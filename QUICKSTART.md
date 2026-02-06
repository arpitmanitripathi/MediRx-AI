# Quick Start Guide

## Prerequisites
- Python 3.8 or higher
- 4GB+ RAM (for AI model)
- Internet connection (for first-time model download)

## Installation

### 1. Navigate to Project Directory
```bash
cd /home/priytosh/Desktop/prescription_OCR
```

### 2. Create Virtual Environment (Recommended)
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate     # Windows
```

### 3. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 4. Run Application
```bash
cd ..
python run.py
```

### 5. Access Web Application
Open browser: `http://localhost:5000`

## First Run Notes
- First run may take 2-5 minutes to download TrOCR model (~500MB)
- Model files are cached for subsequent runs
- GPU acceleration is automatically detected if available

## Usage
1. **Upload**: Drag & drop or click to upload prescription image
2. **Process**: Click "Extract Text with AI" button
3. **Results**: View extracted text and processing details
4. **Copy**: Use copy button to copy extracted text

## Troubleshooting
- **Model Download**: Be patient on first run
- **Memory Issues**: Ensure 4GB+ RAM available
- **Connection**: Check if port 5000 is available