"""
Face Detector using InsightFace SCRFD.
Detects faces and returns bounding boxes + alignment landmarks.
"""

import cv2
import numpy as np
from typing import List, Dict, Optional


class FaceDetector:
    """Face detection using InsightFace's built-in SCRFD detector."""

    def __init__(self, ctx_id: int = 0, det_size: tuple = (640, 640)):
        """
        Initialize the face detector.

        Args:
            ctx_id: GPU id (-1 for CPU)
            det_size: Detection input size
        """
        from insightface.app import FaceAnalysis
        print("[Detector] Loading InsightFace FaceAnalysis (SCRFD + ArcFace)...")
        self.app = FaceAnalysis(
            name='buffalo_l',
            providers=['CPUExecutionProvider'],
            allowed_modules=['detection', 'recognition'],
        )
        self.app.prepare(ctx_id=ctx_id, det_size=det_size)
        print("[Detector] InsightFace loaded!")

    def detect(self, image: np.ndarray) -> List[Dict]:
        """
        Detect faces in an image.

        Args:
            image: BGR image (OpenCV format)

        Returns:
            List of face dicts with bbox, landmark, embedding, etc.
        """
        faces = self.app.get(image)
        results = []
        h, w = image.shape[:2]

        for face in faces:
            bbox = face.bbox.astype(int)  # [x1, y1, x2, y2]
            x1, y1, x2, y2 = bbox

            # Convert to percentage coordinates
            center_x_pct = round(((x1 + x2) / 2 / w) * 100, 2)
            center_y_pct = round(((y1 + y2) / 2 / h) * 100, 2)
            width_pct = round(((x2 - x1) / w) * 100, 2)
            height_pct = round(((y2 - y1) / h) * 100, 2)

            results.append({
                "bbox": {
                    "x1": int(x1), "y1": int(y1),
                    "x2": int(x2), "y2": int(y2),
                },
                "bbox_pct": {
                    "center_x_pct": center_x_pct,
                    "center_y_pct": center_y_pct,
                    "width_pct": width_pct,
                    "height_pct": height_pct,
                },
                "landmark": face.kps.tolist() if face.kps is not None else None,
                "embedding": face.normed_embedding.tolist() if face.normed_embedding is not None else None,
                "det_score": round(float(face.det_score) * 100, 2),
                "age": int(face.age) if hasattr(face, 'age') and face.age is not None else None,
                "gender": int(face.gender) if hasattr(face, 'gender') and face.gender is not None else None,
            })

        return results

    def detect_and_count(self, image: np.ndarray) -> Dict:
        """
        Detect faces and return count + face details.

        Returns:
            {"count": int, "faces": list}
        """
        faces = self.detect(image)
        return {
            "count": len(faces),
            "faces": faces,
        }
