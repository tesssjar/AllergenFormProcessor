import cv2
import numpy as np
import os


def find_L_corner_point(roi, corner_type):
    """
    Find the exact corner point where L-shape lines meet.
    Uses distance-weighted intensity to prefer dark areas closer to the image corner,
    with heavy blur to ignore noise and focus on the large L-shape structure.
    """
    h, w = roi.shape
    
    # Step 1: Create distance weight map - prefer points closer to the corner
    # Create coordinate grids
    y_coords, x_coords = np.mgrid[0:h, 0:w].astype(np.float32)
    
    # Define the target corner position based on corner type
    if corner_type == 'TL':
        target_x, target_y = 0, 0
    elif corner_type == 'TR':
        target_x, target_y = w - 1, 0
    elif corner_type == 'BR':
        target_x, target_y = w - 1, h - 1
    elif corner_type == 'BL':
        target_x, target_y = 0, h - 1
    
    # Calculate distance from each pixel to the target corner
    dist_from_corner = np.sqrt((x_coords - target_x)**2 + (y_coords - target_y)**2)
    max_dist = np.sqrt(w**2 + h**2)
    
    # Create weight map: higher weight for pixels closer to corner (inverted distance)
    # Use exponential decay for stronger preference toward corner
    corner_weight = np.exp(-2.0 * dist_from_corner / max_dist)
    
    # Step 2: Blur the image very heavily to smooth out noise and small dark elements
    # The L-shapes are large, so heavy blur will preserve them while removing noise
    blur_size = 51  # Large kernel for heavy blur
    blurred = cv2.GaussianBlur(roi, (blur_size, blur_size), 0)
    blurred = cv2.GaussianBlur(blurred, (blur_size, blur_size), 0)
    blurred = cv2.GaussianBlur(blurred, (blur_size, blur_size), 0)
    
    # Invert so dark areas become high values
    inverted = 255 - blurred
    
    # Apply corner weight - multiply inverted intensity by corner preference
    weighted = inverted.astype(np.float32) * corner_weight
    
    # Find the maximum (darkest area closest to corner)
    _, _, _, max_loc = cv2.minMaxLoc(weighted)
    coarse_loc = max_loc  # This is our coarse candidate
    
    # Step 3: Create a smaller ROI around the detected point for precise corner detection
    margin = 60
    x1 = max(0, coarse_loc[0] - margin)
    y1 = max(0, coarse_loc[1] - margin)
    x2 = min(w, coarse_loc[0] + margin)
    y2 = min(h, coarse_loc[1] + margin)
    
    small_roi = roi[y1:y2, x1:x2]
    if small_roi.size == 0:
        return coarse_loc
    
    # Step 4: Binarize with moderate blur to find the L-shape contour
    small_blurred = cv2.GaussianBlur(small_roi, (15, 15), 0)
    _, binary = cv2.threshold(small_blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    
    # Clean up with morphological operations
    kernel = np.ones((5, 5), np.uint8)
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
    binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
    
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        return coarse_loc
    
    # Find the largest contour (likely the L-shape)
    largest_contour = max(contours, key=cv2.contourArea)
    
    if cv2.contourArea(largest_contour) < 100:
        return coarse_loc
    
    # Step 5: Find the corner point using centroid-based approach
    # Instead of picking the extreme point (which can be noisy),
    # find the centroid of points in the corner region of the contour
    contour_points = largest_contour.reshape(-1, 2)
    
    # Get bounding box to understand the L-shape dimensions
    bx, by, bw, bh = cv2.boundingRect(largest_contour)
    
    # Define which part of the contour to focus on based on corner type
    # Look at points in the corner quadrant of the bounding box
    corner_region_size = 0.4  # 40% of bounding box from the corner
    
    if corner_type == 'TL':
        mask = (contour_points[:, 0] < bx + bw * corner_region_size) & \
               (contour_points[:, 1] < by + bh * corner_region_size)
    elif corner_type == 'TR':
        mask = (contour_points[:, 0] > bx + bw * (1 - corner_region_size)) & \
               (contour_points[:, 1] < by + bh * corner_region_size)
    elif corner_type == 'BR':
        mask = (contour_points[:, 0] > bx + bw * (1 - corner_region_size)) & \
               (contour_points[:, 1] > by + bh * (1 - corner_region_size))
    elif corner_type == 'BL':
        mask = (contour_points[:, 0] < bx + bw * corner_region_size) & \
               (contour_points[:, 1] > by + bh * (1 - corner_region_size))
    
    corner_points = contour_points[mask]
    
    if len(corner_points) >= 3:
        # Use centroid of corner region points - more stable than single extreme point
        corner_pt = np.mean(corner_points, axis=0).astype(int)
    elif len(corner_points) > 0:
        corner_pt = corner_points[0]
    else:
        # Fallback to extreme point method
        if corner_type == 'TL':
            corner_pt = min(contour_points, key=lambda p: p[0] + p[1])
        elif corner_type == 'TR':
            corner_pt = max(contour_points, key=lambda p: p[0] - p[1])
        elif corner_type == 'BR':
            corner_pt = max(contour_points, key=lambda p: p[0] + p[1])
        elif corner_type == 'BL':
            corner_pt = max(contour_points, key=lambda p: p[1] - p[0])
    
    # Convert back to original ROI coordinates
    return (x1 + int(corner_pt[0]), y1 + int(corner_pt[1]))


def detect_L_markers(gray, debug=False):
    """
    Detect L-shaped corner markers using intensity-based detection.
    Searches in corner regions to find the L-shaped markers (darkest points).
    
    Args:
        gray: Grayscale image
        debug: Enable debug visualization
        
    Returns:
        List of 4 corner points [TL, TR, BR, BL] or empty list if detection fails
    """
    h, w = gray.shape
    
    # Define corner regions - 1/6 of image dimensions, focused on actual corners
    margin_x = w // 8
    margin_y = h // 8
    
    initial_regions = [
        (0, 0, margin_x, margin_y),                    # Top-left
        (w - margin_x, 0, w, margin_y),                # Top-right
        (w - margin_x, h - margin_y, w, h),            # Bottom-right
        (0, h - margin_y, margin_x, h)                 # Bottom-left
    ]
    
    corner_names = ['TL', 'TR', 'BR', 'BL']
    corners = []
    refined_regions = []
    
    for corner_name, (x1, y1, x2, y2) in zip(corner_names, initial_regions):
        roi = gray[y1:y2, x1:x2]
        if roi.size == 0:
            continue
        
        # Find the exact L-corner point
        local_pt = find_L_corner_point(roi, corner_name)
        
        # Convert to global coordinates
        corner_x = x1 + local_pt[0]
        corner_y = y1 + local_pt[1]
        
        corners.append((corner_x, corner_y))
        refined_regions.append((x1, y1, x2, y2))
    
    if len(corners) == 4:
        # Sort corners: TL, TR, BR, BL based on position
        corners_sorted = sorted(zip(corners, refined_regions), key=lambda p: (p[0][1], p[0][0]))
        top_corners = sorted(corners_sorted[:2], key=lambda p: p[0][0])
        bottom_corners = sorted(corners_sorted[2:], key=lambda p: p[0][0])
        
        tl, tr = top_corners[0][0], top_corners[1][0]
        bl, br = bottom_corners[0][0], bottom_corners[1][0]
        
        final_corners = [tl, tr, br, bl]
        final_regions = [top_corners[0][1], top_corners[1][1], bottom_corners[1][1], bottom_corners[0][1]]
        
        if debug:
            visualize_detection(gray, final_corners, final_regions)
        
        return final_corners
    else:
        print("⚠️ Warning: Could not detect all 4 corners")
        return []


def visualize_detection(gray, corners, corner_regions):
    """Save debug visualization of detected corners."""
    dbg = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

    for x1, y1, x2, y2 in corner_regions:
        cv2.rectangle(dbg, (x1, y1), (x2, y2), (100, 100, 100), 2)

    for color, pt, name in zip([(0, 0, 255), (0, 255, 0), (255, 0, 0), (0, 255, 255)],
                               corners, ['TL', 'TR', 'BR', 'BL']):
        cv2.circle(dbg, pt, 15, color, 4)
        cv2.putText(dbg, name, (pt[0] + 15, pt[1] - 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

    cv2.imwrite("annotated_corners_Ldetect.png", dbg)
    print("✅ Saved debug image: annotated_corners_Ldetect.png")


def warp_and_crop(img, corners, output_size=(1600, 2200)):
    """Warp image using detected corners and crop to content."""
    if len(corners) != 4:
        raise ValueError("Need 4 corner points for warping")

    tl, tr, br, bl = corners

    src_pts = np.array([tl, tr, br, bl], dtype=np.float32)
    dst_pts = np.array([
        [0, 0],
        [output_size[0] - 1, 0],
        [output_size[0] - 1, output_size[1] - 1],
        [0, output_size[1] - 1]
    ], dtype=np.float32)

    M = cv2.getPerspectiveTransform(src_pts, dst_pts)
    warped = cv2.warpPerspective(img, M, output_size)

    gray = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY)
    _, bin_img = cv2.threshold(gray, 250, 255, cv2.THRESH_BINARY_INV)
    coords = cv2.findNonZero(bin_img)
    x, y, w, h = cv2.boundingRect(coords)
    cropped = warped[y:y+h, x:x+w]

    return warped, cropped


if __name__ == "__main__":
    input_path = "SCANS/frontNew5.png"
    out_warped = "warped_inputs/13.png"
    out_cropped = "cropped_output.png"

    img = cv2.imread(input_path)
    if img is None:
        raise FileNotFoundError(f"Cannot read {input_path}")

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    corners = detect_L_markers(gray, debug=True)

    if len(corners) == 4:
        warped, cropped = warp_and_crop(img, corners)
        cv2.imwrite(out_warped, warped)
        cv2.imwrite(out_cropped, cropped)
        print(f"✅ Saved warped image as {out_warped}")
        print(f"✅ Saved cropped tight image as {out_cropped}")
    else:
        print("❌ Could not detect all 4 L corners properly.")
