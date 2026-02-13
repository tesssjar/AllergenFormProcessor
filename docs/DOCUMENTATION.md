# Allergen Form Processor - Documentation

**Automatic detection and classification of marked allergens from scanned test forms.**

## Table of Contents

1. [Overview](#overview)
2. [Quick Start](#quick-start)
3. [Installation](#installation)
4. [Architecture](#architecture)
5. [Module Reference](#module-reference)
6. [Configuration](#configuration)
7. [Detailed Documentation](#detailed-documentation)
8. [Troubleshooting](#troubleshooting)

---

## Overview

The Allergen Form Processor is an image-processing pipeline that automatically detects and classifies marked allergens from scanned allergen test forms. It handles:

- **Two-sided forms** - Automatically detects Page 1 (back) or Page 2 (front)
- **Any orientation** - Corrects upside-down scans automatically
- **Distorted scans** - Fixes perspective and alignment issues using L-shaped corner markers
- **Checkbox detection** - Identifies filled checkboxes with configurable thresholds
- **Text detection (OCR)** - Extracts handwritten/printed text from Page 2 forms
- **PDF support** - Processes multi-page PDF documents
- **Row snapping** - Automatic alignment to separator lines for improved accuracy

### Processing Pipeline

```
┌─────────────────────────────────────────────────────────────────────┐
│                        INPUT                                        │
│         Raw Scan (JPEG/PNG) or Multi-page PDF                       │
└───────────────────────────┬─────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│  [1] CORNER DETECTION (warp_and_crop.py)                            │
│      • Distance-weighted intensity search                           │
│      • Find 4 L-shaped registration markers                         │
│      • Locate precise corner points                                 │
└───────────────────────────┬─────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│  [2] PERSPECTIVE WARP (warp_and_crop.py)                            │
│      • Apply perspective transformation                             │
│      • Normalize to 1600×2200 pixels                               │
└───────────────────────────┬─────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│  [3] PAGE & ORIENTATION DETECTION (checkbox_classifier.py)          │
│      • Template matching against reference images                   │
│      • Detect Page 1/2 and normal/upside-down                       │
│      • Auto-rotate if needed                                        │
└───────────────────────────┬─────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│  [4] ROW SNAPPING (checkbox_classifier.py)                          │
│      • Detect horizontal separator lines                            │
│      • Find thin gray lines for precise alignment                   │
│      • Scale/offset row positions proportionally                    │
└───────────────────────────┬─────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│  [5] CHECKBOX DETECTION (checkbox_classifier.py)                    │
│      • HoughCircles detection for circular checkboxes               │
│      • Two-stage approach (strict → lenient)                        │
│      • Dark pixel ratio analysis                                    │
│      • Map to allergen names via layout configuration               │
└───────────────────────────┬─────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│  [6] TEXT DETECTION (text_detection.py) - Page 2 only               │
│      • Multi-method OCR preprocessing (8 methods × 3 PSM modes)     │
│      • Garbage filtering                                            │
│      • Czech language support                                       │
└───────────────────────────┬─────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        OUTPUT                                       │
│         JSON with marked allergens + optional debug images          │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Quick Start

### Using the GUI (Recommended)

```bash
cd solution
./run_ui.sh
```

Or directly:
```bash
python3 ui.py
```

### Using the Command Line

```bash
# Process a single image
python3 solution/process_scan.py path/to/scan.jpg

# Process with debug output
python3 solution/process_scan.py path/to/scan.jpg --debug

# Process a PDF file
python3 solution/process_scan.py path/to/document.pdf

# Save JSON output
python3 solution/process_scan.py path/to/scan.jpg -o results.json
```

---

## Installation

### Prerequisites

- **Python 3.7+**
- **Tesseract OCR** with Czech language pack
- **Poppler** (for PDF support)

### Step-by-Step Installation

#### 1. Clone the Repository

```bash
git clone <repository-url>
cd herasymov
```

#### 2. Create Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/macOS
# or: .venv\Scripts\activate  # Windows
```

#### 3. Install Python Dependencies

```bash
pip install opencv-python numpy matplotlib pytesseract pdf2image pillow
```

Or use requirements file:
```bash
pip install -r requirements.txt
```

#### 4. Install System Dependencies

**macOS:**
```bash
brew install tesseract tesseract-lang poppler
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-ces tesseract-ocr-eng poppler-utils
```

**Windows:**
- Download Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
- Download Poppler from: https://github.com/oschwartz10612/poppler-windows/releases

#### 5. Verify Installation

```bash
python3 -c "import cv2, numpy, PIL, pytesseract; print('All packages installed!')"
tesseract --version
```

---

## Architecture

### Project Structure

```
herasymov/
├── solution/                    # Main source code
│   ├── warp_and_crop.py         # L-marker detection & perspective warp
│   ├── checkbox_classifier.py   # Page detection, checkbox detection, row snapping
│   ├── text_detection.py        # OCR text detection for Page 2
│   ├── process_scan.py          # Main pipeline orchestrator
│   ├── process_pdf.py           # PDF to image conversion
│   ├── ui.py                    # Tkinter GUI
│   ├── form_layout.py           # Page 1 layout configuration
│   ├── form_layout_page2.py     # Page 2 layout configuration
│   ├── Templates/               # Reference images for page detection
│   └── SCANS/                   # Test scan images
│
├── docs/                        # Documentation
│   ├── DOCUMENTATION.md         # This file (master documentation)
│   ├── USER_GUIDE.md           # End-user guide
│   ├── CHECKBOX_CLASSIFIER_DOCS.md # Detailed checkbox classifier docs
│   ├── PIPELINE_README.md      # Pipeline usage and workflow
│   ├── TEXT_DETECTION.md       # OCR text detection details
│   ├── UI_README.md            # GUI documentation
│   ├── COLUMN_TYPE_CONFIG.md   # Column configuration guide
│   └── OCR_INTEGRATION_SUMMARY.md # OCR integration summary
│
├── requirements.txt            # Python dependencies
└── .github/
    └── copilot-instructions.md # AI agent guidelines
```

### Module Dependencies

```
process_scan.py (main entry point)
    ├── warp_and_crop.py (corner detection, warping)
    ├── checkbox_classifier.py (page/checkbox detection)
    │   ├── form_layout.py (Page 1 config)
    │   └── form_layout_page2.py (Page 2 config)
    └── text_detection.py (OCR)

process_pdf.py (PDF entry point)
    └── process_scan.py (per-page processing)

ui.py (GUI entry point)
    ├── process_scan.py
    └── process_pdf.py
```

---

## Module Reference

### warp_and_crop.py - Corner Detection & Warping

**Purpose:** Detects L-shaped registration markers and performs perspective correction.

#### Key Functions

| Function | Description |
|----------|-------------|
| `detect_L_markers(gray, debug=False)` | Find 4 corner markers in grayscale image |
| `find_L_corner_point(roi, corner_type)` | Locate precise corner point using distance-weighted intensity |
| `warp_and_crop(img, corners)` | Apply perspective transform to normalize image |

#### Algorithm Details

1. **Distance-weighted search**: Creates weight map preferring pixels closer to image corners
2. **Heavy blur**: 51×51 Gaussian blur (applied 3 times) to ignore noise
3. **Precise corner finding**: Binarizes ROI, finds L-shape contour, locates exact corner
4. **Corner formulas**: TL (min x+y), TR (max x-y), BR (max x+y), BL (max y-x)

---

### checkbox_classifier.py - Checkbox Detection

**Purpose:** Detects page type, orientation, and filled checkboxes.

#### Key Functions

| Function | Description |
|----------|-------------|
| `detect_page_number(image_path)` | Auto-detect page (1/2) and orientation |
| `detect_checkboxes(image_path, ...)` | Main detection pipeline |
| `find_checkbox(roi)` | Detect checkbox presence and fill state |
| `detect_horizontal_lines(gray, ...)` | Find row separator lines for snapping |
| `find_thin_gray_line(gray, ...)` | Locate thin gray separator lines |
| `adjust_row_positions(...)` | Apply row snapping transformation |
| `load_layout(page_number)` | Load page-specific configuration |

#### Checkbox Detection Thresholds

| Parameter | Value | Description |
|-----------|-------|-------------|
| `center_mean` | < 220 | Mean brightness threshold |
| `center_std` | > 6 | Standard deviation threshold |
| `dark_ratio_150` | > 0.10 | Very dark pixels ratio |
| `dark_ratio_180` | > 0.18 | Dark pixels ratio |
| `dark_ratio_200` | > 0.30 | Moderately dark ratio |

#### Row Snapping

Row snapping aligns detected rows to actual separator lines in the image:

1. **Line detection**: Uses Sobel edge detection to find horizontal lines
2. **Thin gray line search**: `find_thin_gray_line()` with criteria:
   - No dark pixels (< 100)
   - Min brightness > 170
   - Mean brightness 200-245
   - White above and below (> 230)
3. **Proportional scaling**: First/last row detection → scale/offset all rows

---

### text_detection.py - OCR Text Detection

**Purpose:** Extracts text from configured columns using OCR (Page 2 only).

#### Key Functions

| Function | Description |
|----------|-------------|
| `detect_text_in_column(image, ...)` | OCR detection for text columns |
| `is_valid_text(text)` | Filter garbage OCR results |

#### OCR Preprocessing Methods

| Method | Best For |
|--------|----------|
| Raw grayscale | Handwriting |
| Otsu threshold | Printed text |
| Adaptive Gaussian | Uneven lighting |
| CLAHE | Low contrast |
| Strong contrast | Faded text |
| Low threshold | Light ink |
| Bilateral filter | Noisy scans |
| Morphological | Dotted noise |

---

### process_scan.py - Main Pipeline

**Purpose:** Orchestrates the complete processing pipeline.

#### Usage

```bash
python process_scan.py <input> [options]

Options:
  -o <file>         Save JSON output to file
  --debug           Save debug images
  --page <1|2>      Force specific page layout
  --upside-down     Force 180° rotation
  --save-warped     Save warped image
  --no-snap         Disable row snapping
```

#### Function Signature

```python
def process_scan(
    input_path,
    output_json=None,
    debug=False,
    page_number=None,
    force_upside_down=False,
    save_warped=None,
    no_snap=False
) -> str  # JSON result
```

---

### process_pdf.py - PDF Processing

**Purpose:** Converts PDF pages to images and processes each page.

#### Usage

```bash
python process_pdf.py <input.pdf> [options]

Options:
  -o <folder>       Output folder (default: auto-generated)
  --debug           Save debug images
  --dpi <value>     Conversion DPI (default: 200)
  --no-snap         Disable row snapping
```

#### Output Structure

```
output_<pdf_name>_<timestamp>/
├── pages/
│   ├── page_001.png
│   ├── page_001_warped.png
│   ├── page_002.png
│   └── ...
├── debug/           (if --debug)
│   ├── page_001/
│   │   ├── annotated_corners_Ldetect.png
│   │   ├── checkbox_detection_result.png
│   │   └── row_splits_debug.png
│   └── ...
└── results.json
```

---

### ui.py - Graphical Interface

**Purpose:** Tkinter-based GUI for easy form processing.

#### Features

- Browse for images or PDFs
- Auto/manual page selection
- Auto/manual orientation selection
- Debug image saving
- Warped image saving
- JSON export
- Real-time results display

---

## Configuration

### Form Layout Files

Layout files define the grid structure of allergen forms.

#### form_layout.py (Page 1)

```python
COLUMN_BOUNDS = [
    (40, 421),      # Column 0
    (421, 805),     # Column 1
    (805, 1190),    # Column 2
    (1190, 1555),   # Column 3
]

COLUMN_DETECTION_TYPE = {
    0: 'checkbox',
    1: 'checkbox',
    2: 'checkbox',
    3: 'checkbox',
}

CHECKBOX_AREA_WIDTH = 77
ROW_MARGIN = 8

ROW_POSITIONS = {
    0: [75, 113, 143, ...],  # Y positions for column 0
    1: [...],                 # Y positions for column 1
    ...
}

ALLERGEN_NAMES = {
    0: [...],  # Allergen names for column 0
    ...
}

CATEGORY_MAPPING = {
    (0, 0): (0, 0),  # (col, row) → (category, item)
    ...
}
```

#### form_layout_page2.py (Page 2)

Similar structure with different positions and includes text columns:

```python
COLUMN_DETECTION_TYPE = {
    0: 'checkbox',
    1: 'checkbox',
    ...
    5: 'text',  # Text detection column
}
```

---

## Detailed Documentation

For more detailed information, see the following documents:

| Document | Description |
|----------|-------------|
| [USER_GUIDE.md](USER_GUIDE.md) | End-user guide with step-by-step instructions |
| [CHECKBOX_CLASSIFIER_DOCS.md](CHECKBOX_CLASSIFIER_DOCS.md) | Detailed checkbox classifier documentation |
| [PIPELINE_README.md](PIPELINE_README.md) | Pipeline usage and workflow |
| [TEXT_DETECTION.md](TEXT_DETECTION.md) | Text detection details |
| [UI_README.md](UI_README.md) | GUI documentation |
| [COLUMN_TYPE_CONFIG.md](COLUMN_TYPE_CONFIG.md) | Column type configuration |
| [../.github/copilot-instructions.md](../.github/copilot-instructions.md) | AI development guidelines |

---

## Troubleshooting

### Common Issues

#### "Could not detect all 4 L-markers"

**Causes:**
- Poor image quality or lighting
- L-markers obscured or cut off
- Image too small

**Solutions:**
- Ensure all 4 corner markers are visible
- Improve scan quality/lighting
- Use `--debug` to see detection visualization

#### Wrong Page Detected

**Solutions:**
- Use `--page 1` or `--page 2` to force specific page
- Check `Templates/` directory has correct reference images

#### No Checkboxes Detected

**Solutions:**
- Verify warped image quality with `--save-warped`
- Check form layout matches configuration
- Use `--debug` to inspect detection regions

#### Text Detection Returns Garbage

**Solutions:**
- Ensure Tesseract Czech language pack is installed
- Try different preprocessing (text_detection handles this automatically)
- Check OCR debug output

#### PDF Processing Fails

**Solutions:**
- Install pdf2image: `pip install pdf2image`
- Install poppler:
  - macOS: `brew install poppler`
  - Linux: `apt-get install poppler-utils`

### Debug Images

When using `--debug`, the following images are generated:

| File | Description |
|------|-------------|
| `annotated_corners_Ldetect.png` | L-marker detection visualization |
| `row_splits_debug.png` | Row boundaries and checkbox analysis |
| `checkbox_detection_result.png` | Final detection result |
| `text_detection_debug.png` | Text detection regions (Page 2) |

---

## API Reference

### JSON Output Format

```json
{
  "marked_allergens": [
    "Allergen name 1",
    "Allergen name 2"
  ],
  "total_marked": 2,
  "page": 1,
  "is_upside_down": false,
  "text_detections": {
    "5": {
      "rows": [
        {"row": 0, "text": "Detected text"},
        {"row": 1, "text": "More text"}
      ]
    }
  }
}
```

### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Error (image load failed, markers not found, etc.) |

---

## License

See repository for license information.

## Authors

Ivan Herasymov
