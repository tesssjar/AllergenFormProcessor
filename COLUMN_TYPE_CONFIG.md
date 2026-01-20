# Column Type Configuration

## Overview

The pipeline now supports flexible configuration of column detection types. You can mark some columns for checkbox detection and others for text detection in the form layout file.

## How to Configure

Edit `solution/form_layout_page2.py` and modify the `COLUMN_DETECTION_TYPE` dictionary:

```python
COLUMN_DETECTION_TYPE = {
    0: 'checkbox',  # Column 0: checkbox detection
    1: 'checkbox',  # Column 1: checkbox detection
    2: 'checkbox',  # Column 2: checkbox detection
    3: 'checkbox',  # Column 3: checkbox detection
    4: 'checkbox',  # Column 4: checkbox detection
    5: 'text'       # Column 5: text detection (OCR)
}
```

### Supported Types

- **`'checkbox'`**: Detect filled checkboxes in this column using contour analysis
- **`'text'`**: Detect text in this column using OCR (Tesseract with Czech language)

## How It Works

1. **Layout Configuration**: `COLUMN_DETECTION_TYPE` maps column indices to detection types
2. **Pipeline Processing**: `process_scan.py` reads this configuration when Page 2 is detected
3. **Column Iteration**: For each column marked as `'text'`, the pipeline:
   - Calls `text_detection.detect_text_in_column()` with the column index
   - Processes all rows defined in `ROW_POSITIONS` for that column
   - Stores results in the JSON output under `text_detections`

## JSON Output Format

When text columns are configured, the output includes a `text_detections` object:

```json
{
  "marked_allergens": [...],
  "total_marked": 5,
  "page": 2,
  "text_detections": {
    "5": {
      "rows": [
        {"row": 0, "text": "Příjmení:"},
        {"row": 1, "text": "Jméno:"},
        {"row": 2, "text": "Číslo pojištěnce:"},
        ...
      ]
    }
  }
}
```

Each text column gets its own entry (e.g., `"5"` for column 5) with detected text organized by row.

## Multiple Text Columns

You can configure multiple columns for text detection:

```python
COLUMN_DETECTION_TYPE = {
    0: 'checkbox',
    1: 'text',      # Text in column 1
    2: 'checkbox',
    3: 'text',      # Text in column 3
    4: 'checkbox',
    5: 'text'       # Text in column 5
}
```

The JSON output will include all configured text columns:

```json
{
  "text_detections": {
    "1": {"rows": [...]},
    "3": {"rows": [...]},
    "5": {"rows": [...]}
  }
}
```

## Key Functions

### `text_detection.detect_text_in_column()`

```python
def detect_text_in_column(image, row_positions, column_bounds, column_idx, row_margin=3)
```

Detects text in a specified column using Czech OCR.

**Parameters:**
- `image`: Warped image
- `row_positions`: Dictionary of row Y-positions per column (from layout)
- `column_bounds`: List of (x1, x2) column boundaries
- `column_idx`: Index of the column to process
- `row_margin`: Vertical margin around each row (default: 3)

**Returns:** Dictionary mapping row indices to detected text

### Processing in `process_scan.py`

```python
# Get all text columns from layout
text_columns = {
    col_idx: col_type 
    for col_idx, col_type in page2_layout.COLUMN_DETECTION_TYPE.items() 
    if col_type == 'text'
}

# Process each text column
for col_idx in text_columns:
    detected_texts = text_detection.detect_text_in_column(
        warped_img,
        page2_layout.ROW_POSITIONS,
        page2_layout.COLUMN_BOUNDS,
        col_idx,
        page2_layout.ROW_MARGIN
    )
    result_data['text_detections'][str(col_idx)] = {
        'rows': [
            {'row': row_idx, 'text': text}
            for row_idx, text in sorted(detected_texts.items())
        ]
    }
```

## UI Display

The UI (`ui.py`) automatically displays all text columns:

```
Detected Text Fields:
============================================================

Column 5:
----------------------------------------
Row 0: Příjmení:
Row 1: Jméno:
Row 2: Číslo pojištěnce:
...
```

## Debug Output

When running with `--debug`:
- `text_detection_debug.png`: Visualizes the last text column with bounding boxes
- Terminal output shows detection progress for each column

## Example Usage

```bash
# Process a Page 2 scan with text detection
python solution/process_scan.py solution/SCANS/frontNew.png --debug

# Output will include both checkboxes and text
```

## Configuration Best Practices

1. **Define row positions**: Ensure `ROW_POSITIONS` includes entries for all text columns
2. **Column boundaries**: Set accurate `COLUMN_BOUNDS` for proper region extraction
3. **Test configuration**: Use `--debug` to verify text detection regions
4. **Character filtering**: Text is automatically filtered to keep only letters, numbers, colons, and spaces

## Extending for New Forms

To configure a new form layout:

1. Create a new layout file (e.g., `form_layout_custom.py`)
2. Define `COLUMN_BOUNDS` for all columns
3. Define `ROW_POSITIONS` for each column
4. Add `COLUMN_DETECTION_TYPE` marking checkbox vs text columns
5. Update `process_scan.py` to load your layout when appropriate

## Notes

- Text detection requires Tesseract with Czech language pack (`tesseract-lang-ces`)
- OCR preprocessing includes denoising and adaptive thresholding
- Multiple PSM modes (6, 7, 11) are tried to maximize text capture
- Character filtering removes unwanted symbols automatically
