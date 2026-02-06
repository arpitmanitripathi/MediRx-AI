# API Documentation

## Base URL
```
http://localhost:5000
```

## Endpoints

### GET /
**Description**: Health check and application information

**Response**:
```json
{
  "app_name": "Handwritten Prescription OCR API",
  "version": "1.0.0",
  "status": "healthy",
  "description": "AI-powered handwritten prescription text extraction using pretrained TrOCR model",
  "model_info": {
    "model_name": "microsoft/trocr-base-handwritten",
    "model_type": "Pretrained Transformer-based OCR",
    "training_required": false,
    "inference_only": true,
    "specialized_for": "Handwritten text recognition",
    "device": "cpu",
    "framework": "PyTorch + Hugging Face Transformers"
  },
  "endpoints": {
    "POST /api/ocr": "Upload prescription image for text extraction",
    "GET /api/model-info": "Get OCR model information",
    "GET /": "This health check endpoint"
  },
  "note": "This system uses PRETRAINED models for inference only - no training is performed"
}
```

### POST /api/ocr
**Description**: Process prescription image and extract handwritten text

**Request**:
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: `image` file (JPG, PNG, GIF, BMP, TIFF, WEBP)
- Max file size: 10MB

**Success Response** (200):
```json
{
  "success": true,
  "extracted_text": "Take 2 tablets daily with food\nRefill: 2 times\nDr. Smith",
  "processing_time": 2.34,
  "model_used": "microsoft/trocr-base-handwritten",
  "device_used": "cpu",
  "inference_mode": true,
  "confidence": 0.87,
  "file_info": {
    "filename": "prescription_image_a1b2c3d4.jpg",
    "size_bytes": 1248576,
    "size_mb": 1.19
  }
}
```

**Error Response** (400/500):
```json
{
  "success": false,
  "error": "Invalid file type. Supported types: PNG, JPG, JPEG, GIF, BMP, TIFF, WEBP"
}
```

### GET /api/model-info
**Description**: Get detailed information about the OCR model

**Response**:
```json
{
  "success": true,
  "model_name": "microsoft/trocr-base-handwritten",
  "model_type": "Pretrained Transformer-based OCR",
  "training_required": false,
  "inference_only": true,
  "specialized_for": "Handwritten text recognition",
  "device": "cpu",
  "framework": "PyTorch + Hugging Face Transformers"
}
```

## Error Codes

| Code | Description |
|------|-------------|
| 400 | Bad Request - Invalid file type or no file provided |
| 413 | Request Entity Too Large - File size exceeds limit |
| 500 | Internal Server Error - Processing failed |

## Example Usage

### Python
```python
import requests

url = "http://localhost:5000/api/ocr"
files = {"image": open("prescription.jpg", "rb")}

response = requests.post(url, files=files)
result = response.json()

if result["success"]:
    print("Extracted Text:", result["extracted_text"])
else:
    print("Error:", result["error"])
```

### cURL
```bash
curl -X POST \
  -F "image=@prescription.jpg" \
  http://localhost:5000/api/ocr
```

### JavaScript (Fetch)
```javascript
const formData = new FormData();
formData.append('image', fileInput.files[0]);

fetch('http://localhost:5000/api/ocr', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => {
  if (data.success) {
    console.log('Extracted Text:', data.extracted_text);
  } else {
    console.error('Error:', data.error);
  }
});
```