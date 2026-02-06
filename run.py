"""
Application Launcher for Handwritten Prescription OCR
=====================================================

This script launches the complete web application, serving both the Flask backend
for OCR processing and the frontend static files.

The application uses a pretrained TrOCR model for handwritten text recognition.
No training is performed - this is purely an inference system.

Usage:
    python run.py

Then open: http://localhost:5000
"""

import os
import sys
import logging
from pathlib import Path

# Add backend directory to Python path
backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend')
sys.path.insert(0, backend_dir)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def check_dependencies():
    """
    Check if all required dependencies are installed.
    """
    logger.info("Checking dependencies...")
    
    required_packages = [
        'flask',
        'transformers',
        'torch',
        'PIL',
        'numpy',
        'cv2'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'PIL':
                import PIL
            elif package == 'cv2':
                import cv2
            else:
                __import__(package)
            logger.info(f"✅ {package} - Available")
        except ImportError:
            logger.error(f"❌ {package} - Missing")
            missing_packages.append(package)
    
    if missing_packages:
        logger.error(f"Missing packages: {', '.join(missing_packages)}")
        logger.error("Please install missing packages:")
        logger.error("cd backend && pip install -r requirements.txt")
        return False
    
    logger.info("✅ All dependencies available")
    return True

def setup_directories():
    """
    Ensure all required directories exist.
    """
    directories = [
        'uploads',
        'frontend',
        'backend'
    ]
    
    for dir_name in directories:
        dir_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), dir_name)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
            logger.info(f"Created directory: {dir_path}")

def main():
    """
    Main application launcher.
    """
    print("=" * 60)
    print("🏥 HANDWRITTEN PRESCRIPTION OCR WEB APPLICATION")
    print("=" * 60)
    print("🤖 Using Dual OCR System: TrOCR + EasyOCR (No Training Required)")
    print("🔬 Enhanced: Handwritten & Printed Text Extraction")
    print("=" * 60)
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Dependency check failed. Please install required packages.")
        sys.exit(1)
    
    # Setup directories
    setup_directories()
    
    # Import and run Flask app
    try:
        from app import app
        
        print("\n🚀 Starting application...")
        print("📡 Backend API: http://localhost:5000/api/ocr")
        print("🌐 Web Interface: http://localhost:5000")
        print("📊 API Status: http://localhost:5000/api/health")
        print("\n💡 Tips:")
        print("   - Upload clear images of handwritten prescriptions")
        print("   - Supported formats: JPG, PNG, GIF, BMP, TIFF, WEBP")
        print("   - Maximum file size: 10MB")
        print("   - Processing may take 10-30 seconds on first run (model download)")
        print("\n⚠️  Note: This uses INFERENCE only - no model training is performed")
        print("\n🛑 Press Ctrl+C to stop the server")
        print("=" * 60)
        
        # Run the application (routes are already defined in app.py)
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=False,  # Disable debug in production
            use_reloader=False  # Avoid reloading issues with the AI model
        )
        
    except ImportError as e:
        logger.error(f"Failed to import Flask app: {str(e)}")
        print(f"\n❌ Import Error: {str(e)}")
        print("Please ensure you're in the correct directory and dependencies are installed.")
        sys.exit(1)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Application stopped by user")
        sys.exit(0)
        
    except Exception as e:
        logger.error(f"Application error: {str(e)}")
        print(f"\n💥 Error: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()