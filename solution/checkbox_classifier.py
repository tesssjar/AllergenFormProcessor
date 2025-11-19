import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
import matplotlib
matplotlib.use('TkAgg')

def detect_filled_checkboxes(image_path, debug=False):
    # Read image
    img = cv2.imread(image_path)
    if img is None:
        print(f"Error: Could not load image {image_path}")
        return []

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    height, width = gray.shape

    if is_upside_down(gray):
        print("Rotating image 180 degrees")
        img = cv2.rotate(img, cv2.ROTATE_180)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        height, width = gray.shape

    column_width = width // 4
    columns = []
    for i in range(4):
        left = i * column_width
        right = (i + 1) * column_width
        checkbox_area_left = right - 102
        checkbox_area_right = right
        columns.append({
            'left': checkbox_area_left,
            'right': checkbox_area_right,
            'index': i
        })

    if debug:
        plt.figure(figsize=(15, 8))
        plt.subplot(2, 3, 1)
        plt.imshow(gray, cmap='gray')
        plt.title('Original Image')

        img_with_cols = img.copy()
        for col in columns:
            cv2.rectangle(img_with_cols, (col['left'], 0), (col['right'], height), (255, 0, 0), 2)
            cv2.putText(img_with_cols, f"Col {col['index'] + 1}", (col['left'] + 5, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)

        plt.subplot(2, 3, 2)
        plt.imshow(cv2.cvtColor(img_with_cols, cv2.COLOR_BGR2RGB))
        plt.title('Column Regions')

    all_filled_checkboxes = []

    for col in columns:
        col_region = gray[:, col['left']:col['right']]
        col_height, col_width = col_region.shape

        binary1 = cv2.adaptiveThreshold(col_region, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                        cv2.THRESH_BINARY_INV, 21, 8)  # Less aggressive

        binary2 = cv2.threshold(col_region, 125, 255, cv2.THRESH_BINARY_INV)[1]  # Global threshold

        binary = cv2.bitwise_or(binary1, binary2)

        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
        binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)

        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        column_checkboxes = []
        for contour in contours:
            area = cv2.contourArea(contour)

            if area < 12 or area > 450:
                continue

            x, y, w, h = cv2.boundingRect(contour)

            aspect_ratio = w / h
            if aspect_ratio < 0.45 or aspect_ratio > 1.9:
                continue

            if x < 3 or x > col_width - 12:
                continue

            if not has_very_basic_surroundings(col_region, x, y, w, h):
                continue

            roi = col_region[y:y + h, x:x + w]
            if is_likely_filled(roi):
                global_x = col['left'] + x
                column_checkboxes.append((global_x, y, w, h))

        all_filled_checkboxes.extend(column_checkboxes)

        if debug:
            plt.subplot(2, 3, 3 + col['index'])
            debug_col = col_region.copy()
            if len(debug_col.shape) == 2:
                debug_col = cv2.cvtColor(debug_col, cv2.COLOR_GRAY2BGR)

            for checkbox in column_checkboxes:
                x, y, w, h = checkbox
                cv2.rectangle(debug_col, (x - col['left'], y),
                              (x - col['left'] + w, y + h), (0, 255, 0), 2)

            plt.imshow(debug_col)
            plt.title(f'Col {col["index"] + 1}: {len(column_checkboxes)}')


    if debug:
        final_img = img.copy()
        for (x, y, w, h) in all_filled_checkboxes:
            cv2.rectangle(final_img, (x, y), (x + w, y + h), (0, 255, 0), 3)
            cv2.putText(final_img, "FILLED", (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        plt.subplot(2, 3, 6)
        plt.imshow(cv2.cvtColor(final_img, cv2.COLOR_BGR2RGB))
        plt.title(f'Final: {len(all_filled_checkboxes)} filled checkboxes')
        plt.tight_layout()
        plt.show()
        filepath = os.path.join("MARKED_CHECKBOXES.png")
        cv2.imwrite(filepath, final_img)

    print(f"Total filled checkboxes detected: {len(all_filled_checkboxes)}")
    return all_filled_checkboxes


def has_very_basic_surroundings(col_region, x, y, w, h):
    col_height, col_width = col_region.shape

    pad = 3
    x1 = max(0, x - pad)
    y1 = max(0, y - pad)
    x2 = min(col_width, x + w + pad)
    y2 = min(col_height, y + h + pad)

    surrounding = col_region[y1:y2, x1:x2]
    if surrounding.size == 0:
        return True

    dark_ratio = np.sum(surrounding < 100) / surrounding.size
    return dark_ratio < 0.9

def is_upside_down(gray):
    height, width = gray.shape
    top_half = gray[:height//2, :]
    bottom_half = gray[height//2:, :]
    return np.mean(top_half) > np.mean(bottom_half)

def is_likely_filled(roi):
    if roi.size == 0:
        return False

    h, w = roi.shape

    mean_intensity = np.mean(roi)
    if mean_intensity > 200:
        return False

    _, binary = cv2.threshold(roi, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    fill_ratio = np.sum(binary == 255) / (h * w)

    if fill_ratio < 0.18:
        return False

    if fill_ratio > 0.15 and mean_intensity < 160:
        return True

    intensity_std = np.std(roi)
    if mean_intensity < 120 and intensity_std < 80:
        return True

    return fill_ratio > 0.18

if __name__ == "__main__":
    image_path = "warped_inputs/4.png"

    if os.path.exists(image_path):
        filled_boxes = detect_filled_checkboxes(image_path, debug=True)

        print(f"\nFinal count: {len(filled_boxes)} checkboxes")
        for i, (x, y, w, h) in enumerate(filled_boxes):
            print(f"  {i + 1}: Position ({x}, {y}), Size {w}x{h}")

    else:
        print(f"Image {image_path} not found")