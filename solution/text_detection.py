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


def is_valid_text(text, min_conf=0):
    """Check if detected text is likely valid and not garbage."""
    if not text or len(text.strip()) == 0:
        return False
    
    text = text.strip()
    
    # Count character types
    alnum_count = sum(1 for c in text if c.isalnum())
    alpha_count = sum(1 for c in text if c.isalpha())
    space_count = sum(1 for c in text if c.isspace())
    special_count = len(text) - alnum_count - space_count
    
    # Must have at least one alphanumeric
    if alnum_count < 1:
        return False
    
    # Reject if special chars dominate
    if special_count > alnum_count * 0.5:
        return False
    
    # Garbage patterns
    garbage = ['|||', '___', '...', ',,,', '>>>', '<<<', '===', 
               'lll', 'III', '111', 'ooo', 'OOO', '000', 'iii',
               '!!!', '???', '///', '---', '***', '###', '@@@',
               '((', '))', '[[', ']]', '{{', '}}', '""', "''"]
    for g in garbage:
        if g in text:
            return False
    
    # Reject if one char dominates (>50% of non-space)
    text_no_space = text.replace(' ', '')
    if len(text_no_space) >= 3:
        from collections import Counter
        counts = Counter(text_no_space)
        if counts.most_common(1)[0][1] > len(text_no_space) * 0.5:
            return False
    
    # Single char rejection
    if len(text) == 1 and not text.isalnum():
        return False
    
    # Two char - must have letter or digit
    if len(text) <= 2 and alpha_count == 0 and text not in ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0']:
        return False
    
    return True


def detect_text_in_column(image, row_positions, column_bounds, column_idx, row_margin=0):
    """
    Detect text in each row of a specified column using OCR.
    """
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    height, width = gray.shape
    col_x1, col_x2 = column_bounds[column_idx]
    col_x1 = max(0, col_x1)
    col_x2 = min(width, col_x2)
    
    row_starts = row_positions.get(column_idx, [])
    if not row_starts:
        return {}
    
    detected_texts = {}
    
    for row_idx, y_start in enumerate(row_starts):
        if row_idx + 1 < len(row_starts):
            y_end = row_starts[row_idx + 1]
        else:
            y_end = min(y_start + 55, height)
        
        # Add margin for better capture
        y1 = max(0, y_start - 2)
        y2 = min(height, y_end + 2)
        
        if y2 <= y1 or col_x2 <= col_x1:
            continue
        
        roi = gray[y1:y2, col_x1:col_x2]
        
        if roi.shape[0] < 5 or roi.shape[1] < 15:
            continue
        
        # Skip only completely empty rows
        if np.std(roi) < 3:
            continue
        
        # Scale up for OCR
        scale = 4.0
        roi_scaled = cv2.resize(roi, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        
        all_results = []
        
        # Multiple preprocessing approaches
        def try_ocr(img, name=""):
            results = []
            for psm in [7, 6, 8]:  # line, block, word
                try:
                    text = pytesseract.image_to_string(
                        img, lang='ces',
                        config=f'--psm {psm} --oem 3'
                    ).strip()
                    if text:
                        text = ' '.join(text.replace('\n', ' ').split())
                        if is_valid_text(text):
                            results.append(text)
                except:
                    pass
            return results
        
        # 1. Raw grayscale (often best for handwriting)
        all_results.extend(try_ocr(roi_scaled, 'raw'))
        
        # 2. Simple Otsu
        blur = cv2.GaussianBlur(roi_scaled, (3, 3), 0)
        _, otsu = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        all_results.extend(try_ocr(otsu, 'otsu'))
        
        # 3. Adaptive Gaussian
        blur2 = cv2.GaussianBlur(roi_scaled, (5, 5), 0)
        adaptive = cv2.adaptiveThreshold(blur2, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                         cv2.THRESH_BINARY, 41, 12)
        all_results.extend(try_ocr(adaptive, 'adaptive'))
        
        # 4. CLAHE enhancement
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(roi_scaled)
        all_results.extend(try_ocr(enhanced, 'clahe'))
        
        # 5. Strong contrast
        contrast = cv2.convertScaleAbs(roi_scaled, alpha=2.5, beta=-80)
        all_results.extend(try_ocr(contrast, 'contrast'))
        
        # 6. Low threshold for light ink
        _, low = cv2.threshold(roi_scaled, 130, 255, cv2.THRESH_BINARY)
        all_results.extend(try_ocr(low, 'low_thresh'))
        
        # 7. Bilateral filter (preserves edges)
        bilateral = cv2.bilateralFilter(roi_scaled, 9, 75, 75)
        _, bilateral_otsu = cv2.threshold(bilateral, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        all_results.extend(try_ocr(bilateral_otsu, 'bilateral'))
        
        # 8. Morphological opening to clean noise
        _, morph = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        kernel = np.ones((2, 2), np.uint8)
        morph = cv2.morphologyEx(morph, cv2.MORPH_OPEN, kernel)
        all_results.extend(try_ocr(morph, 'morph'))
        
        # Pick best result
        if all_results:
            # Deduplicate
            seen = set()
            unique = []
            for r in all_results:
                r_lower = r.lower().strip()
                if r_lower not in seen:
                    seen.add(r_lower)
                    unique.append(r)
            
            # Prefer longer results (more content)
            unique.sort(key=len, reverse=True)
            detected_texts[row_idx] = unique[0]
    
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
