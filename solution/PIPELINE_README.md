# Complete Pipeline Script

## Overview

`process_scan.py` is a complete end-to-end pipeline that processes raw scanned allergen forms:

1. **L-marker detection** - Finds corner registration markers
2. **Perspective warp** - Corrects distortion and aligns the form
3. **Checkbox detection** - Identifies filled checkboxes
4. **Allergen mapping** - Maps checkboxes to allergen names
5. **JSON output** - Returns structured results

## Usage

### Basic Usage

Process a scan and output JSON to console:
```bash
c
```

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
  "page": 2
}
```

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
Page detection: Page 2 (normal) (confidence: 1.000)
  Page 1 normal: 0.134
  Page 1 upside: 0.052
  Page 2 normal: 1.000
  Page 2 upside: 0.076
Auto-detected: Page 2 (normal)
Saved: checkbox_detection_result.png
Filled checkboxes: 7

============================================================
Results:
============================================================
  Page: 2
  Marked allergens: 7

  Allergens:
    • H1 domácí prach, D1 Derm. pteron., D2 Derm. farinae, I6 šváb
    • F3 treska, F24 kreveta, F37 slávka, F40 tuňák, F41 losos
    ...

============================================================
✓ Processing complete!
============================================================
```

## Requirements

- Python 3
- OpenCV (`cv2`)
- NumPy
- `main.py` (L-marker detection and warping)
- `checkbox_classifier.py` (checkbox detection)
- `form_layout.py` and `form_layout_page2.py` (layout configurations)
- `Templates/` directory with reference images

## Workflow

```
Raw Scan (JPEG/PNG)
        ↓
[1] Load Image
        ↓
[2] Detect L-Markers → Find 4 corners → Perspective Warp
        ↓
Warped Image (1600x2200)
        ↓
[3] Auto-detect Page & Orientation → Detect Checkboxes → Map to Allergens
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
