# Configuration for PokerAI
import os

# YOLO Model Configuration
YOLO_MODEL = "yolov8n.pt"  # nano model (fastest)
# YOLO_MODEL = "yolov8s.pt"  # small model (better accuracy)

# Detection confidence threshold
CONFIDENCE_THRESHOLD = 0.5

# Screenshot capture
SCREENSHOT_SOURCE = "http://localhost:9000/screenshot"  # Windows screenshot server
SCREENSHOT_TIMEOUT = 5.0

# WebSocket server
WS_HOST = "0.0.0.0"
WS_PORT = 8000

# Processing
FPS_LIMIT = 30  # max 30 fps
RESIZE_SCALE = 0.8  # 80% resolution for faster processing

# OCR
USE_OCR = True
OCR_LANGUAGE = "en"

# Logging
DEBUG = True
LOG_DETECTIONS = True
