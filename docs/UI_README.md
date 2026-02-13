# Allergen Form Processor - GUI

Simple graphical interface for processing allergen test forms.

## Quick Start

### Launch the UI

**Option 1: Using the launcher script**
```bash
./run_ui.sh
```

**Option 2: Direct Python**
```bash
python3 ui.py
```

## Features

### Input Selection
- **Browse button** - Select raw scanned image (PNG, JPEG) or PDF file
- Displays selected filename
- PDF files are automatically converted to images and processed page by page

### Processing Parameters

**Page Selection:**
- `auto` - Automatically detect page type (default)
- `1` - Force Page 1 (back of form)
- `2` - Force Page 2 (front of form)

**Orientation:**
- `auto` - Automatically detect orientation (default)
- `normal` - Force normal orientation
- `upside-down` - Force 180° rotation (requires manual page selection)

**Debug Options:**
- ☐ Save debug images - Creates visualization files
- ☐ Save warped image - Saves perspective-corrected image
- ☐ Disable row snapping (no_snap) - Disables automatic row alignment for testing

### Output Options

**Save JSON to file:**
- ☐ Enable to save results to JSON file
- Choose custom location or use default

### Results Display

Shows:
- Processing status
- Detected page number
- Total allergens found
- List of marked allergens
- Full JSON output

## How to Use

1. **Click "Browse..."** to select a scanned form image
2. **Adjust parameters** if needed (or leave on auto)
3. **Click "Process Image"** to start processing
4. **View results** in the text area below
5. **Click "Clear"** to reset and process another image

## Example Workflow

### Basic Processing (Recommended)
1. Browse → Select `SCANS/frontNew4.png`
2. Leave all settings on default (`auto`)
3. Click "Process Image"
4. View results

### Save Everything
1. Browse → Select image
2. Check "Save debug images"
3. Check "Save warped image"
4. Check "Save JSON to file" → Choose location
5. Click "Process Image"

### Manual Control
1. Browse → Select image
2. Set Page: `1`
3. Set Orientation: `upside-down`
4. Click "Process Image"

## Interface Layout

```
┌─────────────────────────────────────────┐
│     Allergen Form Processor             │
├─────────────────────────────────────────┤
│ Input Image:                            │
│ [filename.png]           [Browse...]    │
├─────────────────────────────────────────┤
│ Processing Parameters:                  │
│ Page:         [auto ▼]                  │
│ Orientation:  [auto ▼]                  │
│ ☐ Save debug images                     │
│ ☐ Save warped image                     │
│ ☐ Disable row snapping (no_snap)        │
├─────────────────────────────────────────┤
│ Output Options:                         │
│ ☐ Save JSON to file                     │
│   [output.json]      [Choose location] │
├─────────────────────────────────────────┤
│        [Process Image]  [Clear]         │
│              Processing...               │
├─────────────────────────────────────────┤
│ Results:                                │
│ ┌─────────────────────────────────────┐ │
│ │ PROCESSING COMPLETE                 │ │
│ │ Page: 2                             │ │
│ │ Total marked allergens: 7           │ │
│ │                                     │ │
│ │ 1. H1 domácí prach, D1...          │ │
│ │ 2. F3 treska, F24 kreveta...       │ │
│ │ ...                                 │ │
│ └─────────────────────────────────────┘ │
├─────────────────────────────────────────┤
│ Status: ✓ Processed successfully       │
└─────────────────────────────────────────┘
```

## Requirements

- Python 3
- tkinter (usually included with Python)
- OpenCV (`pip install opencv-python`)
- NumPy
- Pillow (`pip install pillow`)
- pdf2image (`pip install pdf2image`) - for PDF support
- poppler (system package) - for PDF support
- All backend modules (`process_scan.py`, `process_pdf.py`, `warp_and_crop.py`, `checkbox_classifier.py`)

## Generated Files

Depending on options selected:

**Debug mode enabled:**
- `annotated_corners_Ldetect.png` - L-marker detection
- `row_splits_debug.png` - Checkbox detection visualization
- `checkbox_detection_result.png` - Final result image

**Save warped enabled:**
- `{filename}_warped.png` - Perspective-corrected image

**Save JSON enabled:**
- Custom filename or `output.json` - Detection results

## Troubleshooting

**UI doesn't start:**
```bash
# Check tkinter is installed
python3 -c "import tkinter"

# If error, install tkinter (macOS)
brew install python-tk
```

**"Process" button disabled:**
- Make sure you've selected an input image first

**Processing fails:**
- Check console output for detailed error messages
- Ensure image has visible L-markers in corners
- Try with debug mode to see intermediate steps

**Orientation override doesn't work:**
- Orientation can only be forced when page is manually selected
- Set Page to `1` or `2`, then choose orientation

## Known Limitations

- Processing runs in background thread (UI stays responsive)
- One image/PDF at a time
- PDF processing may take longer for multi-page documents
