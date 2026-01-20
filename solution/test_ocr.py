#!/usr/bin/env python3
"""
Quick test script for OCR text detection on Page 2 forms.

Usage:
    python3 test_ocr.py
"""

import sys
import os
import cv2

# Test with a sample Page 2 image
test_image = "SCANS/frontNew4.png"

print("="*60)
print("OCR Text Detection Test")
print("="*60)

# Check if test image exists
if not os.path.exists(test_image):
    print(f"Error: Test image not found: {test_image}")
    print("Please run this script from the solution/ directory")
    sys.exit(1)

print(f"\nTest image: {test_image}")
print("\nRunning full pipeline with text detection...\n")

# Run the full pipeline
from process_scan import process_scan
import json

try:
    result_json = process_scan(
        test_image,
        output_json=None,
        debug=True,
        page_number=None,  # Auto-detect
        force_upside_down=False,
        save_warped="test_warped.png"
    )
    
    # Parse and display text detection results
    result_data = json.loads(result_json)
    
    print("\n" + "="*60)
    print("TEXT DETECTION RESULTS")
    print("="*60)
    
    if 'text_detections' in result_data:
        text_data = result_data['text_detections']
        print(f"\nColumn: {text_data['column']}")
        print(f"Detected text in {len(text_data['rows'])} rows:\n")
        
        for row_info in text_data['rows']:
            print(f"  Row {row_info['row']:2d}: {row_info['text']}")
        
        print("\n" + "="*60)
        print("✓ OCR test completed successfully!")
        print("="*60)
        
        print("\nGenerated files:")
        print("  - test_warped.png (warped image)")
        if os.path.exists('text_detection_debug.png'):
            print("  - text_detection_debug.png (OCR debug visualization)")
        if os.path.exists('checkbox_detection_result.png'):
            print("  - checkbox_detection_result.png (checkbox detection)")
        
    else:
        print("\n⚠ Warning: No text detections in result")
        print("This could mean:")
        print("  - Page 1 was detected instead of Page 2")
        print("  - No text was found in column 4")
        print(f"\nDetected page: {result_data.get('page', 'unknown')}")

except Exception as e:
    print(f"\n❌ Error during test: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
