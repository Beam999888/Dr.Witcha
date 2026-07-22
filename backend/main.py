from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from ultralytics import YOLO
import cv2
import numpy as np
import urllib.request
import os

app = FastAPI(title="YOLOv8 AI People & Face Detection API")

# Allow Frontend (React Vite on port 5173/5174) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load YOLOv8 model (yolov8n.pt will automatically download on first run)
print("Loading YOLOv8 AI Model...")
model = YOLO("yolov8n.pt")
print("YOLOv8 AI Model loaded successfully!")

class UrlDetectRequest(BaseModel):
    url: str

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "YOLOv8 People Detection Server",
        "version": "1.0.0"
    }

@app.post("/detect-people")
async def detect_people(file: UploadFile = File(...)):
    """
    Upload an image file to perform YOLOv8 person detection & bounding box extraction
    """
    try:
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image file format")

        h, w, _ = img.shape

        # Run YOLOv8 detection specifically for Class 0 (Person)
        results = model(img, classes=[0], conf=0.35)
        
        boxes = []
        for box in results[0].boxes:
            # xyxy bounding box pixel coordinates [x1, y1, x2, y2]
            coords = box.xyxy[0].tolist()
            conf = float(box.conf[0])
            
            # Convert to relative percentages (0..100%) for responsive React rendering
            x1_pct = (coords[0] / w) * 100
            y1_pct = (coords[1] / h) * 100
            x2_pct = (coords[2] / w) * 100
            y2_pct = (coords[3] / h) * 100
            
            cx_pct = (x1_pct + x2_pct) / 2
            cy_pct = (y1_pct + y2_pct) / 2
            bw_pct = x2_pct - x1_pct
            bh_pct = y2_pct - y1_pct
            
            boxes.append({
                "raw_xyxy": coords,
                "confidence": round(conf * 100, 1),
                "center_x_pct": round(cx_pct, 2),
                "center_y_pct": round(cy_pct, 2),
                "width_pct": round(bw_pct, 2),
                "height_pct": round(bh_pct, 2)
            })

        return {
            "success": True,
            "person_count": len(boxes),
            "boxes": boxes
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/detect-url")
async def detect_url(req: UrlDetectRequest):
    """
    Provide an image URL to run YOLOv8 person detection remotely
    """
    try:
        req_headers = {'User-Agent': 'Mozilla/5.0'}
        request = urllib.request.Request(req.url, headers=req_headers)
        with urllib.request.urlopen(request) as response:
            image_data = response.read()

        nparr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if img is None:
            raise HTTPException(status_code=400, detail="Could not decode image from URL")

        h, w, _ = img.shape
        results = model(img, classes=[0], conf=0.35)
        
        boxes = []
        for box in results[0].boxes:
            coords = box.xyxy[0].tolist()
            conf = float(box.conf[0])
            
            x1_pct = (coords[0] / w) * 100
            y1_pct = (coords[1] / h) * 100
            x2_pct = (coords[2] / w) * 100
            y2_pct = (coords[3] / h) * 100
            
            cx_pct = (x1_pct + x2_pct) / 2
            cy_pct = (y1_pct + y2_pct) / 2
            bw_pct = x2_pct - x1_pct
            bh_pct = y2_pct - y1_pct
            
            boxes.append({
                "raw_xyxy": coords,
                "confidence": round(conf * 100, 1),
                "center_x_pct": round(cx_pct, 2),
                "center_y_pct": round(cy_pct, 2),
                "width_pct": round(bw_pct, 2),
                "height_pct": round(bh_pct, 2)
            })

        return {
            "success": True,
            "person_count": len(boxes),
            "boxes": boxes
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
