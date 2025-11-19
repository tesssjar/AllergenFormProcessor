import cv2
import numpy as np
import os
import math

def detect_L_markers(gray, debug=False):
    h, w = gray.shape

    corner_regions = [
        (0, 0, w // 5, h // 5),
        (w * 4 // 5, 0, w, h // 5),
        (w * 4 // 5, h * 4 // 5, w, h),
        (0, h * 4 // 5, w // 5, h)
    ]

    corners = []

    for i, (x1, y1, x2, y2) in enumerate(corner_regions):
        corner_roi = gray[y1:y2, x1:x2]
        if corner_roi.size == 0:
            continue

        blurred = cv2.GaussianBlur(corner_roi, (25, 25), 0)

        min_val, _, min_loc, _ = cv2.minMaxLoc(blurred)

        global_x = x1 + min_loc[0]
        global_y = y1 + min_loc[1]
        corners.append((global_x, global_y))

    if len(corners) == 4:
        corners = sorted(corners, key=lambda p: (p[1], p[0]))
        tl, tr = sorted(corners[:2], key=lambda p: p[0])
        bl, br = sorted(corners[2:], key=lambda p: p[0])

        if debug:
            visualize_detection(gray, [tl, tr, br, bl], corner_regions)

        return [tl, tr, br, bl]
    else:
        print("⚠️ Warning: Could not detect all 4 corners")
        return []

def visualize_detection(gray, corners, corner_regions):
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
    input_path = "SCANS/3/5.jpg"
    out_annot = "annotated_L_corners.png"
    out_warped = "warped_inputs/7.png"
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

    # test
    img = cv2.imread("warped_output.png")
