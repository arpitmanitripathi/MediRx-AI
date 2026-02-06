# Technical Architecture

## Overview
This application uses a pretrained AI model to extract text from handwritten medical prescriptions. The architecture follows a clean separation between frontend, backend, and AI processing layers.

## System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   AI Model      │
│                 │    │                 │    │                 │
│ • HTML/CSS/JS   │───▶│ • Flask API     │───▶│ • TrOCR         │
│ • File Upload   │    │ • File Handling │    │ • Transformers  │
│ • Results UI    │    │ • OCR Processor │    │ • PyTorch       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## AI Model Details

### TrOCR (Transformer-based OCR)
- **Model**: `microsoft/trocr-base-handwritten`
- **Architecture**: Vision Transformer (ViT) + GPT-2
- **Training**: Pretrained on handwritten text datasets
- **Inference**: No training required - pure inference
- **Specialization**: Handwritten text recognition

### Model Pipeline
1. **Image Encoding**: Vision Transformer processes image patches
2. **Feature Extraction**: Converts visual features to embeddings
3. **Text Generation**: GPT-2 decoder generates text sequence
4. **Post-processing**: Clean and format extracted text

## Backend Architecture

### Flask Application (`app.py`)
- REST API endpoints
- File upload handling
- Error management
- CORS configuration

### OCR Processor (`ocr_processor.py`)
- Model initialization and loading
- Image preprocessing
- OCR inference execution
- Result formatting

### Utilities (`utils.py`)
- File validation
- Image processing helpers
- Response formatting

## Frontend Architecture

### User Interface
- **Responsive Design**: Works on desktop and mobile
- **Drag & Drop**: Intuitive file upload
- **Real-time Feedback**: Processing progress indicators
- **Results Display**: Formatted text output with copy functionality

### JavaScript Architecture
- **Class-based Structure**: PrescriptionOCR main class
- **Event-driven**: User interactions and API communication
- **Error Handling**: Comprehensive error management
- **API Integration**: RESTful communication with backend

## Data Flow

```
1. User uploads image (Frontend)
   ↓
2. File validation (Frontend)
   ↓
3. API request to /api/ocr (Backend)
   ↓
4. Image preprocessing (Backend)
   ↓
5. TrOCR model inference (AI Model)
   ↓
6. Text extraction and formatting (Backend)
   ↓
7. JSON response (Backend → Frontend)
   ↓
8. Results display (Frontend)
```

## Security Considerations

### File Upload Security
- File type validation
- File size limits (10MB max)
- Secure filename handling
- Temporary file cleanup

### API Security
- CORS configuration
- Input validation
- Error message sanitization
- Request size limits

## Performance Optimization

### Model Loading
- One-time model initialization
- Memory-efficient inference
- GPU acceleration (when available)
- Model caching

### File Processing
- Temporary file management
- Automatic cleanup
- Memory usage optimization
- Batch processing capability

## Deployment Architecture

### Development Environment
```
localhost:5000
├── / (Frontend)
├── /api/ocr (OCR endpoint)
└── /api/model-info (Model info)
```

### Production Considerations
- Load balancing for multiple requests
- GPU acceleration for faster processing
- Redis caching for model states
- Docker containerization
- Horizontal scaling capabilities

## Extensibility

### Phase 2 Enhancements
- Medical text parsing and structuring
- Drug name and dosage extraction
- Confidence scoring improvements
- Multi-language support

### Integration Points
- Database integration for prescription history
- Electronic Health Record (EHR) systems
- Pharmacy management systems
- Mobile application development

## Technology Stack Summary

| Layer | Technologies |
|-------|-------------|
| Frontend | HTML5, CSS3, JavaScript, Fetch API |
| Backend | Python, Flask, Flask-CORS |
| AI/ML | PyTorch, Hugging Face Transformers, TrOCR |
| Image Processing | PIL (Pillow), OpenCV, NumPy |
| Development | Virtual environments, Git |

## No Training Philosophy

This application deliberately uses **inference-only** approaches:
- ✅ Leverages pretrained model weights
- ✅ No custom model training required
- ✅ Faster deployment and development
- ✅ Lower computational requirements
- ✅ Easier maintenance and updates

Future phases may include fine-tuning for medical terminology, but Phase 1 focuses on establishing a working end-to-end pipeline using existing pretrained capabilities.