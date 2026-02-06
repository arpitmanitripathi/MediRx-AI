"""
OCR Processor using Pretrained TrOCR Model
==========================================

This module handles the OCR processing using Microsoft's pretrained TrOCR model.
No training is performed - only inference using the pretrained weights.

The TrOCR model is specifically designed for handwritten text recognition and
uses a Vision Transformer (ViT) for image encoding and a transformer decoder
for text generation.
"""

import torch
from transformers import TrOCRProcessor, VisionEncoderDecoderModel
from PIL import Image
import time
import logging
import numpy as np
import cv2

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HandwrittenOCRProcessor:
    """
    Handwritten OCR processor using pretrained TrOCR model.
    
    This class loads the pretrained Microsoft TrOCR model and provides
    methods for processing handwritten prescription images.
    
    NO TRAINING IS PERFORMED - This is pure inference using pretrained weights.
    """
    
    def __init__(self):
        """
        Initialize the OCR processor with pretrained TrOCR model.
        
        The model is downloaded from Hugging Face model hub on first run.
        Subsequent runs will use cached model files.
        """
        logger.info("Initializing TrOCR processor...")
        
        # Model configuration - using pretrained handwritten OCR model
        self.model_name = "microsoft/trocr-base-handwritten"
        
        # Check if CUDA is available for faster inference
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {self.device}")
        
        try:
            # Load pretrained processor and model (NO TRAINING)
            logger.info("Loading pretrained TrOCR model...")
            self.processor = TrOCRProcessor.from_pretrained(self.model_name)
            self.model = VisionEncoderDecoderModel.from_pretrained(self.model_name)
            
            # Move model to appropriate device
            self.model.to(self.device)
            self.model.eval()  # Set to evaluation mode for inference
            
            logger.info("TrOCR model loaded successfully!")
            
        except Exception as e:
            logger.error(f"Error loading TrOCR model: {str(e)}")
            raise
    
    def preprocess_image(self, image_path):
        """
        Preprocess the uploaded prescription image for better OCR results.
        
        Args:
            image_path (str): Path to the uploaded image
            
        Returns:
            PIL.Image: Preprocessed image ready for OCR
        """
        try:
            # Load image
            image = Image.open(image_path)
            original_size = image.size
            logger.info(f"Original image size: {original_size}")
            
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
                logger.info(f"Converted image from {image.mode} to RGB")
            
            # Convert to numpy array for opencv operations
            img_array = np.array(image)
            
            # Apply image enhancements for better OCR
            # 1. Convert to grayscale for better contrast detection
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            
            # 2. Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            enhanced = clahe.apply(gray)
            
            # 3. Apply slight Gaussian blur to smooth the image
            blurred = cv2.GaussianBlur(enhanced, (3, 3), 0)
            
            # 4. Apply adaptive thresholding to make text clearer
            binary = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                         cv2.THRESH_BINARY, 11, 2)
            
            # 5. Apply morphological operations to clean up the image
            kernel = np.ones((2,2), np.uint8)
            cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
            
            # Convert back to RGB (TrOCR expects RGB)
            cleaned_rgb = cv2.cvtColor(cleaned, cv2.COLOR_GRAY2RGB)
            
            # Convert back to PIL Image
            preprocessed_image = Image.fromarray(cleaned_rgb)
            
            # Resize if too small (TrOCR works better with reasonable size images)
            width, height = preprocessed_image.size
            if width < 200 or height < 100:
                new_width = max(400, width * 2)
                new_height = max(200, height * 2)
                preprocessed_image = preprocessed_image.resize((new_width, new_height), Image.LANCZOS)
                logger.info(f"Resized image from {(width, height)} to {(new_width, new_height)}")
            
            logger.info(f"Image preprocessing completed. Final size: {preprocessed_image.size}")
            return preprocessed_image
            
        except Exception as e:
            logger.error(f"Error preprocessing image: {str(e)}")
            # Return original image if preprocessing fails
            try:
                image = Image.open(image_path)
                if image.mode != 'RGB':
                    image = image.convert('RGB')
                return image
            except:
                raise
    
    def extract_text(self, image_path):
        """
        Extract text from handwritten prescription using pretrained TrOCR model.
        
        This method performs INFERENCE ONLY - no training or fine-tuning is done.
        
        Args:
            image_path (str): Path to the prescription image
            
        Returns:
            dict: Dictionary containing extracted text and metadata
        """
        start_time = time.time()
        
        try:
            logger.info(f"Starting text extraction for: {image_path}")
            
            # Preprocess image
            image = self.preprocess_image(image_path)
            logger.info("Image preprocessing completed")
            
            # Prepare image for the model using the processor
            logger.info("Processing image through TrOCR...")
            pixel_values = self.processor(images=image, return_tensors="pt").pixel_values
            pixel_values = pixel_values.to(self.device)
            logger.info(f"Image tensor shape: {pixel_values.shape}")
            
            # Generate text using pretrained model (INFERENCE ONLY)
            with torch.no_grad():  # No gradient computation needed for inference
                logger.info("Generating text with TrOCR model...")
                
                # Use more diverse generation parameters for better results
                generated_ids = self.model.generate(
                    pixel_values,
                    max_length=512,  # Increased max length
                    min_length=1,
                    num_beams=6,     # More beams for better search
                    early_stopping=True,
                    do_sample=True,  # Enable sampling
                    temperature=0.7, # Control randomness
                    pad_token_id=self.processor.tokenizer.eos_token_id
                )
                
                logger.info(f"Generated token IDs: {generated_ids[0][:20]}...")  # Log first 20 tokens
            
            # Decode the generated text
            extracted_text = self.processor.batch_decode(
                generated_ids, 
                skip_special_tokens=True,
                clean_up_tokenization_spaces=True
            )[0]
            
            # Post-process the extracted text
            extracted_text = self._postprocess_text(extracted_text)
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Prepare result
            result = {
                'success': True,
                'extracted_text': extracted_text.strip(),
                'processing_time': round(processing_time, 2),
                'model_used': self.model_name,
                'device_used': str(self.device),
                'inference_mode': True,  # Emphasize this is inference, not training
                'confidence': self._calculate_confidence(generated_ids),
                'text_length': len(extracted_text.strip()),
                'preprocessing_applied': True
            }
            
            logger.info(f"Text extraction completed in {processing_time:.2f}s")
            logger.info(f"Extracted text ({len(extracted_text)} chars): '{extracted_text[:100]}{'...' if len(extracted_text) > 100 else ''}'")
            
            return result
            
        except Exception as e:
            logger.error(f"Error extracting text: {str(e)}")
            logger.error(f"Error type: {type(e).__name__}")
            return {
                'success': False,
                'error': str(e),
                'processing_time': time.time() - start_time,
                'model_used': self.model_name
            }
    
    def _postprocess_text(self, text):
        """
        Post-process extracted text to clean it up.
        
        Args:
            text (str): Raw extracted text
            
        Returns:
            str: Cleaned text
        """
        if not text:
            return ""
        
        # Remove extra whitespace
        cleaned = ' '.join(text.split())
        
        # Remove common OCR artifacts
        cleaned = cleaned.replace('|', 'I')
        cleaned = cleaned.replace('0', 'O') if len(cleaned) < 10 else cleaned
        
        # Fix common character misrecognitions in medical context
        replacements = {
            ' mg ': 'mg ',
            ' Mg ': 'mg ',
            ' ML ': 'ml ',
            ' ml ': 'ml ',
            'Dr .': 'Dr.',
            'Dr,': 'Dr.',
        }
        
        for old, new in replacements.items():
            cleaned = cleaned.replace(old, new)
        
        return cleaned.strip()
    
    def _calculate_confidence(self, generated_ids):
        """
        Calculate a simple confidence score based on token generation.
        
        Args:
            generated_ids: Generated token IDs from the model
            
        Returns:
            float: Confidence score between 0 and 1
        """
        try:
            # Simple confidence calculation based on sequence length and special tokens
            sequence_length = generated_ids.shape[1]
            
            # Longer sequences generally indicate more confident predictions
            # This is a simplified confidence metric
            confidence = min(0.95, 0.6 + (sequence_length * 0.02))
            
            return round(confidence, 2)
            
        except:
            return 0.8  # Default confidence
    
    def get_model_info(self):
        """
        Get information about the loaded model.
        
        Returns:
            dict: Model information
        """
        return {
            'model_name': self.model_name,
            'model_type': 'Pretrained Transformer-based OCR',
            'training_required': False,
            'inference_only': True,
            'specialized_for': 'Handwritten text recognition',
            'device': str(self.device),
            'framework': 'PyTorch + Hugging Face Transformers'
        }