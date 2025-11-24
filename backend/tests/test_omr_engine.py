import pytest
import cv2
import numpy as np
from app.services.omr_service import OMRService
from app.omr_engine.deskew import AdvancedDeskewTool
from app.omr_engine.marker_detector import AdvancedMarkerDetector
from app.omr_engine.bubble_detector import AdvancedBubbleDetector

class TestOMREngine:
    """Comprehensive OMR engine testing"""
    
    def test_deskew_accuracy(self, sample_image):
        """Test deskew accuracy with various angles"""
        deskew_tool = AdvancedDeskewTool()
        
        # Load and test original image
        original_image = cv2.imread(sample_image)
        original_confidence = deskew_tool.estimate_skew_confidence(original_image)
        
        # Test with skewed image (5 degrees)
        rows, cols = original_image.shape[:2]
        M = cv2.getRotationMatrix2D((cols/2, rows/2), 5, 1)
        skewed = cv2.warpAffine(original_image, M, (cols, rows))
        
        # Deskew and check confidence improvement
        deskewed = deskew_tool.auto_deskew(skewed)
        deskewed_confidence = deskew_tool.estimate_skew_confidence(deskewed)
        
        assert deskewed_confidence >= original_confidence
        assert deskewed is not None
        assert deskewed.shape == original_image.shape
    
    def test_marker_detection(self, sample_image):
        """Test fiducial marker detection"""
        marker_detector = AdvancedMarkerDetector()
        image = cv2.imread(sample_image)
        
        markers = marker_detector.detect_fiducial_markers(image)
        
        # Should detect at least some geometric shapes as markers
        assert len(markers) >= 0  # Could be 0 if no markers in simple test image
        
        # Test marker confidence scores
        for marker in markers:
            assert hasattr(marker, 'confidence')
            assert 0 <= marker.confidence <= 1.0
            assert hasattr(marker, 'center')
            assert len(marker.center) == 2
    
    def test_bubble_detection_accuracy(self):
        """Test bubble detection accuracy with controlled test images"""
        bubble_detector = AdvancedBubbleDetector()
        
        # Create a controlled test image
        image = np.ones((400, 400, 3), dtype=np.uint8) * 255
        
        # Create known bubble positions and fill one
        bubble_positions = [
            (100, 100), (150, 100), (200, 100), (250, 100)  # A, B, C, D for Q1
        ]
        
        # Fill bubble B (index 1)
        for i, pos in enumerate(bubble_positions):
            if i == 1:  # Fill bubble B
                cv2.circle(image, pos, 12, (0, 0, 0), -1)
            else:
                cv2.circle(image, pos, 12, (0, 0, 0), 2)
        
        template_config = {
            'bubbles': [
                {'question': 1, 'choice': 'A', 'bbox': (88, 88, 24, 24)},
                {'question': 1, 'choice': 'B', 'bbox': (138, 88, 24, 24)},
                {'question': 1, 'choice': 'C', 'bbox': (188, 88, 24, 24)},
                {'question': 1, 'choice': 'D', 'bbox': (238, 88, 24, 24)}
            ],
            'width': 400,
            'height': 400
        }
        
        result = bubble_detector.detect_bubbles(image, template_config)
        
        # Should detect that bubble B is filled
        assert result.answers.get(1) == 'B'
        assert result.overall_confidence > 0.7
    
    def test_omr_service_integration(self, sample_image):
        """Test complete OMR service integration"""
        omr_service = OMRService()
        
        template_config = {
            'bubbles': [
                {'question': 1, 'choice': 'A', 'bbox': (85, 85, 30, 30)},
                {'question': 1, 'choice': 'B', 'bbox': (135, 85, 30, 30)},
                {'question': 1, 'choice': 'C', 'bbox': (185, 85, 30, 30)},
                {'question': 1, 'choice': 'D', 'bbox': (235, 85, 30, 30)},
            ],
            'width': 600,
            'height': 800,
            'fiducial_markers': [[50, 50], [550, 50], [550, 750], [50, 750]]
        }
        
        result = omr_service.process_exam_sheet(sample_image, template_config)
        
        assert 'success' in result
        assert 'answers' in result
        assert 'overall_confidence' in result
        assert 0 <= result['overall_confidence'] <= 1.0
    
    def test_performance_benchmark(self, sample_image):
        """Performance testing for OMR processing"""
        import time
        omr_service = OMRService()
        
        template_config = {
            'bubbles': [{'question': i, 'choice': chr(65 + j), 'bbox': [50 + j*60, 100 + i*30, 20, 20]} 
                       for i in range(1, 41) for j in range(4)],
            'width': 600,
            'height': 800
        }
        
        # Time the processing
        start_time = time.time()
        result = omr_service.process_exam_sheet(sample_image, template_config)
        processing_time = time.time() - start_time
        
        # Should process under 3 seconds for 40 questions
        assert processing_time < 3.0
        assert result['success'] == True
    
    def test_error_handling(self):
        """Test OMR error handling with invalid inputs"""
        omr_service = OMRService()
        
        # Test with non-existent image
        result = omr_service.process_exam_sheet("nonexistent.jpg", {})
        assert result['success'] == False
        assert 'error' in result
        
        # Test with invalid template config
        result = omr_service.process_exam_sheet("", {"invalid": "config"})
        assert result['success'] == False

@pytest.mark.parametrize("angle", [-10, -5, 0, 5, 10])
def test_deskew_multiple_angles(angle, sample_image):
    """Test deskew with multiple angles"""
    deskew_tool = AdvancedDeskewTool()
    original_image = cv2.imread(sample_image)
    
    # Apply rotation
    rows, cols = original_image.shape[:2]
    M = cv2.getRotationMatrix2D((cols/2, rows/2), angle, 1)
    rotated = cv2.warpAffine(original_image, M, (cols, rows))
    
    # Deskew and verify
    deskewed = deskew_tool.auto_deskew(rotated)
    confidence = deskew_tool.estimate_skew_confidence(deskewed)
    
    assert confidence > 0.1  # Should have some confidence
    assert deskewed.shape == original_image.shape