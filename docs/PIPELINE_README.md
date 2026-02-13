# Complete Pipeline Script

## Overview

`process_scan.py` is a complete end-to-end pipeline that processes raw scanned allergen forms:

1. **L-marker detection** - Finds corner registration markers using distance-weighted intensity
2. **Perspective warp** - Corrects distortion and aligns the form
3. **Page & orientation detection** - Auto-detects page number and upside-down state
4. **Checkbox detection** - Identifies filled checkboxes
5. **Text detection** - OCR for configured text columns (Page 2)
6. **Allergen mapping** - Maps checkboxes to allergen names
7. **JSON output** - Returns structured results

## Usage

### Basic Usage

Process a scan and output JSON to console:
```bash
python process_scan.py SCANS/frontNew4.png
```

### PDF Support

Process multi-page PDF files:
```bash
python process_scan.py document.pdf
```

PDF processing creates an output folder with:
- `pages/` - Extracted page images
- `debug/` - Debug images per page (if `--debug`)
- `results.json` - Combined results for all pages

### Save JSON to File

```bash
python process_scan.py SCANS/frontNew4.png -o results.json
```

### Debug Mode

Save intermediate debug images:
```bash
python process_scan.py SCANS/frontNew4.png --debug
```

Debug files created:
- `annotated_corners_Ldetect.png` - Shows detected L-markers
- `row_splits_debug.png` - Shows checkbox detection regions
- `text_detection_debug.png` - Shows text detection regions (Page 2 only)

### Save Warped Image

Keep the warped/corrected image:
```bash
python process_scan.py SCANS/frontNew4.png --save-warped warped_output.png
```

### Manual Page Selection

Force specific page and orientation:
```bash
# Page 1, normal orientation
python process_scan.py SCANS/frontNew4.png --page 1

# Page 2, upside-down
python process_scan.py SCANS/frontNew4.png --page 2 --upside-down
```

### Combined Options

```bash
python process_scan.py SCANS/frontNew4.png -o results.json --debug --save-warped warped.png
```

## Command Reference

| Option | Description |
|--------|-------------|
| `<input_image>` | Path to raw scanned image (required) |
| `-o <file>` | Save JSON output to file |
| `--debug` | Enable debug visualizations |
| `--page <1\|2>` | Force specific page layout |
| `--upside-down` | Force 180° rotation (use with `--page`) |
| `--save-warped <file>` | Save warped image to file |
| `--no-snap` | Disable row snapping (for testing) |
| `-h, --help` | Show help message |

## Output Format

JSON structure:
```json
{
  "marked_allergens": [
    "H1 domácí prach, D1 Derm. pteron., D2 Derm. farinae, I6 šváb",
    "F3 treska, F24 kreveta, F37 slávka, F40 tuňák, F41 losos"
  ],
  "total_marked": 2,
  "page": 2,
  "is_upside_down": false,
  "text_detections": {
    "5": {
      "rows": [
        {"row": 0, "text": "AlaTOP-inhalační"},
        {"row": 1, "text": "Fp5 - potraviny 5"}
      ]
    }
  }
}
```

## Pipeline Details

### L-Marker Detection (warp_and_crop.py)

Uses a two-stage approach to find corner markers:

1. **Distance-weighted intensity search**:
   - Searches 1/8 of image dimensions in each corner
   - Creates weight map preferring pixels closer to actual corner
   - Uses heavy Gaussian blur (31×31, applied twice) to ignore small dark elements
   - Combines inverted intensity with corner weight to find L-marker

2. **Precise corner point detection**:
   - Extracts small ROI around detected area
   - Binarizes with Otsu threshold
   - Finds largest contour (the L-shape)
   - Locates exact corner point based on corner type:
     - TL: minimum (x + y)
     - TR: maximum (x - y)
     - BR: maximum (x + y)
     - BL: maximum (y - x)

### Text Detection (text_detection.py)

For columns configured as `'text'` type in layout:

1. **Multi-method OCR**: Tries 8 preprocessing methods × 3 PSM modes
2. **Preprocessing methods**: Raw, Otsu, Adaptive, CLAHE, Contrast, Low threshold, Bilateral, Morphological
3. **Garbage filtering**: Rejects patterns like `|||`, `lll`, repeated characters
4. **Orientation handling**: Rotates image 180° if detected as upside-down

See `TEXT_DETECTION.md` for full documentation.

## Example Output

```
============================================================
Processing: SCANS/frontNew4.png
============================================================

[1/3] Loading image...
  ✓ Image loaded: 1241x1754 pixels

[2/3] Detecting L-markers and warping...
  ✓ Detected 4 corner markers
  ✓ Warped to: 1600x2200 pixels

[3/3] Detecting checkboxes...
Auto-detected: Page 2 (normal)
Saved: checkbox_detection_result.png
Filled checkboxes: 7

[4/4] Detecting text in 1 configured column(s)...
  Rotated image 180° for text detection  (if upside-down)
  ✓ Column 5: Detected text in 4 rows

============================================================
Results:
============================================================
  Page: 2
  Marked allergens: 7

  Allergens:
    • H1 domácí prach, D1 Derm. pteron., D2 Derm. farinae, I6 šváb
    • F3 treska, F24 kreveta, F37 slávka, F40 tuňák, F41 losos
    ...

  Detected Text Fields:

  Column 5:
    Row 0: AlaTOP-inhalační
    Row 1: Fp5 - potraviny 5

============================================================
✓ Processing complete!
============================================================
```

## Requirements

- Python 3
- OpenCV (`cv2`)
- NumPy
- pytesseract (for text detection)
- pdf2image (for PDF support)
- poppler (system dependency for PDF)
- tesseract-ocr with Czech language pack
- `warp_and_crop.py` (L-marker detection and warping)
- `checkbox_classifier.py` (page/checkbox detection)
- `text_detection.py` (OCR text detection)
- `process_pdf.py` (PDF to image conversion)
- `form_layout.py` and `form_layout_page2.py` (layout configurations)
- `Templates/` directory with reference images

## Workflow

```
Raw Scan (JPEG/PNG)
        ↓
[1] Load Image
        ↓
[2] Detect L-Markers (distance-weighted) → Find 4 corners → Perspective Warp
        ↓
Warped Image (1600x2200)
        ↓
[3] Auto-detect Page & Orientation → Detect Checkboxes → Map to Allergens
        ↓
[4] If text columns configured → Rotate if upside-down → OCR Detection
        ↓
JSON Output
```

## Error Handling

**L-marker detection fails:**
- Ensure scan has visible L-shaped markers in all 4 corners
- Check image quality and lighting
- Try with `--debug` to see detection visualization

**Wrong page detected:**
- Use `--page 1` or `--page 2` to force specific page
- Check Templates/ directory has correct reference images

**No checkboxes detected:**
- Verify warped image quality with `--save-warped`
- Check form layout matches `form_layout.py` or `form_layout_page2.py`
- Use `--debug` to inspect detection regions

## Notes

- Input can be any size - script handles perspective correction
- Auto-rotation works for upside-down scans
- Temporary warped file is automatically cleaned up unless `--save-warped` is used
- Both JPEG and PNG formats supported for input
