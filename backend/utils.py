"""
Utility functions for the Prescription OCR application.
"""

import os
import uuid
import logging
from werkzeug.utils import secure_filename

logger = logging.getLogger(__name__)

# Allowed file extensions for image uploads
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff', 'webp'}

def allowed_file(filename):
    """
    Check if the uploaded file has an allowed extension.
    
    Args:
        filename (str): Name of the uploaded file
        
    Returns:
        bool: True if file extension is allowed, False otherwise
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_uploaded_file(file, upload_folder):
    """
    Save uploaded file with a unique filename.
    
    Args:
        file: Flask file object
        upload_folder (str): Path to upload directory
        
    Returns:
        str: Path to saved file
    """
    if not os.path.exists(upload_folder):
        os.makedirs(upload_folder)
    
    # Generate unique filename to avoid conflicts
    filename = secure_filename(file.filename)
    name, ext = os.path.splitext(filename)
    unique_filename = f"{name}_{uuid.uuid4().hex[:8]}{ext}"
    
    file_path = os.path.join(upload_folder, unique_filename)
    file.save(file_path)
    
    logger.info(f"File saved: {file_path}")
    return file_path

def cleanup_file(file_path):
    """
    Remove uploaded file after processing.
    
    Args:
        file_path (str): Path to file to be removed
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"Cleaned up file: {file_path}")
    except Exception as e:
        logger.warning(f"Could not clean up file {file_path}: {str(e)}")

def format_response(success, data=None, error=None):
    """
    Format API response in consistent structure.
    
    Args:
        success (bool): Whether the operation was successful
        data (dict): Response data (if successful)
        error (str): Error message (if failed)
        
    Returns:
        dict: Formatted response
    """
    response = {'success': success}
    
    if success and data:
        response.update(data)
    elif not success and error:
        response['error'] = error
    
    return response

def validate_image_size(file_path, max_size_mb=10):
    """
    Validate that uploaded image is within size limits.
    
    Args:
        file_path (str): Path to uploaded file
        max_size_mb (int): Maximum file size in MB
        
    Returns:
        bool: True if file size is acceptable
    """
    try:
        file_size = os.path.getsize(file_path)
        max_size_bytes = max_size_mb * 1024 * 1024
        
        return file_size <= max_size_bytes
    except:
        return False

def get_file_info(file_path):
    """
    Get information about uploaded file.
    
    Args:
        file_path (str): Path to file
        
    Returns:
        dict: File information
    """
    try:
        stat_info = os.stat(file_path)
        
        return {
            'filename': os.path.basename(file_path),
            'size_bytes': stat_info.st_size,
            'size_mb': round(stat_info.st_size / (1024 * 1024), 2)
        }
    except:
        return {}