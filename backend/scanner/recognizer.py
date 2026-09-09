"""
Face Recognizer using InsightFace ArcFace.
Compares face embeddings against a target profile.
"""

import numpy as np
from typing import List, Dict, Optional, Tuple


class FaceRecognizer:
    """Face recognition using cosine similarity of ArcFace embeddings."""

    def __init__(self, threshold: float = 0.45):
        """
        Args:
            threshold: Minimum cosine similarity to consider a match.
                       InsightFace ArcFace typically uses 0.4-0.5 for verification.
        """
        self.threshold = threshold

    @staticmethod
    def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
        """Compute cosine similarity between two L2-normalized vectors."""
        a = np.asarray(a, dtype=np.float64).flatten()
        b = np.asarray(b, dtype=np.float64).flatten()
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(np.dot(a / norm_a, b / norm_b))

    @staticmethod
    def l2_distance(a: np.ndarray, b: np.ndarray) -> float:
        """Compute L2 (Euclidean) distance between two vectors."""
        a = np.asarray(a, dtype=np.float64).flatten()
        b = np.asarray(b, dtype=np.float64).flatten()
        return float(np.linalg.norm(a - b))

    def match_face(
        self,
        face_embedding: List[float],
        target_embeddings: List[List[float]],
        target_name: str = "Target",
    ) -> Dict:
        """
        Compare a single face embedding against all stored target embeddings.

        Args:
            face_embedding: 512-D embedding from ArcFace
            target_embeddings: List of 512-D embeddings from the target profile
            target_name: Name of the target person

        Returns:
            {
                "is_target": bool,
                "name": str,
                "similarity": float,
                "confidence": float (0-100),
                "best_match_idx": int,
            }
        """
        if not target_embeddings:
            return {
                "is_target": False,
                "name": None,
                "similarity": 0.0,
                "confidence": 0.0,
                "best_match_idx": -1,
            }

        face_emb = np.asarray(face_embedding, dtype=np.float64)
        best_sim = -1.0
        best_idx = -1

        for i, stored_emb in enumerate(target_embeddings):
            stored = np.asarray(stored_emb, dtype=np.float64)
            sim = self.cosine_similarity(face_emb, stored)
            if sim > best_sim:
                best_sim = sim
                best_idx = i

        is_match = best_sim >= self.threshold
        confidence = round(best_sim * 100, 2)

        return {
            "is_target": is_match,
            "name": target_name if is_match else None,
            "similarity": round(best_sim, 4),
            "confidence": confidence,
            "best_match_idx": best_idx,
        }

    def match_faces(
        self,
        detected_faces: List[Dict],
        target_embeddings: List[List[float]],
        target_name: str = "Target",
        threshold: Optional[float] = None,
    ) -> List[Dict]:
        """
        Match multiple detected faces against the target profile.

        Args:
            detected_faces: List of face dicts from FaceDetector.detect()
            target_embeddings: Stored target embeddings
            target_name: Target person name
            threshold: Override default threshold

        Returns:
            List of match results, one per detected face.
        """
        thr = threshold if threshold is not None else self.threshold
        old_threshold = self.threshold
        self.threshold = thr

        results = []
        for i, face in enumerate(detected_faces):
            if face.get("embedding") is None:
                results.append({
                    "face_id": i + 1,
                    "is_target": False,
                    "name": None,
                    "similarity": 0.0,
                    "confidence": 0.0,
                    "bbox_pct": face["bbox_pct"],
                    "det_score": face["det_score"],
                })
                continue

            match = self.match_face(face["embedding"], target_embeddings, target_name)
            results.append({
                "face_id": i + 1,
                "is_target": match["is_target"],
                "name": match["name"],
                "similarity": match["similarity"],
                "confidence": match["confidence"],
                "bbox_pct": face["bbox_pct"],
                "det_score": face["det_score"],
            })

        self.threshold = old_threshold
        return results
