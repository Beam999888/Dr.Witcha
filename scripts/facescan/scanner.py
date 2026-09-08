"""
Scan dusit.ac.th activity pages for one trained person.

Per image: YOLOv8 gates, ArcFace confirms identity. Only images containing the
target are kept, each recorded with the activity, date and year it came from.
Progress is checkpointed so an interrupted scan resumes instead of restarting.
"""

import csv
import json
import logging
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import cv2

from .engine import FaceMatcher
from .paths import person_dir
from .scraper import DusitScraper

log = logging.getLogger("facescan.scanner")


class Scanner:
    def __init__(
        self,
        person_id: str,
        profile,
        reference,
        embedder,
        detector,
        threshold: float,
        save_images: bool = True,
        download_workers: int = 8,
    ):
        self.person_id = person_id
        self.profile = profile
        self.embedder = embedder
        self.detector = detector
        self.matcher = FaceMatcher(reference, threshold=threshold)
        self.threshold = threshold
        self.save_images = save_images
        self.download_workers = download_workers

        self.dir = person_dir(person_id)
        self.matched_dir = self.dir / "matched_images"
        self.results_json = self.dir / "results.json"
        self.results_csv = self.dir / "results.csv"
        self.progress_file = self.dir / "progress.json"

        self.dir.mkdir(parents=True, exist_ok=True)
        if save_images:
            self.matched_dir.mkdir(parents=True, exist_ok=True)

        self.results: List[Dict] = []
        self.done_activities: set = set()
        self.images_scanned = 0
        self.faces_detected = 0
        self._load_state()

    # ── checkpointing ──
    def _load_state(self):
        if self.results_json.exists():
            data = json.loads(self.results_json.read_text(encoding="utf-8"))
            self.results = data.get("matched_images", [])
        if self.progress_file.exists():
            p = json.loads(self.progress_file.read_text(encoding="utf-8"))
            self.done_activities = set(p.get("done_activities", []))
            self.images_scanned = p.get("images_scanned", 0)
            self.faces_detected = p.get("faces_detected", 0)
        if self.results or self.done_activities:
            log.info(
                f"Resuming: {len(self.results)} match(es), "
                f"{len(self.done_activities)} activity(ies) already scanned."
            )

    def _save_state(self):
        self.progress_file.write_text(
            json.dumps({
                "done_activities": sorted(self.done_activities),
                "images_scanned": self.images_scanned,
                "faces_detected": self.faces_detected,
            }, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        self.results_json.write_text(
            json.dumps({
                "person": self.profile.to_dict(),
                "config": {
                    "detector": "YOLOv8",
                    "recognition": "ArcFace-512 (InsightFace buffalo_l)",
                    "match_threshold": self.threshold,
                },
                "statistics": {
                    "images_scanned": self.images_scanned,
                    "faces_detected": self.faces_detected,
                    "matched": len(self.results),
                    "match_rate_pct": round(
                        len(self.results) / max(self.images_scanned, 1) * 100, 2
                    ),
                },
                "generated_at": datetime.now().isoformat(timespec="seconds"),
                "matched_images": self.results,
            }, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _write_csv(self):
        if not self.results:
            return
        cols = [
            "match_id", "activity_title", "activity_date", "activity_year",
            "thai_year", "source_page", "image_url", "filename",
            "similarity", "faces_in_image",
        ]
        with open(self.results_csv, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(self.results)

    # ── one image ──
    def _check_image(self, url, img, meta, aid, max_matches) -> bool:
        """Run the two-stage pipeline on one image. True if it matched."""
        if img is None or len(self.results) >= max_matches:
            return False
        self.images_scanned += 1

        # YOLOv8 gate — skip images with nobody in them.
        boxes = self.detector.detect(img)
        if not boxes:
            return False
        self.faces_detected += len(boxes)

        # ArcFace — is it actually our person?
        embeddings = self.embedder.get_embeddings(img)
        if not embeddings:
            return False
        is_match, sim = self.matcher.best_over_faces(embeddings)
        if not is_match:
            return False

        n = len(self.results) + 1
        filename = f"{self.person_id}_{n:04d}_{aid}.jpg"
        if self.save_images:
            cv2.imwrite(str(self.matched_dir / filename), img)

        self.results.append({
            "match_id": n,
            "image_url": url,
            "filename": filename,
            "activity_title": meta["title"],
            "activity_date": meta["date"],
            "activity_year": meta["year"],
            "thai_year": meta["thai_year"],
            "article_id": aid,
            "source_page": meta["source_url"],
            "similarity": round(sim, 4),
            "faces_in_image": len(embeddings),
            "scanned_at": datetime.now().isoformat(timespec="seconds"),
        })
        if n % 10 == 0:
            log.info(f"  ★ match #{n} (sim {sim:.3f}) — {meta['title'][:40]}")
        return True

    def _scan_urls(self, scraper, urls, meta, aid, max_matches) -> int:
        """Download in parallel (network-bound), analyse in order (CPU-bound)."""
        hits = 0
        if not urls:
            return 0
        with ThreadPoolExecutor(max_workers=self.download_workers) as pool:
            for url, img in zip(urls, pool.map(scraper.download_image, urls)):
                if len(self.results) >= max_matches:
                    break
                if self._check_image(url, img, meta, aid, max_matches):
                    hits += 1
        return hits

    # ── main loop ──
    def run(
        self,
        activities: List[Dict],
        max_matches: int = 1000,
        checkpoint_every: int = 5,
        probe: int = 0,
    ) -> List[Dict]:
        """
        Scan each activity for the target.

        `probe` makes large pools practical: check only the first N images of an
        activity, and read the rest only if the person turned up. Someone who
        attended an event appears in several of its photos, so a probe rarely
        misses them — but it is a sample, so a person present in only one late
        photo of an event can be missed. Use probe=0 for exhaustive scanning.
        """
        scraper = DusitScraper()
        total = len(activities)
        skipped = 0

        for i, activity in enumerate(activities, 1):
            if len(self.results) >= max_matches:
                log.info(f"Reached {max_matches} match(es); stopping.")
                break

            aid = activity["article_id"]
            if aid in self.done_activities:
                continue

            meta, image_urls = scraper.scrape(activity)

            if probe and len(image_urls) > probe:
                head, tail = image_urls[:probe], image_urls[probe:]
                found = self._scan_urls(scraper, head, meta, aid, max_matches)
                if found:
                    log.info(
                        f"[{i}/{total}] {meta['date']} | probe hit -> "
                        f"scanning all {len(image_urls)} | {meta['title'][:40]}"
                    )
                    self._scan_urls(scraper, tail, meta, aid, max_matches)
                else:
                    skipped += 1
            else:
                log.info(
                    f"[{i}/{total}] {meta['date']} | {len(image_urls)} image(s) | "
                    f"{meta['title'][:50]}"
                )
                self._scan_urls(scraper, image_urls, meta, aid, max_matches)

            self.done_activities.add(aid)
            if i % checkpoint_every == 0:
                self._save_state()
                log.info(
                    f"  … {i}/{total} activities | {self.images_scanned:,} images "
                    f"| {len(self.results)} match(es)"
                    + (f" | {skipped} skipped after probe" if probe else "")
                )

        self._save_state()
        self._write_csv()
        return self.results
