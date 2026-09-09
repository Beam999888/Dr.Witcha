"""
Bake the face-scan results into the site bundle.

The Security page draws one box per detected face, coloured by whether the face
is ดร.วิชชา. Those boxes come from the local InsightFace backend, which the
deployed site cannot reach — so a visitor gets "Backend AI ไม่ได้ทำงาน" and no
boxes at all.

The photos never change and neither does the reference face, so the boxes are a
constant. This runs the real backend once over every photo the page can show and
writes the result to src/data/faceScans.json, which ships with the app.

Per-face `similarity` is stored raw, not a yes/no verdict, so the confidence
slider keeps working in the browser with no backend at all.

    python scripts/precompute_face_boxes.py                # first 4 per activity
    python scripts/precompute_face_boxes.py --per-activity 0   # every photo
    python scripts/precompute_face_boxes.py --force        # re-scan what's cached

Needs the backend up: python backend/main.py
"""

import argparse
import io
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib import error, request

ROOT = Path(__file__).resolve().parent.parent
ACTIVITIES = ROOT / "src" / "data" / "activities.json"
OUT = ROOT / "src" / "data" / "faceScans.json"
API = "http://localhost:8000/recognize-face"

# Matches DEFAULT_MATCH_THRESHOLD in scripts/facescan/engine.py. Only used for
# the API call; the stored similarity is threshold-independent.
THRESHOLD = 0.40


def load_json(p, default=None):
    if not p.exists():
        return default
    return json.load(io.open(p, encoding="utf-8"))


def scan(url: str, retries: int = 2) -> dict | None:
    """Ask the backend for one photo's faces. None if it can't be scanned."""
    body = json.dumps({"url": url, "threshold": THRESHOLD}).encode()
    for attempt in range(retries + 1):
        try:
            req = request.Request(
                API, data=body, headers={"Content-Type": "application/json"}
            )
            with request.urlopen(req, timeout=120) as r:
                data = json.load(r)
        except (error.URLError, TimeoutError, json.JSONDecodeError) as e:
            if attempt == retries:
                print(f"  ! {type(e).__name__} {url[-40:]}", flush=True)
                return None
            time.sleep(1 + attempt)
            continue

        if not data.get("success"):
            return None

        # Keep only what the overlay draws, rounded — this ships to every visitor.
        return {
            "personCount": data.get("person_count", 0),
            "faces": [
                {
                    "id": f["face_id"],
                    "x": round(f["center_x_pct"], 2),
                    "y": round(f["center_y_pct"], 2),
                    "w": round(f["width_pct"], 2),
                    "h": round(f["height_pct"], 2),
                    "sim": round(f.get("similarity", 0), 4),
                }
                for f in data.get("face_matches", [])
            ],
        }
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-activity", type=int, default=4,
                    help="photos per activity to bake in; 0 = all")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--force", action="store_true",
                    help="re-scan photos already in faceScans.json")
    args = ap.parse_args()

    activities = load_json(ACTIVITIES)
    if not activities:
        sys.exit(f"no activities at {ACTIVITIES}")

    urls = []
    for act in activities:
        imgs = act.get("images") or []
        urls.extend(imgs if args.per_activity == 0 else imgs[: args.per_activity])
    urls = list(dict.fromkeys(urls))  # de-dupe, keep order

    existing = {} if args.force else (load_json(OUT, {}) or {})
    todo = [u for u in urls if u not in existing]

    print(f"photos on the page : {len(urls):,}")
    print(f"already baked      : {len(urls) - len(todo):,}")
    print(f"to scan            : {len(todo):,}")
    if not todo:
        print("nothing to do")
        return

    results = dict(existing)
    done = failed = 0
    t0 = time.time()

    def work(u):
        return u, scan(u)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for i, (url, res) in enumerate(pool.map(work, todo), 1):
            if res is None:
                failed += 1
            else:
                results[url] = res
                done += 1
            if i % 25 == 0 or i == len(todo):
                rate = i / max(1e-9, time.time() - t0)
                eta = (len(todo) - i) / max(1e-9, rate)
                print(f"  {i}/{len(todo)}  ok={done} fail={failed}  "
                      f"{rate:.1f}/s  eta {eta/60:.1f} min", flush=True)
                io.open(OUT, "w", encoding="utf-8").write(
                    json.dumps(results, ensure_ascii=False, separators=(",", ":")))

    io.open(OUT, "w", encoding="utf-8").write(
        json.dumps(results, ensure_ascii=False, separators=(",", ":")))

    faces = sum(len(v["faces"]) for v in results.values())
    hits = sum(1 for v in results.values()
               if any(f["sim"] >= THRESHOLD for f in v["faces"]))
    size_kb = OUT.stat().st_size / 1024
    print()
    print(f"wrote {OUT.relative_to(ROOT)}  ({size_kb:,.0f} KB)")
    print(f"  photos : {len(results):,}   (failed {failed})")
    print(f"  faces  : {faces:,}")
    print(f"  photos with ดร.วิชชา at >= {THRESHOLD}: {hits:,}")


if __name__ == "__main__":
    main()
