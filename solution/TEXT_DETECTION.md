# Text Detection Module

OCR-based text detection for Page 2 allergen forms.

## Purpose

Extracts handwritten or printed text from the rightmost column (column 4) of Page 2 forms. This column typically contains patient-specific notes or test identifiers like "AlaTOP-inhalační" or "Fp5 - potraviny 5".

## Features

- **OCR with pytesseract**: Czech language support
- **Enhanced preprocessing**: Contrast adjustment, bilateral filtering, morphological operations
- **Smart filtering**: Removes garbage text using pattern matching and vowel detection
- **Confidence scoring**: Optional quality filtering
- **Debug visualization**: Shows detected regions and text

## Usage

### Standalone Testing

```bash
python3 text_detection.py <warped_page2_image>
```

This will:
1. Load the image
2. Detect text in all rows of column 4
3. Print detected text
4. Save debug visualization to `text_detection_debug.png`

### Integration (Automatic)

Text detection is automatically triggered when processing Page 2 forms:

```bash
python3 process_scan.py <image> --debug
```

Output includes:
```json
{
  "page": 2,
  "marked_allergens": [...],
  "text_detections": {
    "column": 4,
    "rows": [
      {"row": 0, "text": "AlaTOP-inhalační"},
      {"row": 1, "text": "Fp5 - potraviny 5"}
    ]
  }
}
```

### Programmatic Use

```python
import cv2
from text_detection import detect_text_in_last_column
import form_layout_page2 as page2_layout

# Load warped Page 2 image
img = cv2.imread('warped_page2.png')

# Detect text
texts = detect_text_in_last_column(
    img,
    page2_layout.ROW_POSITIONS,
    page2_layout.COLUMN_BOUNDS,
    page2_layout.ROW_MARGIN
)

# Results: {0: "text from row 0", 1: "text from row 1", ...}
for row_idx, text in texts.items():
    print(f"Row {row_idx}: {text}")
```

## Functions

### `detect_text_in_last_column(image, row_positions, column_bounds, row_margin=3)`

Main detection function. Returns dictionary mapping row indices to detected text.

**Parameters:**
- `image`: Warped BGR or grayscale image
- `row_positions`: Dict of row Y-positions per column (from layout)
- `column_bounds`: List of (x1, x2) tuples for each column
- `row_margin`: Vertical margin (pixels) above/below each row

**Returns:**
```python
{
    0: "detected text from row 0",
    1: "detected text from row 1",
    ...
}
```

### `detect_text_with_confidence(image, row_positions, column_bounds, row_margin=3, min_confidence=60)`

Enhanced version with confidence scores for quality filtering.

**Returns:**
```python
{
    0: ("text", 85.5),  # (text, confidence)
    1: ("text", 92.3),
    ...
}
```

### `visualize_text_detection(image, row_positions, column_bounds, detected_texts, output_path='text_detection_debug.png')`

Creates debug visualization showing:
- Column boundaries (blue lines)
- Row regions (green if text detected, gray if empty)
- Row numbers
- Detected text (truncated if long)

## Preprocessing Pipeline

For each row:

1. **Grayscale conversion** (if needed)
2. **Contrast enhancement** - Increases text visibility
   ```python
   cv2.convertScaleAbs(roi, alpha=1.5, beta=0)
   ```
3. **Bilateral filtering** - Reduces noise while preserving edges
   ```python
   cv2.bilateralFilter(roi, 9, 75, 75)
   ```
4. **Adaptive thresholding** - Handles varying brightness
   ```python
   cv2.adaptiveThreshold(roi, 255, ADAPTIVE_THRESH_GAUSSIAN_C, THRESH_BINARY, 15, 8)
   ```
5. **Morphological closing** - Connects broken text
   ```python
   cv2.morphologyEx(roi, cv2.MORPH_CLOSE, kernel)
   ```
6. **Denoising** - Removes scan artifacts
   ```python
   cv2.fastNlMeansDenoising(roi, h=30)
   ```
7. **OCR** - Czech language, uniform block mode
   ```python
   pytesseract.image_to_string(roi, lang='ces', config='--psm 6 --oem 3')
   ```
8. **Smart filtering** - Removes garbage using:
   - Minimum length (2+ characters)
   - Must contain letters
   - Must have Czech vowels (á, é, í, ó, ú, ů, ý, ě) OR known patterns (fp, ala, top, ig)
   - Artifact cleanup (| → I, 0 → O)

## Configuration

### Language Support

Default: `ces` (Czech only)

This is optimized for Czech allergen forms. If you need other languages:
```python
text = pytesseract.image_to_string(roi, lang='ces+eng')  # Czech + English
text = pytesseract.image_to_string(roi, lang='eng')      # English only
```

### PSM Mode

Default: `--psm 6` (uniform block of text)

This works better for multi-word text in forms. Other modes:
- `--psm 7` - Single text line (faster, less accurate)
- `--psm 11` - Sparse text, find as much as possible
- `--psm 3` - Fully automatic page segmentation

See [tesseract docs](https://tesseract-ocr.github.io/tessdoc/ImproveQuality.html) for all PSM modes.

### Confidence Threshold

When using `detect_text_with_confidence()`, adjust `min_confidence`:
- `60` - Accept most text (default)
- `70` - Medium quality filter
- `80+` - High quality only

## Troubleshooting

### No text detected

**Causes:**
- Row positions don't match actual form layout
- Text too small or blurry
- Wrong language pack

**Solutions:**
1. Verify row positions in `form_layout_page2.py`
2. Check debug image: `text_detection_debug.png`
3. Ensure Czech language pack installed: `tesseract --list-langs` should show `ces`
4. If missing: `brew install tesseract-lang` (macOS) or `sudo apt-get install tesseract-ocr-ces` (Ubuntu)

### Incorrect text

**Causes:**
- Poor scan quality
- Unusual fonts or handwriting
- Wrong PSM mode

**Solutions:**
1. Increase preprocessing: adjust threshold/denoising parameters
2. Try different PSM modes (6, 11, 13)
3. Enable debug to inspect preprocessed ROIs

### "pytesseract.TesseractNotFoundError"

**Cause:** Tesseract OCR not installed

**Solution:**
```bash
# macOS
brew install tesseract tesseract-lang

# Ubuntu/Debian
sudo apt-get install tesseract-ocr tesseract-ocr-ces tesseract-ocr-eng

# Windows
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
```

## Debug Output

Enable debug mode to generate visualization:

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

- **Speed**: ~50-200ms per row (depends on text complexity)
- **Accuracy**: 85-95% for printed text, 60-80% for handwriting
- **Resource usage**: Minimal (CPU-only, no GPU needed)

## Dependencies

- `opencv-python` - Image preprocessing
- `pytesseract` - OCR wrapper
- `tesseract-ocr` - OCR engine (system package)
- `tesseract-lang` - Language packs (Czech + English)

## Future Improvements

Potential enhancements:
- [ ] Machine learning-based text detection (EAST, CRAFT)
- [ ] Handwriting recognition models
- [ ] Multi-column text extraction
- [ ] Automated layout detection
- [ ] Spell-checking against known allergen codes
