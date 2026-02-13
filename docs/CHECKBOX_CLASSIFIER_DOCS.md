# Checkbox Classifier Documentation

## Overview

The Checkbox Classifier is a computer vision system that automatically detects and identifies filled checkboxes on allergen test forms. It supports **multi-page forms** (Page 1 and Page 2) with different layouts, can auto-detect which page is being processed, and maps detected checkboxes to specific allergen names.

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
  "total_marked": 3,
  "page": 1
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

#### Multi-Page Support

The classifier automatically detects which page (Page 1 or Page 2) and orientation (normal or upside-down) using template matching.

**Auto-detect (recommended):**
```bash
python checkbox_classifier.py --json warped_inputs/1.png
```

Console output shows detection results:
```
Page detection: Page 1 (normal) (confidence: 1.000)
  Page 1 normal: 1.000
  Page 1 upside: -0.020
  Page 2 normal: 0.134
  Page 2 upside: 0.137
Auto-detected: Page 1 (normal)
```

**Force specific page** (if auto-detection fails):
```bash
# Normal orientation
python checkbox_classifier.py --json warped_inputs/1.png --page 1

# Upside-down orientation
python checkbox_classifier.py --json warped_inputs/1_upside.png --page 1 --upside-down
```

### Command Reference

| Command | Description |
|---------|-------------|
| `python checkbox_classifier.py <image>` | Detect checkboxes and save annotated image |
| `python checkbox_classifier.py --json <image>` | Output allergen names as JSON (auto-detect page) |
| `python checkbox_classifier.py --json <image> -o file.json` | Save JSON to file |
| `python checkbox_classifier.py <image> --debug` | Enable debug visualizations |
| `python checkbox_classifier.py <image> --page 1` | Force Page 1 layout (normal orientation) |
| `python checkbox_classifier.py <image> --page 2` | Force Page 2 layout (normal orientation) |
| `python checkbox_classifier.py <image> --page 1 --upside-down` | Force Page 1 layout with 180° rotation |
| `python checkbox_classifier.py --json <image> --page 2 --debug` | Process Page 2 with debug output |

### Expected Input

- **Image Format**: PNG (grayscale or color)
- **Image Type**: Pre-warped allergen test form (perspective-corrected)
- **Image Size**: Typically 1600×2200 pixels
- **Orientation**: Automatically detects and corrects upside-down images using template matching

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
   - Page number (1 or 2) indicating which form layout was used

---

### Architecture

The classifier consists of 4 main components:

```
┌─────────────────────────────────────────┐
│  1. Page & Orientation Detection        │
│     - Template matching vs 4 templates  │
│     - Page 1/2 normal + upside-down     │
│     - Auto-rotate if upside-down        │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│  2. Grid Layout Scanning                │
│     - Load page-specific configuration  │
│     - Iterate M columns × N rows        │
│     - Extract checkbox ROI per cell     │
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

#### `detect_page_number(image_path)`

**Purpose:** Auto-detect which page of the form is being processed AND its orientation

**Parameters:**
- `image_path`: Path to the warped image

**How It Works:**
1. Extracts top 400px of image (contains distinctive headers)
2. Compares against 4 reference templates using normalized cross-correlation:
   - `Templates/backWarped.png` - Page 1 normal
   - `Templates/backWarpedUpside.png` - Page 1 upside-down
   - `Templates/frontWarped.png` - Page 2 normal
   - `Templates/frontWarpedUpside.png` - Page 2 upside-down
3. Selects template with highest match score
4. Returns page number and whether rotation is needed

**Returns:** `(page_number, is_upside_down)`
- `page_number`: 1 or 2
- `is_upside_down`: True if image needs 180° rotation

**Typical match scores:**
- Correct match: 0.7-1.0
- Wrong orientation: 0.05-0.3
- Wrong page: 0.0-0.2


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
   - Calculate mean pixel intensity and standard deviation
   - Count dark pixels at multiple thresholds (150, 180, 200)
   - **Filled if:** `center_mean < 220` AND `center_std > 6` AND significant dark content:
     - `dark_ratio_150 > 0.10` OR `dark_ratio_180 > 0.18` OR `dark_ratio_200 > 0.30`
   - **Empty if:** `center_mean >= 240`

**Returns:** `(has_checkbox: bool, is_filled: bool)`

**Thresholds Explained:**
- **220**: Mean brightness cutoff (stricter than before to reduce false positives)
- **6**: Minimum standard deviation (ensures visible marks, not just noise)
- **Dark ratios**: Multi-threshold approach for robust detection
- Filled checkboxes have dark marks → low intensity values
- Empty checkboxes are mostly white → high intensity values

---

#### `detect_checkboxes(image_path, debug=False, output_json=False, page_number=None, force_upside_down=False, no_snap=False)`

**Purpose:** Main detection pipeline - scan entire form and detect all checkboxes

**Parameters:**
- `image_path`: Path to warped form image
- `debug`: Enable debug visualizations
- `output_json`: Return JSON with allergen names instead of raw tuples
- `page_number`: Force specific page layout (1 or 2). If None, auto-detect.
- `force_upside_down`: Force 180° rotation (only used when `page_number` is specified)
- `no_snap`: Disable row snapping (for testing purposes)

**Algorithm:**

1. **Auto-detect page and orientation** (if page not specified)
   - Call `detect_page_number()` - compares against 4 templates
   - Load appropriate layout via `load_layout(page_number)`
   
   **OR Manual selection** (if page specified):
   - Use provided `page_number`
   - Rotate if `force_upside_down=True`

2. **Load and orient image**
   - Read image with OpenCV
   - Rotate 180° if detected as upside-down
   - Convert to grayscale

3. **For each column**:
   - Get column bounds from `COLUMN_BOUNDS` config
   - Calculate checkbox area: rightmost `CHECKBOX_AREA_WIDTH` pixels
   - Get row start positions from `ROW_POSITIONS[col_idx]`

4. **For each row** in column:
   - Extract row region: `y_start - ROW_MARGIN` to `y_end + ROW_MARGIN`
   - Extract checkbox ROI: `gray[y1:y2, checkbox_x1:col_x2]`
   - Call `find_checkbox(roi)` → get `(has_checkbox, is_filled)`
   - Store result as `(col_idx, row_idx, has_checkbox, is_filled)`

5. **If checkbox is filled:**
   - Look up `(col_idx, row_idx)` in `CATEGORY_MAPPING`
   - Retrieve allergen name from `ALLERGEN_NAMES[cat_idx][item_idx]`
   - Add to `marked_allergens` list (skip headers)

6. **Generate visualizations** (if debug=True)

7. **Return results:**
   - If `output_json=False`: List of `(col_idx, row_idx, has_checkbox, is_filled)` tuples
   - If `output_json=True`: JSON string with `marked_allergens` array and `page` number

**Returns:** 
- `List[Tuple[int, int, bool, bool]]` (default)
- `str` (JSON format if `output_json=True`)

---

#### `load_layout(page_number)`

**Purpose:** Load the appropriate form layout configuration for the specified page

**Parameters:**
- `page_number`: 1 or 2

**Algorithm:**
1. Import `form_layout` (Page 1) or `form_layout_page2` (Page 2)
2. Set global configuration variables:
   - `COLUMN_BOUNDS` - X-coordinates for column boundaries
   - `CHECKBOX_AREA_WIDTH` - Width of checkbox region
   - `ROW_POSITIONS` - Y-coordinates for each row in each column
   - `ROW_MARGIN` - Vertical margin for detection
   - `ALLERGEN_NAMES` - Category and allergen name mappings
   - `CATEGORY_MAPPING` - Maps (col, row) to (category, item)

**Returns:** `page_number`

**Example:**
```python
load_layout(1)  # Loads Page 1 configuration
load_layout(2)  # Loads Page 2 configuration
```

---

#### `save_results_image(img, results)`

**Purpose:** Generate annotated visualization image

**Visualization:**
- **Green boxes (thick)**: Filled checkboxes with `col,row` labels
- **Cyan boxes (thin)**: Empty checkboxes
- Saved as `checkbox_detection_result.png`

---

### Configuration Files (form_layout.py & form_layout_page2.py)

The classifier uses separate configuration files for each page layout:
- **`form_layout.py`** - Page 1 configuration
- **`form_layout_page2.py`** - Page 2 configuration

Both files have the same structure but different values:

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
- **Each page has different allergen categories and layouts**
- **Page 1 and Page 2 have different row counts and content**
- Each column may have different numbers of rows
- Row heights vary
- Allergens are organized by categories (Dairy, Nuts, Seafood, etc.)
- Mapping allows flexible form layouts
- Dynamic layout loading enables multi-page support

**Page Differences:**
- **Page 1**: Comprehensive allergen list with ~67 rows in column 0
- **Page 2**: Different test categories with fewer rows per column
- Column boundaries may differ between pages
- Allergen codes and naming conventions may vary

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

#### 3. Orientation Detection via Template Matching

**How it works:**
- Compares top 400px of input image against 4 reference templates
- Uses normalized cross-correlation for matching
- Detects both page type (1 or 2) AND orientation (normal or upside-down) simultaneously

**Templates in `solution/Templates/`:**
- `backWarped.png` / `backWarpedUpside.png` - Page 1
- `frontWarped.png` / `frontWarpedUpside.png` - Page 2

**Match scores:**
- Correct: 0.7-1.0
- Wrong: 0.0-0.3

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
- **Bottlenecks**: HoughCircles detection

**Possible optimization:**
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

#### Issue: Upside-Down Detection Fails

**Solutions:**
1. **Check templates exist:**
   ```bash
   ls -l solution/Templates/*.png
   ```

2. **Check match scores** in console - correct orientation should be > 0.7

3. **Regenerate templates** from known good images:
   ```python
   import cv2
   img = cv2.imread('warped_inputs/1.png')
   cv2.imwrite('solution/Templates/backWarped.png', img)
   upside = cv2.rotate(img, cv2.ROTATE_180)
   cv2.imwrite('solution/Templates/backWarpedUpside.png', upside)
   ```

4. **Manual override with orientation:**
   ```bash
   # Normal orientation
   python checkbox_classifier.py image.png --page 1
   
   # Upside-down orientation
   python checkbox_classifier.py image.png --page 1 --upside-down
   ```

#### Issue: Wrong Page Detected

**Solutions:**
1. **Force specific page and orientation:**
   ```bash
   # Normal
   python checkbox_classifier.py image.png --page 1 --debug
   
   # Upside-down
   python checkbox_classifier.py image.png --page 1 --upside-down --debug
   ```

2. **Check templates** - Ensure they match your form layout:
   ```bash
   ls -l solution/Templates/
   ```

3. **Regenerate templates** if forms changed:
   ```python
   import cv2
   img = cv2.imread('warped_inputs/1.png')
   cv2.imwrite('solution/Templates/backWarped.png', img)
   ```

---

### Multi-Page Workflow

**Batch processing with auto-detection:**

```bash
for image in warped_inputs/*.png; do
    python checkbox_classifier.py --json "$image" -o "outputs/$(basename $image .png).json"
done
```

**Check detected page:**

```python
import json
with open('output.json') as f:
    data = json.load(f)
    print(f"Page: {data['page']}, Allergens: {len(data['marked_allergens'])}")
```

---

### Development Roadmap

**Completed:**
- [x] Multi-page form support (Page 1 and Page 2)
- [x] Dynamic layout loading
- [x] Page number in JSON output
- [x] Manual page selection via `--page` flag
- [x] Automatic page and orientation detection via template matching
- [x] Auto-rotation of upside-down images

**Potential Enhancements:**
- [ ] Multi-page PDF processing
- [ ] Machine learning classifier (CNN) for robustness
- [ ] Batch processing with progress tracking
- [ ] OCR integration

---