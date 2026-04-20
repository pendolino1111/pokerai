#!/usr/bin/env python3
"""
PokerAI Backend - Real-time card detection using YOLO + OCR on GPU
Runs in WSL 2 with CUDA acceleration
"""

import asyncio
import base64
import cv2
import logging
import numpy as np
import requests
import time
from io import BytesIO
from typing import Optional
from PIL import Image
from fastapi import FastAPI, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from ultralytics import YOLO
import easyocr

from config import (
    YOLO_MODEL,
    CONFIDENCE_THRESHOLD,
    SCREENSHOT_SOURCE,
    WS_HOST,
    WS_PORT,
    FPS_LIMIT,
    RESIZE_SCALE,
    USE_OCR,
    DEBUG,
    LOG_DETECTIONS,
)

# Logging setup
logging.basicConfig(level=logging.DEBUG if DEBUG else logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(title="PokerAI Backend")

# Global variables
model: Optional[YOLO] = None
ocr_reader: Optional[easyocr.Reader] = None
frame_count = 0
last_time = time.time()

# ==================== INITIALIZATION ====================

def initialize_model():
    """Load YOLO model on GPU"""
    global model
    logger.info(f"Loading YOLO model: {YOLO_MODEL}")
    model = YOLO(YOLO_MODEL)
    
    # Check if GPU is available
    device = model.device
    logger.info(f"Model loaded on device: {device}")
    logger.info(f"YOLO device: {model.device}")
    
    return model

def initialize_ocr():
    """Load EasyOCR on GPU"""
    global ocr_reader
    if USE_OCR:
        logger.info("Loading OCR model...")
        ocr_reader = easyocr.Reader(['en'], gpu=True)
        logger.info("OCR model loaded")

@app.on_event("startup")
async def startup():
    """Initialize models on startup"""
    initialize_model()
    initialize_ocr()
    logger.info("Backend ready!")

# ==================== HELPER FUNCTIONS ====================

def get_screenshot() -> Optional[np.ndarray]:
    """Fetch screenshot from Windows capture server"""
    try:
        response = requests.get(SCREENSHOT_SOURCE, timeout=2)
        response.raise_for_status()
        
        img_data = Image.open(BytesIO(response.content))
        frame = cv2.cvtColor(np.array(img_data), cv2.COLOR_RGB2BGR)
        
        # Resize for faster processing
        height, width = frame.shape[:2]
        new_width = int(width * RESIZE_SCALE)
        new_height = int(height * RESIZE_SCALE)
        frame = cv2.resize(frame, (new_width, new_height))
        
        return frame
    except Exception as e:
        logger.error(f"Failed to get screenshot: {e}")
        return None

def detect_objects(frame: np.ndarray) -> dict:
    """Run YOLO detection on frame"""
    if model is None:
        return {"detections": [], "error": "Model not loaded"}
    
    try:
        results = model(frame, verbose=False)[0]
        detections = []
        
        for box in results.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            conf = float(box.conf[0])
            cls = int(box.cls[0])
            label = model.names[cls]
            
            if conf >= CONFIDENCE_THRESHOLD:
                detection = {
                    "label": label,
                    "confidence": round(conf, 3),
                    "bbox": {"x1": x1, "y1": y1, "x2": x2, "y2": y2},
                }
                
                # Extract ROI for OCR if needed
                if USE_OCR and label.lower() in ["card", "number", "text"]:
                    roi = frame[y1:y2, x1:x2]
                    ocr_text = extract_text(roi)
                    if ocr_text:
                        detection["ocr_text"] = ocr_text
                
                detections.append(detection)
        
        if LOG_DETECTIONS and detections:
            logger.info(f"Detected {len(detections)} objects")
        
        return {"detections": detections}
    
    except Exception as e:
        logger.error(f"Detection error: {e}")
        return {"detections": [], "error": str(e)}

def extract_text(roi: np.ndarray) -> Optional[str]:
    """Extract text from ROI using OCR"""
    if ocr_reader is None or roi.size == 0:
        return None
    
    try:
        results = ocr_reader.readtext(roi)
        if results:
            texts = [text[1] for text in results]
            return " ".join(texts)
    except Exception as e:
        logger.error(f"OCR error: {e}")
    
    return None

def draw_detections(frame: np.ndarray, detections: list) -> np.ndarray:
    """Draw bounding boxes and labels on frame"""
    frame_with_boxes = frame.copy()
    
    for det in detections:
        bbox = det["bbox"]
        label = det["label"]
        conf = det["confidence"]
        
        x1, y1, x2, y2 = bbox["x1"], bbox["y1"], bbox["x2"], bbox["y2"]
        
        # Draw box
        cv2.rectangle(frame_with_boxes, (x1, y1), (x2, y2), (0, 255, 0), 2)
        
        # Draw label with confidence
        text = f"{label} {conf:.2f}"
        cv2.putText(
            frame_with_boxes, text, (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2
        )
        
        # Draw OCR text if present
        if "ocr_text" in det:
            ocr_text = det["ocr_text"][:30]  # Limit length
            cv2.putText(
                frame_with_boxes, f"OCR: {ocr_text}", (x1, y2 + 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1
            )
    
    return frame_with_boxes

def encode_frame(frame: np.ndarray) -> str:
    """Encode frame to base64 JPEG"""
    _, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
    return base64.b64encode(buffer).decode()

# ==================== WEBSOCKET ====================

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Main WebSocket endpoint for streaming"""
    await websocket.accept()
    logger.info("Client connected")
    
    global frame_count, last_time
    frame_interval = 1 / FPS_LIMIT
    
    try:
        while True:
            # Get screenshot
            frame = get_screenshot()
            if frame is None:
                await websocket.send_text("ERROR: Failed to capture screenshot")
                await asyncio.sleep(0.5)
                continue
            
            # Detect
            results = detect_objects(frame)
            detections = results.get("detections", [])
            
            # Draw
            frame_with_boxes = draw_detections(frame, detections)
            
            # Add info overlay
            frame_count += 1
            fps = frame_count / (time.time() - last_time) if frame_count > 0 else 0
            cv2.putText(
                frame_with_boxes, f"FPS: {fps:.1f} | Detections: {len(detections)}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2
            )
            
            # Encode and send
            jpg_b64 = encode_frame(frame_with_boxes)
            await websocket.send_json({
                "image": jpg_b64,
                "detections": detections,
                "fps": round(fps, 1),
                "frame": frame_count,
            })
            
            await asyncio.sleep(frame_interval)
    
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        logger.info("Client disconnected")

# ==================== HTTP ROUTES ====================

@app.get("/")
async def root():
    """Serve frontend"""
    return FileResponse("../frontend/index.html")

@app.get("/health")
async def health():
    """Health check"""
    return {
        "status": "ok",
        "model_loaded": model is not None,
        "ocr_loaded": ocr_reader is not None,
    }

@app.get("/stats")
async def stats():
    """Get stats"""
    return {
        "frames_processed": frame_count,
        "uptime": time.time() - last_time,
        "model": YOLO_MODEL,
        "gpu": str(model.device) if model else "N/A",
    }

# ==================== MAIN ====================

if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting PokerAI Backend on {WS_HOST}:{WS_PORT}")
    uvicorn.run(
        app,
        host=WS_HOST,
        port=WS_PORT,
        log_level="debug" if DEBUG else "info",
    )
