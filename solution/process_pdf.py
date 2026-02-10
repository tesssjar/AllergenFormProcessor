#!/usr/bin/env python3
"""
PDF Processing Pipeline for Allergen Forms

Processes multi-page PDF files containing scanned allergen forms:
1. Converts PDF pages to images
2. Runs the detection pipeline on each page
3. Saves all outputs (debug images, JSON) to a dedicated folder

Usage:
    python process_pdf.py <input.pdf>                       # Process PDF, output to console
    python process_pdf.py <input.pdf> --debug               # Save debug images for each page
    python process_pdf.py <input.pdf> -o output_folder      # Specify output folder
    python process_pdf.py <input.pdf> --dpi 200             # Set conversion DPI (default: 200)

Requirements:
    pip install pdf2image
    brew install poppler  (macOS) or apt-get install poppler-utils (Linux)
"""

import sys
import os
import json
import shutil
import tempfile
from datetime import datetime

# Check for pdf2image
try:
    from pdf2image import convert_from_path
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False

# Import the main processing function
from process_scan import process_scan


def process_pdf(pdf_path, output_folder=None, debug=False, dpi=200, page_number=None, no_snap=False):
    """
    Process a PDF file containing scanned allergen forms.
    
    Args:
        pdf_path: Path to input PDF file
        output_folder: Folder to save outputs (default: auto-generated based on PDF name)
        debug: Enable debug visualizations
        dpi: DPI for PDF to image conversion (higher = better quality but slower)
        page_number: Force specific page layout (1 or 2), None = auto-detect per page
        no_snap: Disable row snapping (use layout positions as-is)
        
    Returns:
        dict with results for all pages
    """
    if not PDF2IMAGE_AVAILABLE:
        print("Error: pdf2image is not installed.")
        print("Install it with: pip install pdf2image")
        print("Also install poppler:")
        print("  macOS: brew install poppler")
        print("  Linux: apt-get install poppler-utils")
        sys.exit(1)
    
    if not os.path.exists(pdf_path):
        print(f"Error: PDF file not found: {pdf_path}")
        sys.exit(1)
    
    # Create output folder
    if output_folder is None:
        # Generate folder name from PDF name + timestamp
        pdf_basename = os.path.splitext(os.path.basename(pdf_path))[0]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_folder = f"output_{pdf_basename}_{timestamp}"
    
    # Create output directory structure
    os.makedirs(output_folder, exist_ok=True)
    pages_folder = os.path.join(output_folder, "pages")
    os.makedirs(pages_folder, exist_ok=True)
    
    if debug:
        debug_folder = os.path.join(output_folder, "debug")
        os.makedirs(debug_folder, exist_ok=True)
    
    print(f"{'='*60}")
    print(f"Processing PDF: {pdf_path}")
    print(f"Output folder: {output_folder}")
    print(f"{'='*60}")
    
    # Convert PDF to images
    print(f"\n[1/2] Converting PDF to images (DPI={dpi})...")
    try:
        images = convert_from_path(pdf_path, dpi=dpi)
        print(f"  ✓ Converted {len(images)} page(s)")
    except Exception as e:
        print(f"Error converting PDF: {e}")
        print("Make sure poppler is installed:")
        print("  macOS: brew install poppler")
        print("  Linux: apt-get install poppler-utils")
        sys.exit(1)
    
    # Process each page
    print(f"\n[2/2] Processing pages...")
    all_results = {
        "pdf_file": os.path.basename(pdf_path),
        "total_pages": len(images),
        "processed_at": datetime.now().isoformat(),
        "pages": []
    }
    
    # Save current working directory
    original_cwd = os.getcwd()
    
    for page_idx, image in enumerate(images):
        page_num = page_idx + 1
        print(f"\n{'─'*40}")
        print(f"Page {page_num}/{len(images)}")
        print(f"{'─'*40}")
        
        # Save page image temporarily
        page_image_path = os.path.join(pages_folder, f"page_{page_num:03d}.png")
        image.save(page_image_path, "PNG")
        print(f"  Saved: {page_image_path}")
        
        # Create page-specific debug folder if debug mode
        if debug:
            page_debug_folder = os.path.join(debug_folder, f"page_{page_num:03d}")
            os.makedirs(page_debug_folder, exist_ok=True)
            # Change to debug folder so debug images are saved there
            os.chdir(page_debug_folder)
        
        # Process the page
        try:
            json_result = process_scan(
                page_image_path,
                output_json=None,  # Don't save individual JSON yet
                debug=debug,
                page_number=page_number,
                save_warped=os.path.join(pages_folder, f"page_{page_num:03d}_warped.png") if debug else None,
                no_snap=no_snap
            )
            
            # Parse result
            page_result = json.loads(json_result)
            page_result["page_number"] = page_num
            page_result["image_file"] = f"page_{page_num:03d}.png"
            all_results["pages"].append(page_result)
            
        except Exception as e:
            print(f"  ⚠ Error processing page {page_num}: {e}")
            all_results["pages"].append({
                "page_number": page_num,
                "error": str(e),
                "image_file": f"page_{page_num:03d}.png"
            })
        
        # Return to original directory
        if debug:
            os.chdir(original_cwd)
    
    # Restore working directory
    os.chdir(original_cwd)
    
    # Calculate totals
    total_allergens = []
    for page in all_results["pages"]:
        if "marked_allergens" in page:
            total_allergens.extend(page["marked_allergens"])
    
    all_results["total_marked_allergens"] = len(total_allergens)
    all_results["all_allergens"] = total_allergens
    
    # Save combined JSON
    combined_json_path = os.path.join(output_folder, "results.json")
    with open(combined_json_path, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    # Print summary
    print(f"\n{'='*60}")
    print("PDF Processing Complete!")
    print(f"{'='*60}")
    print(f"\n  Total pages: {len(images)}")
    print(f"  Total allergens found: {len(total_allergens)}")
    print(f"\n  Output folder: {output_folder}")
    print(f"  Combined results: {combined_json_path}")
    
    if total_allergens:
        print(f"\n  All detected allergens:")
        for allergen in total_allergens:
            print(f"    • {allergen}")
    
    print(f"\n{'='*60}\n")
    
    return all_results


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ['-h', '--help']:
        print(__doc__)
        sys.exit(0)
    
    pdf_path = sys.argv[1]
    
    # Check if it's a PDF
    if not pdf_path.lower().endswith('.pdf'):
        print(f"Error: Expected a PDF file, got: {pdf_path}")
        print("For image files, use process_scan.py instead.")
        sys.exit(1)
    
    # Parse arguments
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
                if page_number not in [1, 2]:
                    print(f"Error: Page number must be 1 or 2, got {page_number}")
                    sys.exit(1)
            except ValueError:
                print(f"Error: Invalid page number: {sys.argv[page_idx + 1]}")
                sys.exit(1)
    
    # Process PDF
    process_pdf(
        pdf_path,
        output_folder=output_folder,
        debug=debug,
        dpi=dpi,
        page_number=page_number
    )


if __name__ == "__main__":
    main()
