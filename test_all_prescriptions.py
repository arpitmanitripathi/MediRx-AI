#!/usr/bin/env python3
"""
Comprehensive OCR Test Suite
============================

Tests the prescription OCR system with all available test images.
Provides detailed analysis and comparison of OCR performance across
different prescription types and formats.

Usage:
    python test_all_prescriptions.py

Requirements:
    - OCR server running on http://localhost:5000
    - Test images in test_images/ directory
"""

import requests
import os
import time
import json
from pathlib import Path

class PrescriptionOCRTester:
    """Comprehensive OCR testing suite"""
    
    def __init__(self, api_url="http://localhost:5000/api/ocr", images_dir="test_images"):
        self.api_url = api_url
        self.images_dir = Path(images_dir)
        self.results = []
        
    def check_api_health(self):
        """Check if OCR API is available"""
        try:
            health_response = requests.get("http://localhost:5000/api/health", timeout=5)
            if health_response.status_code == 200:
                info = health_response.json()
                print(f"✅ OCR API is healthy")
                print(f"   App: {info.get('app_name', 'Unknown')}")
                print(f"   Version: {info.get('version', 'Unknown')}")
                print(f"   Status: {info.get('status', 'Unknown')}")
                return True
        except:
            pass
        
        print("❌ OCR API is not available at http://localhost:5000")
        print("   Please start the server with: python run.py or python backend/app.py")
        return False
    
    def get_test_images(self):
        """Get all test images with their categories"""
        if not self.images_dir.exists():
            print(f"❌ Test images directory '{self.images_dir}' not found")
            return []
        
        images = []
        image_files = list(self.images_dir.glob("*.png")) + list(self.images_dir.glob("*.jpg"))
        
        for image_path in sorted(image_files):
            # Categorize based on filename
            category = self.categorize_image(image_path.name)
            images.append({
                'path': image_path,
                'name': image_path.name,
                'category': category
            })
        
        return images
    
    def categorize_image(self, filename):
        """Categorize image based on filename"""
        filename_lower = filename.lower()
        
        if 'emergency' in filename_lower or 'urgent' in filename_lower:
            return "Emergency/Urgent"
        elif 'pediatric' in filename_lower or 'child' in filename_lower:
            return "Pediatric"
        elif 'chronic' in filename_lower or 'diabetes' in filename_lower:
            return "Chronic Care"
        elif 'handwritten' in filename_lower:
            return "Handwritten"
        elif 'psychiatric' in filename_lower or 'specialty' in filename_lower:
            return "Specialty"
        elif 'clear' in filename_lower:
            return "Clear Text"
        elif 'complex' in filename_lower or 'detailed' in filename_lower:
            return "Complex Layout"
        elif 'mixed' in filename_lower:
            return "Mixed Format"
        else:
            return "General"
    
    def test_image(self, image_info):
        """Test OCR on a single image"""
        image_path = image_info['path']
        
        print(f"\n📸 Testing: {image_info['name']}")
        print(f"   Category: {image_info['category']}")
        print("-" * 50)
        
        try:
            with open(image_path, 'rb') as f:
                files = {'image': f}
                start_time = time.time()
                
                print("   📤 Sending request...")
                response = requests.post(self.api_url, files=files, timeout=120)
                
                request_time = time.time() - start_time
                
                if response.status_code == 200:
                    result = response.json()
                    
                    extracted_text = result.get('extracted_text', '')
                    confidence = result.get('confidence', 0)
                    processing_time = result.get('processing_time', request_time)
                    method_used = result.get('method_used', 'Unknown')
                    
                    # Calculate metrics
                    text_length = len(extracted_text)
                    words_count = len(extracted_text.split()) if extracted_text else 0
                    
                    print(f"   ✅ SUCCESS!")
                    print(f"   📝 Text Length: {text_length} characters")
                    print(f"   📊 Word Count: {words_count} words")
                    print(f"   🎯 Confidence: {confidence:.2f}")
                    print(f"   ⏱️  Processing: {processing_time:.2f}s")
                    print(f"   🤖 Method: {method_used}")
                    
                    # Preview extracted text (first 100 chars)
                    preview = extracted_text[:100] + "..." if len(extracted_text) > 100 else extracted_text
                    print(f"   💭 Preview: '{preview}'")
                    
                    return {
                        'image': image_info['name'],
                        'category': image_info['category'],
                        'success': True,
                        'text': extracted_text,
                        'text_length': text_length,
                        'word_count': words_count,
                        'confidence': confidence,
                        'processing_time': processing_time,
                        'method_used': method_used,
                        'request_time': request_time
                    }
                    
                else:
                    print(f"   ❌ FAILED: HTTP {response.status_code}")
                    print(f"   📄 Error: {response.text[:100]}")
                    
                    return {
                        'image': image_info['name'],
                        'category': image_info['category'],
                        'success': False,
                        'error': f"HTTP {response.status_code}",
                        'error_details': response.text[:200]
                    }
                    
        except requests.exceptions.Timeout:
            print("   ❌ TIMEOUT: Request took too long")
            return {
                'image': image_info['name'],
                'category': image_info['category'],
                'success': False,
                'error': 'Timeout'
            }
            
        except Exception as e:
            print(f"   ❌ ERROR: {str(e)}")
            return {
                'image': image_info['name'],
                'category': image_info['category'],
                'success': False,
                'error': str(e)
            }
    
    def run_comprehensive_test(self):
        """Run comprehensive OCR testing on all images"""
        print("🔬 COMPREHENSIVE PRESCRIPTION OCR TEST SUITE")
        print("=" * 55)
        
        # Check API health
        if not self.check_api_health():
            return False
        
        # Get test images
        test_images = self.get_test_images()
        if not test_images:
            print("❌ No test images found")
            return False
        
        print(f"\n📋 Found {len(test_images)} test images")
        
        # Test each image
        for i, image_info in enumerate(test_images, 1):
            print(f"\n[{i}/{len(test_images)}]", end="")
            result = self.test_image(image_info)
            self.results.append(result)
            
            # Small delay between tests
            time.sleep(1)
        
        # Generate summary report
        self.generate_summary_report()
        
        return True
    
    def generate_summary_report(self):
        """Generate comprehensive test summary"""
        print("\n" + "=" * 55)
        print("📊 COMPREHENSIVE TEST SUMMARY")
        print("=" * 55)
        
        successful_results = [r for r in self.results if r['success']]
        failed_results = [r for r in self.results if not r['success']]
        
        # Overall stats
        total_tests = len(self.results)
        success_count = len(successful_results)
        failure_count = len(failed_results)
        success_rate = (success_count / total_tests * 100) if total_tests > 0 else 0
        
        print(f"\n🎯 OVERALL PERFORMANCE:")
        print(f"   Total Tests: {total_tests}")
        print(f"   Successful: {success_count}")
        print(f"   Failed: {failure_count}")
        print(f"   Success Rate: {success_rate:.1f}%")
        
        if successful_results:
            # Performance metrics
            avg_confidence = sum(r['confidence'] for r in successful_results) / len(successful_results)
            avg_processing_time = sum(r['processing_time'] for r in successful_results) / len(successful_results)
            total_characters = sum(r['text_length'] for r in successful_results)
            total_words = sum(r['word_count'] for r in successful_results)
            
            print(f"\n📈 PERFORMANCE METRICS:")
            print(f"   Average Confidence: {avg_confidence:.2f}")
            print(f"   Average Processing Time: {avg_processing_time:.2f}s")
            print(f"   Total Characters Extracted: {total_characters:,}")
            print(f"   Total Words Extracted: {total_words:,}")
            
            # Category performance
            categories = {}
            for result in successful_results:
                cat = result['category']
                if cat not in categories:
                    categories[cat] = []
                categories[cat].append(result)
            
            print(f"\n📋 PERFORMANCE BY CATEGORY:")
            for category, results in categories.items():
                avg_conf = sum(r['confidence'] for r in results) / len(results)
                avg_length = sum(r['text_length'] for r in results) / len(results)
                print(f"   {category}: {len(results)} images, avg confidence {avg_conf:.2f}, avg length {avg_length:.0f} chars")
            
            # Top performers
            print(f"\n🏆 TOP PERFORMERS (by text length):")
            top_results = sorted(successful_results, key=lambda x: x['text_length'], reverse=True)[:3]
            for i, result in enumerate(top_results, 1):
                print(f"   {i}. {result['image']}: {result['text_length']} chars (confidence: {result['confidence']:.2f})")
            
            # Method usage
            methods = {}
            for result in successful_results:
                method = result.get('method_used', 'Unknown')
                methods[method] = methods.get(method, 0) + 1
            
            print(f"\n🤖 OCR METHODS USED:")
            for method, count in methods.items():
                print(f"   {method}: {count} times")
        
        # Failure analysis
        if failed_results:
            print(f"\n❌ FAILURE ANALYSIS:")
            error_types = {}
            for result in failed_results:
                error = result.get('error', 'Unknown')
                error_types[error] = error_types.get(error, 0) + 1
            
            for error, count in error_types.items():
                print(f"   {error}: {count} images")
        
        # Save detailed results
        self.save_results_to_file()
        
        print(f"\n🌐 WEB INTERFACE: http://localhost:5000")
        print(f"📁 Test Images: {self.images_dir}")
        print(f"📊 Detailed Results: test_results.json")
    
    def save_results_to_file(self):
        """Save detailed results to JSON file"""
        results_file = "test_results.json"
        
        report = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'total_tests': len(self.results),
            'successful_tests': len([r for r in self.results if r['success']]),
            'failed_tests': len([r for r in self.results if not r['success']]),
            'results': self.results
        }
        
        try:
            with open(results_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            print(f"💾 Detailed results saved to: {results_file}")
        except Exception as e:
            print(f"⚠️  Could not save results to file: {e}")

def main():
    """Main test execution"""
    # Create tester instance
    tester = PrescriptionOCRTester()
    
    # Run comprehensive test
    success = tester.run_comprehensive_test()
    
    if success:
        print(f"\n✅ Test suite completed successfully!")
    else:
        print(f"\n❌ Test suite failed to complete.")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())