"""Shared filesystem layout for the facescan package."""

from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = SCRIPTS_DIR.parent
BACKEND_DIR = PROJECT_DIR / "backend"

# Where the user drops training photos: backend/training_data/<person_id>/
TRAINING_ROOT = BACKEND_DIR / "training_data"

# Where per-person results live: output/persons/<person_id>/
PERSONS_ROOT = PROJECT_DIR / "output" / "persons"

# Shared pool of discovered dusit.ac.th activity URLs.
URL_POOL = PROJECT_DIR / "output" / "discovered_urls.json"

# Legacy hand-curated URL list (usable as a discovery source).
LEGACY_URL_FILE = PROJECT_DIR / "URLDR.Witcha.txt"

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/*,*/*;q=0.8",
    "Accept-Language": "th,en;q=0.9",
}


def training_dir(person_id: str) -> Path:
    """Folder holding a person's training photos."""
    return TRAINING_ROOT / person_id


def person_dir(person_id: str) -> Path:
    """Folder holding a person's profile, embeddings and scan results."""
    return PERSONS_ROOT / person_id
