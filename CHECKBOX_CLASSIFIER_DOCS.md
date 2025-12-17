# Checkbox Classifier Documentation

## Overview

Checkbox classifier processes scanned images, locates checkboxes across multiple columns and rows, determines which are marked, and maps them to specific allergen names.

---

## User Documentation

### Quick Start

#### Basic Usage - Save Detection Image

```bash
python checkbox_classifier.py <image_path>
```

**Example:**
```bash
python checkbox_classifier.py warped_inputs/1.png
```

**Output:**
- `checkbox_detection_result.png` - Annotated image showing detected checkboxes
- Console output showing number of filled checkboxes

#### JSON Output - Get Allergen Names

```bash
python checkbox_classifier.py --json <image_path>
```

**Example:**
```bash
python checkbox_classifier.py --json warped_inputs/1.png
```

**Output:**
```json
{
  "marked_allergens": [
    "Milk",
    "Eggs",
    "Peanuts"
  ],
  "total_marked": 3
}
```

#### Save JSON to File

```bash
python checkbox_classifier.py --json <image_path> -o output.json
```

#### Debug Mode

Add `--debug` flag to save additional visualization images:

```bash
python checkbox_classifier.py --json warped_inputs/1.png --debug
```

**Additional Debug Output:**
- `row_splits_debug.png` - Shows row boundaries, column divisions, and checkbox states
  - Gray boxes = header rows (no checkbox)
  - Cyan boxes = empty checkboxes
  - Green boxes = filled checkboxes

### Command Reference

| Command | Description |
|---------|-------------|
| `python checkbox_classifier.py <image>` | Detect checkboxes and save annotated image |
| `python checkbox_classifier.py --json <image>` | Output allergen names as JSON |
| `python checkbox_classifier.py --json <image> -o file.json` | Save JSON to file |
| `python checkbox_classifier.py <image> --debug` | Enable debug visualizations |

### Expected Input

- **Image Format**: PNG (grayscale or color)
- **Image Type**: Pre-warped allergen test form (perspective-corrected)
- **Image Size**: Typically 1600×2200 pixels
- **Orientation**: Automatically detects and corrects upside-down images

### Output Files

1. **checkbox_detection_result.png** (always generated)
   - Original image with green boxes around filled checkboxes
   - Checkbox coordinates displayed as `col,row` labels

2. **row_splits_debug.png** (debug mode only)
   - Shows internal detection structure
   - Row boundaries, column divisions, and checkbox analysis regions
   - Color-coded checkbox states

3. **JSON output** (when `--json` flag used)
   - List of detected allergen names
   - Total count of marked allergens

---

### Architecture

The classifier consists of 4 main components:

```
┌─────────────────────────────────────────┐
│  1. Image Loading & Preprocessing      │
│     - Load image                        │
│     - Detect rotation                   │
│     - Auto-correct upside-down images   │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│  2. Grid Layout Scanning                │
│     - Iterate 4 columns × N rows        │
│     - Extract checkbox ROI per cell     │
│     - Load row positions from config    │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│  3. Checkbox Detection (find_checkbox)  │
│     - HoughCircles for circular outline │
│     - Center brightness analysis        │
│     - Determine filled/empty state      │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│  4. Result Mapping & Output             │
│     - Map (col,row) → allergen name     │
│     - Generate visualizations           │
│     - Export JSON or tuple list         │
└─────────────────────────────────────────┘
```

### Core Functions

#### `load_and_preprocess_image(image_path)`

**Purpose:** Load image and correct orientation

**Algorithm:**
1. Load image using OpenCV
2. Convert to grayscale
3. Compare top-half vs bottom-half brightness
4. If top is brighter → image is upside-down → rotate 180°

**Returns:** `(color_img, gray_img)` or `(None, None)` on failure

---

#### `find_checkbox(roi)`

**Purpose:** Detect checkbox presence and state in a small image region

**Parameters:**
- `roi`: Grayscale image region (typically 20-40px tall × 50px wide)

**Algorithm:**

1. **Apply Gaussian blur** (3×3 kernel) to reduce noise

2. **HoughCircles detection** to find circular checkbox outlines:
   - `dp=1.2` - Inverse accumulator resolution ratio
   - `minDist=15` - Minimum distance between circle centers
   - `param1=40` - Canny edge threshold
   - `param2=18` - Circle detection accumulator threshold
   - `minRadius=6`, `maxRadius=16` - Checkbox size range

3. **For each detected circle:**
   - Extract center region (circle radius)
   - Calculate mean pixel intensity
   - **Filled if:** `center_mean < 230`
   - **Empty if:** `center_mean >= 230`

**Returns:** `(has_checkbox: bool, is_filled: bool)`

**Thresholds Explained:**
- **230**: Brightness cutoff distinguishing filled (dark) from empty (light) checkboxes
- Filled checkboxes have dark marks → low intensity values
- Empty checkboxes are mostly white → high intensity values

---

#### `detect_checkboxes(image_path, debug=False, output_json=False)`

**Purpose:** Main detection pipeline - scan entire form and detect all checkboxes

**Parameters:**
- `image_path`: Path to warped form image
- `debug`: Enable debug visualizations
- `output_json`: Return JSON with allergen names instead of raw tuples

**Algorithm:**

1. **Load and preprocess** image (auto-rotate if needed)

2. **For each column** (0-3):
   - Get column bounds from `COLUMN_BOUNDS` config
   - Calculate checkbox area: rightmost `CHECKBOX_AREA_WIDTH` pixels
   - Get row start positions from `ROW_POSITIONS[col_idx]`

3. **For each row** in column:
   - Extract row region: `y_start - ROW_MARGIN` to `y_end + ROW_MARGIN`
   - Extract checkbox ROI: `gray[y1:y2, checkbox_x1:col_x2]`
   - Call `find_checkbox(roi)` → get `(has_checkbox, is_filled)`
   - Store result as `(col_idx, row_idx, has_checkbox, is_filled)`

4. **If checkbox is filled:**
   - Look up `(col_idx, row_idx)` in `CATEGORY_MAPPING`
   - Retrieve allergen name from `ALLERGEN_NAMES[cat_idx][item_idx]`
   - Add to `marked_allergens` list (skip headers)

5. **Generate visualizations** (if debug=True)

6. **Return results:**
   - If `output_json=False`: List of `(col_idx, row_idx, has_checkbox, is_filled)` tuples
   - If `output_json=True`: JSON string with `marked_allergens` array

**Returns:** 
- `List[Tuple[int, int, bool, bool]]` (default)
- `str` (JSON format if `output_json=True`)

---

#### `save_results_image(img, results)`

**Purpose:** Generate annotated visualization image

**Visualization:**
- **Green boxes (thick)**: Filled checkboxes with `col,row` labels
- **Cyan boxes (thin)**: Empty checkboxes
- Saved as `checkbox_detection_result.png`

---

### Configuration (form_layout.py)

The classifier relies on external configuration defining the form structure:

```python
# Column boundaries (x-coordinates)
COLUMN_BOUNDS = [
    (0, 375),        # Column 0
    (375, 750),      # Column 1
    (750, 1125),     # Column 2
    (1125, 1500)     # Column 3
]

# Checkbox area width (rightmost pixels of each column)
CHECKBOX_AREA_WIDTH = 50

# Row start Y-coordinates for each column
ROW_POSITIONS = {
    0: [75, 113, 145, ...],  # Column 0 row positions
    1: [75, 113, 145, ...],  # Column 1 row positions
    # ...
}

# Margin added above/below row boundaries for better detection
ROW_MARGIN = 3

# Allergen names organized by category
ALLERGEN_NAMES = {
    0: {  # Category 0
        0: "Header: Dairy",
        1: "Milk",
        2: "Cheese",
        # ...
    },
    # ...
}

# Mapping (col, row) → (category_idx, item_idx)
CATEGORY_MAPPING = {
    (0, 0): (0, 0),  # Column 0, Row 0 → Category 0, Item 0
    (0, 1): (0, 1),  # Column 0, Row 1 → Category 0, Item 1
    # ...
}
```

**Why this structure?**
- Each column may have different numbers of rows
- Row heights vary (headers ~38px, allergens ~32px)
- Allergens are organized by categories (Dairy, Nuts, Seafood, etc.)
- Mapping allows flexible form layouts

---

### Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Computer Vision** | OpenCV (`cv2`) | Image processing, contour detection, circle detection |
| **Numerical Computing** | NumPy | Array operations, image analysis, statistics |
| **Circle Detection** | Hough Circle Transform | Detect circular checkbox outlines |
| **Image Preprocessing** | Gaussian Blur, Grayscale conversion | Noise reduction, simplify analysis |
| **Rotation Detection** | Brightness comparison | Auto-correct upside-down scans |
| **Output Format** | JSON | Structured allergen list output |

### Key Algorithms

#### 1. Hough Circle Transform

**Why it works:**
- Checkboxes are circular on the form
- Robust to minor distortions and noise
- Works for both filled and empty checkboxes (detects outline)

**Parameters tuned for checkboxes:**
- Radius range 6-16px matches typical checkbox size after warping
- `param2=18` allows detection of faint circles while avoiding false positives

#### 2. Brightness-Based Fill Detection

**Why it works:**
- Filled checkboxes contain dark pen/pencil marks
- Empty checkboxes are mostly white background
- Threshold at 230 (out of 255) cleanly separates the two states

**Robust to:**
- Different marking styles (X, checkmark, filled circle)
- Pen vs pencil marks
- Varying scan quality

#### 3. Upside-Down Detection

**Algorithm:** Compare mean brightness of top half vs bottom half

**Why it works:**
- Forms have asymmetric brightness distribution
- Top section typically has more white space
- Bottom section has denser text/boxes
- If top is brighter → form is upside-down

---

### Extending the Classifier

#### Add New Form Layout

1. Measure column widths and checkbox positions
2. Create new config in `form_layout.py`:
   - Define `COLUMN_BOUNDS`
   - Measure row Y-positions for each column
   - Build `ROW_POSITIONS` dict
   - Map allergen names in `ALLERGEN_NAMES`
   - Create `CATEGORY_MAPPING`

3. No code changes needed in classifier!

#### Adjust Detection Sensitivity

**To detect more filled checkboxes:**
```python
# In find_checkbox(), line ~88
center_mean = np.mean(roi[y1:y2, x1:x2])
return True, center_mean < 240  # Increase threshold (was 230)
```

**To require darker marks:**
```python
return True, center_mean < 220  # Decrease threshold
```

#### Add Additional Detection Methods

The `find_checkbox()` function can be extended with fallback methods:

```python
def find_checkbox(roi):
    # Method 1: HoughCircles (current)
    circles = cv2.HoughCircles(...)
    if circles is not None:
        return True, center_mean < 230
    
    # Method 2: Contour analysis (example extension)
    _, binary = cv2.threshold(roi, 150, 255, cv2.THRESH_BINARY_INV)
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, ...)
    # Analyze contours...
    
    # Method 3: Dark pixel clustering (example extension)
    dark_pixels = np.sum(roi < 150)
    if dark_pixels > threshold:
        return True, True
    
    return False, False
```

---

### Testing & Validation

#### Visual Validation

1. Run with `--debug` flag
2. Check `row_splits_debug.png`:
   - Verify row boundaries align with actual form rows
   - Check checkbox regions are correctly positioned
   - Confirm filled checkboxes are marked green

#### Accuracy Testing

```python
# Test on known samples
test_cases = [
    ("warped_inputs/1.png", ["Milk", "Eggs"]),
    ("warped_inputs/2.png", ["Peanuts", "Shellfish"]),
]

for image_path, expected_allergens in test_cases:
    result = detect_checkboxes(image_path, output_json=True)
    data = json.loads(result)
    detected = set(data["marked_allergens"])
    expected = set(expected_allergens)
    
    if detected == expected:
        print(f"✓ {image_path}")
    else:
        print(f"✗ {image_path}")
        print(f"  Expected: {expected}")
        print(f"  Got: {detected}")
```

---

### Performance Considerations

- **Processing Speed**: ~0.2-0.5 seconds per image (1600×2200px)
- **Memory Usage**: ~50MB per image during processing
- **Bottlenecks**: HoughCircles detection (can be optimized with smaller ROIs)

**Optimization Tips:**
- Process multiple images in parallel using multiprocessing
- Reduce image resolution if checkbox size allows
- Cache `form_layout` data to avoid repeated imports

---

### Common Issues & Solutions

#### Issue: False Positives (Empty checkboxes detected as filled)

**Solution:** Decrease brightness threshold
```python
return True, center_mean < 220  # Lower threshold
```

#### Issue: False Negatives (Filled checkboxes not detected)

**Solutions:**
1. Increase brightness threshold: `center_mean < 240`
2. Check ROW_MARGIN is sufficient: increase from 3 to 5
3. Verify `CHECKBOX_AREA_WIDTH` covers entire checkbox region

#### Issue: Circles Not Detected

**Solutions:**
1. Adjust HoughCircles parameters:
   - Decrease `param2` (e.g., 15 instead of 18)
   - Expand radius range: `minRadius=5, maxRadius=18`
2. Save ROI images for visual inspection:
   ```python
   cv2.imwrite(f"roi_{col_idx}_{row_idx}.png", checkbox_roi)
   ```

---

### Development Roadmap

**Potential Enhancements:**
- [ ] Multi-page PDF processing
- [ ] Confidence scores for each detection
- [ ] Machine learning classifier (CNN) for robustness
- [ ] Batch processing with progress tracking
- [ ] Support for different form templates
- [ ] OCR integration for allergen name verification

---