"""
YOLOv8 AI Face Recognition & Security API v5.0
Uses InsightFace (SCRFD detection + ArcFace recognition) for face analysis.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import cv2
import numpy as np
import base64
import tempfile
import shutil
import asyncio
import time
import os
from typing import Optional, List

from face_registry import get_registry

app = FastAPI(title="AI Face Recognition & Security API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Load InsightFace (detection + recognition in one call) ──
print("[Server] Loading InsightFace (SCRFD + ArcFace)...")
from scanner.detector import FaceDetector
from scanner.recognizer import FaceRecognizer

_detector = FaceDetector(ctx_id=-1, det_size=(640, 640))
_recognizer = FaceRecognizer(threshold=0.40)
print("[Server] InsightFace loaded!")

# ── Load face database ──
print("[Server] Loading Face Database...")
face_db = get_registry()
print(f"[Server] Face Database: {face_db.get_person_count()} person(s).")


# ── Request models ──
class RecognizeFaceRequest(BaseModel):
    url: Optional[str] = None
    image_base64: Optional[str] = None
    threshold: float = 0.40


class UrlDetectRequest(BaseModel):
    url: Optional[str] = None
    image_base64: Optional[str] = None


# ── Helper functions ──
def _decode_base64_image(b64: str) -> np.ndarray:
    if ',' in b64 and b64.startswith('data:'):
        b64 = b64.split(',', 1)[1]
    data = base64.b64decode(b64)
    arr = np.frombuffer(data, np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Cannot decode base64 image")
    return img


def _download_image(url: str) -> np.ndarray:
    import urllib.request
    headers = {"User-Agent": "Mozilla/5.0"}
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = resp.read()
    arr = np.frombuffer(data, np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Cannot decode downloaded image")
    return img


def _load_image(url: Optional[str] = None, image_base64: Optional[str] = None) -> np.ndarray:
    if image_base64:
        return _decode_base64_image(image_base64)
    elif url:
        return _download_image(url)
    else:
        raise ValueError("No image provided")


def _process_image(img: np.ndarray, threshold: float = 0.40) -> dict:
    """
    Full InsightFace pipeline:
    1. Detect all faces (SCRFD)
    2. Extract embeddings (ArcFace)
    3. Count total people
    4. Match against target profile
    """
    t0 = time.time()

    # Step 1+2: Detect faces + extract embeddings (InsightFace does both)
    detected_faces = _detector.detect(img)

    # Step 3: Count people = number of detected faces
    person_count = len(detected_faces)

    # Step 4: Match against target profile
    target = face_db.get_target_profile()
    face_matches = []

    if target and detected_faces:
        target_embeddings = target.get("embeddings", [])
        target_name = target.get("name", "Target")

        if target_embeddings:
            matches = _recognizer.match_faces(
                detected_faces,
                target_embeddings,
                target_name=target_name,
                threshold=threshold,
            )
            for m in matches:
                face_matches.append({
                    "face_id": m["face_id"],
                    "center_x_pct": m["bbox_pct"]["center_x_pct"],
                    "center_y_pct": m["bbox_pct"]["center_y_pct"],
                    "width_pct": m["bbox_pct"]["width_pct"],
                    "height_pct": m["bbox_pct"]["height_pct"],
                    "is_target": m["is_target"],
                    "match_name": m["name"],
                    "match_role": target.get("role", ""),
                    "match_confidence": m["confidence"],
                    "similarity": m["similarity"],
                    "det_score": m["det_score"],
                })
        else:
            # No embeddings stored yet
            for i, f in enumerate(detected_faces):
                face_matches.append({
                    "face_id": i + 1,
                    "center_x_pct": f["bbox_pct"]["center_x_pct"],
                    "center_y_pct": f["bbox_pct"]["center_y_pct"],
                    "width_pct": f["bbox_pct"]["width_pct"],
                    "height_pct": f["bbox_pct"]["height_pct"],
                    "is_target": False,
                    "match_name": None,
                    "match_role": None,
                    "match_confidence": 0,
                    "similarity": 0,
                    "det_score": f["det_score"],
                })
    else:
        # No target registered or no faces detected
        for i, f in enumerate(detected_faces):
            face_matches.append({
                "face_id": i + 1,
                "center_x_pct": f["bbox_pct"]["center_x_pct"],
                "center_y_pct": f["bbox_pct"]["center_y_pct"],
                "width_pct": f["bbox_pct"]["width_pct"],
                "height_pct": f["bbox_pct"]["height_pct"],
                "is_target": False,
                "match_name": None,
                "match_role": None,
                "match_confidence": 0,
                "similarity": 0,
                "det_score": f["det_score"],
            })

    matched_count = len([f for f in face_matches if f["is_target"]])
    elapsed_ms = round((time.time() - t0) * 1000)

    return {
        "success": True,
        "person_count": person_count,
        "face_count": len(face_matches),
        "matched_count": matched_count,
        "face_matches": face_matches,
        "processing_ms": elapsed_ms,
        "ai_engines": {
            "face_detection": "InsightFace SCRFD",
            "face_alignment": "InsightFace",
            "face_recognition": "ArcFace (512-D)",
            "matching": "Cosine Similarity",
        },
    }


# ── API Endpoints ──
@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "InsightFace AI Face Recognition & Security API",
        "version": "5.0.0",
        "engine": "InsightFace (SCRFD + ArcFace)",
        "face_database": {
            "persons_registered": face_db.get_person_count(),
            "persons": face_db.get_registered_persons(),
        },
    }


@app.get("/face-status")
async def face_status():
    return {
        "success": True,
        "database_loaded": face_db.is_loaded(),
        "persons_count": face_db.get_person_count(),
        "persons": face_db.get_registered_persons(),
    }


@app.post("/recognize-face")
async def recognize_face(req: RecognizeFaceRequest):
    """
    Full face recognition pipeline:
    1. Load image (from URL or base64)
    2. InsightFace detects all faces + extracts embeddings
    3. Compare each face against target profile
    4. Return bounding boxes + match results
    """
    try:
        img = _load_image(url=req.url, image_base64=req.image_base64)
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, _process_image, img, req.threshold)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/detect-url")
async def detect_url(req: UrlDetectRequest):
    """Detect faces in an image (count + bounding boxes)."""
    try:
        img = _load_image(url=req.url, image_base64=req.image_base64)
        loop = asyncio.get_event_loop()

        def _detect_only(image):
            t0 = time.time()
            detected = _detector.detect(image)
            elapsed_ms = round((time.time() - t0) * 1000)
            boxes = []
            for i, f in enumerate(detected):
                boxes.append({
                    "face_id": i + 1,
                    "center_x_pct": f["bbox_pct"]["center_x_pct"],
                    "center_y_pct": f["bbox_pct"]["center_y_pct"],
                    "width_pct": f["bbox_pct"]["width_pct"],
                    "height_pct": f["bbox_pct"]["height_pct"],
                    "det_score": f["det_score"],
                    "is_target": False,
                    "match_name": None,
                    "match_confidence": 0,
                })
            return {
                "success": True,
                "person_count": len(boxes),
                "face_count": len(boxes),
                "boxes": boxes,
                "processing_ms": elapsed_ms,
            }

        result = await loop.run_in_executor(None, _detect_only, img)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/train-face")
async def train_face(req: RecognizeFaceRequest):
    """
    Register a target face from a single image.
    Detects the face, extracts embedding, stores in database.
    """
    try:
        img = _load_image(url=req.url, image_base64=req.image_base64)
        loop = asyncio.get_event_loop()

        def _register(image):
            detected = _detector.detect(image)
            if not detected:
                return {"success": False, "error": "No face detected in image"}

            # Use the face with highest detection score
            best = max(detected, key=lambda f: f["det_score"])
            embedding = best["embedding"]

            # Get or create target profile
            target = face_db.get_target_profile()
            if target:
                person_id = target["id"]
                face_db.add_embeddings(person_id, [embedding])
            else:
                face_db.register_person(
                    person_id="wichcha_chimploy",
                    name="ดร.วิชชา ฉิมพลี",
                    role="ประธานสภาคณาจารย์และพนักงาน",
                    title="ผู้ช่วยศาสตราจารย์ ดร.",
                    embeddings=[embedding],
                )
                person_id = "wichcha_chimploy"

            return {
                "success": True,
                "person_id": person_id,
                "total_embeddings": face_db.get_person_count(),
                "det_score": round(float(best["det_score"]) * 100, 2),
            }

        result = await loop.run_in_executor(None, _register, img)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
