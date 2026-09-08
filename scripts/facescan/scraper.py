"""
Pull activity metadata (what it was, what date) and gallery image URLs
from a dusit.ac.th page.
"""

import logging
import re
import time
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin

import cv2
import numpy as np
import requests
from bs4 import BeautifulSoup

from .paths import HEADERS, IMAGE_EXTENSIONS

log = logging.getLogger("facescan.scraper")

REQUEST_TIMEOUT = 15

THAI_MONTHS = {
    "มกราคม": 1, "กุมภาพันธ์": 2, "มีนาคม": 3, "เมษายน": 4,
    "พฤษภาคม": 5, "มิถุนายน": 6, "กรกฎาคม": 7, "สิงหาคม": 8,
    "กันยายน": 9, "ตุลาคม": 10, "พฤศจิกายน": 11, "ธันวาคม": 12,
    "ม.ค.": 1, "ก.พ.": 2, "มี.ค.": 3, "เม.ย.": 4, "พ.ค.": 5, "มิ.ย.": 6,
    "ก.ค.": 7, "ส.ค.": 8, "ก.ย.": 9, "ต.ค.": 10, "พ.ย.": 11, "ธ.ค.": 12,
}

_THAI_DATE_RES = [
    re.compile(
        r"(\d{1,2})\s*(มกราคม|กุมภาพันธ์|มีนาคม|เมษายน|พฤษภาคม|มิถุนายน|"
        r"กรกฎาคม|สิงหาคม|กันยายน|ตุลาคม|พฤศจิกายน|ธันวาคม)\s*(?:พ\.ศ\.\s*)?(\d{4})"
    ),
    re.compile(
        r"(\d{1,2})\s*(ม\.ค\.|ก\.พ\.|มี\.ค\.|เม\.ย\.|พ\.ค\.|มิ\.ย\.|"
        r"ก\.ค\.|ส\.ค\.|ก\.ย\.|ต\.ค\.|พ\.ย\.|ธ\.ค\.)\s*(\d{2,4})"
    ),
]


class DusitScraper:
    def __init__(self, delay: float = 0.3):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.delay = delay

    def fetch(self, url: str) -> Optional[BeautifulSoup]:
        try:
            r = self.session.get(url, timeout=REQUEST_TIMEOUT)
            r.raise_for_status()
            return BeautifulSoup(r.content, "lxml")
        except Exception as e:
            log.debug(f"fetch failed {url}: {e}")
            return None

    # ── metadata ──
    def metadata(self, soup: BeautifulSoup, activity: Dict) -> Dict:
        title = ""
        t = soup.find("h1", class_="entry-title") or soup.find("h1")
        if t:
            title = t.get_text(strip=True)

        date_str = ""
        year = activity["year"]

        tag = soup.find("time", class_="entry-date") or soup.find("time")
        if tag and tag.get("datetime"):
            try:
                dt = datetime.fromisoformat(tag["datetime"].replace("Z", "+00:00"))
                date_str, year = dt.strftime("%Y-%m-%d"), dt.year
            except Exception:
                pass

        if not date_str:
            meta = soup.find("meta", {"property": "article:published_time"})
            if meta and meta.get("content"):
                try:
                    dt = datetime.fromisoformat(meta["content"].replace("Z", "+00:00"))
                    date_str, year = dt.strftime("%Y-%m-%d"), dt.year
                except Exception:
                    pass

        if not date_str:
            text = soup.get_text()
            for rx in _THAI_DATE_RES:
                m = rx.search(text)
                if not m:
                    continue
                day, mon, yr = int(m.group(1)), m.group(2), int(m.group(3))
                if yr > 2500:          # Buddhist year
                    year = yr - 543
                elif yr < 100:         # two-digit Buddhist year
                    year = 2500 + yr - 543
                else:
                    year = yr
                if THAI_MONTHS.get(mon):
                    date_str = f"{year}-{THAI_MONTHS[mon]:02d}-{day:02d}"
                break

        if not date_str:
            date_str = f"{year}-01-01"

        return {
            "title": title or f"กิจกรรม {activity['article_id']}",
            "date": date_str,
            "year": year,
            "thai_year": year + 543,
            "article_id": activity["article_id"],
            "source_url": activity["base_url"],
        }

    # ── gallery images ──
    def gallery_images(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        urls = set()

        for a in soup.select("div.ngg-gallery-thumbnail a, a.ngg-fancybox, a[data-image-id]"):
            href = a.get("href", "")
            if href and any(href.lower().endswith(e) for e in IMAGE_EXTENSIONS):
                urls.add(urljoin(base_url, href))

        for a in soup.find_all("a", href=True):
            href = a["href"]
            if ("wp-content/gallery/" in href or "wp-content/uploads/" in href) and \
               any(href.lower().endswith(e) for e in IMAGE_EXTENSIONS):
                urls.add(urljoin(base_url, href))

        for img in soup.find_all("img"):
            src = img.get("src", "")
            if "wp-content/gallery/" in src or "wp-content/uploads/" in src:
                urls.add(urljoin(base_url, src))
            for entry in (img.get("srcset") or "").split(","):
                parts = entry.strip().split()
                if not parts:
                    continue
                cand = urljoin(base_url, parts[0])
                if "wp-content/gallery/" in cand or "wp-content/uploads/" in cand:
                    urls.add(cand)

        # Normalise to the full-size original.
        #   WordPress:  name-1024x768.jpg      -> name.jpg
        #   NextGEN:    .../thumbs/thumbs_X.jpg -> .../X.jpg
        # Galleries link both the thumbnail and the original, so normalising
        # collapses each pair into a single full-resolution download — the
        # thumbnails are only 240x160 and recognise noticeably worse.
        cleaned = set()
        for u in urls:
            u = re.sub(r"-\d+x\d+(?=\.\w+$)", "", u)
            u = re.sub(r"/thumbs/thumbs_", "/", u)
            if any(u.lower().endswith(e) for e in IMAGE_EXTENSIONS):
                cleaned.add(u)
        return sorted(cleaned)

    def find_gallery_pages(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Follow NextGEN pagination links found on the first page."""
        pages = set()
        for a in soup.find_all("a", href=True):
            m = re.search(r"/nggallery/page/(\d+)", a["href"])
            if m:
                pages.add(f"{base_url}/nggallery/page/{int(m.group(1))}")
        return sorted(pages)

    def scrape(self, activity: Dict) -> Tuple[Dict, List[str]]:
        """Metadata plus every gallery image across all paginated gallery pages."""
        pages = list(activity.get("pages") or [activity["base_url"]])
        meta: Optional[Dict] = None
        images = set()
        visited = set()

        first = self.fetch(pages[0])
        if first is not None:
            meta = self.metadata(first, activity)
            images.update(self.gallery_images(first, pages[0]))
            visited.add(pages[0])
            for p in self.find_gallery_pages(first, activity["base_url"]):
                if p not in pages:
                    pages.append(p)

        for p in pages:
            if p in visited:
                continue
            soup = self.fetch(p)
            visited.add(p)
            if soup is None:
                continue
            if meta is None:
                meta = self.metadata(soup, activity)
            images.update(self.gallery_images(soup, p))
            time.sleep(self.delay)

        if meta is None:
            meta = {
                "title": f"กิจกรรม {activity['article_id']}",
                "date": f"{activity['year']}-01-01",
                "year": activity["year"],
                "thai_year": activity["year"] + 543,
                "article_id": activity["article_id"],
                "source_url": activity["base_url"],
            }
        return meta, sorted(images)

    def download_image(self, url: str) -> Optional[np.ndarray]:
        try:
            r = self.session.get(url, timeout=REQUEST_TIMEOUT)
            r.raise_for_status()
            return cv2.imdecode(np.frombuffer(r.content, np.uint8), cv2.IMREAD_COLOR)
        except Exception:
            return None
