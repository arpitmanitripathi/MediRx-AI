"""
Enhanced OCR Processor with Multiple Model Support
==================================================

This module provides OCR capabilities using different models:
1. TrOCR for handwritten text
2. EasyOCR for general text recognition (printed + handwritten)
3. Fallback mechanisms for better accuracy
"""

import torch
from transformers import TrOCRProcessor, VisionEncoderDecoderModel
from PIL import Image
import time
import logging
import numpy as np
import cv2
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnhancedOCRProcessor:
    """
    Enhanced OCR processor with multiple recognition strategies.
    """
    
    def __init__(self):
        """Initialize the enhanced OCR processor."""
        logger.info("Initializing Enhanced OCR processor...")
        
        # TrOCR for handwritten text
        self.model_name = "microsoft/trocr-base-handwritten"
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {self.device}")
        
        # Load TrOCR model and processor
        try:
            logger.info(f"Loading TrOCR model: {self.model_name}")
            self.processor = TrOCRProcessor.from_pretrained(self.model_name)
            self.model = VisionEncoderDecoderModel.from_pretrained(self.model_name).to(self.device)
            self.model.eval()  # Set to evaluation mode for inference
            logger.info("TrOCR model loaded successfully!")
        except Exception as e:
            logger.error(f"Failed to load TrOCR model: {e}")
            raise
        
        # Try to initialize EasyOCR as well (if available)
        self.easyocr_reader = None
        try:
            import easyocr
            logger.info("Initializing EasyOCR...")
            self.easyocr_reader = easyocr.Reader(['en'])
            logger.info("EasyOCR initialized successfully!")
        except ImportError:
            logger.warning("EasyOCR not available. Only TrOCR will be used.")
        except Exception as e:
            logger.warning(f"Failed to initialize EasyOCR: {e}")
    
    def preprocess_image_advanced(self, image):
        """
        Advanced image preprocessing for better OCR results.
        
        Args:
            image: PIL Image object
            
        Returns:
            PIL Image: Processed image optimized for OCR
        """
        logger.info("Applying advanced preprocessing...")
        
        # Convert to numpy array
        img_array = np.array(image.convert('L'))  # Convert to grayscale
        
        # Apply multiple preprocessing techniques
        
        # 1. Noise reduction with bilateral filter
        denoised = cv2.bilateralFilter(img_array, 9, 75, 75)
        
        # 2. Enhance contrast with CLAHE
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(denoised)
        
        # 3. Adaptive thresholding for better text separation
        binary = cv2.adaptiveThreshold(
            enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        
        # 4. Morphological operations to clean up text
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 1))
        cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        
        # 5. Resize for optimal OCR (if image is too small or too large)
        height, width = cleaned.shape
        if height < 64 or width < 64:
            # Upscale small images
            scale_factor = max(2, 64 / min(height, width))
            new_height = int(height * scale_factor)
            new_width = int(width * scale_factor)
            cleaned = cv2.resize(cleaned, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
        elif height > 1024 or width > 1024:
            # Downscale very large images
            scale_factor = min(1024 / height, 1024 / width)
            new_height = int(height * scale_factor)
            new_width = int(width * scale_factor)
            cleaned = cv2.resize(cleaned, (new_width, new_height), interpolation=cv2.INTER_AREA)
        
        # Convert back to PIL Image
        processed_image = Image.fromarray(cleaned).convert('RGB')
        
        return processed_image
    
    def extract_text_trocr(self, image):
        """
        Extract text using TrOCR model.
        
        Args:
            image: PIL Image object
            
        Returns:
            tuple: (extracted_text, confidence_score)
        """
        try:
            logger.info("Processing image with TrOCR...")
            
            # Preprocess the image
            processed_image = self.preprocess_image_advanced(image)
            
            # Prepare inputs for the model
            pixel_values = self.processor(processed_image, return_tensors="pt").pixel_values.to(self.device)
            
            # Generate text with improved parameters
            with torch.no_grad():
                generated_ids = self.model.generate(
                    pixel_values,
                    max_length=256,        # Increased max length
                    num_beams=8,           # More beam search paths
                    early_stopping=True,
                    do_sample=True,        # Enable sampling
                    temperature=0.7,       # Control randomness
                    top_p=0.9,            # Nucleus sampling
                    length_penalty=1.2,    # Encourage longer sequences
                    repetition_penalty=1.1, # Reduce repetition
                    no_repeat_ngram_size=2  # Avoid repeating phrases
                )
            
            # Decode the generated text
            text = self.processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
            
            # Post-process the text
            text = self.post_process_text(text)
            
            # Calculate a simple confidence score (this is a rough estimate)
            confidence = min(0.9, len(text.strip()) / 100.0 + 0.5)
            
            logger.info(f"TrOCR extracted: '{text}' (confidence: {confidence:.2f})")
            
            return text, confidence
            
        except Exception as e:
            logger.error(f"TrOCR extraction failed: {e}")
            return "", 0.0
    
    def extract_text_easyocr(self, image):
        """
        Extract text using EasyOCR (if available).
        
        Args:
            image: PIL Image object
            
        Returns:
            tuple: (extracted_text, confidence_score)
        """
        if not self.easyocr_reader:
            return "", 0.0
        
        try:
            logger.info("Processing image with EasyOCR...")
            
            # Convert PIL image to numpy array
            img_array = np.array(image)
            
            # Extract text
            results = self.easyocr_reader.readtext(img_array)
            
            # Combine all detected text
            text_parts = []
            confidence_scores = []
            
            for (bbox, text, confidence) in results:
                if confidence > 0.3:  # Filter low-confidence results
                    text_parts.append(text)
                    confidence_scores.append(confidence)
            
            # Combine text parts
            combined_text = ' '.join(text_parts)
            avg_confidence = np.mean(confidence_scores) if confidence_scores else 0.0
            
            logger.info(f"EasyOCR extracted: '{combined_text}' (confidence: {avg_confidence:.2f})")
            
            return combined_text, avg_confidence
            
        except Exception as e:
            logger.error(f"EasyOCR extraction failed: {e}")
            return "", 0.0
    
    def post_process_text(self, text):
        """
        Post-process extracted text to improve readability.
        
        Args:
            text: Raw extracted text
            
        Returns:
            str: Cleaned and processed text
        """
        if not text:
            return ""
        
        # Basic text cleaning
        text = text.strip()
        
        # Remove excessive whitespace
        text = ' '.join(text.split())
        
        # Fix common OCR errors (you can expand this)
        replacements = {
            ' 0 ': ' o ',  # Zero might be letter O
            ' 1 ': ' l ',  # One might be letter l
            'rn': 'm',     # Common OCR mistake
            '|': 'l',      # Vertical line to letter l
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text
    
    def extract_text(self, image_path):
        """
        Extract text from image using multiple OCR strategies.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            dict: OCR results with extracted text and metadata
        """
        start_time = time.time()
        
        try:
            # Load and validate image
            image = Image.open(image_path)
            logger.info(f"Processing image: {image_path} (size: {image.size})")
            
            # Try multiple OCR approaches
            results = []
            
            # 1. Try TrOCR
            trocr_text, trocr_conf = self.extract_text_trocr(image)
            if trocr_text:
                results.append({
                    'method': 'TrOCR',
                    'text': trocr_text,
                    'confidence': trocr_conf,
                    'length': len(trocr_text)
                })
            
            # 2. Try EasyOCR (if available)
            easyocr_text, easyocr_conf = self.extract_text_easyocr(image)
            if easyocr_text:
                results.append({
                    'method': 'EasyOCR',
                    'text': easyocr_text,
                    'confidence': easyocr_conf,
                    'length': len(easyocr_text)
                })
            
            # Choose the best result
            if results:
                # Prioritize by a combination of confidence and text length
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