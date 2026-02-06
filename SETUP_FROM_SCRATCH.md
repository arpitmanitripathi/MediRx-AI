# 🔧 Complete Setup Guide - Prescription OCR System

This comprehensive guide will walk you through setting up the Prescription OCR system from scratch on any Linux/Ubuntu system. Follow these steps for a complete installation.

## 📋 Table of Contents

1. [System Requirements](#system-requirements)
2. [Environment Setup](#environment-setup)
3. [Project Setup](#project-setup)
4. [Dependency Installation](#dependency-installation)
5. [Model Downloads](#model-downloads)
6. [Configuration](#configuration)
7. [Testing Installation](#testing-installation)
8. [Troubleshooting](#troubleshooting)
9. [Advanced Configuration](#advanced-configuration)

## 💻 System Requirements

### Minimum Requirements
- **OS**: Ubuntu 18.04+ or similar Linux distribution
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum (8GB recommended)
- **Storage**: 5GB free space (for models and dependencies)
- **Network**: Internet connection for initial setup

### Recommended Requirements
- **RAM**: 8GB+ for better performance
- **CPU**: 4+ cores for faster processing
- **Storage**: SSD for better I/O performance

## 🛠️ Environment Setup

### 1. Update System Packages
```bash
# Update package lists
sudo apt update

# Upgrade existing packages
sudo apt upgrade -y

# Install essential build tools
sudo apt install -y build-essential curl wget git
```

### 2. Install Python 3.8+
```bash
# Check current Python version
python3 --version

# If Python 3.8+ is not installed, install it
sudo apt install -y python3.8 python3.8-dev python3.8-venv

# Install pip for Python 3
sudo apt install -y python3-pip

# Verify installation
python3.8 --version
pip3 --version
```

### 3. Install System Dependencies
```bash
# Install required system libraries for image processing
sudo apt install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgtk-3-0

# Install font packages (for test image generation)
sudo apt install -y \
    fonts-dejavu-core \
    fonts-dejavu-extra \
    fontconfig
```

## 📁 Project Setup

### 1. Create Project Directory
```bash
# Navigate to your desired location (e.g., Desktop)
cd ~/Desktop

# Create project directory
mkdir prescription_OCR
cd prescription_OCR

# Verify you're in the right directory
pwd
# Should output: /home/yourusername/Desktop/prescription_OCR
```

### 2. Set Up Python Virtual Environment
```bash
# Create virtual environment using Python 3.8
python3.8 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Verify virtual environment is active (you should see (venv) in prompt)
which python
# Should output: /home/yourusername/Desktop/prescription_OCR/venv/bin/python

# Upgrade pip within virtual environment
pip install --upgrade pip setuptools wheel
```

## 📦 Dependency Installation

### 1. Create Requirements File
Create `requirements.txt` with the following content:

```bash
cat > requirements.txt << 'EOF'
# Web Framework
Flask==3.0.0
Flask-CORS==4.0.0
Werkzeug==3.0.1

# AI/ML Libraries
torch==2.1.2
torchvision==0.16.2
transformers==4.36.2
tokenizers==0.15.0

# OCR Libraries
easyocr==1.7.2

# Image Processing
Pillow==10.1.0
opencv-python-headless==4.13.0.92
numpy==1.24.4
scikit-image==0.21.0

# Utilities
requests==2.31.0
python-bidi==0.6.7
PyYAML==6.0.3
scipy==1.10.1

# Additional dependencies
filelock==3.16.1
packaging==26.0
Jinja2==3.1.6
MarkupSafe==2.1.5
EOF
```

### 2. Install Python Dependencies
```bash
# Make sure virtual environment is active
source venv/bin/activate

# Install all dependencies (this may take several minutes)
pip install -r requirements.txt

# Verify key packages are installed
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import transformers; print(f'Transformers: {transformers.__version__}')"
python -c "import easyocr; print('EasyOCR installed successfully')"
```

## 🧠 Model Downloads

### 1. Pre-download AI Models
Create a script to download models in advance:

```bash
cat > download_models.py << 'EOF'
"""Pre-download all required AI models"""

print("🔄 Downloading AI models...")

# Download TrOCR model
print("📥 Downloading TrOCR model...")
from transformers import TrOCRProcessor, VisionEncoderDecoderModel
processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-handwritten")
model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-handwritten")
print("✅ TrOCR model downloaded")

# Initialize EasyOCR (downloads models automatically)
print("📥 Downloading EasyOCR models...")
import easyocr
reader = easyocr.Reader(['en'])
print("✅ EasyOCR models downloaded")

print("🎉 All models downloaded successfully!")
EOF

# Run the download script
python download_models.py
```

## 📝 Project Files Setup

### 1. Create Project Structure
```bash
# Create necessary directories
mkdir -p backend frontend test_images uploads

# Create backend files
mkdir -p backend
```

### 2. Create Main Application Files

**Backend - Enhanced OCR Processor (`backend/ocr_processor_enhanced.py`)**:
```bash
cat > backend/ocr_processor_enhanced.py << 'EOF'
"""
Enhanced OCR Processor with Multiple Model Support
==================================================
"""

import torch
from transformers import TrOCRProcessor, VisionEncoderDecoderModel
from PIL import Image
import time
import logging
import numpy as np
import cv2
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnhancedOCRProcessor:
    def __init__(self):
        logger.info("Initializing Enhanced OCR processor...")
        
        self.model_name = "microsoft/trocr-base-handwritten"
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {self.device}")
        
        # Load TrOCR
        try:
            logger.info(f"Loading TrOCR model: {self.model_name}")
            self.processor = TrOCRProcessor.from_pretrained(self.model_name)
            self.model = VisionEncoderDecoderModel.from_pretrained(self.model_name).to(self.device)
            self.model.eval()
            logger.info("TrOCR model loaded successfully!")
        except Exception as e:
            logger.error(f"Failed to load TrOCR model: {e}")
            raise
        
        # Initialize EasyOCR
        self.easyocr_reader = None
        try:
            import easyocr
            logger.info("Initializing EasyOCR...")
            self.easyocr_reader = easyocr.Reader(['en'])
            logger.info("EasyOCR initialized successfully!")
        except Exception as e:
            logger.warning(f"EasyOCR initialization failed: {e}")
    
    def preprocess_image_advanced(self, image):
        logger.info("Applying advanced preprocessing...")
        img_array = np.array(image.convert('L'))
        
        denoised = cv2.bilateralFilter(img_array, 9, 75, 75)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(denoised)
        
        binary = cv2.adaptiveThreshold(
            enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 1))
        cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        
        height, width = cleaned.shape
        if height < 64 or width < 64:
            scale_factor = max(2, 64 / min(height, width))
            new_height = int(height * scale_factor)
            new_width = int(width * scale_factor)
            cleaned = cv2.resize(cleaned, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
        elif height > 1024 or width > 1024:
            scale_factor = min(1024 / height, 1024 / width)
            new_height = int(height * scale_factor)
            new_width = int(width * scale_factor)
            cleaned = cv2.resize(cleaned, (new_width, new_height), interpolation=cv2.INTER_AREA)
        
        processed_image = Image.fromarray(cleaned).convert('RGB')
        return processed_image
    
    def extract_text_trocr(self, image):
        try:
            logger.info("Processing image with TrOCR...")
            processed_image = self.preprocess_image_advanced(image)
            pixel_values = self.processor(processed_image, return_tensors="pt").pixel_values.to(self.device)
            
            with torch.no_grad():
                generated_ids = self.model.generate(
                    pixel_values,
                    max_length=256,
                    num_beams=8,
                    early_stopping=True,
                    do_sample=True,
                    temperature=0.7,
                    top_p=0.9,
                    length_penalty=1.2,
                    repetition_penalty=1.1,
                    no_repeat_ngram_size=2
                )
            
            text = self.processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
            text = self.post_process_text(text)
            confidence = min(0.9, len(text.strip()) / 100.0 + 0.5)
            
            logger.info(f"TrOCR extracted: '{text}' (confidence: {confidence:.2f})")
            return text, confidence
            
        except Exception as e:
            logger.error(f"TrOCR extraction failed: {e}")
            return "", 0.0
    
    def extract_text_easyocr(self, image):
        if not self.easyocr_reader:
            return "", 0.0
        
        try:
            logger.info("Processing image with EasyOCR...")
            img_array = np.array(image)
            results = self.easyocr_reader.readtext(img_array)
            
            text_parts = []
            confidence_scores = []
            
            for (bbox, text, confidence) in results:
                if confidence > 0.3:
                    text_parts.append(text)
                    confidence_scores.append(confidence)
            
            combined_text = ' '.join(text_parts)
            avg_confidence = np.mean(confidence_scores) if confidence_scores else 0.0
            
            logger.info(f"EasyOCR extracted: '{combined_text}' (confidence: {avg_confidence:.2f})")
            return combined_text, avg_confidence
            
        except Exception as e:
            logger.error(f"EasyOCR extraction failed: {e}")
            return "", 0.0
    
    def post_process_text(self, text):
        if not text:
            return ""
        
        text = text.strip()
        text = ' '.join(text.split())
        
        replacements = {
            ' 0 ': ' o ',
            ' 1 ': ' l ',
            'rn': 'm',
            '|': 'l',
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text
    
    def extract_text(self, image_path):
        start_time = time.time()
        
        try:
            image = Image.open(image_path)
            logger.info(f"Processing image: {image_path} (size: {image.size})")
            
            results = []
            
            trocr_text, trocr_conf = self.extract_text_trocr(image)
            if trocr_text:
                results.append({
                    'method': 'TrOCR',
                    'text': trocr_text,
                    'confidence': trocr_conf,
                    'length': len(trocr_text)
                })
            
            easyocr_text, easyocr_conf = self.extract_text_easyocr(image)
            if easyocr_text:
                results.append({
                    'method': 'EasyOCR',
                    'text': easyocr_text,
                    'confidence': easyocr_conf,
                    'length': len(easyocr_text)
                })
            
            if results:
                best_result = max(results, key=lambda x: x['confidence'] * (1 + x['length']/100))
                final_text = best_result['text']
                final_confidence = best_result['confidence']
                method_used = best_result['method']
            else:
                final_text = ""
                final_confidence = 0.0
                method_used = "None"
            
            processing_time = time.time() - start_time
            
            return {
                'success': True,
                'extracted_text': final_text,
                'confidence': final_confidence,
                'processing_time': processing_time,
                'method_used': method_used,
                'all_results': results,
                'model_used': self.model_name,
                'device_used': str(self.device),
                'preprocessing_applied': True,
                'inference_mode': True
            }
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"OCR processing failed: {e}")
            
            return {
                'success': False,
                'error': str(e),
                'processing_time': processing_time,
                'model_used': self.model_name,
                'device_used': str(self.device)
            }
EOF
```

**Backend - Utilities (`backend/utils.py`)**:
```bash
cat > backend/utils.py << 'EOF'
"""Utility functions for the OCR application"""

import os
import uuid
from PIL import Image

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_uploaded_file(file, upload_folder):
    if not os.path.exists(upload_folder):
        os.makedirs(upload_folder)
    
    filename = str(uuid.uuid4()) + "_" + file.filename
    filepath = os.path.join(upload_folder, filename)
    file.save(filepath)
    return filepath

def cleanup_file(filepath):
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
    except Exception:
        pass

def validate_image_size(image_path, max_size_mb=16):
    file_size = os.path.getsize(image_path)
    size_mb = file_size / (1024 * 1024)
    return size_mb <= max_size_mb, size_mb

def get_file_info(filepath):
    file_size = os.path.getsize(filepath)
    return {
        'filename': os.path.basename(filepath),
        'size_bytes': file_size,
        'size_mb': round(file_size / (1024 * 1024), 2)
    }

def format_response(success, data=None, error=None):
    response = {'success': success}
    if data:
        response.update(data)
    if error:
        response['error'] = error
    return response
EOF
```

### 3. Continue with remaining files...

**Backend - Main Application (`backend/app.py`)**:
```bash
cat > backend/app.py << 'EOF'
"""
Flask Backend for Enhanced Prescription OCR
===========================================
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import logging
from werkzeug.exceptions import RequestEntityTooLarge

from ocr_processor_enhanced import EnhancedOCRProcessor
from utils import (
    allowed_file, 
    save_uploaded_file, 
    cleanup_file, 
    format_response,
    validate_image_size,
    get_file_info
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'uploads')

logger.info("Initializing OCR processor...")
try:
    ocr_processor = EnhancedOCRProcessor()
    logger.info("OCR processor initialized successfully!")
except Exception as e:
    logger.error(f"Failed to initialize OCR processor: {str(e)}")
    ocr_processor = None

@app.route('/')
def serve_frontend():
    frontend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frontend')
    return send_from_directory(frontend_dir, 'index.html')

@app.route('/<path:filename>')
def serve_static_files(filename):
    frontend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frontend')
    return send_from_directory(frontend_dir, filename)

@app.route('/api/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'ocr_processor': ocr_processor is not None,
        'version': '2.0.0'
    })

@app.route('/api/model-info')
def model_info():
    if not ocr_processor:
        return jsonify({'error': 'OCR processor not available'}), 503
    
    return jsonify({
        'model_name': ocr_processor.model_name,
        'device': str(ocr_processor.device),
        'trocr_available': True,
        'easyocr_available': ocr_processor.easyocr_reader is not None,
        'status': 'ready'
    })

@app.route('/api/ocr', methods=['POST'])
def process_ocr():
    logger.info("🔍 OCR processing request received")
    
    if not ocr_processor:
        logger.error("❌ OCR processor not available")
        return jsonify(format_response(False, error="OCR service not available")), 503
    
    if 'image' not in request.files:
        logger.error("❌ No image file provided")
        return jsonify(format_response(False, error="No image file provided")), 400
    
    file = request.files['image']
    if file.filename == '':
        logger.error("❌ No file selected")
        return jsonify(format_response(False, error="No file selected")), 400
    
    if not allowed_file(file.filename):
        logger.error(f"❌ File type not allowed: {file.filename}")
        return jsonify(format_response(False, error="File type not allowed")), 400
    
    saved_filepath = None
    try:
        saved_filepath = save_uploaded_file(file, UPLOAD_FOLDER)
        logger.info(f"📁 File saved: {saved_filepath}")
        
        is_valid_size, file_size_mb = validate_image_size(saved_filepath)
        if not is_valid_size:
            logger.error(f"❌ File too large: {file_size_mb}MB")
            return jsonify(format_response(False, error=f"File too large: {file_size_mb}MB (max 16MB)")), 400
        
        file_info = get_file_info(saved_filepath)
        logger.info(f"📊 File info: {file_info}")
        
        logger.info("🔄 Starting OCR processing...")
        ocr_result = ocr_processor.extract_text(saved_filepath)
        
        if ocr_result['success']:
            logger.info(f"✅ OCR completed successfully")
            logger.info(f"📝 Extracted text length: {len(ocr_result.get('extracted_text', ''))}")
            
            response_data = {
                'extracted_text': ocr_result['extracted_text'],
                'confidence': ocr_result['confidence'],
                'processing_time': ocr_result['processing_time'],
                'method_used': ocr_result.get('method_used', 'Unknown'),
                'text_length': len(ocr_result.get('extracted_text', '')),
                'file_info': file_info,
                'model_used': ocr_result['model_used'],
                'device_used': ocr_result['device_used'],
                'preprocessing_applied': ocr_result.get('preprocessing_applied', False),
                'inference_mode': ocr_result.get('inference_mode', True)
            }
            
            if 'all_results' in ocr_result:
                response_data['all_results'] = ocr_result['all_results']
            
            return jsonify(format_response(True, response_data))
        else:
            logger.error(f"❌ OCR processing failed: {ocr_result.get('error')}")
            return jsonify(format_response(False, error=ocr_result.get('error'))), 500
            
    except RequestEntityTooLarge:
        logger.error("❌ File too large")
        return jsonify(format_response(False, error="File too large (max 16MB)")), 413
    except Exception as e:
        logger.error(f"❌ Unexpected error: {str(e)}")
        return jsonify(format_response(False, error=f"Processing error: {str(e)}")), 500
    finally:
        if saved_filepath:
            cleanup_file(saved_filepath)

@app.errorhandler(413)
def too_large(e):
    return jsonify(format_response(False, error="File too large (max 16MB)")), 413

@app.errorhandler(500)
def server_error(e):
    return jsonify(format_response(False, error="Internal server error")), 500

if __name__ == '__main__':
    logger.info("🚀 Starting Enhanced Prescription OCR Server...")
    logger.info(f"📁 Upload folder: {UPLOAD_FOLDER}")
    logger.info(f"🌐 Access the application at: http://localhost:5000")
    
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
EOF
```

### 4. Create Frontend Files

**Frontend - HTML (`frontend/index.html`)**:
```bash
cat > frontend/index.html << 'EOF'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Prescription OCR System</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>🏥 Prescription OCR System</h1>
            <p>Upload prescription images to extract text using AI</p>
        </header>

        <main>
            <div id="uploadSection" class="section">
                <div id="uploadArea" class="upload-area">
                    <div class="upload-icon">📄</div>
                    <h3>Upload Prescription Image</h3>
                    <p>Drag and drop an image here, or click to browse</p>
                    <p class="file-types">Supports: PNG, JPG, JPEG (max 16MB)</p>
                    <input type="file" id="fileInput" accept="image/*" hidden>
                    <button id="uploadBtn" class="btn btn-primary">Choose File</button>
                </div>
            </div>

            <div id="previewSection" class="section" style="display: none;">
                <h3>📸 Image Preview</h3>
                <div class="image-container">
                    <img id="previewImage" alt="Preview">
                </div>
                <div class="preview-actions">
                    <button id="processBtn" class="btn btn-success">Extract Text</button>
                    <button id="cancelBtn" class="btn btn-secondary">Cancel</button>
                </div>
            </div>

            <div id="loadingSection" class="section" style="display: none;">
                <div class="loading-container">
                    <div class="loading-spinner"></div>
                    <h3>🔄 Processing Image...</h3>
                    <p id="loadingMessage">Analyzing prescription image with AI models</p>
                    <div class="progress-bar">
                        <div class="progress-fill"></div>
                    </div>
                </div>
            </div>

            <div id="resultsSection" class="section" style="display: none;">
                <h3>✅ Extraction Results</h3>
                <div class="results-container">
                    <div class="result-stats">
                        <div class="stat">
                            <label>Confidence:</label>
                            <span id="confidenceScore">-</span>
                        </div>
                        <div class="stat">
                            <label>Processing Time:</label>
                            <span id="processingTime">-</span>
                        </div>
                        <div class="stat">
                            <label>Method Used:</label>
                            <span id="methodUsed">-</span>
                        </div>
                        <div class="stat">
                            <label>Text Length:</label>
                            <span id="textLength">-</span>
                        </div>
                    </div>
                    
                    <div class="extracted-text">
                        <h4>📝 Extracted Text:</h4>
                        <div id="extractedTextContent" class="text-content"></div>
                    </div>
                    
                    <div class="result-actions">
                        <button id="copyTextBtn" class="btn btn-primary">Copy Text</button>
                        <button id="newImageBtn" class="btn btn-secondary">Process New Image</button>
                    </div>
                </div>
            </div>

            <div id="errorSection" class="section error-section" style="display: none;">
                <h3>❌ Error</h3>
                <div class="error-container">
                    <p id="errorMessage">An error occurred</p>
                    <button id="retryBtn" class="btn btn-primary">Try Again</button>
                </div>
            </div>
        </main>

        <footer>
            <p>🤖 Powered by TrOCR + EasyOCR | For educational purposes only</p>
        </footer>
    </div>

    <script src="script.js"></script>
</body>
</html>
EOF
```

### 5. Create Application Launcher

**Main Application Runner (`run.py`)**:
```bash
cat > run.py << 'EOF'
#!/usr/bin/env python3
"""
Prescription OCR Application Launcher
====================================

Starts the Flask server for the Prescription OCR system.
"""

import os
import sys
import logging
from pathlib import Path

# Add backend directory to Python path
backend_dir = Path(__file__).parent / 'backend'
sys.path.insert(0, str(backend_dir))

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main application entry point"""
    logger.info("🚀 Starting Prescription OCR System...")
    
    # Check if we're in virtual environment
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        logger.warning("⚠️  Virtual environment not detected. Consider using: source venv/bin/activate")
    
    # Import and run the Flask app
    try:
        from app import app
        logger.info("🌐 Server starting at http://localhost:5000")
        logger.info("📁 Upload test images from test_images/ directory")
        logger.info("🧪 Run tests with: python test_all_prescriptions.py")
        
        app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
        
    except ImportError as e:
        logger.error(f"❌ Failed to import Flask app: {e}")
        logger.error("💡 Make sure dependencies are installed: pip install -r requirements.txt")
        return 1
    except Exception as e:
        logger.error(f"❌ Failed to start server: {e}")
        return 1

if __name__ == "__main__":
    exit(main())
EOF

# Make the run script executable
chmod +x run.py
```

## 🧪 Testing Installation

### 1. Test Model Loading
```bash
# Test if models load correctly
python -c "
from backend.ocr_processor_enhanced import EnhancedOCRProcessor
processor = EnhancedOCRProcessor()
print('✅ Models loaded successfully!')
"
```

### 2. Start the Application
```bash
# Make sure virtual environment is active
source venv/bin/activate

# Start the application
python run.py
```

### 3. Test Web Interface
1. Open browser to http://localhost:5000
2. You should see the prescription OCR interface
3. Try uploading test images from `test_images/` directory

### 4. Run Comprehensive Tests
```bash
# In another terminal, with venv activated
source venv/bin/activate
python test_all_prescriptions.py
```

## 🔧 Troubleshooting

### Common Issues and Solutions

#### 1. Import Errors
```bash
# Problem: ModuleNotFoundError
# Solution: Ensure virtual environment is activated and dependencies installed
source venv/bin/activate
pip install -r requirements.txt
```

#### 2. Model Download Issues
```bash
# Problem: Model download fails
# Solution: Clear cache and retry
rm -rf ~/.cache/huggingface
python download_models.py
```

#### 3. Memory Issues
```bash
# Problem: Out of memory errors
# Solution: Check available RAM
free -h
# If less than 4GB available, close other applications
```

#### 4. Port Already in Use
```bash
# Problem: Port 5000 already in use
# Solution: Kill existing processes or use different port
sudo lsof -i :5000
# Or modify port in run.py
```

#### 5. Permission Issues
```bash
# Problem: Permission denied errors
# Solution: Fix directory permissions
chmod -R 755 ~/Desktop/prescription_OCR
```

#### 6. Missing System Dependencies
```bash
# Problem: Library not found errors
# Solution: Install missing system packages
sudo apt update
sudo apt install -y libgl1-mesa-glx libglib2.0-0 libsm6 libxext6 libxrender-dev
```

## ⚙️ Advanced Configuration

### 1. Performance Tuning
```bash
# For better performance, consider:
# - Using SSD storage
# - Increasing available RAM
# - Using GPU if available (requires CUDA setup)

# Check GPU availability
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
```

### 2. Custom Configuration
Create a `config.py` file for custom settings:

```bash
cat > config.py << 'EOF'
"""Configuration settings for Prescription OCR"""

# Server settings
HOST = '0.0.0.0'
PORT = 5000
DEBUG = False

# File upload settings
MAX_FILE_SIZE_MB = 16
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

# OCR settings
DEFAULT_MAX_LENGTH = 256
DEFAULT_NUM_BEAMS = 8
DEFAULT_TEMPERATURE = 0.7

# Preprocessing settings
CLAHE_CLIP_LIMIT = 2.0
CLAHE_TILE_GRID_SIZE = (8, 8)
ADAPTIVE_THRESHOLD_BLOCK_SIZE = 11
ADAPTIVE_THRESHOLD_C = 2
EOF
```

### 3. Production Deployment
For production use:

```bash
# Install production WSGI server
pip install gunicorn

# Create production startup script
cat > start_production.sh << 'EOF'
#!/bin/bash
source venv/bin/activate
gunicorn --bind 0.0.0.0:5000 --workers 4 backend.app:app
EOF

chmod +x start_production.sh
```

## ✅ Verification Checklist

After completing setup, verify:

- [ ] Virtual environment created and activated
- [ ] All dependencies installed (`pip list` shows required packages)
- [ ] Models downloaded successfully (check `~/.cache/huggingface`)
- [ ] Application starts without errors
- [ ] Web interface accessible at http://localhost:5000
- [ ] Test images can be uploaded and processed
- [ ] OCR extraction returns meaningful results
- [ ] Test suite runs successfully

## 🎯 Next Steps

1. **Explore Test Images**: Try different prescription types from `test_images/`
2. **Run Full Test Suite**: Execute `python test_all_prescriptions.py`
3. **Customize Settings**: Modify preprocessing parameters for your use case
4. **API Integration**: Use the REST API for programmatic access
5. **Performance Optimization**: Monitor resource usage and optimize as needed

---

**🎉 Congratulations!** Your Prescription OCR system is now fully set up and ready to use. Visit http://localhost:5000 to start extracting text from prescription images!

## 📞 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review application logs in the terminal
3. Ensure all system requirements are met
4. Verify network connectivity for model downloads

Remember: This system is for educational and research purposes only.