# Allergen Form Processor

**Automatic detection and classification of marked allergens from scanned test forms.**

[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)

## Features

- 🔍 **Automatic L-marker detection** - Finds corner registration markers for perspective correction
- 📄 **Multi-page support** - Processes both Page 1 (back) and Page 2 (front) of forms
- 🔄 **Orientation correction** - Automatically detects and corrects upside-down scans
- ☑️ **Checkbox detection** - Identifies filled checkboxes with configurable thresholds
- 📝 **Text detection (OCR)** - Extracts handwritten/printed text from Page 2 forms
- 📑 **PDF support** - Processes multi-page PDF documents
- 🖥️ **GUI & CLI** - Both graphical and command-line interfaces available

## Quick Start

### GUI (Recommended)

```bash
cd solution
./run_ui.sh
```

### Command Line

```bash
# Process a single image
python3 solution/process_scan.py path/to/scan.jpg

# Process with debug output
python3 solution/process_scan.py path/to/scan.jpg --debug

# Process a PDF
python3 solution/process_scan.py path/to/document.pdf
```

## Installation

```bash
# Clone repository
git clone <repository-url>
cd herasymov

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install Python dependencies
pip install opencv-python numpy matplotlib pytesseract pdf2image pillow

# Install system dependencies (macOS)
brew install tesseract tesseract-lang poppler

# Install system dependencies (Ubuntu)
sudo apt-get install tesseract-ocr tesseract-ocr-ces poppler-utils
```

## Output Example

```json
{
  "marked_allergens": [
    "G2 troskut, G6 bojínek, T3 bříza...",
    "F1 vaječný bílek, F2 kravské mléko...",
    "I3 - vosa"
  ],
  "total_marked": 3,
  "page": 2,
  "is_upside_down": false
}
```

## Documentation

| Document | Description |
|----------|-------------|
| **[DOCUMENTATION.md](DOCUMENTATION.md)** | **Master documentation** (start here) |
| [USER_GUIDE.md](USER_GUIDE.md) | End-user guide |
| [CHECKBOX_CLASSIFIER_DOCS.md](CHECKBOX_CLASSIFIER_DOCS.md) | Checkbox detection details |
| [solution/PIPELINE_README.md](solution/PIPELINE_README.md) | Pipeline usage |
| [solution/TEXT_DETECTION.md](solution/TEXT_DETECTION.md) | OCR text detection |
| [solution/UI_README.md](solution/UI_README.md) | GUI documentation |

## Project Structure

```
herasymov/
├── solution/                    # Main source code
│   ├── main.py                  # Corner detection & warping
│   ├── checkbox_classifier.py   # Checkbox detection
│   ├── text_detection.py        # OCR text detection
│   ├── process_scan.py          # Main pipeline
│   ├── process_pdf.py           # PDF processing
│   ├── ui.py                    # GUI
│   └── form_layout*.py          # Layout configurations
├── DOCUMENTATION.md             # Master documentation
├── USER_GUIDE.md               # User guide
└── requirements.txt            # Dependencies
```

## Requirements

- Python 3.7+
- OpenCV
- NumPy
- pytesseract
- pdf2image
- Tesseract OCR (with Czech language pack)
- Poppler (for PDF support)

## Author

Ivan Herasymov

## License

See repository for license information.
