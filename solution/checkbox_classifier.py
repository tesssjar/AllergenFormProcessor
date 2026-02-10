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
        param1=50, param2=18, minRadius=5, maxRadius=18
    )
    
    # Stage 2: If no circle found but ROI has variation, try lenient params
    if circles is None and np.std(roi) > 10:
        circles = cv2.HoughCircles(
            blur, cv2.HOUGH_GRADIENT, dp=1.0, minDist=8,
            param1=30, param2=8, minRadius=4, maxRadius=22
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
                # Stricter thresholds to avoid false positives
                if center_mean < 220 and center_std > 6:
                    # Count dark pixels - use three thresholds
                    dark_pixels_150 = np.sum(center_region < 150)
                    dark_pixels_180 = np.sum(center_region < 180)
                    dark_pixels_200 = np.sum(center_region < 200)
                    total_pixels = center_region.size
                    dark_ratio_150 = dark_pixels_150 / total_pixels
                    dark_ratio_180 = dark_pixels_180 / total_pixels
                    dark_ratio_200 = dark_pixels_200 / total_pixels
                    
                    # Filled if significant dark content - stricter thresholds
                    # 10% very dark OR 18% moderately dark OR 30% dark
                    if dark_ratio_150 > 0.10 or dark_ratio_180 > 0.18 or dark_ratio_200 > 0.30:
                        return True, True
                    else:
                        return True, False
                elif center_mean >= 240:
                    # Very bright center - empty checkbox
                    return True, False
    
    return False, False


def detect_horizontal_lines(gray, col_x1, col_x2, debug_img=None):
    """
    Detect horizontal lines (row separators) in a column region using edge detection.
    Filters out text lines which are wider and darker than actual separator lines.
    
    Args:
        gray: Grayscale image
        col_x1, col_x2: Column X boundaries
        debug_img: Optional image for debug visualization
        
    Returns: Sorted list of Y positions where horizontal lines were detected
    """
    height = gray.shape[0]
    
    # Extract column region
    col_region = gray[:, col_x1:col_x2]
    
    # Use Sobel to detect horizontal edges (vertical gradient)
    sobel_y = cv2.Sobel(col_region, cv2.CV_64F, 0, 1, ksize=3)
    sobel_y_abs = np.abs(sobel_y)
    
    # Sum along horizontal direction to find rows with strong horizontal edges
    row_edge_strength = np.sum(sobel_y_abs, axis=1)
    
    # Normalize
    max_strength = np.max(row_edge_strength)
    if max_strength > 0:
        row_edge_strength = row_edge_strength / max_strength
    
    # Find peaks (local maxima) above threshold
    threshold = 0.15
    candidate_lines = []
    min_distance = 18  # Minimum distance between detected lines
    
    for y in range(5, height - 5):
        if row_edge_strength[y] > threshold:
            # Check if local maximum
            if row_edge_strength[y] >= row_edge_strength[y-1] and row_edge_strength[y] >= row_edge_strength[y+1]:
                # Check distance from last detected line
                if not candidate_lines or (y - candidate_lines[-1]) >= min_distance:
                    candidate_lines.append(y)
    
    # Filter out text lines (which are wider and darker than thin separator lines)
    lines = []
    
    for y in candidate_lines:
        # Check a small vertical window around the detected line
        y_start = max(0, y - 2)
        y_end = min(height, y + 3)
        line_region = col_region[y_start:y_end, :]
        
        # Measure minimum brightness in the line (text will have very dark pixels ~0-50)
        min_brightness = np.min(line_region)
        
        # Count very dark pixels (text)
        very_dark_pixels = np.sum(line_region < 80)
        
        # Measure line width - how many rows have notable dark content
        row_means = np.mean(line_region, axis=1)
        dark_rows = np.sum(row_means < 210)
        
        # Accept if:
        # - no very dark pixels (text has pixels < 80, separator lines don't)
        # - line is thin (few dark rows)
        if very_dark_pixels == 0 and dark_rows <= 4:
            lines.append(y)
    
    return sorted(lines)


def find_thin_gray_line(gray, col_x1, col_x2, target_y, search_window=15, debug=False):
    """
    Search for a thin gray horizontal line in a small window around target_y.
    
    This is a more targeted search than detect_horizontal_lines(), looking specifically
    for thin separator lines (1-3 pixels thick, gray color ~180-230, not text which is darker).
    
    The key distinguishing features of a thin separator line:
    - Relatively uniform brightness (low std deviation)
    - No very dark pixels (text has pixels < 100)
    - Minimum brightness > 170 (separator lines are light gray, not dark)
    - Both above AND below should be white/light (> 235)
    
    Args:
        gray: Grayscale image
        col_x1, col_x2: Column boundaries
        target_y: Center of search window
        search_window: Half-width of search window in pixels
        debug: Print debug info
        
    Returns: Y position of best thin gray line, or None if not found
    """
    height = gray.shape[0]
    y_start = max(10, target_y - search_window)
    y_end = min(height - 10, target_y + search_window)
    
    col_region = gray[y_start:y_end, col_x1:col_x2]
    
    best_y = None
    best_score = 0
    
    for local_y in range(5, col_region.shape[0] - 5):
        global_y = y_start + local_y
        
        # Extract a thin horizontal strip (3 pixels tall for the line itself)
        strip = col_region[local_y-1:local_y+2, :]
        
        # Calculate metrics for a thin gray line
        strip_mean = np.mean(strip)
        strip_min = np.min(strip)
        strip_std = np.std(strip)
        
        # Count very dark pixels (text indicator - text has many pixels < 100)
        very_dark = np.sum(strip < 100)
        
        # Check regions above and below - they should be white background (>235)
        # Use a wider band to ensure we're checking actual content area
        above = col_region[local_y-5:local_y-2, :]
        below = col_region[local_y+2:local_y+5, :]
        above_mean = np.mean(above)
        below_mean = np.mean(below)
        above_min = np.min(above)
        below_min = np.min(below)
        
        # A thin separator line must have:
        # 1. No very dark pixels (text has lots of dark pixels)
        # 2. Minimum brightness > 170 (separator lines are light gray)
        # 3. Mean brightness in range 200-245 (gray line, not white background)
        # 4. BOTH above and below must be white (> 230 mean, > 180 min)
        #    This ensures we're finding a thin line, not the edge of a gray block
        
        is_thin_line = (
            very_dark == 0 and              # No text (very dark pixels)
            strip_min > 170 and             # Line itself is light gray
            200 <= strip_mean <= 245 and    # Gray but not too dark
            above_mean > 230 and            # White above
            below_mean > 230 and            # White below (not gray block)
            above_min > 180 and             # No dark pixels above
            below_min > 180                 # No dark pixels below
        )
        
        if is_thin_line:
            # Score: prefer lines closer to target and with higher contrast
            contrast = (above_mean + below_mean) / 2 - strip_mean
            distance_penalty = abs(global_y - target_y) * 0.3  # Mild penalty for distance
            score = contrast - distance_penalty
            
            if score > best_score:
                best_score = score
                best_y = global_y
    
    if debug and best_y is not None:
        print(f"    Found thin gray line at y={best_y} (target={target_y}, score={best_score:.1f})")
    
    return best_y


def adjust_row_positions(layout_rows, detected_lines, gray=None, col_x1=None, col_x2=None, snap_threshold=17, debug=False):
    """
    Adjust row positions by detecting only the first and last row lines,
    then scaling/shifting all intermediate rows proportionally.
    
    This is more robust for poor quality scans where intermediate lines
    may not be visible or may be confused with text.
    
    Args:
        layout_rows: Original row Y positions from layout
        detected_lines: Detected horizontal line Y positions
        gray: Grayscale image (for checking header above first row)
        col_x1, col_x2: Column boundaries
        snap_threshold: Maximum distance to snap first/last rows (pixels)
        debug: Print debug info
        
    Returns: Adjusted row positions
    """
    if len(detected_lines) < 5 or len(layout_rows) < 2:
        return layout_rows
    
    first_layout = layout_rows[0]
    last_layout = layout_rows[-1]
    
    # Search window for first row - slightly smaller due to header line risk
    search_window = min(snap_threshold, 12)  # Max 12px for first row
    
    # Find detected line closest to first layout row
    # Skip lines that have gray header pixels above them
    first_candidates = [line for line in detected_lines if abs(line - first_layout) <= search_window]
    
    # Filter out lines with gray header above (if gray image is provided)
    # The header line (gray above) should be skipped - use original layout position instead
    if gray is not None and col_x1 is not None and col_x2 is not None and first_candidates:
        valid_first_candidates = []
        for line in first_candidates:
            # Check multiple regions above the line for gray header
            if line > 15:
                # Check immediate area above (3-8px)
                region_immediate = gray[line-8:line-3, col_x1:col_x2]
                mean_immediate = np.mean(region_immediate)
                
                # Check slightly further above (8-15px) for gray header background
                region_further = gray[line-15:line-8, col_x1:col_x2]
                mean_further = np.mean(region_further)
                
                # Header is gray (~150-210), white background is ~235+
                # Skip if either region above is gray (header)
                # Both regions should be white for this to be a valid first row line
                if mean_immediate > 230 and mean_further > 230:
                    valid_first_candidates.append(line)
        
        # Use valid candidates if found
        if valid_first_candidates:
            first_candidates = valid_first_candidates
        # If no valid candidates but we have header-line candidates very close, use them
        # This handles forms where the first row starts right after gray header
        elif first_candidates:
            closest = min(first_candidates, key=lambda x: abs(x - first_layout))
            if abs(closest - first_layout) <= 10:  # Only if very close (10px)
                first_candidates = [closest]
            else:
                first_candidates = []
    
    if first_candidates:
        first_detected = min(first_candidates, key=lambda x: abs(x - first_layout))
    else:
        first_detected = first_layout  # Keep original
    
    # Find detected line closest to last layout row
    # Use larger window for last row to handle scans with different aspect ratios
    last_search_window = snap_threshold  # Full snap_threshold (default 17px)
    last_candidates = [line for line in detected_lines if abs(line - last_layout) <= last_search_window]
    
    # If no candidates from detected_lines, do a dedicated thin line search
    if gray is not None and col_x1 is not None and col_x2 is not None:
        if not last_candidates:
            # Search for thin gray line in a small window around last_layout
            last_detected = find_thin_gray_line(gray, col_x1, col_x2, last_layout, 
                                                 search_window=last_search_window, debug=debug)
            if last_detected is None:
                last_detected = last_layout
        else:
            # Validate existing candidates
            valid_last_candidates = []
            height = gray.shape[0]
            for line in last_candidates:
                # Check pixels in the line region itself (should be a thin gray line, not text)
                if line > 5 and line < height - 15:
                    line_region = gray[line-2:line+3, col_x1:col_x2]
                    min_brightness_in_line = np.min(line_region)
                    
                    # Count very dark pixels (text has many, thin lines have few/none)
                    very_dark_count = np.sum(line_region < 80)
                    
                    # Valid if: line doesn't have many very dark pixels (text)
                    if very_dark_count == 0 and min_brightness_in_line > 80:
                        valid_last_candidates.append(line)
            
            if valid_last_candidates:
                last_detected = min(valid_last_candidates, key=lambda x: abs(x - last_layout))
            else:
                # Try dedicated search as fallback
                last_detected = find_thin_gray_line(gray, col_x1, col_x2, last_layout,
                                                     search_window=last_search_window, debug=debug)
                if last_detected is None:
                    last_detected = last_layout
    else:
        if last_candidates:
            last_detected = min(last_candidates, key=lambda x: abs(x - last_layout))
        else:
            last_detected = last_layout  # Keep original
    
    # Calculate offset and scale
    layout_span = last_layout - first_layout
    detected_span = last_detected - first_detected
    
    if layout_span == 0:
        return layout_rows
    
    scale = detected_span / layout_span
    offset = first_detected - first_layout
    
    # Only apply adjustment if the change is reasonable
    # Scale should be close to 1.0 (within 5%)
    # Offset should be small (within snap_threshold)
    if abs(scale - 1.0) > 0.05 or abs(offset) > snap_threshold:
        if debug:
            print(f"    Row adjustment skipped: scale={scale:.3f}, offset={offset:+d}px (out of range)")
        return layout_rows
    
    if debug:
        # Show which lines were snapped to
        first_snapped = first_detected != first_layout
        last_snapped = last_detected != last_layout
        snap_info = []
        if first_snapped:
            snap_info.append(f"first: {first_layout}→{first_detected}")
        if last_snapped:
            snap_info.append(f"last: {last_layout}→{last_detected}")
        if snap_info:
            print(f"    Row snapping: {', '.join(snap_info)}")
        print(f"    Row adjustment: offset={offset:+d}px, scale={scale:.4f}")
    
    # Apply linear transformation to all rows
    adjusted_rows = []
    for layout_y in layout_rows:
        # Transform: new_y = first_detected + (layout_y - first_layout) * scale
        relative_pos = layout_y - first_layout
        new_y = int(first_detected + relative_pos * scale)
        adjusted_rows.append(new_y)
    
    return adjusted_rows


def detect_checkboxes(image_path, debug=False, output_json=False, page_number=None, force_upside_down=False, no_snap=False):
    """
    Detect all checkboxes in the image and their states.
    
    Args:
        image_path: Path to the form image
        debug: If True, save debug visualization images
        output_json: If True, return JSON with allergen names instead of raw results
        page_number: Force specific page layout (1 or 2). If None, auto-detect.
        force_upside_down: Force upside-down rotation (only used when page_number is specified)
        no_snap: If True, disable row snapping (use layout positions as-is)
        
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
    
    # Detect horizontal lines for row snapping
    # Use first column to detect lines (they span all columns)
    first_col_x1, first_col_x2 = COLUMN_BOUNDS[0]
    detected_lines = detect_horizontal_lines(gray, first_col_x1, first_col_x2, debug_img)
    
    if debug:
        print(f"Detected {len(detected_lines)} horizontal lines for row snapping")
    
    # Only process columns configured for checkbox detection
    for col_idx in range(len(COLUMN_BOUNDS)):
        # Skip if this column is configured for text detection
        if COLUMN_DETECTION_TYPE.get(col_idx) == 'text':
            continue
            
        col_x1, col_x2 = COLUMN_BOUNDS[col_idx]
        checkbox_x1 = col_x2 - CHECKBOX_AREA_WIDTH
        layout_rows = ROW_POSITIONS.get(col_idx, [])
        
        # Adjust row positions based on detected lines (unless no_snap is True)
        if not no_snap and len(layout_rows) >= 2 and len(detected_lines) >= 5:
            row_starts = adjust_row_positions(
                layout_rows, detected_lines,
                gray=gray, col_x1=col_x1, col_x2=col_x2,
                debug=(debug and col_idx == 0)  # Only print debug for first column
            )
        else:
            row_starts = layout_rows
            if no_snap and debug and col_idx == 0:
                print("    Row snapping disabled (no_snap=True)")
        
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
        # Only draw column separators, not detected lines (rows are already shown via red lines)
        for col_idx, (col_x1, _) in enumerate(COLUMN_BOUNDS):
            cv2.line(debug_img, (col_x1, 0), (col_x1, height), (255, 0, 0), 2)
            cv2.putText(debug_img, f"Col {col_idx}", (col_x1 + 10, 25),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        
        cv2.imwrite("row_splits_debug.png", debug_img)
        print(f"Saved: row_splits_debug.png (detected {len(detected_lines)} anchor lines)")
        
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
