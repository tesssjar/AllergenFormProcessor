#!/usr/bin/env python3
"""
Text Detection Module for Allergen Form Page 2

Detects text in the rightmost column of Page 2 forms using OCR.
Each row in the last column contains patient-specific notes or values.
"""

import cv2
import numpy as np
import pytesseract
from pytesseract import Output


def detect_text_in_column(image, row_positions, column_bounds, column_idx, row_margin=0):
    """
    Detect text in each row of a specified column using OCR.
    
    Args:
        image: Warped and oriented image (BGR or grayscale)
        row_positions: Dictionary of row Y-positions per column (from layout)
        column_bounds: List of (x1, x2) tuples for each column
        column_idx: Index of the column to process
        row_margin: Vertical margin to add above/below each row
        
    Returns:
        Dictionary mapping row_idx to detected text:
        {
            0: "detected text from row 0",
            1: "detected text from row 1",
            ...
        }
    """
    # Convert to grayscale if needed
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    height = gray.shape[0]
    
    # Get column boundaries
    col_x1, col_x2 = column_bounds[column_idx]
    
    # Get row positions for this column
    row_starts = row_positions.get(column_idx, [])
    
    if not row_starts:
        print(f"Warning: No row positions found for column {column_idx}")
        return {}
    
    detected_texts = {}
    
    # Process each row
    for row_idx, y_start in enumerate(row_starts):
        # Determine row end
        if row_idx + 1 < len(row_starts):
            y_end = row_starts[row_idx + 1]
        else:
            y_end = min(y_start + 35, height)  # Default row height
        
        # Add margin
        y1 = max(0, y_start - row_margin)
        y2 = min(height, y_end + row_margin)
        
        if y2 <= y1:
            continue
        
        # Extract ROI for this row
        roi = gray[y1:y2, col_x1:col_x2]
        
        # Skip if ROI is too small
        if roi.shape[0] < 5 or roi.shape[1] < 15:
            continue
        
        # preprocessing
        # 1. Denoise
        roi_denoised = cv2.fastNlMeansDenoising(roi, h=10)
        
        # 2. Adaptive threshold
        roi_binary = cv2.adaptiveThreshold(
            roi_denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Try multiple PSM modes to catch all text
        best_text = ""
        for psm in [6, 7, 11]:  # Block, line, sparse text
            text = pytesseract.image_to_string(
                roi_binary, 
                lang='ces',
                config=f'--psm {psm}'
            ).strip()
            
            # Keep the longest result
            if len(text) > len(best_text):
                best_text = text
        
        # Store any non-empty text
        if best_text:
            detected_texts[row_idx] = best_text
    
    return detected_texts


def detect_text_with_confidence(image, row_positions, column_bounds, column_idx,
                                 row_margin=3, min_confidence=60):
    """
    Detect text with confidence scores for quality filtering.
    
    Args:
        image: Warped and oriented image
        row_positions: Dictionary of row Y-positions per column
        column_bounds: List of (x1, x2) tuples for each column
        column_idx: Index of the column to process
        row_margin: Vertical margin around each row
        min_confidence: Minimum OCR confidence (0-100) to accept
        
    Returns:
        Dictionary mapping row_idx to (text, confidence):
        {
            0: ("text", 85.5),
            1: ("text", 92.3),
            ...
        }
    """
    # Convert to grayscale if needed
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    height = gray.shape[0]
    
    # Get column boundaries
    col_x1, col_x2 = column_bounds[column_idx]
    row_starts = row_positions.get(column_idx, [])
    
    if not row_starts:
        print(f"Warning: No row positions found for column {column_idx}")
        return {}
    
    results = {}
    
    for row_idx, y_start in enumerate(row_starts):
        # Determine row boundaries
        if row_idx + 1 < len(row_starts):
            y_end = row_starts[row_idx + 1]
        else:
            y_end = min(y_start + 35, height)
        
        y1 = max(0, y_start - row_margin)
        y2 = min(height, y_end + row_margin)
        
        if y2 <= y1:
            continue
        
        # Extract and preprocess ROI
        roi = gray[y1:y2, col_x1:col_x2]
        
        # Skip if too small
        if roi.shape[0] < 10 or roi.shape[1] < 20:
            continue
        
        # Enhanced preprocessing
        roi_contrast = cv2.convertScaleAbs(roi, alpha=1.5, beta=0)
        roi_filtered = cv2.bilateralFilter(roi_contrast, 9, 75, 75)
        roi_thresh = cv2.adaptiveThreshold(
            roi_filtered, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 15, 8
        )
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
        roi_processed = cv2.morphologyEx(roi_thresh, cv2.MORPH_CLOSE, kernel)
        roi_processed = cv2.fastNlMeansDenoising(roi_processed, h=30)
        
        # Get detailed OCR data with confidence
        ocr_data = pytesseract.image_to_data(
            roi_processed,
            lang='ces',
            config='--psm 6 --oem 3',
            output_type=Output.DICT
        )
        
        # Extract text and calculate average confidence
        texts = []
        confidences = []
        
        for i, conf in enumerate(ocr_data['conf']):
            if conf > 0:
                text = ocr_data['text'][i].strip()
                if text:
                    texts.append(text)
                    confidences.append(float(conf))
        
        if texts:
            combined_text = ' '.join(texts)
            avg_confidence = sum(confidences) / len(confidences)
            
            alpha_ratio = sum(c.isalnum() or c.isspace() for c in combined_text) / len(combined_text)
            
            # Validate text quality
            if (avg_confidence >= min_confidence and 
                len(combined_text) >= 2 and 
                alpha_ratio > 0.6 and
                any(c.isalpha() for c in combined_text) and
                (any(c.lower() in 'aeiouyáéíóúůýě' for c in combined_text) or 
                 any(pattern in combined_text.lower() for pattern in ['fp', 'ala', 'top', 'ig', 'krev']))):
                # Clean up text
                combined_text = combined_text.replace('|', 'I').replace('0', 'O').strip()
                results[row_idx] = (combined_text, avg_confidence)
    
    return results


def visualize_text_detection(image, row_positions, column_bounds, 
                             detected_texts, column_idx=None, output_path='text_detection_debug.png'):
    """
    Create debug visualization showing detected text regions.
    
    Args:
        image: Original image
        row_positions: Row positions dictionary
        column_bounds: Column bounds list
        detected_texts: Dictionary of detected texts by row
        column_idx: Column to visualize (defaults to last column if None)
        output_path: Where to save debug image
    """
    if len(image.shape) == 2:
        debug_img = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    else:
        debug_img = image.copy()
    
    height = debug_img.shape[0]
    
    # Use provided column or default to last
    if column_idx is None:
        column_idx = len(column_bounds) - 1
    
    col_x1, col_x2 = column_bounds[column_idx]
    row_starts = row_positions.get(column_idx, [])
    
    # Draw column boundary
    cv2.line(debug_img, (col_x1, 0), (col_x1, height), (255, 0, 0), 2)
    cv2.line(debug_img, (col_x2, 0), (col_x2, height), (255, 0, 0), 2)
    
    # Draw each row and text
    for row_idx, y_start in enumerate(row_starts):
        if row_idx + 1 < len(row_starts):
            y_end = row_starts[row_idx + 1]
        else:
            y_end = min(y_start + 35, height)
        
        # Color based on detection
        if row_idx in detected_texts:
            color = (0, 255, 0)  # Green if text detected
            thickness = 2
        else:
            color = (128, 128, 128)  # Gray if no text
            thickness = 1
        
        # Draw row boundary
        cv2.rectangle(debug_img, (col_x1, y_start), (col_x2, y_end), color, thickness)
        
        # Draw row number
        cv2.putText(debug_img, str(row_idx), (col_x1 - 25, y_start + 15),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 0), 1)
        
        # Draw detected text
        if row_idx in detected_texts:
            text = detected_texts[row_idx]
            if isinstance(text, tuple):
                text, conf = text
                label = f"{text[:20]}... ({conf:.0f}%)" if len(text) > 20 else f"{text} ({conf:.0f}%)"
            else:
                label = text[:25] + "..." if len(text) > 25 else text
            
            cv2.putText(debug_img, label, (col_x1 + 5, y_start + 12),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 255, 0), 1)
    
    cv2.imwrite(output_path, debug_img)
    print(f"✓ Saved text detection debug image: {output_path}")


if __name__ == "__main__":
    # Simple test
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python text_detection.py <warped_page2_image>")
        sys.exit(1)
    
    # Load test image
    img = cv2.imread(sys.argv[1])
    if img is None:
        print(f"Error: Could not load {sys.argv[1]}")
        sys.exit(1)
    
    # Import Page 2 layout
    import form_layout_page2 as page2_layout
    
    # Get last column index (for backward compatibility)
    last_col_idx = len(page2_layout.COLUMN_BOUNDS) - 1
    
    # Run detection
    print(f"Detecting text in column {last_col_idx}...")
    texts = detect_text_in_column(
        img,
        page2_layout.ROW_POSITIONS,
        page2_layout.COLUMN_BOUNDS,
        last_col_idx,
        page2_layout.ROW_MARGIN
    )
    
    # Display results
    print(f"\nDetected text in {len(texts)} rows:")
    for row_idx, text in sorted(texts.items()):
        print(f"  Row {row_idx}: {text}")
    
    # Create visualization
    visualize_text_detection(
        img,
        page2_layout.ROW_POSITIONS,
        page2_layout.COLUMN_BOUNDS,
        texts,
        column_idx=last_col_idx
    )
