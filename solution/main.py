import cv2
import numpy as np
import os

# ================================
#  Detect the L-shaped corner markers
# ================================
def detect_L_markers(gray, debug=False):
    """Detect thick L-shaped corner markers on the form."""
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    _, bin_img = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    contours, _ = cv2.findContours(bin_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    h, w = gray.shape
    corner_candidates = []

    min_area = (w * h) * 0.0003
    max_area = (w * h) * 0.02

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if not (min_area < area < max_area):
            continue

        x, y, cw, ch = cv2.boundingRect(cnt)
        aspect = cw / float(ch)
        if aspect < 0.3 or aspect > 3.5:
            continue

        cx, cy = x + cw / 2, y + ch / 2
        dist_tl = np.hypot(cx, cy)
        dist_tr = np.hypot(w - cx, cy)
        dist_br = np.hypot(w - cx, h - cy)
        dist_bl = np.hypot(cx, h - cy)
        min_dist = min(dist_tl, dist_tr, dist_br, dist_bl)
        corner_candidates.append((min_dist, (int(cx), int(cy))))

    corner_candidates.sort(key=lambda x: x[0])
    corners = [p for _, p in corner_candidates[:4]]
    if len(corners) < 4:
        print("⚠️ Warning: less than 4 corners detected.")
        return []

    # Sort into TL, TR, BR, BL
    corners = sorted(corners, key=lambda p: (p[1], p[0]))  # sort by y, then x
    tl, tr = sorted(corners[:2], key=lambda p: p[0])
    bl, br = sorted(corners[2:], key=lambda p: p[0])

    if debug:
        dbg = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        for color, pt, name in zip([(0,0,255),(0,255,0),(255,0,0),(0,255,255)],
                                   [tl, tr, br, bl], ['TL','TR','BR','BL']):
            cv2.circle(dbg, pt, 25, color, 4)
            cv2.putText(dbg, name, (pt[0]+10, pt[1]-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 2)
        cv2.imwrite("annotated_corners_Ldetect.png", dbg)
        print("✅ Saved debug image: annotated_corners_Ldetect.png")

    return [tl, tr, br, bl]


# ================================
#  Warp + crop based on detected corners
# ================================
def warp_and_crop(img, corners, output_size=(1600, 2200)):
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

    # Crop tight to content (ignore any white margins)
    gray = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY)
    _, bin_img = cv2.threshold(gray, 250, 255, cv2.THRESH_BINARY_INV)
    coords = cv2.findNonZero(bin_img)
    x, y, w, h = cv2.boundingRect(coords)
    cropped = warped[y:y+h, x:x+w]

    return warped, cropped


if __name__ == "__main__":
    input_path = "demo2-3.png"
    out_annot = "annotated_L_corners.png"
    out_warped = "warped_output.png"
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
