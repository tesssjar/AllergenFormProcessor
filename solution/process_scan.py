#!/usr/bin/env python3
"""
Complete Allergen Form Processing Pipeline

Processes raw scanned allergen forms from start to finish:
1. Detects L-shaped corner markers
2. Applies perspective warp to correct distortion
3. Detects filled checkboxes
4. Maps checkboxes to allergen names
5. Outputs JSON results

Supports both image files (JPG, PNG) and PDF files (single or multi-page).

Usage:
    python process_scan.py <input_image>                    # Process and output JSON to console
    python process_scan.py <input_image> -o output.json     # Save JSON to file
    python process_scan.py <input_image> --debug            # Save debug images
    python process_scan.py <input_image> --page 1           # Force specific page
    python process_scan.py <input_image> --save-warped warped.png  # Save warped image
    
    # For PDF files:
    python process_scan.py <input.pdf>                      # Process all pages
    python process_scan.py <input.pdf> --debug              # With debug output
    python process_scan.py <input.pdf> -o output_folder     # Specify output folder
"""

import sys
import os
import cv2
import json
import tempfile

# Import pipeline components
from warp_and_crop import detect_L_markers, warp_and_crop
import checkbox_classifier
import text_detection


def process_scan(input_path, output_json=None, debug=False, page_number=None, 
                 force_upside_down=False, save_warped=None, no_snap=False):
    """
    Args:
        input_path: Path to raw scanned image
        output_json: Path to save JSON output (None = print to console)
        debug: Enable debug visualizations
        page_number: Force specific page (1 or 2), None = auto-detect
        force_upside_down: Force upside-down rotation (only with manual page)
        save_warped: Path to save warped image (optional)
        no_snap: Disable row snapping (use layout positions as-is)
        
    Returns:
        JSON string with detection results
    """
    
    print(f"{'='*60}")
    print(f"Processing: {input_path}")
    print(f"{'='*60}")
    
    # Step 1: Load image
    print("\n[1/3] Loading image...")
    img = cv2.imread(input_path)
    if img is None:
        print(f"Error: Could not load {input_path}")
        sys.exit(1)
    
    print(f"  ✓ Image loaded: {img.shape[1]}x{img.shape[0]} pixels")
    
    # Step 2: Detect L-markers and warp
    print("\n[2/3] Detecting L-markers and warping...")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    corners = detect_L_markers(gray, debug=debug)
    
    if len(corners) != 4:
        print(f"Error: Could not detect all 4 L-markers (found {len(corners)})")
        sys.exit(1)
    
    print(f"  ✓ Detected 4 corner markers")
    
    # Warp image
    warped, cropped = warp_and_crop(img, corners)
    print(f"  ✓ Warped to: {warped.shape[1]}x{warped.shape[0]} pixels")
    
    # Save warped image temporarily or to specified path
    if save_warped:
        warped_path = save_warped
        cv2.imwrite(warped_path, warped)
        print(f"  ✓ Saved warped image: {warped_path}")
    else:
        # Use temporary file
        temp_fd, warped_path = tempfile.mkstemp(suffix='.png')
        os.close(temp_fd)
        cv2.imwrite(warped_path, warped)
    
    # Step 3: Detect checkboxes
    print("\n[3/3] Detecting checkboxes...")
    json_result = checkbox_classifier.detect_checkboxes(
        warped_path, 
        debug=debug, 
        output_json=True,
        page_number=page_number,
        force_upside_down=force_upside_down,
        no_snap=no_snap
    )
    
    # Parse results
    result_data = json.loads(json_result)
    detected_page = result_data['page']
    is_upside_down = result_data.get('is_upside_down', False)
    
    # Step 4: Process text columns based on layout configuration
    # Load the appropriate layout
    if detected_page == 1:
        import form_layout as layout
    else:
        import form_layout_page2 as layout
    
    # Check if layout has any text columns configured
    text_columns = {
        col_idx: col_type 
        for col_idx, col_type in layout.COLUMN_DETECTION_TYPE.items() 
        if col_type == 'text'
    }
    
    if text_columns:
        print(f"\n[4/4] Detecting text in {len(text_columns)} configured column(s)...")
        
        # Load the warped image for OCR
        warped_img = cv2.imread(warped_path)
        
        # Rotate if the page was detected as upside-down
        if is_upside_down:
            warped_img = cv2.rotate(warped_img, cv2.ROTATE_180)
            print("  Rotated image 180° for text detection")
        
        result_data['text_detections'] = {}
        
        for col_idx in text_columns:
            detected_texts = text_detection.detect_text_in_column(
                warped_img,
                layout.ROW_POSITIONS,
                layout.COLUMN_BOUNDS,
                col_idx,
                layout.ROW_MARGIN
            )
            
            result_data['text_detections'][str(col_idx)] = {
                'rows': [
                    {'row': row_idx, 'text': text}
                    for row_idx, text in sorted(detected_texts.items())
                ]
            }
            
            print(f"  ✓ Column {col_idx}: Detected text in {len(detected_texts)} rows")
        
        # Create debug visualization if requested
        if debug:
            # Visualize the last text column for debugging
            last_text_col = max(text_columns.keys())
            last_texts = {
                row['row']: row['text'] 
                for row in result_data['text_detections'][str(last_text_col)]['rows']
            }
            text_detection.visualize_text_detection(
                warped_img,
                layout.ROW_POSITIONS,
                layout.COLUMN_BOUNDS,
                last_texts,
                column_idx=last_text_col,
                output_path='text_detection_debug.png'
            )
    
    # Clean up temporary file if used
    if not save_warped:
        try:
            os.unlink(warped_path)
        except:
            pass
    
    # Serialize updated result
    json_result = json.dumps(result_data, indent=2, ensure_ascii=False)
    
    # Display results
    print(f"\n{'='*60}")
    print(f"Results:")
    print(f"{'='*60}")
    print(f"  Page: {result_data['page']}")
    print(f"  Marked allergens: {result_data['total_marked']}")
    
    if result_data['total_marked'] > 0:
        print(f"\n  Allergens:")
        for allergen in result_data['marked_allergens']:
            print(f"    • {allergen}")
    
    # Display text detections if any were found
    if 'text_detections' in result_data and result_data['text_detections']:
        print(f"\n  Detected Text Fields:")
        for col_idx, col_data in result_data['text_detections'].items():
            print(f"\n  Column {col_idx}:")
            for row_data in col_data['rows']:
                print(f"    Row {row_data['row']}: {row_data['text']}")
    
    # Save or print JSON
    if output_json:
        with open(output_json, 'w', encoding='utf-8') as f:
            f.write(json_result)
        print(f"\n✓ JSON saved to: {output_json}")
    else:
        print(f"\n{'='*60}")
        print("JSON output:")
        print(f"{'='*60}")
        print(json_result)
    
    print(f"\n{'='*60}")
    print("✓ Processing complete!")
    print(f"{'='*60}\n")
    
    return json_result


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ['-h', '--help']:
        print(__doc__)
        sys.exit(0)
    
    input_path = sys.argv[1]
    
    if not os.path.exists(input_path):
        print(f"Error: File not found: {input_path}")
        sys.exit(1)
    
    # Check if input is a PDF file - delegate to process_pdf.py
    if input_path.lower().endswith('.pdf'):
        from process_pdf import process_pdf
        
        # Parse PDF-specific arguments
        output_folder = None
        debug = "--debug" in sys.argv
        dpi = 200
        page_number = None
        
        if "-o" in sys.argv:
            o_idx = sys.argv.index("-o")
            if o_idx + 1 < len(sys.argv):
                output_folder = sys.argv[o_idx + 1]
        
        if "--dpi" in sys.argv:
            dpi_idx = sys.argv.index("--dpi")
            if dpi_idx + 1 < len(sys.argv):
                try:
                    dpi = int(sys.argv[dpi_idx + 1])
                except ValueError:
                    print(f"Error: Invalid DPI value: {sys.argv[dpi_idx + 1]}")
                    sys.exit(1)
        
        if "--page" in sys.argv:
            page_idx = sys.argv.index("--page")
            if page_idx + 1 < len(sys.argv):
                try:
                    page_number = int(sys.argv[page_idx + 1])
                except ValueError:
                    pass
        
        process_pdf(
            input_path,
            output_folder=output_folder,
            debug=debug,
            dpi=dpi,
            page_number=page_number
        )
        sys.exit(0)
    
    # Parse arguments for image files
    output_json = None
    debug = "--debug" in sys.argv
    page_number = None
    force_upside_down = "--upside-down" in sys.argv
    save_warped = None
    
    if "--page" in sys.argv:
        page_idx = sys.argv.index("--page")
        if page_idx + 1 < len(sys.argv):
            try:
                page_number = int(sys.argv[page_idx + 1])
                if page_number not in [1, 2]:
                    print(f"Error: Page number must be 1 or 2, got {page_number}")
                    sys.exit(1)
            except ValueError:
                print(f"Error: Invalid page number: {sys.argv[page_idx + 1]}")
                sys.exit(1)
    
    if "-o" in sys.argv:
        o_idx = sys.argv.index("-o")
        if o_idx + 1 < len(sys.argv):
            output_json = sys.argv[o_idx + 1]
    
    if "--save-warped" in sys.argv:
        sw_idx = sys.argv.index("--save-warped")
        if sw_idx + 1 < len(sys.argv):
            save_warped = sys.argv[sw_idx + 1]
    
    # Run pipeline
    process_scan(
        input_path,
        output_json=output_json,
        debug=debug,
        page_number=page_number,
        force_upside_down=force_upside_down,
        save_warped=save_warped
    )
