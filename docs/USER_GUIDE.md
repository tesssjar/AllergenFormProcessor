# Allergen Form Processor - User Guide

Complete documentation for processing allergen test forms automatically.

## Table of Contents

1. [Overview](#overview)
2. [Quick Start](#quick-start)
3. [Installation](#installation)
4. [Using the GUI (Recommended)](#using-the-gui-recommended)
5. [Using the Command Line](#using-the-command-line)
6. [Understanding the Output](#understanding-the-output)
7. [Troubleshooting](#troubleshooting)
8. [Advanced Usage](#advanced-usage)

---

## Overview

This system automatically processes scanned allergen test forms to detect which allergens have been marked. It handles:

- **Two-sided forms** - Automatically detects Page 1 (back) or Page 2 (front)
- **Any orientation** - Corrects upside-down scans automatically
- **Distorted scans** - Fixes perspective and alignment issues
- **Checkbox detection** - Identifies filled checkboxes accurately
- **Allergen mapping** - Converts checkboxes to allergen names

### What You Need

- A scanned image of an allergen test form (PNG, JPEG) or a multi-page PDF
- The form must have L-shaped corner markers visible
- Python 3

### Processing Flow

```
Raw Scan Image
      ↓
  Find corner markers
      ↓
  Correct perspective
      ↓
  Detect page & orientation
      ↓
  Find filled checkboxes
      ↓
  Map to allergen names
      ↓
JSON Results + Images
```

---

## Quick Start

### Option 1: GUI (Easiest)

1. **Open Terminal** and navigate to the project folder:
   ```bash
   cd path/to/herasymov/solution
   ```

2. **Launch the GUI**:
   ```bash
   ./run_ui.sh
   ```
   Or directly:
   ```bash
   python3 ui.py
   ```

3. **Click "Browse..."** and select your scanned form image

4. **Click "Process Image"**

5. **View results** - The allergen list appears in the results area

### Option 2: Command Line (Fast)

Process a single scan:
```bash
cd path/to/herasymov/solution
python3 process_scan.py SCANS/frontNew4.png
```

Results will be displayed in the terminal.

---

## Installation

### Prerequisites

1. **Python 3** - Check if installed:
   ```bash
   python3 --version
   ```
   Should show Python 3.7 or higher.

2. **Tesseract OCR** - Required for text detection in Page 2 forms:
   
   **macOS:**
   ```bash
   brew install tesseract tesseract-lang
   ```
   
   **Ubuntu/Debian:**
   ```bash
   sudo apt-get install tesseract-ocr tesseract-ocr-ces tesseract-ocr-eng
   ```
   
   **Windows:**
   - Download installer from: https://github.com/UB-Mannheim/tesseract/wiki
   - Install and add to PATH

3. **Install required Python packages**:
   ```bash
   pip install opencv-python numpy pillow pytesseract pdf2image
   ```
   
   Or use the requirements file:
   ```bash
   pip install -r requirements.txt
   ```

4. **Install poppler** (required for PDF support):
   
   **macOS:**
   ```bash
   brew install poppler
   ```
   
   **Ubuntu/Debian:**
   ```bash
   sudo apt-get install poppler-utils
   ```

5. **Verify installation**:
   ```bash
   python3 -c "import cv2, numpy, PIL, pytesseract; print('All packages installed!')"
   ```

### Download the Project

```bash
git clone <repository-url>
cd herasymov/solution
```

### Test with Sample Image

```bash
python3 process_scan.py SCANS/frontNew4.png
```

If you see results with detected allergens, installation is successful!

---

## Using the GUI (Recommended)

### Starting the GUI

```bash
cd solution
./run_ui.sh
```

### Interface Guide

#### 1. Input Section
- **"No file selected"** - Shows selected filename after browsing
- **"Browse..." button** - Opens file picker

**How to select a file:**
1. Click "Browse..."
2. Navigate to your scan image
3. Select the file
4. Filename appears in the input section

#### 2. Processing Parameters

**Page:**
- `auto` - Let system detect automatically (recommended)
- `1` - Force Page 1 (back of form)
- `2` - Force Page 2 (front of form)

**Orientation:**
- `auto` - Let system detect automatically (recommended)
- `normal` - No rotation
- `upside-down` - Rotate 180°

*Note:* Manual orientation only works when Page is also set manually

**Checkboxes:**
- ☐ **Save debug images** - Creates visualization files showing detection process
- ☐ **Save warped image** - Saves perspective-corrected image as `{filename}_warped.png`

#### 3. Output Options

**Save JSON to file:**
- ☐ Check this box to save results to a file
- Click "Choose location..." to select where to save
- Default: `output.json`

#### 4. Processing

**"Process Image" button:**
- Only enabled when an image is selected
- Click to start processing
- Shows "Processing..." while working
- Button re-enables when complete

**"Clear" button:**
- Resets all fields
- Clears results
- Ready for next image

#### 5. Results Area

Displays:
```
============================================================
PROCESSING COMPLETE
============================================================

Input: frontNew4.png
Page: 2
Total marked allergens: 7

Marked Allergens:
------------------------------------------------------------
1. H1 domácí prach, D1 Derm. pteron., D2 Derm. farinae, I6 šváb
2. F3 treska, F24 kreveta, F37 slávka, F40 tuňák, F41 losos
3. G3 srha, G4 kostřava, G5 jílek, G6 bojínek, G8 lipnice
...

============================================================
JSON Output:
============================================================
{
  "marked_allergens": [...],
  "total_marked": 7,
  "page": 2
}
```

#### 6. Status Bar

Bottom of window shows:
- Current operation
- Success/error messages
- File paths

### Common Workflows

#### Simple Processing
1. Browse → Select image
2. Leave all on `auto`
3. Click "Process Image"
4. Read results

#### Save Everything for Records
1. Browse → Select image
2. Check "Save debug images"
3. Check "Save warped image"
4. Check "Save JSON to file"
5. Click "Choose location..." → Save as `patient_001.json`
6. Click "Process Image"
7. Results saved in files

#### Process Upside-Down Scan
1. Browse → Select image
2. Click "Process Image"
3. System auto-detects and rotates
4. View results

If auto-detection fails:
1. Set Page: `1` (or `2`)
2. Set Orientation: `upside-down`
3. Click "Process Image"

---

## Using the Command Line

### Basic Usage

**Process and display results:**
```bash
python3 process_scan.py <image_file>
```

**Example:**
```bash
python3 process_scan.py SCANS/frontNew4.png
```

### Save Results to File

```bash
python3 process_scan.py SCANS/frontNew4.png -o results.json
```

### Enable Debug Mode

```bash
python3 process_scan.py SCANS/frontNew4.png --debug
```

Creates:
- `annotated_corners_Ldetect.png` - Shows detected corner markers
- `row_splits_debug.png` - Shows checkbox detection regions
- `checkbox_detection_result.png` - Final annotated image

### Save Warped Image

```bash
python3 process_scan.py SCANS/frontNew4.png --save-warped corrected.png
```

### Manual Page Selection

**Force Page 1:**
```bash
python3 process_scan.py SCANS/frontNew4.png --page 1
```

**Force Page 2:**
```bash
python3 process_scan.py SCANS/frontNew4.png --page 2
```

**Force upside-down:**
```bash
python3 process_scan.py SCANS/frontNew4.png --page 1 --upside-down
```

### Combined Options

```bash
python3 process_scan.py SCANS/frontNew4.png \
  -o results.json \
  --debug \
  --save-warped warped.png \
  --page 2
```

### Batch Processing

Process multiple files:
```bash
for file in SCANS/*.png; do
    python3 process_scan.py "$file" -o "results/$(basename $file .png).json"
done
```

---

## Understanding the Output

### JSON Structure

**Page 1 (Back - Allergens only):**
```json
{
  "marked_allergens": [
    "Category1: allergen1, allergen2",
    "Category2: allergen3, allergen4"
  ],
  "total_marked": 2,
  "page": 1
}
```

**Page 2 (Front - Allergens + Text Detection):**
```json
{
  "marked_allergens": [
    "Category1: allergen1, allergen2"
  ],
  "total_marked": 1,
  "page": 2,
  "text_detections": {
    "column": 4,
    "rows": [
      {"row": 0, "text": "AlaTOP-inhalační"},
      {"row": 1, "text": "Fp5 - potraviny 5"}
    ]
  }
}
```

**Fields:**
- `marked_allergens` - Array of detected allergen groups
- `total_marked` - Count of marked groups
- `page` - Which form page was detected (1 or 2)
- `text_detections` - (Page 2 only) OCR results from last column
  - `column` - Column index (4 = rightmost column)
  - `rows` - Array of detected text per row
    - `row` - Row index
    - `text` - OCR-detected text

### Console Output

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
Page detection: Page 2 (normal) (confidence: 1.000)
  Page 1 normal: 0.134
  Page 1 upside: 0.052
  Page 2 normal: 1.000
  Page 2 upside: 0.076
Auto-detected: Page 2 (normal)
Filled checkboxes: 7

[4/4] Detecting text in last column (Page 2)...
  ✓ Detected text in 2 rows

============================================================
Results:
============================================================
  Page: 2
  Marked allergens: 7

  Allergens:
    • H1 domácí prach, D1 Derm. pteron., D2 Derm. farinae, I6 šváb
    • F3 treska, F24 kreveta, F37 slávka, F40 tuňák, F41 losos
    ...
  
  Text in column 4:
    Row 0: AlaTOP-inhalační
    Row 1: Fp5 - potraviny 5
```

### Generated Files

**Always created:**
- `checkbox_detection_result.png` - Original with green boxes around filled checkboxes

**With --debug:**
- `annotated_corners_Ldetect.png` - Shows L-marker detection
- `row_splits_debug.png` - Checkbox detection visualization
- `text_detection_debug.png` - (Page 2 only) OCR regions visualization

**With --save-warped:**
- Custom filename or `{input}_warped.png` - Corrected image

---

## Troubleshooting

### Problem: "Could not detect all 4 L-markers"

**Causes:**
- Corner markers not visible in scan
- Image too dark/light
- Markers partially cut off

**Solutions:**
1. Check scan quality - corners must be visible
2. Rescan with better lighting
3. Ensure full form is captured
4. Try `--debug` to see what was detected

### Problem: "Wrong page detected"

**Symptoms:**
- Console shows wrong page number
- No allergens found when there should be

**Solutions:**
1. Force correct page:
   ```bash
   python3 process_scan.py image.png --page 1
   ```
2. Check Templates/ folder has correct reference images
3. Run with `--debug` to verify detection

### Problem: "No allergens detected" (but checkboxes are marked)

**Causes:**
- Checkboxes too light
- Scan quality poor
- Wrong page layout selected

**Solutions:**
1. Enable debug mode:
   ```bash
   python3 process_scan.py image.png --debug
   ```
2. Check `row_splits_debug.png` - are checkboxes in correct regions?
3. Verify page detection is correct
4. Try rescanning with better contrast

### Problem: "Too many false detections"

**Symptoms:**
- Empty checkboxes marked as filled
- Spots/defects detected as checkboxes

**Solutions:**
1. Already optimized in current version
2. If still issues, rescan with cleaner form
3. Check debug images to see what's being detected

### Problem: Image is upside-down but not corrected

**Symptoms:**
- Wrong allergens detected
- Low confidence scores

**Solutions:**
1. Let auto-detection work:
   ```bash
   python3 process_scan.py image.png
   ```
2. If fails, force orientation:
   ```bash
   python3 process_scan.py image.png --page 1 --upside-down
   ```
---

## Advanced Usage

### Custom Form Layouts

If you have different form layouts:

1. Create new layout file: `solution/form_layout_page3.py`
2. Define column bounds, row positions, allergen names
3. Update `checkbox_classifier.py` to load your layout

See `form_layout.py` and `form_layout_page2.py` for examples.

### Adjusting Detection Sensitivity

**To detect lighter marks:**

Edit `solution/checkbox_classifier.py`, line ~95:
```python
if center_mean < 240:  # Was 200
    return True, True
```

**To require darker marks:**
```python
if center_mean < 180:  # Was 200
    return True, True
```

### Integration with Other Systems

**Export to CSV:**
```python
import json
import csv

with open('results.json') as f:
    data = json.load(f)

with open('results.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['Allergen', 'Page'])
    for allergen in data['marked_allergens']:
        writer.writerow([allergen, data['page']])
```

**Batch process with logging:**
```bash
#!/bin/bash
for file in scans/*.png; do
    echo "Processing $file..."
    python3 process_scan.py "$file" -o "results/$(basename $file .png).json" 2>&1 | tee -a process.log
done
```

### Performance Tips

**Process many images:**
- Use command-line instead of GUI
- Store results in organized directory structure

---

## File Structure

```
herasymov/
├── solution/
│   ├── process_scan.py          # Complete pipeline script
│   ├── ui.py                    # GUI application
│   ├── run_ui.sh                # GUI launcher
│   ├── main.py                  # L-marker detection & warping
│   ├── checkbox_classifier.py   # Checkbox detection
│   ├── form_layout.py           # Page 1 layout config
│   ├── form_layout_page2.py     # Page 2 layout config
│   ├── Templates/               # Reference images for detection
│   │   ├── backWarped.png
│   │   ├── backWarpedUpside.png
│   │   ├── frontWarped.png
│   │   └── frontWarpedUpside.png
│   ├── SCANS/                   # Sample scan images
│   └── warped_inputs/           # Pre-warped test images
├── USER_GUIDE.md               # This file
├── CHECKBOX_CLASSIFIER_DOCS.md # Technical documentation
├── PIPELINE_README.md          # Pipeline script docs
└── UI_README.md                # GUI docs
```

---

## Getting Help

### Documentation

- **This file** - Complete user guide
- `PIPELINE_README.md` - Command-line tool details
- `UI_README.md` - GUI interface details
- `CHECKBOX_CLASSIFIER_DOCS.md` - Technical details for developers

---

## Quick Reference

### GUI Mode
```bash
./run_ui.sh
```
1. Browse → Select image
2. Click "Process Image"
3. Read results

### Command Line Mode
```bash
# Basic
python3 process_scan.py scan.png

# With options
python3 process_scan.py scan.png -o result.json --debug

# Force settings
python3 process_scan.py scan.png --page 1 --upside-down
```

### Batch Processing
```bash
for f in scans/*.png; do
    python3 process_scan.py "$f" -o "results/$(basename $f .png).json"
done
```

---
