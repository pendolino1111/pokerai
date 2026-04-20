#!/usr/bin/env python3
"""
PokerAI - Pure Python Test (NO PyTorch required)
Tests core image processing without ML
"""

import cv2
import numpy as np
from PIL import Image, ImageDraw
import time

def create_test_image():
    """Create a test image with simple shapes"""
    img = Image.new('RGB', (640, 480), color='white')
    draw = ImageDraw.Draw(img)
    
    # Draw some rectangles (simulating cards)
    rectangles = [
        [(50, 50), (200, 250), 'red'],
        [(250, 100), (450, 300), 'blue'],
        [(450, 200), (600, 400), 'green'],
    ]
    
    for (x1, y1), (x2, y2), color in rectangles:
        draw.rectangle([(x1, y1), (x2, y2)], outline=color, width=3)
        draw.text((x1 + 5, y1 + 5), f'{color}', fill=color)
    
    return np.array(img)

def test_image_processing():
    """Test basic image processing"""
    print("=" * 60)
    print("🎴 PokerAI - Pure Python Test")
    print("=" * 60)
    
    # Test 1: Create image
    print("\n1️⃣  Creating test image...")
    img = create_test_image()
    print(f"   ✅ Shape: {img.shape}")
    print(f"   ✅ Dtype: {img.dtype}")
    
    # Test 2: Save image
    print("\n2️⃣  Saving image...")
    filename = "test_pure_python.jpg"
    cv2.imwrite(filename, cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    print(f"   ✅ Saved: {filename}")
    
    # Test 3: Load image
    print("\n3️⃣  Loading image...")
    loaded = cv2.imread(filename)
    print(f"   ✅ Loaded: {loaded.shape}")
    
    # Test 4: Image operations
    print("\n4️⃣  Image operations...")
    
    # Draw boxes
    img_with_boxes = loaded.copy()
    cv2.rectangle(img_with_boxes, (50, 50), (200, 250), (0, 255, 0), 3)
    cv2.rectangle(img_with_boxes, (250, 100), (450, 300), (255, 0, 0), 3)
    cv2.putText(img_with_boxes, "Card 1", (60, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    print(f"   ✅ Drew boxes and text")
    
    # Save result
    result_file = "test_result_pure.jpg"
    cv2.imwrite(result_file, img_with_boxes)
    print(f"   ✅ Saved result: {result_file}")
    
    # Test 5: Performance
    print("\n5️⃣  Performance test...")
    start = time.time()
    for i in range(10):
        _ = cv2.resize(loaded, (320, 240))
    elapsed = time.time() - start
    print(f"   ✅ 10x resize: {elapsed:.3f}s ({10/elapsed:.0f} ops/sec)")
    
    print("\n" + "=" * 60)
    print("✅ All tests passed!")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    try:
        test_image_processing()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
