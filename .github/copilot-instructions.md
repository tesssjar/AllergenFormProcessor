## Purpose

This file gives concise, actionable guidance for AI agents working in this repository so they can be immediately productive.

## Big picture

- This project is an image-processing pipeline for scanned allergen forms.
- Three primary stages are implemented in `solution/`:
  - `warp_and_crop.py`: Detects four L-shaped registration markers using distance-weighted intensity, performs perspective warp.
  - `checkbox_classifier.py`: Detects page type, orientation, and filled checkboxes.
  - `text_detection.py`: OCR for text columns (Page 2) using multi-method preprocessing.
- Full pipeline: `process_scan.py` orchestrates everything and outputs JSON.
- Data flow: raw scans → L-marker detection → warped images → checkbox detection → text detection (if configured) → JSON output.

## How to run (developer-focused)

- Create a Python 3 venv and install dependencies:

  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  pip install opencv-python numpy matplotlib pytesseract pdf2image
  ```

- Install poppler (required for PDF support):
  ```bash
  # macOS
  brew install poppler
  
  # Ubuntu
  sudo apt-get install poppler-utils
  ```

- Install Tesseract OCR with Czech language:
  ```bash
  # macOS
  brew install tesseract tesseract-lang
  
  # Ubuntu
  sudo apt-get install tesseract-ocr tesseract-ocr-ces
  ```

- Run the full pipeline:

  ```bash
  python3 solution/process_scan.py solution/SCANS/1/1.jpg --debug
  ```

- Run with UI:
  ```bash
  cd solution && ./run_ui.sh
  ```

## Project-specific conventions & patterns

### Corner Detection (warp_and_crop.py)

- `detect_L_markers(gray, debug=False)` uses two-stage detection:
  1. **Distance-weighted search**: Creates weight map preferring pixels closer to image corners, applies heavy blur (31×31 twice), finds darkest weighted point.
  2. **Precise corner finding**: Binarizes small ROI, finds L-shape contour, locates exact corner point using formulas (TL: min x+y, TR: max x-y, BR: max x+y, BL: max y-x).
- Search regions: 1/8 of image dimensions per corner.
- Returns corners in order: TL, TR, BR, BL.

### Checkbox Detection (checkbox_classifier.py)

- Columns configured via `COLUMN_DETECTION_TYPE` in layout files.
- Returns JSON with `is_upside_down` flag for text detection.
- **Row snapping**: Uses `find_thin_gray_line()` to detect separator lines for precise row alignment.
- **Stricter thresholds**: `center_mean < 220`, `center_std > 6`, dark ratios 0.10/0.18/0.30.
- `no_snap` parameter available to disable row snapping for testing.

### Text Detection (text_detection.py)

- `detect_text_in_column()` tries 8 preprocessing methods × 3 PSM modes.
- Methods: Raw, Otsu, Adaptive Gaussian, CLAHE, Strong contrast, Low threshold, Bilateral filter, Morphological.
- PSM modes: 7 (line), 6 (block), 8 (word).
- Scale: 4.0x upscaling for better OCR.
- Picks longest valid result after garbage filtering.

### Orientation Handling (process_scan.py)

- `checkbox_classifier` returns `is_upside_down` in JSON.
- `process_scan.py` rotates image 180° before text detection if upside-down.

## Debugging aids & observable outputs

- `warp_and_crop.py` with `debug=True`: saves `annotated_corners_Ldetect.png`.
- `checkbox_classifier.py` with `debug=True`: saves `row_splits_debug.png`.
- `text_detection.py`: saves `text_detection_debug.png`.
- Full pipeline: `python3 solution/process_scan.py <image> --debug`

## Important files & where to look

- `solution/warp_and_crop.py` — L-marker detection (`detect_L_markers`, `find_L_corner_point`), perspective warp (`warp_and_crop`).
- `solution/checkbox_classifier.py` — page detection, checkbox detection, orientation detection.
- `solution/text_detection.py` — OCR with multi-method preprocessing, garbage filtering (`is_valid_text`).
- `solution/process_scan.py` — Full pipeline orchestration.
- `solution/form_layout.py`, `solution/form_layout_page2.py` — Column/row positions, detection types.
- `solution/SCANS/` — Test scan images.
- `solution/Templates/` — Reference images for page detection.

## Documentation

- `docs/DOCUMENTATION.md` — Master documentation (start here).
- `docs/PIPELINE_README.md` — Full pipeline usage and workflow.
- `docs/TEXT_DETECTION.md` — Text detection details and troubleshooting.
- `docs/UI_README.md` — Web UI documentation.
- `docs/USER_GUIDE.md` — End-user guide.
- `docs/CHECKBOX_CLASSIFIER_DOCS.md` — Checkbox detection details.

## Integration points & external dependencies

- External libs: `opencv-python`, `numpy`, `matplotlib`, `pytesseract`, `pdf2image`.
- System deps: `tesseract-ocr`, `tesseract-ocr-ces` (Czech language pack), `poppler` (for PDF support).

### PDF Support

- `process_pdf.py` converts multi-page PDFs to images using pdf2image/poppler.
- `process_scan.py` automatically detects PDF files and delegates to `process_pdf`.
- Output includes `pages/` subdirectory with extracted images and `results.json`.

## Quick change guidelines for AI edits

- When modifying detection:
  - Run `process_scan.py` with `--debug` on representative images.
  - Compare debug images before/after changes.
  - Test both normal and upside-down scans.
  - Test with `--no-snap` to compare row snapping effects.
- Corner detection: Adjust `corner_weight` exponential decay or blur size in `find_L_corner_point()`.
- Row snapping: Adjust `find_thin_gray_line()` thresholds (brightness 170-245, white above/below > 230).
- Checkbox detection: Modify thresholds in `find_checkbox()` (center_mean, center_std, dark ratios).
- Text detection: Add preprocessing methods to `detect_text_in_column()` or patterns to `is_valid_text()`.
- Prefer parameters with defaults over hard-coded constants.

---

If any of these details are incomplete or you want the instructions tailored toward a different workflow (unit tests, batch processing, or containerized runs), tell me which direction and I will update this file.
