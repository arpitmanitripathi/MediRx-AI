"""
Flask Backend for Handwritten Prescription OCR
==============================================

This Flask application provides a REST API for processing handwritten prescription
images using a pretrained TrOCR model. No machine learning training is performed -
this is purely an inference system using pretrained model weights.

API Endpoints:
- GET /: Health check and basic info
- POST /api/ocr: Process prescription image and extract text
- GET /api/model-info: Get information about the OCR model
"""

from flask import Flask, request, jsonify, render_template_string, send_from_directory, send_file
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

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'uploads')

# Initialize OCR processor (loads pretrained model)
logger.info("Initializing OCR processor...")
try:
    ocr_processor = EnhancedOCRProcessor()
    logger.info("OCR processor initialized successfully!")
except Exception as e:
    logger.error(f"Failed to initialize OCR processor: {str(e)}")
    ocr_processor = None

@app.route('/')
def serve_frontend():
    """
    Serve the main frontend page.
    """
    frontend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frontend')
    return send_file(os.path.join(frontend_dir, 'index.html'))

@app.route('/api/')
@app.route('/api/health')
def health_check():
    """
    Health check endpoint with basic application information.
    """
    status = "healthy" if ocr_processor else "unhealthy"
    
    return jsonify({
        "app_name": "Enhanced Prescription OCR API",
        "version": "2.0.0",
        "status": status,
        "description": "AI-powered prescription text extraction using TrOCR + EasyOCR",
        "ocr_processor_loaded": ocr_processor is not None,
        "models": {
            "trocr": "microsoft/trocr-base-handwritten",
            "easyocr": "Available" if ocr_processor and ocr_processor.easyocr_reader else "Not available"
        },
        "endpoints": {
            "POST /api/ocr": "Upload prescription image for text extraction",
            "GET /api/model-info": "Get OCR model information",
            "GET /api/health": "This health check endpoint"
        },
        "note": "This system uses PRETRAINED models for inference only - no training is performed"
    })

@app.route('/<path:filename>')
def serve_static_files(filename):
    """
    Serve static frontend files.
    """
    frontend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frontend')
    try:
        return send_from_directory(frontend_dir, filename)
    except:
        # If file not found, return 404
        return "File not found", 404

@app.route('/api/model-info', methods=['GET'])
def get_model_info():
    """
    Get information about the loaded OCR model.
    """
    if not ocr_processor:
        return jsonify(format_response(
            success=False,
            error="OCR processor not initialized"
        )), 500
    
    model_info = ocr_processor.get_model_info()
    return jsonify(format_response(success=True, data=model_info))

@app.route('/api/ocr', methods=['POST'])
def process_prescription():
    """
    Process uploaded prescription image and extract handwritten text.
    
    This endpoint:
    1. Validates uploaded image
    2. Saves image temporarily
    3. Runs OCR using pretrained TrOCR model (INFERENCE ONLY)
    4. Returns extracted text
    5. Cleans up temporary files
    
    Returns:
        JSON response with extracted text or error message
    """
    
    logger.info("=== OCR REQUEST RECEIVED ===")
    logger.info(f"Request method: {request.method}")
    logger.info(f"Request files: {list(request.files.keys())}")
    
    # Check if OCR processor is available
    if not ocr_processor:
        logger.error("OCR processor not available")
        return jsonify(format_response(
            success=False,
            error="OCR processor not available"
        )), 500
    
    # Validate request has file
    if 'image' not in request.files:
        logger.error("No image file provided in request")
        return jsonify(format_response(
            success=False,
            error="No image file provided"
        )), 400
    
    file = request.files['image']
    logger.info(f"Received file: {file.filename}, size: {file.content_length if file.content_length else 'unknown'}")
    
    # Validate file was selected
    if file.filename == '':
        logger.error("No file selected")
        return jsonify(format_response(
            success=False,
            error="No file selected"
        )), 400
    
    # Validate file type
    if not allowed_file(file.filename):
        logger.error(f"Invalid file type: {file.filename}")
        return jsonify(format_response(
            success=False,
            error="Invalid file type. Supported types: PNG, JPG, JPEG, GIF, BMP, TIFF, WEBP"
        )), 400
    
    file_path = None
    try:
        # Save uploaded file
        file_path = save_uploaded_file(file, UPLOAD_FOLDER)
        logger.info(f"File saved to: {file_path}")
        
        # Validate file size
        if not validate_image_size(file_path):
            logger.error("File size too large")
            return jsonify(format_response(
                success=False,
                error="File size too large. Maximum size: 10MB"
            )), 400
        
        # Get file information
        file_info = get_file_info(file_path)
        logger.info(f"Processing prescription image: {file_info}")
        
        # Extract text using pretrained OCR model (INFERENCE)
        logger.info("Starting OCR processing...")
        result = ocr_processor.extract_text(file_path)
        logger.info(f"OCR processing completed: success={result['success']}")
        
        # Add file info to result
        if result['success']:
            result['file_info'] = file_info
            logger.info(f"Extracted text: {result['extracted_text'][:100]}...")
        else:
            logger.error(f"OCR failed: {result.get('error', 'Unknown error')}")
        
        # Return appropriate HTTP status code
        status_code = 200 if result['success'] else 500
        logger.info(f"Returning response with status: {status_code}")
        
        return jsonify(result), status_code
        
    except RequestEntityTooLarge:
        return jsonify(format_response(
            success=False,
            error="File too large"
        )), 413
        
    except Exception as e:
        logger.error(f"Error processing prescription: {str(e)}")
        return jsonify(format_response(
            success=False,
            error=f"Processing error: {str(e)}"
        )), 500
        
    finally:
        # Clean up uploaded file
        if file_path:
            cleanup_file(file_path)

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error."""
    return jsonify(format_response(
        success=False,
        error="File too large. Maximum size: 16MB"
    )), 413

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors."""
    return jsonify(format_response(
        success=False,
        error="Endpoint not found"
    )), 404

@app.errorhandler(500)
def internal_error(e):
    """Handle internal server errors."""
    return jsonify(format_response(
        success=False,
        error="Internal server error"
    )), 500

if __name__ == '__main__':
    # Create upload directory if it doesn't exist
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    
    logger.info("Starting Flask application...")
    logger.info(f"Upload folder: {UPLOAD_FOLDER}")
    
    # Run in development mode
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False  # Avoid reloading issues with the model
    )