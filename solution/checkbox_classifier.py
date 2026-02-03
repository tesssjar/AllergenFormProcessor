"""
Checkbox Classifier for Allergen Test Forms

Detects filled checkboxes on allergen test forms and maps them to allergen names.
The form is split into 4 columns, each with rows defined in form_layout.py.

Usage:
    python checkbox_classifier.py --json <image>                    # Output marked allergens as JSON (auto-detect page)
    python checkbox_classifier.py --json <image> -o out.json        # Save JSON to file
    python checkbox_classifier.py --json <image> --debug            # Also save debug images
    python checkbox_classifier.py --json <image> --page 2           # Force page 2 layout (auto-detect orientation)
    python checkbox_classifier.py --json <image> --page 1 --upside-down  # Force page 1, upside-down
    python checkbox_classifier.py --json <image> --templates        # Use template matching instead of HoughCircles
    python checkbox_classifier.py <image>                           # Save checkbox_detection_result.png
    python checkbox_classifier.py <image> --debug                   # Also save debug image
    python checkbox_classifier.py <image> --page 1                  # Force page 1 layout

Template Matching:
    The --templates flag uses extracted checkbox samples for more accurate detection.
    Run extract_checkboxes.py first to generate templates from your scans.
"""

import cv2
import numpy as np
import os
import json

# Import both page layouts
import form_layout as page1_layout
import form_layout_page2 as page2_layout

# Global variables that will be set based on page selection
COLUMN_BOUNDS = None
CHECKBOX_AREA_WIDTH = None
ROW_POSITIONS = None
ROW_MARGIN = None
ALLERGEN_NAMES = None
CATEGORY_MAPPING = None
COLUMN_DETECTION_TYPE = None


def load_layout(page_number=1):
    """Load the appropriate form layout based on page number."""
    global COLUMN_BOUNDS, CHECKBOX_AREA_WIDTH, ROW_POSITIONS, ROW_MARGIN, ALLERGEN_NAMES, CATEGORY_MAPPING, COLUMN_DETECTION_TYPE
    
    if page_number == 1:
        layout = page1_layout
    elif page_number == 2:
        layout = page2_layout
    else:
        raise ValueError(f"Invalid page number: {page_number}. Must be 1 or 2.")
    
    COLUMN_BOUNDS = layout.COLUMN_BOUNDS
    CHECKBOX_AREA_WIDTH = layout.CHECKBOX_AREA_WIDTH
    ROW_POSITIONS = layout.ROW_POSITIONS
    ROW_MARGIN = layout.ROW_MARGIN
    ALLERGEN_NAMES = layout.ALLERGEN_NAMES
    CATEGORY_MAPPING = layout.CATEGORY_MAPPING
    COLUMN_DETECTION_TYPE = layout.COLUMN_DETECTION_TYPE
    
    return page_number


def find_checkbox(roi):
    """
    Detect checkbox in a region of interest (ROI).
    
    Checkboxes are circular - pale outline when empty, dark filled when checked.
    Header rows have gray backgrounds without checkboxes.
    
    Uses a two-stage approach:
    1. Try strict HoughCircles parameters first
    2. If no circle found but ROI has high variance, try lenient parameters
    
    Args:
        roi: Grayscale image region containing potential checkbox
        
    Returns: (has_checkbox: bool, is_filled: bool)
    """
    if roi is None or roi.size == 0:
        return False, False
    
    h, w = roi.shape
    blur = cv2.GaussianBlur(roi, (3, 3), 0)
    
    # Stage 1: Try strict HoughCircles parameters
    circles = cv2.HoughCircles(
        blur, cv2.HOUGH_GRADIENT, dp=1.2, minDist=15,
        param1=50, param2=20, minRadius=6, maxRadius=16
    )
    
    # Stage 2: If no circle found but ROI has variation, try lenient params
    if circles is None and np.std(roi) > 15:
        circles = cv2.HoughCircles(
            blur, cv2.HOUGH_GRADIENT, dp=1.0, minDist=10,
            param1=40, param2=12, minRadius=5, maxRadius=18
        )
    
    if circles is not None:
        for circle in circles[0]:
            x, y_c, r = int(circle[0]), int(circle[1]), int(circle[2])
            if 3 < x < w-3 and 3 < y_c < h-3:
                # Extract center region
                y1, y2 = max(0, y_c-r), min(h, y_c+r)
                x1, x2 = max(0, x-r), min(w, x+r)
                center_region = roi[y1:y2, x1:x2]
                
                if center_region.size == 0:
                    continue
                
                center_mean = np.mean(center_region)
                center_std = np.std(center_region)
                
                # Check if this looks like a checkbox with content
                if center_mean < 215 and center_std > 8:
                    # Count dark pixels - use two thresholds
                    dark_pixels_150 = np.sum(center_region < 150)
                    dark_pixels_180 = np.sum(center_region < 180)
                    total_pixels = center_region.size
                    dark_ratio_150 = dark_pixels_150 / total_pixels
                    dark_ratio_180 = dark_pixels_180 / total_pixels
                    
                    # Filled if significant dark content
                    # Either 15% very dark OR 25% moderately dark
                    if dark_ratio_150 > 0.12 or dark_ratio_180 > 0.22:
                        return True, True
                    else:
                        return True, False
                elif center_mean >= 235:
                    # Very bright center - empty checkbox
                    return True, False
    
    return False, False


def detect_checkboxes(image_path, debug=False, output_json=False, page_number=None, force_upside_down=False):
    """
    Detect all checkboxes in the image and their states.
    
    Args:
        image_path: Path to the form image
        debug: If True, save debug visualization images
        output_json: If True, return JSON with allergen names instead of raw results
        page_number: Force specific page layout (1 or 2). If None, auto-detect.
        force_upside_down: Force upside-down rotation (only used when page_number is specified)
        
    Returns: 
        If output_json=False: List of (col_idx, row_idx, has_checkbox, is_filled)
        If output_json=True: JSON string with marked_allergens list and total_marked count
    """
    # Auto-detect page if not specified
    needs_rotation = force_upside_down
    if page_number is None:
        page_number, needs_rotation = detect_page_number(image_path)
        orientation_str = "upside-down" if needs_rotation else "normal"
        print(f"Auto-detected: Page {page_number} ({orientation_str})")
    else:
        # Manual page selection
        if force_upside_down:
            print(f"Manual selection: Page {page_number} (upside-down)")
        else:
            print(f"Manual selection: Page {page_number} (normal)")
    
    # Load the appropriate layout
    load_layout(page_number)
    
    # Load image
    img = cv2.imread(image_path)
    if img is None:
        print(f"Error: Could not load {image_path}")
        if output_json:
            return json.dumps({"marked_allergens": [], "total_marked": 0, "page": page_number})
        return []
    
    # Rotate if detected as upside-down
    if needs_rotation:
        img = cv2.rotate(img, cv2.ROTATE_180)
        print("  Rotated image 180° to correct orientation")
    
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    height, width = gray.shape
    results = []
    marked_allergens = []
    debug_img = img.copy() if debug else None
    
    # Only process columns configured for checkbox detection
    for col_idx in range(len(COLUMN_BOUNDS)):
        # Skip if this column is configured for text detection
        if COLUMN_DETECTION_TYPE.get(col_idx) == 'text':
            continue
            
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
            
            # Look up allergen name if filled
            if is_filled and (col_idx, row_idx) in CATEGORY_MAPPING:
                cat_idx, item_idx = CATEGORY_MAPPING[(col_idx, row_idx)]
                if cat_idx in ALLERGEN_NAMES and item_idx in ALLERGEN_NAMES[cat_idx]:
                    allergen_name = ALLERGEN_NAMES[cat_idx][item_idx]
                    if not allergen_name.startswith("Header"):
                        marked_allergens.append(allergen_name)
            
            # debug visualization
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
    
    if output_json:
        return json.dumps({
            "marked_allergens": marked_allergens,
            "total_marked": len(marked_allergens),
            "page": page_number,
            "is_upside_down": needs_rotation
        }, ensure_ascii=False, indent=2)
    
    return results


def detect_page_number(image_path):
    """
    Auto-detect which page of the form this is and its orientation using template matching.
    
    Compares the input image against templates for:
    - Page 1 (back): normal and upside-down
    - Page 2 (front): normal and upside-down
    
    Uses normalized cross-correlation on the top region of the image.
    
    Returns: (page_number, is_upside_down)
        page_number: 1 (back) or 2 (front)
        is_upside_down: True if image needs 180° rotation
    """
    # Load input image
    img = cv2.imread(image_path)
    if img is None:
        print(f"Warning: Could not load {image_path}, defaulting to page 1")
        return 1, False
    
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Extract top region for comparison (first 400 pixels)
    # This region contains distinctive headers and layout
    height, width = gray.shape
    fingerprint_height = min(400, height)
    fingerprint = gray[0:fingerprint_height, :]
    
    # Load templates
    script_dir = os.path.dirname(os.path.abspath(__file__))
    template_dir = os.path.join(script_dir, "Templates")
    
    template_files = {
        'page1': os.path.join(template_dir, "backWarped.png"),
        'page1_upside': os.path.join(template_dir, "backWarpedUpside.png"),
        'page2': os.path.join(template_dir, "frontWarped.png"),
        'page2_upside': os.path.join(template_dir, "frontWarpedUpside.png")
    }
    
    # Load all templates
    templates = {}
    for key, path in template_files.items():
        if os.path.exists(path):
            templates[key] = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        else:
            templates[key] = None
    
    # Fallback if templates missing
    if all(t is None for t in templates.values()):
        print(f"Warning: Template files not found in {template_dir}, defaulting to page 1")
        return 1, False
    
    # Extract fingerprint regions from templates and compute match scores
    scores = {}
    for key, template in templates.items():
        if template is None:
            scores[key] = -1.0
            continue
        
        # Extract same top region from template
        template_fingerprint = template[0:fingerprint_height, :]
        
        # Resize template to match input image width if needed
        if template_fingerprint.shape[1] != width:
            template_fingerprint = cv2.resize(template_fingerprint, (width, fingerprint_height))
        
        # Compare using normalized cross-correlation
        scores[key] = cv2.matchTemplate(fingerprint, template_fingerprint, cv2.TM_CCOEFF_NORMED)[0, 0]
    
    # Find best match across all orientations
    best_match = max(scores.items(), key=lambda x: x[1])
    best_key, best_score = best_match
    
    # Determine page number and orientation
    if best_key == 'page1':
        page_number, is_upside = 1, False
    elif best_key == 'page1_upside':
        page_number, is_upside = 1, True
    elif best_key == 'page2':
        page_number, is_upside = 2, False
    elif best_key == 'page2_upside':
        page_number, is_upside = 2, True
    else:
        # Fallback
        page_number, is_upside = 1, False
    
    # Debug output
    print(f"Page detection: Page {page_number} {'(upside-down)' if is_upside else '(normal)'} (confidence: {best_score:.3f})")
    print(f"  Page 1 normal: {scores.get('page1', -1):.3f}")
    print(f"  Page 1 upside: {scores.get('page1_upside', -1):.3f}")
    print(f"  Page 2 normal: {scores.get('page2', -1):.3f}")
    print(f"  Page 2 upside: {scores.get('page2_upside', -1):.3f}")
    
    return page_number, is_upside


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


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    # Parse page number argument
    page_number = None
    force_upside_down = "--upside-down" in sys.argv
    
    if "--page" in sys.argv:
        page_idx = sys.argv.index("--page")
        if page_idx + 1 < len(sys.argv):
            try:
                page_number = int(sys.argv[page_idx + 1])
                if page_number not in [1, 2]:
                    print(f"Error: Page number must be 1 or 2, got {page_number}")
                    sys.exit(1)
            except ValueError:
                print(f"Error: Invalid page number: {sys.argv[page_idx + 1]}")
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
        
        json_output = detect_checkboxes(image_path, debug=save_debug, output_json=True, 
                                       page_number=page_number, force_upside_down=force_upside_down)
        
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
        results = detect_checkboxes(image_path, debug=save_debug, 
                                   page_number=page_number, force_upside_down=force_upside_down)
