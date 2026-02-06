#!/bin/bash

# Installation and Setup Script for Prescription OCR
# ==================================================
# This script automates the setup process for the handwritten prescription OCR application

set -e  # Exit on any error

echo "=============================================="
echo "🏥 PRESCRIPTION OCR SETUP SCRIPT"
echo "=============================================="
echo "🤖 Setting up AI-powered handwriting recognition"
echo "📱 Phase 1: End-to-end OCR pipeline"
echo "=============================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Python is installed
print_status "Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    print_success "Python $PYTHON_VERSION found"
else
    print_error "Python 3 is required but not installed"
    exit 1
fi

# Check Python version (3.8+)
PYTHON_MIN_VERSION="3.8"
if python3 -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)"; then
    print_success "Python version is compatible"
else
    print_error "Python 3.8+ is required"
    exit 1
fi

# Create virtual environment
print_status "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_success "Virtual environment already exists"
fi

# Activate virtual environment
print_status "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
print_status "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
print_status "Installing Python dependencies..."
print_warning "This may take 5-10 minutes (downloading AI models and dependencies)"

cd backend
pip install -r requirements.txt
cd ..

print_success "Dependencies installed successfully"

# Create necessary directories
print_status "Creating directory structure..."
mkdir -p uploads
mkdir -p logs

print_success "Directory structure created"

# Run initial model download test
print_status "Testing AI model initialization..."
print_warning "First-time model download may take 2-5 minutes (~500MB)"

python3 -c "
import sys
sys.path.insert(0, 'backend')
try:
    from ocr_processor import HandwrittenOCRProcessor
    print('✅ OCR processor initialized successfully')
    processor = HandwrittenOCRProcessor()
    model_info = processor.get_model_info()
    print(f'✅ Model loaded: {model_info[\"model_name\"]}')
    print('✅ AI model ready for inference')
except Exception as e:
    print(f'❌ Model initialization failed: {str(e)}')
    sys.exit(1)
"

if [ $? -eq 0 ]; then
    print_success "AI model initialized successfully"
else
    print_error "AI model initialization failed"
    exit 1
fi

# Final setup completion
print_success "Setup completed successfully!"

echo ""
echo "=============================================="
echo "🚀 READY TO START"
echo "=============================================="
echo "To run the application:"
echo ""
echo "1. Activate virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Start the application:"
echo "   python run.py"
echo ""
echo "3. Open browser:"
echo "   http://localhost:5000"
echo ""
echo "=============================================="
echo "📋 QUICK TIPS"
echo "=============================================="
echo "• Upload clear prescription images"
echo "• Supported: JPG, PNG, GIF, BMP, TIFF, WEBP"
echo "• Maximum file size: 10MB"
echo "• Processing time: 10-30 seconds per image"
echo "• Model uses INFERENCE only (no training)"
echo ""
echo "🔧 Troubleshooting:"
echo "• Port 5000 must be available"
echo "• Ensure 4GB+ RAM for optimal performance"
echo "• GPU acceleration auto-detected if available"
echo "=============================================="

# Ask if user wants to start the application
echo ""
read -p "Would you like to start the application now? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_status "Starting Prescription OCR application..."
    python run.py
else
    print_success "Setup complete! Run 'python run.py' when ready."
fi