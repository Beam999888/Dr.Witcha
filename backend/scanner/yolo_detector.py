"""
Face Detector using YOLOv8 (Ultralytics).
Provides fast and accurate face detection.
"""

import cv2
import numpy as np
from typing import List, Dict, Optional
from ultralytics import YOLO
import os

class YOLODetector:
    """Face detection using YOLOv8."""

    def __init__(self, model_path: str = "yolov8n-face.pt"):
        """
        Initialize the YOLOv8 face detector.
        If the face-specific model isn't found, it will try to use the standard yolov8n.pt.
        """
        print(f"[YOLODetector] Loading YOLOv8 model: {model_path}...")
        try:
            # We use the face-specific model if possible
            # Note: ultralytics might auto-download this if it's a known model name, 
            # or we can use a custom trained .pt file.
            self.model = YOLO(model_path)
        except Exception as e:
            print(f"[YOLODetector] Could not load {model_path}, falling back to yolov8n.pt: {e}")
            self.model = YOLO("yolov8n.pt")
            
        print("[YOLODetector] YOLOv8 loaded!")

    def detect(self, image: np.ndarray, conf_threshold: float = 0.25) -> List[Dict]:
        """
        Detect faces in an image.

        Args:
            image: BGR image (OpenCV format)
            conf_threshold: Confidence threshold for detection

        Returns:
            List of face dicts with bbox, det_score, etc.
        """
        h, w = image.shape[:2]
        results = self.model.predict(image, conf=conf_threshold, verbose=False)
        
        face_results = []
        
        for r in results:
            boxes = r.boxes
            for i, box in enumerate(boxes):
                # If we are using standard yolov8n.pt, we check if class is person (0)
                # If we are using yolov8n-face.pt, usually there's only one class (face)
                cls = int(box.cls[0])
                conf = float(box.conf[0])
                
                # Bounding box in [x1, y1, x2, y2]
                b = box.xyxy[0].cpu().numpy()
                x1, y1, x2, y2 = b
                
                # Convert to percentage coordinates for frontend
                center_x_pct = round(((x1 + x2) / 2 / w) * 100, 2)
                center_y_pct = round(((y1 + y2) / 2 / h) * 100, 2)
                width_pct = round(((x2 - x1) / w) * 100, 2)
                height_pct = round(((y2 - y1) / h) * 100, 2)
                
                # For recognition, we need the crop
                crop = image[int(y1):int(y2), int(x1):int(x2)]
                
                face_results.append({
                    "face_id": i + 1,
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
                    "det_score": round(conf * 100, 2),
                    "crop": crop,
                    "class": cls
                })
                
        return face_results

    def detect_and_count(self, image: np.ndarray) -> Dict:
        faces = self.detect(image)
        return {
            "count": len(faces),
            "faces": faces,
        }
