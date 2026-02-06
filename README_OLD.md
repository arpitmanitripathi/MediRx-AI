# Handwritten Prescription OCR Web Application

## Overview
A web-based system that uses pretrained AI models to extract text from handwritten medical prescriptions. This application leverages Microsoft's TrOCR (Transformer-based Optical Character Recognition) model for accurate handwriting recognition.

## 🚀 Features
- **Web Interface**: Simple drag-and-drop image upload
- **AI-Powered OCR**: Uses pretrained TrOCR model (no training required)
- **REST API**: Clean backend API for OCR processing
- **Real-time Processing**: Fast inference on uploaded prescription images
- **Responsive UI**: Works on desktop and mobile devices

## 🛠 Tech Stack

### Frontend
- HTML5, CSS3, JavaScript
- Responsive design
- Drag-and-drop file upload

### Backend
- Python 3.8+
- Flask web framework
- REST API architecture

### AI/ML
- **TrOCR** (Transformer-based OCR) - Pretrained model
- Hugging Face Transformers
- PyTorch
- PIL (Python Imaging Library)

## 📁 Project Structure
```
prescription_OCR/
├── backend/
│   ├── app.py              # Flask application
│   ├── ocr_processor.py    # OCR logic using TrOCR
│   ├── utils.py            # Utility functions
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── index.html          # Main web page
│   ├── style.css           # Styling
│   ├── script.js           # Frontend JavaScript
│   └── assets/             # Static assets
├── uploads/                # Temporary upload folder
├── README.md               # This file
└── run.py                  # Application launcher
```

## 🔧 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)
- 4GB+ RAM (for model inference)

### Step 1: Clone/Navigate to Project
```bash
cd /home/priytosh/Desktop/prescription_OCR
```

### Step 2: Create Virtual Environment (Recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### Step 4: Run the Application
```bash
# From project root directory
python run.py
```

### Step 5: Access the Web Application
Open your browser and navigate to: `http://localhost:5000`

## 🧠 AI Model Details

### TrOCR (Transformer-based OCR)
- **Model**: `microsoft/trocr-base-handwritten`
- **Type**: Pretrained transformer model
- **Purpose**: Handwritten text recognition
- **No Training Required**: Uses inference only
- **Accuracy**: Specifically optimized for handwritten text

### How it Works (Inference, NOT Training)
1. **Image Preprocessing**: Resize and normalize uploaded image
2. **Feature Extraction**: Vision transformer extracts visual features
3. **Text Generation**: Language model generates text sequence
4. **Post-processing**: Clean and format extracted text

## 📡 API Endpoints

### POST /api/ocr
Upload and process prescription image

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: `image` file

**Response:**
```json
{
  "success": true,
  "extracted_text": "Take 2 tablets daily with food",
  "confidence": 0.95,
  "processing_time": 2.3
}
```

## 🎯 Usage

1. **Upload Image**: Drag and drop or click to upload prescription image
2. **Processing**: Backend processes image using TrOCR model
3. **Results**: Extracted text is displayed on the web page
4. **Copy/Export**: Copy extracted text for further use

## 🔮 Future Enhancements (Phase 2+)
- Medical text parsing and structuring
- Medicine name and dosage extraction
- Fine-tuning TrOCR for medical terminology
- Database integration for prescription history
- Multi-language support
- Batch processing capability

## 🐛 Troubleshooting

### Common Issues
1. **Model Download**: First run may take time to download TrOCR model
2. **Memory**: Ensure sufficient RAM (4GB+) for model inference
3. **Dependencies**: Use virtual environment to avoid conflicts

### Performance Tips
- Use GPU if available (automatic detection)
- Optimize image size (max 2MB recommended)
- Clear browser cache if upload issues occur

## 📄 License
This project is for educational and development purposes.

## 🤝 Contributing
This is Phase 1 of a larger AI project. Contributions welcome for:
- UI/UX improvements
- OCR accuracy enhancements
- Medical text processing features