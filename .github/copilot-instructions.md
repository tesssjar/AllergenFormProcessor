## Purpose

This file gives concise, actionable guidance for AI agents working in this repository so they can be immediately productive.

## Big picture

- This project is a small image-processing pipeline for scanned forms (see `SCANS/`).
- Two primary stages are implemented in `solution/`:
  - `main.py`: Detects four L-shaped registration markers in the image corners, performs a perspective warp (`warp_and_crop`) and writes outputs to `warped_inputs/` and `cropped_output.png`.
  - `checkbox_classifier.py`: Scans a warped image, splits it into 4 vertical columns, and detects filled checkboxes using thresholding and contour heuristics.
- Data flow: raw scans → L-marker detection (`main.py`) → warped/cropped images → checkbox detection (`solution/checkbox_classifier.py`).

## How to run (developer-focused)

- Create a Python 3 venv and install minimal dependencies:

  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  pip install opencv-python numpy matplotlib
  ```

- Run the warp example (hard-coded paths in `main.py`):

  ```bash
  python3 solution/main.py
  ```

- Run the checkbox detector (it expects a warped image at `warped_inputs/7.png` by default):

  ```bash
  python3 solution/checkbox_classifier.py
  ```

Notes: both scripts use hard-coded example paths. Adjust `input_path` / `image_path` variables in the `__main__` block for custom runs.

## Project-specific conventions & patterns

- Corner detection: `detect_L_markers(gray, debug=False)` in `main.py` searches four corner regions (each corner = ~1/5 of width/height). It selects the darkest point via `cv2.minMaxLoc` and returns TL, TR, BR, BL in that order.
- Warping: `warp_and_crop(img, corners, output_size=(1600,2200))` uses those four points to compute a perspective transform and then crops to the bounding rect of non-white pixels (threshold 250 → binary inverted).
- Checkbox columns: `checkbox_classifier.py` splits the image into exactly 4 columns (width // 4). For each column it examines only the rightmost ~102px of the column (see `checkbox_area_left = right - 102`).
- Contour heuristics: the checkbox detector accepts contours with area between ~12 and 450, aspect ratio between 0.45 and 1.9, and position roughly away from column edges. These numeric thresholds are project-specific — change carefully and validate with debug images.
- Filled-box decision: uses Otsu thresholding on the ROI and a `fill_ratio` threshold (0.15–0.18) combined with mean intensity and stddev tests in `is_likely_filled`.

## Debugging aids & observable outputs

- Both modules include debug modes that save/visualize images:
  - `main.py` when `debug=True` saves `annotated_corners_Ldetect.png` and writes warped/cropped outputs (`warped_inputs/*`, `cropped_output.png`).
  - `checkbox_classifier.py` when `debug=True` opens Matplotlib windows (uses `TkAgg`) and writes `MARKED_CHECKBOXES.png`.
- If running headless (CI or container), replace or remove the `matplotlib.use('TkAgg')` line in `checkbox_classifier.py` and use `Agg` backend to avoid display errors:

  ```python
  import matplotlib
  matplotlib.use('Agg')
  ```

## Important files & where to look

- `solution/main.py` — L-marker detection + perspective warp helpers (`detect_L_markers`, `warp_and_crop`).
- `solution/checkbox_classifier.py` — column-splitting, contour filtering, `is_likely_filled` logic.
- `SCANS/` — raw scan images organized in numeric subfolders used by examples.
- `warped_inputs/` — intended destination for warped images used by the classifier.
- `solution/labels_less_strict.csv` and `crops_less_strict/` — examples of labeled crops; use to validate or refine heuristics.

## Integration points & external dependencies

- External libs: `opencv-python`, `numpy`, `matplotlib` (Tk backend used by default in code).
- No CI or tests found in repo — run experiments locally and save debug images for verification.

## Quick change guidelines for AI edits

- When modifying detection thresholds or geometric heuristics, always:
  - Run both `main.py` and `checkbox_classifier.py` on a few representative images from `SCANS/`.
  - Use the debug flags to generate annotated images and compare before/after changes.
  - Prefer adding parameters to functions (with sane defaults) rather than changing hard-coded constants throughout the code.
- Prefer non-interactive output for CI: switch Matplotlib to `Agg` and ensure debug images are written to disk.

## Minimal example edits to add tests or automation

- Add a small script `tools/run_example.py` that accepts an input path and outputs warped + marked checkbox images; this makes it easy to integrate into CI.

---

If any of these details are incomplete or you want the instructions tailored toward a different workflow (unit tests, batch processing, or containerized runs), tell me which direction and I will update this file.
