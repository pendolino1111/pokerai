#!/usr/bin/env python3
"""
PokerAI Test Script - Offline detection testing
Testuje YOLO detekci bez WebSocket serveru

Usage:
    source venv/bin/activate
    python test_detection.py /path/to/image.jpg
    
    or use screenshot:
    python test_detection.py --screenshot
"""

import sys
import argparse
import cv2
import time
import logging
from pathlib import Path
from urllib.parse import urljoin

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from backend.config import YOLO_MODEL, CONFIDENCE_THRESHOLD, USE_OCR
from ultralytics import YOLO
import easyocr
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_image(image_path):
    """Load image from file or URL"""
    if image_path.startswith("http"):
        import requests
        from io import BytesIO
        from PIL import Image
        resp = requests.get(image_path)
        img = Image.open(BytesIO(resp.content))
        return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    else:
        img = cv2.imread(image_path)
        if img is None:
            raise FileNotFoundError(f"Image not found: {image_path}")
        return img

def capture_screenshot():
    """Capture screenshot via HTTP"""
    try:
        import requests
        from io import BytesIO
        from PIL import Image
        
        response = requests.get("http://localhost:9000/screenshot", timeout=2)
        img_data = Image.open(BytesIO(response.content))
        return cv2.cvtColor(np.array(img_data), cv2.COLOR_RGB2BGR)
    except Exception as e:
        logger.error(f"Screenshot capture failed: {e}")
        logger.info("Make sure Windows screenshot server is running on port 9000")
        return None

def test_detection(image_path=None, use_screenshot=False):
    """Test YOLO detection"""
    
    # Load model
    logger.info(f"Loading YOLO model: {YOLO_MODEL}")
    model = YOLO(YOLO_MODEL)
    logger.info(f"Model device: {model.device}")
    
    # Load OCR if enabled
    ocr_reader = None
    if USE_OCR:
        logger.info("Loading OCR model...")
        ocr_reader = easyocr.Reader(['en'], gpu=True)
    
    # Get image
    if use_screenshot:
        logger.info("Capturing screenshot...")
        image = capture_screenshot()
        if image is None:
            return
    else:
        logger.info(f"Loading image: {image_path}")
        image = load_image(image_path)
    
    logger.info(f"Image size: {image.shape}")
    
    # Run detection
    logger.info("Running detection...")
    start = time.time()
    results = model(image, verbose=False)[0]
    elapsed = time.time() - start
    logger.info(f"Detection time: {elapsed:.2f}s")
    
    # Draw results
    frame = image.copy()
    detections = []
    
    for box in results.boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        conf = float(box.conf[0])
        cls = int(box.cls[0])
        label = model.names[cls]
        
        if conf >= CONFIDENCE_THRESHOLD:
            detections.append({
                "label": label,
                "confidence": conf,
                "bbox": (x1, y1, x2, y2),
            })
            
            # Draw box
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # Draw label
            text = f"{label} {conf:.2f}"
            cv2.putText(frame, text, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Try OCR if enabled
            if USE_OCR:
                roi = image[y1:y2, x1:x2]
                if roi.size > 0:
                    try:
                        ocr_results = ocr_reader.readtext(roi)
                        if ocr_results:
                            texts = [text[1] for text in ocr_results]
                            ocr_text = " ".join(texts)[:50]
                            cv2.putText(frame, f"OCR: {ocr_text}", (x1, y2 + 20),
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
                            detections[-1]["ocr_text"] = ocr_text
                    except:
                        pass
    
    # Print results
    print("\n" + "="*50)
    print(f"DETECTIONS: {len(detections)}")
    print("="*50)
    
    for i, det in enumerate(detections, 1):
        print(f"\n{i}. {det['label'].upper()}")
        print(f"   Confidence: {det['confidence']:.2%}")
        print(f"   Box: {det['bbox']}")
        if "ocr_text" in det:
            print(f"   OCR: {det['ocr_text']}")
    
    print("\n" + "="*50)
    
    # Save result
    output_path = "test_result.jpg"
    cv2.imwrite(output_path, frame)
    logger.info(f"Result saved to: {output_path}")
    
    # Display (if GUI available)
    try:
        cv2.imshow("PokerAI Test", frame)
        print("\nPress any key to close...")
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    except:
        logger.info("GUI not available (headless mode)")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PokerAI Detection Test")
    parser.add_argument("image", nargs="?", help="Image file or URL")
    parser.add_argument("--screenshot", action="store_true", help="Capture screenshot from Windows")
    
    args = parser.parse_args()
    
    if args.screenshot:
        test_detection(use_screenshot=True)
    elif args.image:
        test_detection(image_path=args.image)
    else:
        parser.print_help()
        print("\nExamples:")
        print("  python test_detection.py sample.jpg")
        print("  python test_detection.py --screenshot")
        print("  python test_detection.py https://example.com/image.jpg")
