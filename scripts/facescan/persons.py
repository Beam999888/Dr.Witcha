"""
Person profiles: train the AI on someone's photos, store their face signature.

Training is deliberately tolerant of messy input. Folders of photos collected
from the web are usually *group* shots that merely contain the target, so
"take the biggest face in each photo" silently builds a profile of whoever
happened to stand closest to the camera.

Instead we use the one thing the folder guarantees — the target is in every
photo — and isolate the identity that recurs across the most photos.
"""

import json
import logging
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

from .paths import IMAGE_EXTENSIONS, PERSONS_ROOT, person_dir, training_dir

log = logging.getLogger("facescan.persons")

# Threshold for deciding two faces are the same person while grouping the
# training folder. Same-person pairs measure ~0.65+, different people ~0.0-0.25.
IDENTITY_CLUSTER_THRESHOLD = 0.35

# Below this, the reference set probably still mixes two or more people.
MIN_HEALTHY_COHESION = 0.45


@dataclass
class Profile:
    person_id: str
    name: str
    role: str = ""
    embedding_count: int = 0
    source_images: int = 0
    rejected_images: int = 0
    cohesion: float = 0.0
    trained_at: str = ""
    model: str = "ArcFace-512 (InsightFace buffalo_l)"

    def to_dict(self) -> Dict:
        return asdict(self)


def list_persons() -> List[Dict]:
    """Every trained person, plus untrained folders that are ready to train."""
    found: Dict[str, Dict] = {}

    if PERSONS_ROOT.exists():
        for d in sorted(PERSONS_ROOT.iterdir()):
            pf = d / "profile.json"
            if pf.exists():
                data = json.loads(pf.read_text(encoding="utf-8"))
                data["trained"] = (d / "embeddings.npy").exists()
                found[data["person_id"]] = data

    from .paths import TRAINING_ROOT
    if TRAINING_ROOT.exists():
        for d in sorted(TRAINING_ROOT.iterdir()):
            if not d.is_dir() or d.name in found:
                continue
            n = len([p for p in d.iterdir()
                     if p.suffix.lower() in IMAGE_EXTENSIONS])
            if n:
                found[d.name] = {
                    "person_id": d.name,
                    "name": d.name,
                    "trained": False,
                    "source_images": n,
                    "embedding_count": 0,
                }

    return list(found.values())


def collect_training_images(person_id: str, images_dir: Optional[Path] = None) -> List[Path]:
    d = images_dir or training_dir(person_id)
    if not d.exists():
        return []
    return sorted(
        p for p in d.rglob("*")
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    )


def train_person(
    person_id: str,
    embedder,
    name: str = "",
    role: str = "",
    images_dir: Optional[Path] = None,
    threshold: float = IDENTITY_CLUSTER_THRESHOLD,
) -> Tuple[np.ndarray, Profile]:
    """
    Build a clean face signature for one person.

      1. Extract every face from every training photo.
      2. Score each face by how many *other* photos contain a similar face.
         The target recurs across the folder; a bystander appears once.
      3. Seed from the best-supported face, then refine a centroid, keeping at
         most one face per photo — the one matching the centroid, not the
         largest one.

    Returns the reference embeddings and the saved profile.
    """
    paths = collect_training_images(person_id, images_dir)
    if not paths:
        raise FileNotFoundError(
            f"No training images for '{person_id}'. "
            f"Put photos in {training_dir(person_id)}"
        )

    log.info(f"Training '{person_id}' from {len(paths)} photo(s)...")

    # 1. every face from every photo
    embs: List[np.ndarray] = []
    srcs: List[str] = []
    unreadable = 0
    faceless: List[str] = []

    for p in paths:
        img = cv2.imread(str(p))
        if img is None:
            unreadable += 1
            continue
        faces = embedder.get_embeddings(img)
        if not faces:
            faceless.append(p.name)
            continue
        for e in faces:
            embs.append(e)
            srcs.append(p.name)

    if not embs:
        raise ValueError(
            f"No faces found in any training photo for '{person_id}'."
        )

    E = np.asarray(embs, dtype=np.float32)
    E /= np.linalg.norm(E, axis=1, keepdims=True)
    src = np.asarray(srcs)
    n_images = len(set(srcs))
    log.info(f"  {len(E)} candidate face(s) across {n_images} photo(s).")

    # 2. cross-photo support
    S = E @ E.T
    support = np.array([
        len(set(src[np.where(S[i] >= threshold)[0]]) - {src[i]})
        for i in range(len(E))
    ])
    seed = int(np.argmax(support))

    if support[seed] == 0 and n_images > 1:
        log.warning(
            "No face recurs across photos — the folder may show different "
            "people, or every photo may be too different to link. Falling back "
            "to the single clearest face."
        )

    # 3. refine centroid, at most one face per photo
    members = np.where(S[seed] >= threshold)[0]
    centroid = E[members].mean(axis=0)
    centroid /= np.linalg.norm(centroid)

    chosen: Dict[str, Tuple[int, float]] = {}
    for _ in range(3):
        sims = E @ centroid
        chosen = {}
        for i, fname in enumerate(src):
            if sims[i] < threshold:
                continue
            if fname not in chosen or sims[i] > chosen[fname][1]:
                chosen[fname] = (i, float(sims[i]))
        if not chosen:
            break
        idxs = [v[0] for v in chosen.values()]
        centroid = E[idxs].mean(axis=0)
        centroid /= np.linalg.norm(centroid)

    if not chosen:
        # Single usable photo, or nothing clustered: keep the seed alone.
        chosen = {src[seed]: (seed, 1.0)}

    idxs = sorted(v[0] for v in chosen.values())
    reference = E[idxs].astype(np.float32)

    # cohesion = how tightly the kept faces agree; low means mixed identities
    if len(reference) > 1:
        C = reference / np.linalg.norm(reference, axis=1, keepdims=True)
        Sc = C @ C.T
        np.fill_diagonal(Sc, np.nan)
        cohesion = float(np.nanmean(Sc))
    else:
        cohesion = 1.0

    rejected = sorted(set(srcs) - set(chosen.keys()))
    log.info(
        f"  Reference set: {len(reference)} face(s) from {len(chosen)} photo(s); "
        f"{len(E) - len(reference)} bystander face(s) discarded."
    )
    log.info(f"  Cohesion: {cohesion:.3f}")
    if cohesion < MIN_HEALTHY_COHESION:
        log.warning(
            f"  Cohesion below {MIN_HEALTHY_COHESION} — the photos may show more "
            f"than one person. Check the folder before trusting scan results."
        )
    if rejected:
        preview = ", ".join(rejected[:6]) + (" ..." if len(rejected) > 6 else "")
        log.info(f"  {len(rejected)} photo(s) contributed no matching face: {preview}")
    if faceless:
        log.info(f"  {len(faceless)} photo(s) had no detectable face.")
    if unreadable:
        log.info(f"  {unreadable} file(s) could not be read.")

    profile = Profile(
        person_id=person_id,
        name=name or person_id,
        role=role,
        embedding_count=len(reference),
        source_images=n_images,
        rejected_images=len(rejected),
        cohesion=round(cohesion, 4),
        trained_at=datetime.now().isoformat(timespec="seconds"),
    )
    save_profile(profile, reference)
    return reference, profile


def save_profile(profile: Profile, reference: np.ndarray) -> None:
    d = person_dir(profile.person_id)
    d.mkdir(parents=True, exist_ok=True)
    np.save(str(d / "embeddings.npy"), reference)
    (d / "profile.json").write_text(
        json.dumps(profile.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    log.info(f"Saved profile -> {d}")


def load_profile(person_id: str) -> Tuple[np.ndarray, Profile]:
    d = person_dir(person_id)
    emb_path, prof_path = d / "embeddings.npy", d / "profile.json"
    if not emb_path.exists():
        raise FileNotFoundError(
            f"'{person_id}' is not trained yet. Run:  train {person_id}"
        )
    reference = np.load(str(emb_path))
    profile = Profile(**json.loads(prof_path.read_text(encoding="utf-8"))) \
        if prof_path.exists() else Profile(person_id=person_id, name=person_id)
    return reference, profile
