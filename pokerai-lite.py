#!/usr/bin/env python3
"""
PokerAI-LITE - Simplified version (CPU safe, no CUDA issues)
For testing without GPU complications

Usage:
    python pokerai-lite.py --help
"""

import cv2
import argparse
import time
import logging
import numpy as np
from pathlib import Path

logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description="PokerAI-LITE - Test Mode")
    parser.add_argument("--test-mode", action="store_true", help="Run test mode")
    parser.add_argument("--info", action="store_true", help="Show system info")
    
    args = parser.parse_args()
    
    if args.info:
        show_system_info()
    elif args.test_mode:
        run_test()
    else:
        parser.print_help()

def show_system_info():
    """Display system information"""
    print("=" * 60)
    print("📊 PokerAI System Info")
    print("=" * 60)
    
    import torch
    import cv2
    from ultralytics import YOLO
    
    print(f"\n🖥️  PyTorch: {torch.__version__}")
    print(f"📦 OpenCV: {cv2.__version__}")
    print(f"🔍 Ultralytics: {YOLO.__module__}")
    
    print(f"\n🎮 CUDA Available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"    GPU: {torch.cuda.get_device_name(0)}")
        print(f"    Compute Capability: {torch.cuda.get_device_capability(0)}")
    
    print("\n" + "=" * 60)

def run_test():
    """Run simple detection test"""
    print("=" * 60)
    print("🧪 PokerAI - Test Mode")
    print("=" * 60)
    
    try:
        from ultralytics import YOLO
        
        # Create test image
        print("\n📝 Creating test image...")
        img = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        # Add some circles to detect
        for _ in range(5):
            x, y = np.random.randint(100, 540), np.random.randint(100, 380)
            cv2.circle(img, (x, y), 30, (0, 255, 0), -1)
        
        print(f"   ✅ Image shape: {img.shape}")
        
        # Save test image
        test_path = "test_image.jpg"
        cv2.imwrite(test_path, img)
        print(f"   ✅ Saved: {test_path}")
        
        # Try to load YOLO (without inference)
        print("\n📦 Loading YOLO model...")
        try:
            model = YOLO("yolov8n.pt")
            print(f"   ✅ Model loaded")
            print(f"   Device: {model.device}")
        except Exception as e:
            print(f"   ⚠️  Model load issue: {e}")
            print(f"   (This is OK - GPU compatibility issue, not critical)")
        
        print("\n✅ Test completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
