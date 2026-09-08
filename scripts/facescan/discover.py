"""
Discover dusit.ac.th activity pages.

Two sources:
  sitemap  — the site's WordPress sitemap (~40,000 posts, 2013 to today).
             This is what makes scanning for *anyone* possible.
  urlfile  — a hand-curated list, when you already know which pages to look at.
"""

import json
import logging
import re
import time
from pathlib import Path
from typing import Dict, List, Optional

import requests

from .paths import HEADERS, LEGACY_URL_FILE, URL_POOL

log = logging.getLogger("facescan.discover")

SITEMAP_INDEX = "https://www.dusit.ac.th/home/wp-sitemap.xml"
POST_URL_RE = re.compile(r"https://www\.dusit\.ac\.th/home/(\d{4})/(\d+)\.html")

# A handful of permalinks on the site carry a malformed year (e.g. /home/0009/).
# The real date still comes from the page itself, but keep the pool sane.
MIN_YEAR, MAX_YEAR = 2000, 2100


def _session() -> requests.Session:
    s = requests.Session()
    s.headers.update(HEADERS)
    return s


def from_sitemap(
    limit: Optional[int] = None,
    years: Optional[List[int]] = None,
    delay: float = 0.3,
) -> List[Dict]:
    """Walk the WordPress sitemap index and collect every activity page."""
    s = _session()
    log.info(f"Reading sitemap index: {SITEMAP_INDEX}")
    r = s.get(SITEMAP_INDEX, timeout=30)
    r.raise_for_status()

    sub = [
        m for m in re.findall(r"<loc>([^<]+)</loc>", r.text)
        if "posts-post" in m
    ]
    log.info(f"Found {len(sub)} post sitemap(s).")

    seen: Dict[str, Dict] = {}
    for i, sm in enumerate(sub, 1):
        try:
            rr = s.get(sm, timeout=30)
            rr.raise_for_status()
        except Exception as e:
            log.warning(f"  sitemap {sm} failed: {e}")
            continue

        added = 0
        for loc in re.findall(r"<loc>([^<]+)</loc>", rr.text):
            m = POST_URL_RE.fullmatch(loc.strip())
            if not m:
                continue
            year, article_id = int(m.group(1)), m.group(2)
            if not (MIN_YEAR <= year <= MAX_YEAR):
                log.debug(f"  skipping malformed permalink year: {loc}")
                continue
            if years and year not in years:
                continue
            if article_id in seen:
                continue
            seen[article_id] = {
                "base_url": m.group(0),
                "year": year,
                "article_id": article_id,
            }
            added += 1

        log.info(f"  [{i}/{len(sub)}] +{added} (total {len(seen)})")

        if limit and len(seen) >= limit:
            log.info(f"Reached limit of {limit} page(s).")
            break
        time.sleep(delay)

    out = sorted(seen.values(), key=lambda a: (-a["year"], a["article_id"]))
    if limit:
        out = out[:limit]
    return out


def from_search(
    query: str,
    max_pages: int = 60,
    years: Optional[List[int]] = None,
    delay: float = 0.3,
) -> List[Dict]:
    """
    Find activity pages whose text mentions `query` (e.g. a person's surname).

    Far higher yield than the full sitemap: the site's own search narrows tens
    of thousands of pages down to a few hundred. Note it only finds pages that
    *name* the person in text — they appear in plenty of photos without being
    named — so treat this as the high-yield pass, not a complete one.
    """
    s = _session()
    log.info(f"Searching dusit.ac.th for: {query!r}")

    seen: Dict[str, Dict] = {}
    exhausted: set = set()   # every post id encountered, filtered out or not
    for page in range(1, max_pages + 1):
        url = ("https://www.dusit.ac.th/home/" if page == 1
               else f"https://www.dusit.ac.th/home/page/{page}/")
        try:
            r = s.get(url, params={"s": query}, timeout=30)
            if r.status_code != 200:
                break
        except Exception as e:
            log.warning(f"  search page {page} failed: {e}")
            break

        added = 0
        fresh = 0          # posts on this page not seen before, ignoring the year filter
        for loc in set(re.findall(
            r"https://www\.dusit\.ac\.th/home/\d{4}/\d+\.html", r.text
        )):
            m = POST_URL_RE.fullmatch(loc)
            if not m:
                continue
            year, aid = int(m.group(1)), m.group(2)
            if not (MIN_YEAR <= year <= MAX_YEAR):
                continue
            if aid in seen or aid in exhausted:
                continue
            exhausted.add(aid)
            fresh += 1
            if years and year not in years:
                continue
            seen[aid] = {"base_url": loc, "year": year, "article_id": aid}
            added += 1

        log.info(f"  search page {page}: +{added} (total {len(seen)})")
        # Results run newest-first, so with a year filter the early pages can
        # legitimately contribute nothing. Only stop once a page shows no
        # previously-unseen posts at all.
        if fresh == 0:
            break
        time.sleep(delay)

    return sorted(seen.values(), key=lambda a: (-a["year"], a["article_id"]))


def from_url_file(path: Optional[Path] = None) -> List[Dict]:
    """Parse a hand-curated URL list, honouring /nggallery/page/N and N-M ranges."""
    f = path or LEGACY_URL_FILE
    if not f.exists():
        return []

    acts: Dict[str, Dict] = {}
    for line in f.read_text(encoding="utf-8").split("\n"):
        for url in line.strip().split():
            if not url.startswith("http"):
                continue
            url = re.sub(r"^https?://(www\.)?dusit\.ac\.th",
                         "https://www.dusit.ac.th", url)
            m = POST_URL_RE.match(url)
            if not m:
                continue

            base, year, aid = m.group(0), int(m.group(1)), m.group(2)
            acts.setdefault(aid, {
                "base_url": base, "year": year,
                "article_id": aid, "pages": [base],
            })

            pg = re.search(r"/nggallery/page/(\d+)(?:-(\d+))?", url)
            if pg:
                start = int(pg.group(1))
                end = int(pg.group(2)) if pg.group(2) else start
                for p in range(start, end + 1):
                    u = f"{base}/nggallery/page/{p}"
                    if u not in acts[aid]["pages"]:
                        acts[aid]["pages"].append(u)

    return sorted(acts.values(), key=lambda a: (a["year"], a["article_id"]))


def save_pool(activities: List[Dict], path: Optional[Path] = None) -> Path:
    p = path or URL_POOL
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(
        json.dumps(
            {"count": len(activities), "activities": activities},
            ensure_ascii=False, indent=2,
        ),
        encoding="utf-8",
    )
    log.info(f"Saved {len(activities)} activity URL(s) -> {p}")
    return p


def load_pool(path: Optional[Path] = None) -> List[Dict]:
    p = path or URL_POOL
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8")).get("activities", [])
