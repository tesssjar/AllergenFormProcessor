"""
Checkbox Classifier for Allergen Test Forms

Detects filled checkboxes on allergen test forms and maps them to allergen names.
The form is split into 4 columns, each with rows defined in form_layout.py.

Usage:
    python checkbox_classifier.py --json <image>              # Output marked allergens as JSON
    python checkbox_classifier.py --json <image> -o out.json  # Save JSON to file
    python checkbox_classifier.py --json <image> --debug      # Also save debug images
    python checkbox_classifier.py <image>                     # Save checkbox_detection_result.png
    python checkbox_classifier.py <image> --debug             # Also save debug image
"""

import cv2
import numpy as np
import os
import json

from form_layout import (
    COLUMN_BOUNDS,
    CHECKBOX_AREA_WIDTH,
    ROW_POSITIONS,
    ROW_MARGIN,
    ALLERGEN_NAMES,
    CATEGORY_MAPPING
)

def is_upside_down(gray):
    height, width = gray.shape
    top_half = gray[:height//2, :]
    bottom_half = gray[height//2:, :]
    return np.mean(top_half) > np.mean(bottom_half)


def load_and_preprocess_image(image_path):
    """
    Load image and rotate if upside down.
    
    Returns: (color_image, grayscale_image) or (None, None) if failed
    """
    img = cv2.imread(image_path)
    if img is None:
        print(f"Error: Could not load {image_path}")
        return None, None
    
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    if is_upside_down(gray):
        img = cv2.rotate(img, cv2.ROTATE_180)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    return img, gray


def find_checkbox(roi):
    """
    Detect checkbox in a region of interest (ROI).
    
    Checkboxes are circular - pale outline when empty, dark filled when checked.
    Header rows have gray backgrounds without checkboxes.
    
    Args:
        roi: Grayscale image region containing potential checkbox
        
    Returns: (has_checkbox: bool, is_filled: bool)
    """
    if roi is None or roi.size == 0:
        return False, False
    
    h, w = roi.shape
    blur = cv2.GaussianBlur(roi, (3, 3), 0)
    
    # Check if this is a header row (gray background, no checkbox)
    corners = [roi[0:8, 0:8], roi[0:8, w-8:w], roi[h-8:h, 0:8], roi[h-8:h, w-8:w]]
    avg_corner_brightness = np.mean([np.mean(c) for c in corners])
    
    dark_pixel_count = np.sum(roi < 150)
    has_dark_cluster = dark_pixel_count > 50
    
    # Skip if corners are gray (header) AND no dark cluster present
    if avg_corner_brightness < 235 and not has_dark_cluster:
        return False, False
    
    # Contour analysis for filled checkboxes
    for threshold in [200, 180, 160]:
        _, binary = cv2.threshold(blur, threshold, 255, cv2.THRESH_BINARY_INV)
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if 100 < area < 600:
                perimeter = cv2.arcLength(contour, True)
                if perimeter > 0:
                    circularity = 4 * np.pi * area / (perimeter * perimeter)
                    _, _, cw, ch = cv2.boundingRect(contour)
                    aspect_ratio = cw / ch if ch > 0 else 0
                    
                    if circularity > 0.45 and 0.6 < aspect_ratio < 1.8:
                        return True, True
    
    # Dark cluster detection for filled checkboxes
    if has_dark_cluster:
        dark_mask = roi < 150
        dark_coords = np.where(dark_mask)
        if len(dark_coords[0]) > 40:
            y_min, y_max = dark_coords[0].min(), dark_coords[0].max()
            x_min, x_max = dark_coords[1].min(), dark_coords[1].max()
            cluster_w, cluster_h = x_max - x_min, y_max - y_min
            
            if 10 < cluster_w < 35 and 4 < cluster_h < 35:
                aspect = cluster_w / cluster_h if cluster_h > 0 else 0
                if 0.4 < aspect < 2.5:
                    cluster_region = roi[y_min:y_max+1, x_min:x_max+1]
                    cluster_mean = np.mean(cluster_region)
                    dark_count = len(dark_coords[0])
                    
                    if ((cluster_mean < 155 and dark_count > 120) or
                        cluster_mean < 140 or
                        (cluster_mean < 150 and dark_count > 200)):
                        return True, True
    
    # HoughCircles for empty checkbox detection
    circles = cv2.HoughCircles(
        blur, cv2.HOUGH_GRADIENT, dp=1.2, minDist=15,
        param1=40, param2=18, minRadius=6, maxRadius=14
    )
    
    if circles is not None:
        for circle in circles[0]:
            x, y_c, r = int(circle[0]), int(circle[1]), int(circle[2])
            if 3 < x < w-3 and 3 < y_c < h-3:
                # Check center brightness to determine if filled
                y1, y2 = max(0, y_c-r), min(h, y_c+r)
                x1, x2 = max(0, x-r), min(w, x+r)
                center_mean = np.mean(roi[y1:y2, x1:x2])
                return True, center_mean < 100
    
    return False, False


def detect_checkboxes(image_path, debug=False):
    """
    Detect all checkboxes in the image and their states.
    
    Args:
        image_path: Path to the form image
        debug: If True, save debug visualization images
        
    Returns: List of (col_idx, row_idx, has_checkbox, is_filled)
    """
    img, gray = load_and_preprocess_image(image_path)
    if img is None:
        return []
    
    height, width = gray.shape
    results = []
    debug_img = img.copy() if debug else None
    
    for col_idx in range(4):
        col_x1, col_x2 = COLUMN_BOUNDS[col_idx]
        checkbox_x1 = col_x2 - CHECKBOX_AREA_WIDTH
        
        row_starts = ROW_POSITIONS.get(col_idx, [])
        
        for row_idx, y_start in enumerate(row_starts):
            y_end = row_starts[row_idx + 1] if row_idx + 1 < len(row_starts) else min(y_start + 30, height)
            
            # margin for better detection
            y1 = max(0, y_start - ROW_MARGIN)
            y2 = min(height, y_end + ROW_MARGIN)
            
            if y2 <= y1:
                continue
            
            # Extract and analyze checkbox region
            checkbox_roi = gray[y1:y2, checkbox_x1:col_x2]
            has_checkbox, is_filled = find_checkbox(checkbox_roi)
            
            results.append((col_idx, row_idx, has_checkbox, is_filled))
            
            # debug
            if debug:
                cv2.line(debug_img, (col_x1, y_start), (col_x2, y_start), (0, 0, 255), 1)
                
                if not has_checkbox:
                    color, thickness = (150, 150, 150), 1  # Gray - header
                elif is_filled:
                    color, thickness = (0, 255, 0), 2      # Green - filled
                else:
                    color, thickness = (255, 200, 0), 1    # Cyan - empty
                
                cv2.rectangle(debug_img, (checkbox_x1, y_start), (col_x2, y_end), color, thickness)
                cv2.putText(debug_img, str(row_idx), (col_x1 + 5, y_start + 12),
                cv2.FONT_HERSHEY_SIMPLEX, 0.3, (255, 0, 0), 1)
    
    if debug:
        for col_idx, (col_x1, _) in enumerate(COLUMN_BOUNDS):
            cv2.line(debug_img, (col_x1, 0), (col_x1, height), (255, 0, 0), 2)
            cv2.putText(debug_img, f"Col {col_idx}", (col_x1 + 10, 25),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        
        cv2.imwrite("row_splits_debug.png", debug_img)
        print("Saved: row_splits_debug.png")
        
        total_checkboxes = sum(1 for r in results if r[2])
        print(f"Rows with checkboxes: {total_checkboxes}")
    
    save_results_image(img, results)
    filled_count = sum(1 for r in results if r[3])
    print(f"Filled checkboxes: {filled_count}")
    
    return results


def save_results_image(img, results):
    img_copy = img.copy()
    
    for col_idx, row_idx, has_checkbox, is_filled in results:
        col_x1, col_x2 = COLUMN_BOUNDS[col_idx]
        checkbox_x1 = col_x2 - CHECKBOX_AREA_WIDTH
        
        row_starts = ROW_POSITIONS.get(col_idx, [])
        if row_idx >= len(row_starts):
            continue
            
        y_start = row_starts[row_idx]
        y_end = row_starts[row_idx + 1] if row_idx + 1 < len(row_starts) else y_start + 30
        
        if is_filled:
            cv2.rectangle(img_copy, (checkbox_x1, y_start), (col_x2, y_end), (0, 255, 0), 2)
            cv2.putText(img_copy, f"{col_idx},{row_idx}", (checkbox_x1 - 45, y_start + 15),
            cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
        elif has_checkbox:
            cv2.rectangle(img_copy, (checkbox_x1, y_start), (col_x2, y_end), (255, 200, 0), 1)
    
    cv2.imwrite("checkbox_detection_result.png", img_copy)
    print("Saved: checkbox_detection_result.png")


def get_marked_allergens_json(image_path, save_debug_image=False):
    """
    Detect filled checkboxes and return JSON with allergen names.
    
    Args:
        image_path: Path to the form image
        save_debug_image: If True, save debug visualization images
        
    Returns: JSON string with marked_allergens list and total_marked count
    """
    img, gray = load_and_preprocess_image(image_path)
    if img is None:
        return json.dumps({"marked_allergens": [], "total_marked": 0})
    
    height = gray.shape[0]
    marked_allergens = []
    results = []
    debug_img = img.copy() if save_debug_image else None
    
    for col_idx in range(4):
        col_x1, col_x2 = COLUMN_BOUNDS[col_idx]
        checkbox_x1 = col_x2 - CHECKBOX_AREA_WIDTH
        row_starts = ROW_POSITIONS.get(col_idx, [])
        
        for row_idx, y_start in enumerate(row_starts):
            y_end = row_starts[row_idx + 1] if row_idx + 1 < len(row_starts) else min(y_start + 30, height)
            y1, y2 = max(0, y_start - ROW_MARGIN), min(height, y_end + ROW_MARGIN)
            
            if y2 <= y1:
                continue
            
            checkbox_roi = gray[y1:y2, checkbox_x1:col_x2]
            has_checkbox, is_filled = find_checkbox(checkbox_roi)
            results.append((col_idx, row_idx, has_checkbox, is_filled))
            
            # If filled, look up allergen
            if is_filled and (col_idx, row_idx) in CATEGORY_MAPPING:
                cat_idx, item_idx = CATEGORY_MAPPING[(col_idx, row_idx)]
                if cat_idx in ALLERGEN_NAMES and item_idx in ALLERGEN_NAMES[cat_idx]:
                    allergen_name = ALLERGEN_NAMES[cat_idx][item_idx]
                    if not allergen_name.startswith("Header"):
                        marked_allergens.append(allergen_name)
            
            if save_debug_image:
                cv2.line(debug_img, (col_x1, y_start), (col_x2, y_start), (0, 0, 255), 1)
                if not has_checkbox:
                    color, thickness = (150, 150, 150), 1
                elif is_filled:
                    color, thickness = (0, 255, 0), 2
                else:
                    color, thickness = (255, 200, 0), 1
                cv2.rectangle(debug_img, (checkbox_x1, y_start), (col_x2, y_end), color, thickness)
                cv2.putText(debug_img, str(row_idx), (col_x1 + 5, y_start + 12),
                cv2.FONT_HERSHEY_SIMPLEX, 0.3, (255, 0, 0), 1)
    
    if save_debug_image:
        for col_idx, (col_x1, _) in enumerate(COLUMN_BOUNDS):
            cv2.line(debug_img, (col_x1, 0), (col_x1, height), (255, 0, 0), 2)
            cv2.putText(debug_img, f"Col {col_idx}", (col_x1 + 10, 25),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        cv2.imwrite("row_splits_debug.png", debug_img)
        print("Saved: row_splits_debug.png")
    
    save_results_image(img, results)
    print(f"Filled checkboxes: {len(marked_allergens)}")
    
    return json.dumps({
        "marked_allergens": marked_allergens,
        "total_marked": len(marked_allergens)
    }, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    if sys.argv[1] == "--json":
        image_path = sys.argv[2] if len(sys.argv) > 2 else "warped_inputs/1.png"
        save_debug = "--debug" in sys.argv
        output_file = None
        
        for i, arg in enumerate(sys.argv):
            if arg == "-o" and i + 1 < len(sys.argv):
                output_file = sys.argv[i + 1]
                break
        
        if not os.path.exists(image_path):
            print(f"Error: Image not found: {image_path}")
            sys.exit(1)
        
        json_output = get_marked_allergens_json(image_path, save_debug_image=save_debug)
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(json_output)
            print(f"JSON saved to: {output_file}")
        else:
            print(json_output)
    
    else:
        image_path = sys.argv[1]
        if not os.path.exists(image_path):
            print(f"Error: Image not found: {image_path}")
            sys.exit(1)
        
        save_debug = "--debug" in sys.argv
        results = detect_checkboxes(image_path, debug=save_debug)
