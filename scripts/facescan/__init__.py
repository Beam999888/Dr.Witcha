"""
facescan — train the AI on anyone's photos, then find them on dusit.ac.th.

Pipeline: YOLOv8 detects faces, ArcFace (512-D) confirms identity.

Modules:
    engine     detection / embedding / matching
    persons    person profiles and training
    discover   crawl dusit.ac.th for activity pages
    scraper    pull gallery images + activity metadata from a page
    report     render the matched-image report
"""

from .paths import (
    TRAINING_ROOT,
    PERSONS_ROOT,
    URL_POOL,
    person_dir,
    training_dir,
)

__all__ = [
    "TRAINING_ROOT",
    "PERSONS_ROOT",
    "URL_POOL",
    "person_dir",
    "training_dir",
]
