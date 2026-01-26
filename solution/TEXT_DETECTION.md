# Text Detection Module

OCR-based text detection for Page 2 allergen forms.

## Purpose

Extracts handwritten or printed text from configured text columns of Page 2 forms. Text columns are defined in `form_layout_page2.py` using `COLUMN_DETECTION_TYPE`. This typically includes patient-specific notes or test identifiers like "AlaTOP-inhalační" or "Fp5 - potraviny 5".

## Features

- **Multi-method OCR**: Tries 8 different preprocessing approaches to maximize detection
- **Handwriting support**: Optimized for both printed and handwritten text
- **Smart garbage filtering**: Removes OCR artifacts using pattern matching
- **Orientation-aware**: Automatically rotates image if detected as upside-down
- **Multiple PSM modes**: Tries line, block, and word modes for best results
- **Czech language support**: Uses `ces` language pack

## How It Works

### Detection Pipeline

For each row in a text column:

1. **Extract ROI** - Get the row region with small margin (±2 pixels)
2. **Empty check** - Skip rows with very low standard deviation (< 3)
3. **Scale up 4x** - Larger images improve OCR accuracy
4. **Try 8 preprocessing methods** - Each optimized for different text types
5. **Run OCR with 3 PSM modes** - Per preprocessing method (24 total attempts)
6. **Validate results** - Filter garbage using `is_valid_text()`
7. **Pick best result** - Select longest valid text (more content = better)

### Preprocessing Methods

| Method | Best For | Description |
|--------|----------|-------------|
| Raw grayscale | Handwriting | No preprocessing, often works best |
| Otsu threshold | Printed text | Automatic global threshold |
| Adaptive Gaussian | Uneven lighting | Local threshold (block=41, C=12) |
| CLAHE | Low contrast | Contrast Limited Adaptive Histogram Equalization |
| Strong contrast | Faded text | Alpha=2.5, Beta=-80 |
| Low threshold | Light ink | Fixed threshold at 130 |
| Bilateral filter | Noisy scans | Edge-preserving noise reduction |
| Morphological | Dotted noise | Opening operation to clean artifacts |

### PSM Modes Used

- **PSM 7**: Single text line (primary)
- **PSM 6**: Uniform block of text
- **PSM 8**: Single word

### Garbage Filtering (`is_valid_text`)

Rejects text that:
- Has no alphanumeric characters
- Has more special chars than 50% of alphanumeric count
- Contains repeated patterns: `|||`, `___`, `...`, `lll`, `III`, `000`, etc.
- Has one character dominating >50% of the text
- Is a single punctuation mark

## Usage

### Standalone Testing

```bash
python3 text_detection.py <warped_page2_image>
```

This will:
1. Load the image
2. Detect text in the last column
3. Print detected text
4. Save debug visualization to `text_detection_debug.png`

### Integration (Automatic)

Text detection is automatically triggered when processing Page 2 forms:

```bash
python3 process_scan.py <image> --debug
```

The pipeline:
1. Detects page orientation (normal/upside-down)
2. Processes checkboxes
3. **Rotates image 180° if upside-down** before text detection
4. Runs text detection on configured text columns

Output includes:
```json
{
  "page": 2,
  "is_upside_down": false,
  "marked_allergens": [...],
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

### Programmatic Use

```python
import cv2
from text_detection import detect_text_in_column
import form_layout_page2 as layout

# Load warped Page 2 image
img = cv2.imread('warped_page2.png')

# Detect text in column 5 (configured as 'text' type)
texts = detect_text_in_column(
    img,
    layout.ROW_POSITIONS,
    layout.COLUMN_BOUNDS,
    column_idx=5,
    row_margin=layout.ROW_MARGIN
)

# Results: {0: "text from row 0", 1: "text from row 1", ...}
for row_idx, text in texts.items():
    print(f"Row {row_idx}: {text}")
```

## Functions

### `detect_text_in_column(image, row_positions, column_bounds, column_idx, row_margin=0)`

Main detection function. Tries multiple preprocessing methods and OCR modes.

**Parameters:**
- `image`: Warped BGR or grayscale image
- `row_positions`: Dict of row Y-positions per column (from layout)
- `column_bounds`: List of (x1, x2) tuples for each column
- `column_idx`: Index of the column to process
- `row_margin`: Vertical margin (pixels) above/below each row

**Returns:**
```python
{
    0: "detected text from row 0",
    1: "detected text from row 1",
    ...
}
```

### `is_valid_text(text, min_conf=0)`

Validates OCR output to filter garbage.

**Parameters:**
- `text`: String to validate
- `min_conf`: Unused (kept for API compatibility)

**Returns:** `True` if text appears valid, `False` if likely garbage

### `visualize_text_detection(image, row_positions, column_bounds, detected_texts, column_idx=None, output_path='text_detection_debug.png')`

Creates debug visualization showing:
- Column boundaries (blue lines)
- Row regions (green if text detected, gray if empty)
- Row numbers
- Detected text (truncated if long)

## Configuration

### Column Configuration

Text columns are configured in `form_layout_page2.py`:

```python
COLUMN_DETECTION_TYPE = {
    0: 'checkbox',
    1: 'checkbox',
    2: 'checkbox',
    3: 'checkbox',
    4: 'checkbox',
    5: 'text'       # This column uses text detection
}
```

### Language Support

Default: `ces` (Czech)

To change language, modify the `lang` parameter in `detect_text_in_column()`:
```python
text = pytesseract.image_to_string(img, lang='ces+eng')  # Czech + English
```

### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| Scale | 4.0 | Image upscaling factor |
| Empty threshold | std < 3 | Skip rows with very low variation |
| Row margin | 2 | Pixels above/below row boundary |
| CLAHE clip limit | 3.0 | Contrast enhancement strength |
| Low threshold | 130 | For detecting light handwriting |

## Troubleshooting

### No text detected

**Causes:**
- Row positions don't match actual form layout
- Text too light or blurry
- Wrong language pack

**Solutions:**
1. Verify row positions in `form_layout_page2.py`
2. Check debug image: `text_detection_debug.png`
3. Ensure Czech language pack installed:
   ```bash
   tesseract --list-langs  # Should show 'ces'
   ```
4. If missing:
   ```bash
   # macOS
   brew install tesseract-lang
   
   # Ubuntu/Debian
   sudo apt-get install tesseract-ocr-ces
   ```

### Garbage text detected

**Causes:**
- Scan artifacts or noise
- Form lines being read as text

**Solutions:**
1. The `is_valid_text()` function filters most garbage
2. If persistent, add patterns to the `garbage` list
3. Increase empty threshold if needed

### Handwritten text not detected

**Causes:**
- Very light ink
- Unusual handwriting style

**Solutions:**
1. The module tries 8 preprocessing methods including:
   - Raw grayscale (often best for handwriting)
   - Low threshold (130) for light ink
   - CLAHE for low contrast
2. Increase scale factor if text is very small
3. Check that the row boundaries capture the full text

### Upside-down text

**Cause:** Page was scanned upside-down

**Solution:** The pipeline now automatically:
1. Detects orientation via `checkbox_classifier.detect_page_number()`
2. Returns `is_upside_down` flag in JSON
3. Rotates image 180° in `process_scan.py` before text detection

### "pytesseract.TesseractNotFoundError"

**Cause:** Tesseract OCR not installed

**Solution:**
```bash
# macOS
brew install tesseract tesseract-lang

# Ubuntu/Debian
sudo apt-get install tesseract-ocr tesseract-ocr-ces

# Windows
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
```

## Debug Output

Enable debug mode:
```bash
python3 process_scan.py <image> --debug
```

Creates `text_detection_debug.png`:
- **Blue lines** - Column boundaries
- **Green rectangles** - Rows with detected text
- **Gray rectangles** - Empty rows
- **Small numbers** - Row indices
- **Green text** - Detected text (truncated)

## Performance

- **Speed**: ~100-300ms per row (8 methods × 3 PSM modes)
- **Accuracy**: 
  - Printed text: 90-98%
  - Handwriting: 70-85% (varies by quality)
- **Resource usage**: CPU-only, no GPU needed

## Dependencies

- `opencv-python` - Image preprocessing
- `pytesseract` - OCR wrapper
- `numpy` - Array operations
- `tesseract-ocr` - OCR engine (system package)
- `tesseract-ocr-ces` - Czech language pack
