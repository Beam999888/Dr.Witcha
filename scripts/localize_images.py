"""
Pull the activity photos local, resized, so the deployed site doesn't hotlink them.

The photos live on dusit.ac.th at full camera resolution — measured average
748 KB each, with individual images taking 11-22 seconds to arrive. The Security
grid alone shows 294 of them, so a visitor would be asked for ~215 MB from a slow
origin behind the browser's 6-connections-per-host limit: the page stays dark for
minutes. Netlify serves these from its CDN instead, and lazy loading means a
visitor only fetches the handful of cards actually on screen.

Writes:
  public/img/<sha1>.jpg      resized photo
  src/data/localImages.json  original URL -> /img/<sha1>.jpg

Photos not in the map fall back to the original URL, so a partial run is safe.

    python scripts/localize_images.py                 # what the grids show
    python scripts/localize_images.py --all           # every photo, incl. albums
    python scripts/localize_images.py --width 900
"""

import argparse
import hashlib
import io
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib import error, request

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
ACTIVITIES = ROOT / "src" / "data" / "activities.json"
IMG_DIR = ROOT / "public" / "img"
MAP_FILE = ROOT / "src" / "data" / "localImages.json"

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def name_for(url: str) -> str:
    return hashlib.sha1(url.encode()).hexdigest()[:16] + ".jpg"


def fetch_resize(url: str, width: int, quality: int) -> int | None:
    """Download one photo and write it resized. Returns bytes written."""
    out = IMG_DIR / name_for(url)
    if out.exists():
        return out.stat().st_size
    try:
        req = request.Request(url, headers=UA)
        with request.urlopen(req, timeout=90) as r:
            raw = r.read()
    except (error.URLError, TimeoutError, OSError):
        return None

    try:
        im = Image.open(io.BytesIO(raw))
        im = ImageOps.exif_transpose(im)
        if im.mode not in ("RGB", "L"):
            im = im.convert("RGB")
        if im.width > width:
            h = round(im.height * width / im.width)
            im = im.resize((width, h), Image.LANCZOS)
        im.save(out, "JPEG", quality=quality, optimize=True, progressive=True)
    except Exception:
        out.unlink(missing_ok=True)
        return None
    return out.stat().st_size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-activity", type=int, default=2,
                    help="photos per activity (grids show 2); ignored with --all")
    ap.add_argument("--all", action="store_true", help="every photo, album included")
    ap.add_argument("--width", type=int, default=800)
    ap.add_argument("--quality", type=int, default=78)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    activities = json.load(io.open(ACTIVITIES, encoding="utf-8"))
    urls = []
    for act in activities:
        imgs = act.get("images") or []
        urls.extend(imgs if args.all else imgs[: args.per_activity])
    urls = list(dict.fromkeys(urls))

    IMG_DIR.mkdir(parents=True, exist_ok=True)
    mapping = {}
    if MAP_FILE.exists():
        mapping = json.load(io.open(MAP_FILE, encoding="utf-8"))

    print(f"photos to host : {len(urls):,}")
    print(f"target width   : {args.width}px  q{args.quality}")

    ok = fail = 0
    total_bytes = 0
    t0 = time.time()

    def work(u):
        return u, fetch_resize(u, args.width, args.quality)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for i, (url, size) in enumerate(pool.map(work, urls), 1):
            if size is None:
                fail += 1
            else:
                ok += 1
                total_bytes += size
                mapping[url] = "/img/" + name_for(url)
            if i % 25 == 0 or i == len(urls):
                rate = i / max(1e-9, time.time() - t0)
                print(f"  {i}/{len(urls)}  ok={ok} fail={fail}  "
                      f"{rate:.1f}/s  eta {(len(urls)-i)/max(1e-9,rate)/60:.1f} min",
                      flush=True)
                io.open(MAP_FILE, "w", encoding="utf-8").write(
                    json.dumps(mapping, ensure_ascii=False, indent=0))

    io.open(MAP_FILE, "w", encoding="utf-8").write(
        json.dumps(mapping, ensure_ascii=False, indent=0))

    print()
    print(f"wrote {len(mapping):,} photos to public/img")
    print(f"  hosted    : {total_bytes/1024/1024:.1f} MB"
          f"  (avg {total_bytes/max(1,ok)/1024:.0f} KB)")
    print(f"  failed    : {fail}")
    print(f"  map       : {MAP_FILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
