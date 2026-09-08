"""
Feed scan results into the website's data file.

Reads output/persons/<person_id>/results.json and merges the face-verified
images into src/data/activities.ts (and its activities.json mirror).

Merging, not replacing: the site already holds activities the scan did not
cover (it goes back to 2013, a scan may only cover recent years), and those
entries carry hand-written context text worth keeping. Existing activities
gain any newly-found images; activities the site has never seen are added,
with their description pulled from the news page.

Usage:
    python scripts/export_to_site.py wichcha_chimploy
    python scripts/export_to_site.py wichcha_chimploy --dry-run
"""

import argparse
import json
import logging
import re
import shutil
import sys
from collections import OrderedDict
from datetime import datetime
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))

from facescan.paths import PROJECT_DIR, person_dir
from facescan.scraper import DusitScraper

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger("export_to_site")

DATA_DIR = PROJECT_DIR / "src" / "data"
TS_FILE = DATA_DIR / "activities.ts"
JSON_FILE = DATA_DIR / "activities.json"

TS_HEADER = """export interface Activity {
  id: string;
  images: string[];
  date: string;
  year: number; // พ.ศ.
  title: string;
  context: string;
  what: string;
  where: string;
  how: string;
  sourceUrls?: string[];
}

export const activities: Activity[] = """

DEFAULT_HOW = "เข้าร่วมกิจกรรมและดำเนินงานตามภารกิจของมหาวิทยาลัย"
DEFAULT_WHERE = "มหาวิทยาลัยสวนดุสิต"


def load_existing() -> List[Dict]:
    """Pull the activity array out of the .ts file."""
    if not TS_FILE.exists():
        return []
    text = TS_FILE.read_text(encoding="utf-8")
    decl = text.find("export const activities")
    if decl == -1:
        raise ValueError("Could not locate the activities array in activities.ts")
    # Anchor past the '=' so the '[]' in the `Activity[]` type annotation
    # is not mistaken for the start of the array.
    eq = text.find("=", decl)
    start = text.find("[", eq)
    end = text.rfind("]")
    if eq == -1 or start == -1 or end == -1:
        raise ValueError("Could not locate the activities array in activities.ts")
    return json.loads(text[start:end + 1])


def fetch_context(scraper: DusitScraper, url: str) -> str:
    """First slice of the news article body, used as the activity description."""
    soup = scraper.fetch(url)
    if soup is None:
        return ""
    for sel in ("div.post-content", "div.entry-content", "article"):
        node = soup.select_one(sel)
        if not node:
            continue
        text = re.sub(r"\s+", " ", node.get_text(" ", strip=True)).strip()
        if len(text) > 40:
            return text[:400] + ("..." if len(text) > 400 else "")
    return ""


def write_outputs(activities: List[Dict], dry_run: bool) -> None:
    body = json.dumps(activities, ensure_ascii=False, indent=2)
    if dry_run:
        log.info("--dry-run: not writing files")
        return

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for f in (TS_FILE, JSON_FILE):
        if f.exists():
            backup = f.with_suffix(f.suffix + f".{stamp}.bak")
            shutil.copy2(f, backup)
            log.info(f"backup -> {backup.name}")

    TS_FILE.write_text(TS_HEADER + body + ";\n", encoding="utf-8")
    JSON_FILE.write_text(body + "\n", encoding="utf-8")
    log.info(f"wrote {TS_FILE.relative_to(PROJECT_DIR)} and "
             f"{JSON_FILE.relative_to(PROJECT_DIR)}")


def main():
    ap = argparse.ArgumentParser(description="Merge scan results into the website data")
    ap.add_argument("person_id")
    ap.add_argument("--dry-run", action="store_true", help="report changes without writing")
    ap.add_argument("--no-context", action="store_true",
                    help="skip fetching description text for new activities")
    ap.add_argument("--min-year", type=int, metavar="BE",
                    help="drop activities before this Buddhist-era year "
                         "(e.g. 2560), applied to both existing and new entries")
    args = ap.parse_args()

    results_file = person_dir(args.person_id) / "results.json"
    if not results_file.exists():
        log.error(f"No scan results for '{args.person_id}' at {results_file}")
        sys.exit(1)

    data = json.loads(results_file.read_text(encoding="utf-8"))
    matches = data.get("matched_images", [])
    if not matches:
        log.error("Scan results contain no matched images.")
        sys.exit(1)

    # Group the face-verified images by activity, keeping match order.
    grouped: "OrderedDict[str, Dict]" = OrderedDict()
    for m in matches:
        key = f"{m['activity_year']}-{m['article_id']}"
        g = grouped.setdefault(key, {
            "id": key,
            "year": m["thai_year"],
            "title": m["activity_title"],
            "date": f"ปี พ.ศ. {m['thai_year']}",
            "source": m["source_page"],
            "images": [],
        })
        if m["image_url"] not in g["images"]:
            g["images"].append(m["image_url"])

    existing = load_existing()
    by_id = {a["id"]: a for a in existing}
    log.info(f"site has {len(existing)} activities / "
             f"{sum(len(a['images']) for a in existing):,} images")
    log.info(f"scan has {len(grouped)} activities / {len(matches):,} verified images")

    scraper = DusitScraper()
    added_activities = 0
    added_images = 0

    for key, g in grouped.items():
        if key in by_id:
            act = by_id[key]
            before = len(act["images"])
            have = set(act["images"])
            act["images"].extend(u for u in g["images"] if u not in have)
            gained = len(act["images"]) - before
            added_images += gained
            urls = act.setdefault("sourceUrls", [])
            if g["source"] not in urls:
                urls.append(g["source"])
        else:
            context = "" if args.no_context else fetch_context(scraper, g["source"])
            entry = {
                "id": key,
                "year": g["year"],
                "images": g["images"],
                "date": g["date"],
                "title": g["title"],
                "context": context or g["title"],
                "what": g["title"],
                "where": DEFAULT_WHERE,
                "how": DEFAULT_HOW,
                "sourceUrls": [g["source"]],
            }
            existing.append(entry)
            by_id[key] = entry
            added_activities += 1
            added_images += len(g["images"])
            log.info(f"  + {key} ({len(g['images'])} images) {g['title'][:45]}")

    if args.min_year:
        before_a = len(existing)
        before_i = sum(len(a["images"]) for a in existing)
        existing = [a for a in existing if int(a.get("year", 0)) >= args.min_year]
        dropped_a = before_a - len(existing)
        dropped_i = before_i - sum(len(a["images"]) for a in existing)
        log.info(f"min-year {args.min_year}: dropped {dropped_a} activities / "
                 f"{dropped_i} images from before พ.ศ. {args.min_year}")

    existing.sort(key=lambda a: (-int(a.get("year", 0)), a.get("id", "")))

    total_images = sum(len(a["images"]) for a in existing)
    log.info("-" * 60)
    log.info(f"new activities : {added_activities}")
    log.info(f"new images     : {added_images}")
    log.info(f"site total     : {len(existing)} activities / {total_images:,} images")

    write_outputs(existing, args.dry_run)


if __name__ == "__main__":
    main()
