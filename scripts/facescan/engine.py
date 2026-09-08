"""
Face detection (YOLOv8) and identity confirmation (ArcFace 512-D).

The two stages do different jobs and neither replaces the other:

  YOLOv8    fast gate — is there a person/face in this image at all?
            Skips the expensive stage on empty images.
  ArcFace   confirms *who* it is, via cosine similarity against a person's
            reference embeddings.
"""

import logging
from typing import Dict, List, Optional, Tuple

import numpy as np

log = logging.getLogger("facescan.engine")

# Same-person pairs score ~0.65+; different people ~0.0-0.25 on this data.
DEFAULT_MATCH_THRESHOLD = 0.40
DEFAULT_YOLO_CONF = 0.30


class FaceEmbedder:
    """Extracts ArcFace 512-D embeddings using InsightFace (SCRFD + ArcFace)."""

    def __init__(self, det_size: Tuple[int, int] = (640, 640)):
        from insightface.app import FaceAnalysis

        log.info("Loading InsightFace (SCRFD + ArcFace)...")
        self.app = FaceAnalysis(
            name="buffalo_l",
            providers=["CPUExecutionProvider"],
            allowed_modules=["detection", "recognition"],
        )
        self.app.prepare(ctx_id=-1, det_size=det_size)
        log.info("InsightFace ready.")

    def get_faces(self, image: np.ndarray) -> List[Dict]:
        """All faces in the image, each with its embedding and box."""
        out = []
        for f in self.app.get(image):
            if f.normed_embedding is None:
                continue
            x1, y1, x2, y2 = (int(v) for v in f.bbox)
            out.append({
                "embedding": f.normed_embedding,
                "bbox": [x1, y1, x2, y2],
                "det_score": float(f.det_score),
            })
        return out

    def get_embeddings(self, image: np.ndarray) -> List[np.ndarray]:
        return [f["embedding"] for f in self.get_faces(image)]


class YOLOFaceDetector:
    """
    YOLOv8 detector used as a fast pre-filter.

    Prefers a face-specific model when one is present next to the project;
    otherwise falls back to the official yolov8n.pt and keeps only the
    'person' class. Measured on this site the fallback misses nothing that
    ArcFace would have matched (0 false negatives over a 60-image sample).
    """

    def __init__(self, model_path: str = "yolov8n-face.pt", conf: float = DEFAULT_YOLO_CONF):
        from ultralytics import YOLO

        self.conf = conf
        try:
            self.model = YOLO(model_path)
            self.face_model = True
            log.info(f"YOLOv8 face model loaded: {model_path}")
        except Exception:
            self.model = YOLO("yolov8n.pt")
            self.face_model = False
            log.info("YOLOv8n (person class) loaded as detection gate.")

    def detect(self, image: np.ndarray) -> List[Dict]:
        h, w = image.shape[:2]
        results = self.model.predict(image, conf=self.conf, verbose=False)

        found = []
        for r in results:
            for box in r.boxes:
                cls = int(box.cls[0])
                # yolov8n.pt: class 0 == person. A face model has one class.
                if not self.face_model and cls != 0:
                    continue

                b = box.xyxy[0].cpu().numpy()
                x1, y1 = max(0, int(b[0])), max(0, int(b[1]))
                x2, y2 = min(w, int(b[2])), min(h, int(b[3]))
                if x2 - x1 < 20 or y2 - y1 < 20:
                    continue

                found.append({
                    "bbox": [x1, y1, x2, y2],
                    "confidence": round(float(box.conf[0]), 4),
                })
        return found


class FaceMatcher:
    """Cosine-similarity matcher against one person's reference embeddings."""

    def __init__(self, reference: np.ndarray, threshold: float = DEFAULT_MATCH_THRESHOLD):
        ref = np.asarray(reference, dtype=np.float64)
        self.ref = ref / np.linalg.norm(ref, axis=1, keepdims=True)
        self.threshold = threshold

    def best_similarity(self, embedding: np.ndarray) -> float:
        emb = np.asarray(embedding, dtype=np.float64).flatten()
        n = np.linalg.norm(emb)
        if n == 0:
            return 0.0
        return float(np.max(self.ref @ (emb / n)))

    def match(self, embedding: np.ndarray) -> Tuple[bool, float]:
        sim = self.best_similarity(embedding)
        return sim >= self.threshold, sim

    def best_over_faces(self, embeddings: List[np.ndarray]) -> Tuple[bool, float]:
        """Best similarity across every face found in one image."""
        best = 0.0
        for emb in embeddings:
            best = max(best, self.best_similarity(emb))
        return best >= self.threshold, best
