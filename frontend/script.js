/**
 * Prescription OCR Frontend JavaScript
 * ===================================
 * 
 * This script handles the frontend interactions for the handwritten prescription
 * OCR web application. It manages file uploads, API communication with the Flask
 * backend, and displays results from the pretrained TrOCR model.
 * 
 * Key Features:
 * - Drag and drop file upload
 * - Real-time processing feedback
 * - Result display with copy functionality
 * - Error handling and user feedback
 * - Responsive design support
 */

class PrescriptionOCR {
    constructor() {
        // API configuration
        this.API_BASE = 'http://localhost:5000';
        this.currentFile = null;
        
        console.log('🏗️ PrescriptionOCR constructor called');
        console.log('🔗 API Base set to:', this.API_BASE);
        
        // Initialize the application
        this.init();
    }
    
    /**
     * Initialize the application and set up event listeners
     */
    init() {
        console.log('🚀 Initializing Prescription OCR Application');
        
        this.setupEventListeners();
        this.checkAPIHealth();
        
        console.log('✅ Application initialized successfully');
    }
    
    /**
     * Set up all event listeners for the application
     */
    setupEventListeners() {
        // File input and upload area
        const uploadArea = document.getElementById('uploadArea');
        const fileInput = document.getElementById('fileInput');
        const uploadBtn = document.getElementById('uploadBtn');
        
        // Upload area click to trigger file input
        uploadArea.addEventListener('click', () => {
            fileInput.click();
        });
        
        // File input change event
        fileInput.addEventListener('change', (e) => {
            if (e.target.files && e.target.files[0]) {
                this.handleFileSelect(e.target.files[0]);
            }
        });
        
        // Drag and drop events
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('drag-over');
        });
        
        uploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('drag-over');
        });
        
        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('drag-over');
            
            const files = e.dataTransfer.files;
            if (files && files[0]) {
                this.handleFileSelect(files[0]);
            }
        });
        
        // Upload button click
        uploadBtn.addEventListener('click', () => {
            if (this.currentFile) {
                this.processImage();
            }
        });
        
        // Copy button
        const copyBtn = document.getElementById('copyBtn');
        copyBtn.addEventListener('click', () => {
            this.copyToClipboard();
        });
        
        // Clear button
        const clearBtn = document.getElementById('clearBtn');
        clearBtn.addEventListener('click', () => {
            this.clearResults();
        });
        
        // Retry button
        const retryBtn = document.getElementById('retryBtn');
        retryBtn.addEventListener('click', () => {
            this.hideAllSections();
            if (this.currentFile) {
                this.showFilePreview(this.currentFile);
            }
        });
    }
    
    /**
     * Check API health status
     */
    async checkAPIHealth() {
        try {
            console.log('🔍 Checking API health...');
            const response = await fetch(`${this.API_BASE}/`);
            const data = await response.json();
            
            console.log('✅ API Status:', data.status);
            console.log('🤖 Model Info:', data.model_info);
            
        } catch (error) {
            console.warn('⚠️ API health check failed:', error.message);
            console.log('ℹ️ This is expected if the backend is not running');
        }
    }
    
    /**
     * Handle file selection and validation
     */
    handleFileSelect(file) {
        console.log('📁 File selected:', file.name, `(${(file.size / 1024 / 1024).toFixed(2)} MB)`);
        
        // Validate file type
        const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/bmp', 'image/tiff', 'image/webp'];
        if (!allowedTypes.includes(file.type)) {
            this.showError('Invalid file type. Please upload an image file (JPG, PNG, GIF, BMP, TIFF, WEBP).');
            return;
        }
        
        // Validate file size (10MB limit)
        const maxSize = 10 * 1024 * 1024;
        if (file.size > maxSize) {
            this.showError('File size too large. Maximum allowed size is 10MB.');
            return;
        }
        
        this.currentFile = file;
        this.showFilePreview(file);
        
        // Enable upload button
        const uploadBtn = document.getElementById('uploadBtn');
        uploadBtn.disabled = false;
        uploadBtn.innerHTML = '<i class="fas fa-magic"></i> Extract Text with AI';
    }
    
    /**
     * Show file preview
     */
    showFilePreview(file) {
        const previewSection = document.getElementById('previewSection');
        const previewImage = document.getElementById('previewImage');
        
        // Create file URL and display preview
        const fileURL = URL.createObjectURL(file);
        previewImage.src = fileURL;
        previewImage.onload = () => {
            URL.revokeObjectURL(fileURL); // Clean up
        };
        
        // Hide other sections and show preview
        this.hideAllSections();
        previewSection.style.display = 'block';
    }
    
    /**
     * Process the uploaded image using the OCR API
     */
    async processImage() {
        console.log('🔄 Starting OCR processing...');
        console.log('📁 Current file:', this.currentFile);
        console.log('🌐 API Base:', this.API_BASE);
        
        if (!this.currentFile) {
            console.error('❌ No file selected');
            this.showError('No file selected for processing.');
            return;
        }
        
        try {
            // Show loading state
            this.showLoading();
            console.log('⏳ Showing loading state...');
            
            // Create form data
            const formData = new FormData();
            formData.append('image', this.currentFile);
            console.log('📦 Form data created with file:', this.currentFile.name);
            
            console.log('📤 Making API request to:', `${this.API_BASE}/api/ocr`);
            
            // Make API request
            const response = await fetch(`${this.API_BASE}/api/ocr`, {
                method: 'POST',
                body: formData
            });
            
            console.log('📥 Response received:', response);
            console.log('📥 Response status:', response.status);
            console.log('📥 Response headers:', response.headers);
            
            if (!response.ok) {
                console.error('❌ Response not OK:', response.status, response.statusText);
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const result = await response.json();
            console.log('📄 Parsed JSON result:', result);
            
            if (result.success) {
                console.log('✅ OCR processing completed successfully');
                console.log('📝 Extracted text:', result.extracted_text);
                this.showResults(result);
            } else {
                console.error('❌ OCR processing failed:', result.error);
                this.showError(result.error || 'Failed to process the image.');
            }
            
        } catch (error) {
            console.error('💥 Error during OCR processing:', error);
            console.error('💥 Error details:', {
                name: error.name,
                message: error.message,
                stack: error.stack
            });
            
            if (error.name === 'TypeError' && error.message.includes('fetch')) {
                this.showError('Cannot connect to the OCR service. Please make sure the backend server is running on http://localhost:5000');
            } else {
                this.showError(`Processing error: ${error.message}`);
            }
        }
    }
    
    /**
     * Show loading state with progress animation
     */
    showLoading() {
        this.hideAllSections();
        const loadingSection = document.getElementById('loadingSection');
        loadingSection.style.display = 'block';
        
        // Animate progress steps
        setTimeout(() => this.activateStep('step2'), 500);
        setTimeout(() => this.activateStep('step3'), 1500);
    }
    
    /**
     * Activate a progress step
     */
    activateStep(stepId) {
        const step = document.getElementById(stepId);
        if (step) {
            step.classList.add('active');
        }
    }
    
    /**
     * Show processing results
     */
    showResults(result) {
        console.log('📊 Displaying results...');
        console.log('📊 Result data:', result);
        
        this.hideAllSections();
        
        // Activate final step
        this.activateStep('step4');
        
        // Show results after a brief delay for better UX
        setTimeout(() => {
            console.log('⏰ Showing results after delay...');
            
            const resultsSection = document.getElementById('resultsSection');
            const extractedText = document.getElementById('extractedText');
            const processingInfo = document.getElementById('processingInfo');
            
            console.log('🎯 Results section element:', resultsSection);
            console.log('🎯 Extracted text element:', extractedText);
            console.log('🎯 Processing info element:', processingInfo);
            
            if (!resultsSection || !extractedText || !processingInfo) {
                console.error('❌ Required DOM elements not found!');
                console.error('❌ resultsSection:', resultsSection);
                console.error('❌ extractedText:', extractedText);
                console.error('❌ processingInfo:', processingInfo);
                this.showError('UI Error: Required elements not found. Please refresh the page.');
                return;
            }
            
            // Display extracted text
            const textToShow = result.extracted_text || 'No text could be extracted from the image.';
            console.log('📝 Setting extracted text to:', textToShow);
            extractedText.textContent = textToShow;
            
            // Display processing information
            const infoHTML = `
                <h4>🤖 AI Processing Details</h4>
                <p><strong>Processing Time:</strong> ${result.processing_time}s</p>
                <p><strong>Model Used:</strong> ${result.model_used || 'TrOCR (Transformer-based OCR)'}</p>
                <p><strong>Device:</strong> ${result.device_used || 'Auto-detected'}</p>
                <p><strong>Confidence:</strong> ${result.confidence || 'N/A'}</p>
                <p><strong>Mode:</strong> Inference Only (No Training)</p>
                ${result.file_info ? `<p><strong>File Size:</strong> ${result.file_info.size_mb} MB</p>` : ''}
            `;
            console.log('📊 Setting processing info HTML');
            processingInfo.innerHTML = infoHTML;
            
            console.log('🎨 Setting results section to visible');
            resultsSection.style.display = 'block';
            resultsSection.classList.add('success-animation');
            
            console.log('✨ Results displayed successfully');
        }, 1000);
    }
    
    /**
     * Show error message
     */
    showError(message) {
        console.error('❌ Showing error:', message);
        
        this.hideAllSections();
        const errorSection = document.getElementById('errorSection');
        const errorMessage = document.getElementById('errorMessage');
        
        errorMessage.textContent = message;
        errorSection.style.display = 'block';
    }
    
    /**
     * Hide all sections
     */
    hideAllSections() {
        const sections = ['previewSection', 'resultsSection', 'loadingSection', 'errorSection'];
        sections.forEach(sectionId => {
            const section = document.getElementById(sectionId);
            if (section) {
                section.style.display = 'none';
            }
        });
        
        // Reset progress steps
        const steps = ['step1', 'step2', 'step3', 'step4'];
        steps.forEach(stepId => {
            const step = document.getElementById(stepId);
            if (step) {
                step.classList.remove('active');
            }
        });
        
        // Always keep step1 active (upload complete)
        const step1 = document.getElementById('step1');
        if (step1) {
            step1.classList.add('active');
        }
    }
    
    /**
     * Copy extracted text to clipboard
     */
    async copyToClipboard() {
        const extractedText = document.getElementById('extractedText');
        const text = extractedText.textContent;
        
        try {
            await navigator.clipboard.writeText(text);
            
            // Show success feedback
            const copyBtn = document.getElementById('copyBtn');
            const originalHTML = copyBtn.innerHTML;
            copyBtn.innerHTML = '<i class="fas fa-check"></i>';
            copyBtn.style.background = '#10b981';
            
            setTimeout(() => {
                copyBtn.innerHTML = originalHTML;
                copyBtn.style.background = '';
            }, 2000);
            
            console.log('📋 Text copied to clipboard');
            
        } catch (error) {
            console.error('❌ Failed to copy text:', error);
            
            // Fallback: select text for manual copy
            const range = document.createRange();
            range.selectNode(extractedText);
            window.getSelection().removeAllRanges();
            window.getSelection().addRange(range);
            
            alert('Text selected. Please use Ctrl+C (or Cmd+C on Mac) to copy.');
        }
    }
    
    /**
     * Clear all results and reset the application
     */
    clearResults() {
        console.log('🧹 Clearing results...');
        
        // Reset file input and current file
        const fileInput = document.getElementById('fileInput');
        fileInput.value = '';
        this.currentFile = null;
        
        // Disable upload button
        const uploadBtn = document.getElementById('uploadBtn');
        uploadBtn.disabled = true;
        uploadBtn.innerHTML = '<i class="fas fa-magic"></i> Extract Text with AI';
        
        // Hide all sections
        this.hideAllSections();
        
        console.log('✅ Application reset successfully');
    }
}

// Initialize the application when the DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    console.log('🌟 DOM loaded, starting Prescription OCR application...');
    console.log('🔧 Initializing PrescriptionOCR class...');
    window.prescriptionOCR = new PrescriptionOCR();
    console.log('✅ PrescriptionOCR initialized successfully');
});

// Handle page errors
window.addEventListener('error', (event) => {
    console.error('💥 Application error:', event.error);
});

// Handle unhandled promise rejections
window.addEventListener('unhandledrejection', (event) => {
    console.error('💥 Unhandled promise rejection:', event.reason);
});