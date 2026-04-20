#!/usr/bin/env python3
"""
PokerAI - All-in-One Card Detection Script
Snímá plochu → YOLO detekce → Zobrazení
Bez FastAPI/WebSocket/Services - just Python!

Usage:
    python pokerai.py                 # Live desktop stream
    python pokerai.py --file image.jpg   # Process single image
    python pokerai.py --fps 15        # Limit FPS
    python pokerai.py --ocr           # Enable OCR text reading
"""

import cv2
import argparse
import time
import logging
import threading
from pathlib import Path
from collections import deque
from typing import Optional, Tuple
import numpy as np

try:
    from ultralytics import YOLO
    from PIL import ImageGrab
    import easyocr
except ImportError as e:
    print(f"❌ Missing dependency: {e}")
    print("Install with: pip install -r requirements.txt")
    exit(1)

# ==================== CONFIG ====================

YOLO_MODEL = "yolov8n.pt"          # nano (fastest)
# YOLO_MODEL = "yolov8s.pt"        # small (better accuracy)

CONFIDENCE_THRESHOLD = 0.5
FPS_LIMIT = 30
RESIZE_SCALE = 0.8                 # 0.6-1.0 (smaller = faster)
SCREENSHOT_REGION = None           # None = full screen, or (x1, y1, x2, y2)

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ==================== GLOBALS ====================

model: Optional[YOLO] = None
ocr_reader: Optional[easyocr.Reader] = None
frame_count = 0
fps_deque = deque(maxlen=30)
running = True

# ==================== INITIALIZATION ====================

def init_model(model_name: str = YOLO_MODEL) -> YOLO:
    """Initialize YOLO model on GPU"""
    global model
    logger.info(f"Loading YOLO model: {model_name}")
    
    # Fix PyTorch 2.6 weights_only issue by patching torch.load
    import torch
    original_load = torch.load
    def patched_load(f, *args, **kwargs):
        kwargs['weights_only'] = False
        return original_load(f, *args, **kwargs)
    torch.load = patched_load
    
    model = YOLO(model_name)
    torch.load = original_load  # Restore original
    logger.info(f"Model loaded on device: {model.device}")
    return model

def init_ocr() -> Optional[easyocr.Reader]:
    """Initialize OCR model on GPU"""
    global ocr_reader
    logger.info("Loading OCR model...")
    ocr_reader = easyocr.Reader(['en'], gpu=True)
    logger.info("OCR model loaded")
    return ocr_reader

# ==================== CAPTURE ====================

def capture_screenshot() -> Optional[np.ndarray]:
    """
    Capture desktop screenshot
    Falls back to HTTP if direct capture fails
    """
    try:
        # Direct capture (Windows/Linux)
        screen = ImageGrab.grab(bbox=SCREENSHOT_REGION)
        frame = cv2.cvtColor(np.array(screen), cv2.COLOR_RGB2BGR)
        
        # Resize for faster processing
        height, width = frame.shape[:2]
        new_width = int(width * RESIZE_SCALE)
        new_height = int(height * RESIZE_SCALE)
        frame = cv2.resize(frame, (new_width, new_height))
        
        return frame
    
    except Exception as e:
        # Try HTTP fallback if on WSL
        try:
            import requests
            from io import BytesIO
            from PIL import Image
            
            response = requests.get("http://localhost:9000/screenshot", timeout=1)
            img = Image.open(BytesIO(response.content))
            frame = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
            
            height, width = frame.shape[:2]
            new_width = int(width * RESIZE_SCALE)
            new_height = int(height * RESIZE_SCALE)
            frame = cv2.resize(frame, (new_width, new_height))
            
            return frame
        except:
            return None

def load_image(image_path: str) -> Optional[np.ndarray]:
    """Load image from file"""
    img = cv2.imread(image_path)
    if img is None:
        logger.error(f"Failed to load image: {image_path}")
        return None
    
    height, width = img.shape[:2]
    new_width = int(width * RESIZE_SCALE)
    new_height = int(height * RESIZE_SCALE)
    return cv2.resize(img, (new_width, new_height))

# ==================== DETECTION ====================

def detect_objects(frame: np.ndarray) -> list:
    """Run YOLO detection on frame"""
    if model is None:
        logger.error("Model not loaded")
        return []
    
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
                    "confidence": conf,
                    "bbox": (x1, y1, x2, y2),
                    "area": (x2 - x1) * (y2 - y1),
                }
                
                # Extract text if OCR enabled
                if ocr_reader is not None:
                    roi = frame[y1:y2, x1:x2]
                    if roi.size > 0:
                        try:
                            ocr_results = ocr_reader.readtext(roi)
                            if ocr_results:
                                texts = [text[1] for text in ocr_results]
                                detection["text"] = " ".join(texts)
                        except:
                            pass
                
                detections.append(detection)
        
        return sorted(detections, key=lambda x: x["area"], reverse=True)
    
    except Exception as e:
        logger.error(f"Detection error: {e}")
        return []

def draw_detections(frame: np.ndarray, detections: list) -> np.ndarray:
    """Draw bounding boxes and labels on frame"""
    output = frame.copy()
    
    colors = {
        "card": (0, 255, 0),      # Green
        "person": (255, 0, 0),    # Blue
        "text": (0, 255, 255),    # Yellow
        "default": (0, 255, 0),   # Green
    }
    
    for i, det in enumerate(detections, 1):
        x1, y1, x2, y2 = det["bbox"]
        label = det["label"]
        conf = det["confidence"]
        
        # Get color based on label
        color = colors.get(label.lower(), colors["default"])
        
        # Draw bounding box
        cv2.rectangle(output, (x1, y1), (x2, y2), color, 2)
        
        # Draw label with confidence
        text = f"{i}. {label.upper()} {conf:.1%}"
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
        
        # Background for text
        cv2.rectangle(output, (x1, y1 - 25), (x1 + text_size[0], y1), color, -1)
        cv2.putText(output, text, (x1, y1 - 8),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
        
        # Draw OCR text if available
        if "text" in det:
            ocr_text = det["text"][:40]
            cv2.putText(output, f"📝 {ocr_text}", (x1, y2 + 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    
    return output

def add_info_overlay(frame: np.ndarray, fps: float, detections: int) -> np.ndarray:
    """Add FPS and detection counter overlay"""
    output = frame.copy()
    
    # Info text
    info_texts = [
        f"PokerAI v1.0",
        f"FPS: {fps:.1f}",
        f"Detections: {detections}",
        f"Model: {YOLO_MODEL}",
    ]
    
    # Background panel
    panel_height = len(info_texts) * 25 + 10
    cv2.rectangle(output, (5, 5), (300, panel_height), (0, 0, 0), -1)
    cv2.rectangle(output, (5, 5), (300, panel_height), (0, 255, 0), 1)
    
    # Draw texts
    for i, text in enumerate(info_texts):
        y = 25 + i * 25
        cv2.putText(output, text, (15, y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)
    
    # Help text at bottom
    help_text = "Press: Q=Quit | S=Screenshot | Space=Pause"
    cv2.putText(output, help_text, (10, output.shape[0] - 10),
               cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
    
    return output

# ==================== MAIN LOOP ====================

def process_live_stream():
    """Main live stream processing loop"""
    global frame_count, fps_deque, running
    
    logger.info("Starting live stream... (Press Q to quit)")
    
    last_time = time.time()
    paused = False
    
    while running:
        # Capture
        frame = capture_screenshot()
        if frame is None:
            logger.warning("Failed to capture screenshot, retrying...")
            time.sleep(0.5)
            continue
        
        if not paused:
            # Detect
            detections = detect_objects(frame)
            
            # Draw
            frame_with_boxes = draw_detections(frame, detections)
        else:
            detections = []
            frame_with_boxes = frame
        
        # Calculate FPS
        current_time = time.time()
        frame_time = current_time - last_time
        fps = 1 / frame_time if frame_time > 0 else 0
        fps_deque.append(fps)
        avg_fps = np.mean(fps_deque) if fps_deque else 0
        
        frame_count += 1
        last_time = current_time
        
        # Add overlay
        frame_with_info = add_info_overlay(frame_with_boxes, avg_fps, len(detections))
        
        # Display
        cv2.imshow("PokerAI - Live Detection", frame_with_info)
        
        # Keyboard input
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q') or key == 27:  # Q or ESC
            logger.info("Quitting...")
            running = False
        
        elif key == ord('s'):  # S for screenshot
            filename = f"pokerai_screenshot_{int(time.time())}.jpg"
            cv2.imwrite(filename, frame_with_info)
            logger.info(f"Screenshot saved: {filename}")
        
        elif key == ord(' '):  # Space for pause
            paused = not paused
            logger.info(f"Paused: {paused}")
        
        # FPS limiting
        if FPS_LIMIT > 0:
            frame_delay = 1 / FPS_LIMIT
            time.sleep(max(0, frame_delay - frame_time))
    
    cv2.destroyAllWindows()
    logger.info(f"Stream ended. Total frames: {frame_count}, Avg FPS: {avg_fps:.1f}")

def process_single_image(image_path: str):
    """Process single image and save result"""
    logger.info(f"Processing image: {image_path}")
    
    frame = load_image(image_path)
    if frame is None:
        return
    
    # Detect
    detections = detect_objects(frame)
    logger.info(f"Found {len(detections)} detections")
    
    # Draw
    frame_with_boxes = draw_detections(frame, detections)
    frame_with_info = add_info_overlay(frame_with_boxes, 0, len(detections))
    
    # Save
    output_path = f"pokerai_result_{int(time.time())}.jpg"
    cv2.imwrite(output_path, frame_with_info)
    logger.info(f"Result saved: {output_path}")
    
    # Display
    cv2.imshow("PokerAI - Detection Result", frame_with_info)
    logger.info("Press any key to close...")
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    
    # Print detections
    if detections:
        print("\n" + "="*60)
        print(f"DETECTIONS ({len(detections)})")
        print("="*60)
        for i, det in enumerate(detections, 1):
            print(f"\n{i}. {det['label'].upper()}")
            print(f"   Confidence: {det['confidence']:.1%}")
            print(f"   Box: {det['bbox']}")
            if "text" in det:
                print(f"   Text: {det['text']}")
        print("\n" + "="*60)

# ==================== CLI ====================

def main():
    global YOLO_MODEL, FPS_LIMIT, RESIZE_SCALE, CONFIDENCE_THRESHOLD
    
    parser = argparse.ArgumentParser(
        description="PokerAI - Real-time Card Detection",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python pokerai.py                      # Live stream
  python pokerai.py --file image.jpg     # Single image
  python pokerai.py --model yolov8s.pt   # Better accuracy
  python pokerai.py --fps 15             # Slower but better
  python pokerai.py --ocr                # Enable OCR
  python pokerai.py --resize 0.6         # Faster processing
        """
    )
    
    parser.add_argument(
        "--file", "-f",
        help="Process single image instead of live stream"
    )
    parser.add_argument(
        "--model", "-m",
        default=YOLO_MODEL,
        choices=["yolov8n.pt", "yolov8s.pt", "yolov8m.pt", "yolov8l.pt"],
        help="YOLO model to use"
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=FPS_LIMIT,
        help="Target FPS (0 = unlimited)"
    )
    parser.add_argument(
        "--resize",
        type=float,
        default=RESIZE_SCALE,
        help="Input resize scale (0.5-1.0, smaller = faster)"
    )
    parser.add_argument(
        "--conf",
        type=float,
        default=CONFIDENCE_THRESHOLD,
        help="Confidence threshold (0.0-1.0)"
    )
    parser.add_argument(
        "--ocr",
        action="store_true",
        help="Enable OCR text reading"
    )
    parser.add_argument(
        "--gpu",
        action="store_true",
        default=True,
        help="Use GPU acceleration (default: True)"
    )
    
    args = parser.parse_args()
    
    # Update globals from CLI
    YOLO_MODEL = args.model
    FPS_LIMIT = args.fps
    RESIZE_SCALE = min(1.0, max(0.5, args.resize))
    CONFIDENCE_THRESHOLD = min(1.0, max(0.0, args.conf))
    
    # Print config
    logger.info("=" * 60)
    logger.info("PokerAI Configuration")
    logger.info("=" * 60)
    logger.info(f"Model: {YOLO_MODEL}")
    logger.info(f"Confidence: {CONFIDENCE_THRESHOLD:.1%}")
    logger.info(f"Resize Scale: {RESIZE_SCALE}")
    logger.info(f"FPS Limit: {FPS_LIMIT if FPS_LIMIT > 0 else 'Unlimited'}")
    logger.info(f"OCR: {'Enabled' if args.ocr else 'Disabled'}")
    logger.info("=" * 60 + "\n")
    
    try:
        # Initialize models
        init_model(YOLO_MODEL)
        if args.ocr:
            init_ocr()
        
        # Process
        if args.file:
            process_single_image(args.file)
        else:
            process_live_stream()
    
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
    finally:
        global running
        running = False
        logger.info("Cleanup complete")

if __name__ == "__main__":
    main()
