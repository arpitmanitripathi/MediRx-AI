# 🏥 Prescription OCR System

A comprehensive web-based Optical Character Recognition (OCR) system specifically designed for extracting text from prescription images. The system uses advanced AI models to accurately recognize both handwritten and printed medical prescriptions.

## ✨ Features

- 🤖 **Dual OCR Engine**: Combines TrOCR (handwritten) and EasyOCR (general text) for optimal accuracy
- 🌐 **Web Interface**: User-friendly drag-and-drop interface for easy image upload
- 📱 **Responsive Design**: Works seamlessly on desktop and mobile devices  
- 🔧 **Advanced Preprocessing**: Automatic image enhancement for better OCR results
- 📊 **Detailed Analysis**: Provides confidence scores, processing times, and method used
- 🎯 **Smart Model Selection**: Automatically chooses the best OCR method based on content
- 📁 **Multiple Formats**: Supports PNG, JPG, JPEG image formats
- ⚡ **Real-time Processing**: Fast processing with progress indicators

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip package manager
- 4GB+ RAM (recommended for optimal performance)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd prescription_OCR
   ```

2. **Run the automated installer**
   ```bash
   chmod +x install.sh
   ./install.sh
   ```
   Or manually:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Start the application**
   ```bash
   python run.py
   ```

4. **Access the web interface**
   Open your browser to: http://localhost:5000

## 🧪 Testing

### Run Comprehensive Tests
Test the OCR system with various prescription types:

```bash
# Make sure the server is running first
python run.py

# In another terminal, run the test suite
python test_all_prescriptions.py
```

### Test Categories
The system includes comprehensive test images covering:

- **Emergency/Urgent Prescriptions**: Time-sensitive medications
- **Pediatric Prescriptions**: Child-specific dosages and medications  
- **Chronic Care**: Long-term medication management
- **Handwritten Style**: Simulated doctor handwriting
- **Psychiatric Specialty**: Mental health medications
- **Clear Text**: High-quality printed prescriptions
- **Complex Layouts**: Multi-medication prescriptions
- **Mixed Formats**: Various prescription styles

## 📁 Project Structure

```
prescription_OCR/
├── backend/                    # Flask API server
│   ├── app.py                 # Main Flask application
│   ├── ocr_processor_enhanced.py  # Enhanced OCR engine
│   └── utils.py               # Utility functions
├── frontend/                   # Web interface
│   ├── index.html             # Main HTML page
│   ├── style.css              # Styling
│   └── script.js              # Frontend JavaScript
├── test_images/               # Test prescription images
│   ├── prescription_emergency_urgent.png
│   ├── prescription_pediatric_child.png
│   ├── prescription_chronic_care_diabetes.png
│   └── ... (more test images)
├── test_all_prescriptions.py  # Comprehensive test suite
├── run.py                     # Application launcher
└── requirements.txt           # Python dependencies
```

## 🔧 Technical Details

### OCR Models
1. **TrOCR (Transformer-based OCR)**: Microsoft's model specifically trained for handwritten text
2. **EasyOCR**: General-purpose OCR engine with excellent printed text recognition
3. **Smart Selection**: System automatically chooses the best result

### Image Preprocessing
- **Noise Reduction**: Bilateral filtering to remove image noise
- **Contrast Enhancement**: CLAHE (Contrast Limited Adaptive Histogram Equalization)
- **Adaptive Thresholding**: Better text separation from background
- **Morphological Operations**: Text cleanup and enhancement
- **Automatic Resizing**: Optimal sizing for OCR processing

### API Endpoints
- `GET /`: Main web interface
- `POST /api/ocr`: Process prescription image
- `GET /api/model-info`: Get OCR model information
- `GET /api/health`: Health check endpoint

## 📊 Performance Metrics

The system provides detailed performance metrics including:
- **Confidence Scores**: OCR accuracy estimation
- **Processing Time**: Time taken for text extraction
- **Text Length**: Number of characters extracted
- **Method Used**: Which OCR engine was selected
- **Success Rate**: Overall system performance statistics

## 🤝 Usage Examples

### Basic Usage
1. Start the server: `python run.py`
2. Open http://localhost:5000 in your browser
3. Upload a prescription image (drag & drop or click to browse)
4. Click "Extract Text" to process
5. View the extracted prescription details

### API Usage
```bash
curl -X POST -F "image=@prescription.png" http://localhost:5000/api/ocr
```

### Programmatic Usage
```python
import requests

with open('prescription.png', 'rb') as f:
    response = requests.post('http://localhost:5000/api/ocr', files={'image': f})
    result = response.json()
    print(f"Extracted text: {result['extracted_text']}")
```

## ⚠️ Important Notes

- **No Training Required**: Uses pretrained models - no machine learning training needed
- **CPU Optimized**: Designed to work efficiently on CPU (no GPU required)
- **Privacy Focused**: Images are processed locally and automatically cleaned up
- **Medical Use**: For educational/research purposes - not for clinical diagnosis
- **File Size Limit**: Maximum 16MB per image upload

## 🛠️ Troubleshooting

### Common Issues
1. **Server won't start**: Check if port 5000 is available
2. **OCR returns empty text**: Try different image formats or higher quality images
3. **Slow processing**: First run downloads models (one-time setup)
4. **Memory issues**: Ensure minimum 4GB RAM available

### Performance Tips
- Use high-resolution, clear images for best results
- Ensure good contrast between text and background
- Avoid blurry or heavily shadowed images
- JPG/PNG formats work best

## 📄 License

This project is for educational and research purposes. Please ensure compliance with local regulations regarding medical data processing.

## 🔗 Additional Documentation

- [API Documentation](API_DOCS.md) - Detailed API reference
- [Architecture Guide](ARCHITECTURE.md) - System architecture details  
- [Quick Start Guide](QUICKSTART.md) - Step-by-step setup instructions
- [Setup from Scratch](SETUP_FROM_SCRATCH.md) - Complete setup guide

## 🎯 Next Steps

After setup, try:
1. Upload sample prescriptions from `test_images/`
2. Run the comprehensive test suite
3. Explore the API endpoints
4. Customize the preprocessing parameters for your use case

---

**Ready to extract prescription text?** Start with `python run.py` and visit http://localhost:5000!# MediRx-AI
