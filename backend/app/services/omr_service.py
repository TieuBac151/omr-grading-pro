import cv2
import numpy as np
from typing import Dict, List, Optional
import logging
from ..omr_engine import (
    AdvancedDeskewTool, AdvancedMarkerDetector, AdvancedBubbleDetector,
    DeskewConfig, MarkerConfig, BubbleConfig
)
from ..core.error_handlers import ImageProcessingException, TemplateValidationException

logger = logging.getLogger(__name__)

class OMRService:
    def __init__(self):
        self.deskew_tool = AdvancedDeskewTool()
        self.marker_detector = AdvancedMarkerDetector()
        self.bubble_detector = AdvancedBubbleDetector()
    
    def process_exam_sheet(self, image_path: str, template_config: Dict) -> Dict:
        """
        Complete OMR processing pipeline with comprehensive error handling
        """
        try:
            logger.info(f"Starting OMR processing for image: {image_path}")
            
            # 1. Load image
            image = cv2.imread(image_path)
            if image is None:
                raise ImageProcessingException(
                    message="Không thể đọc file ảnh",
                    error_code="IMAGE_LOAD_ERROR",
                    details={"image_path": image_path}
                )
            
            logger.info(f"Image loaded successfully: {image.shape}")
            
            # 2. Auto deskew
            deskewed_image = self.deskew_tool.auto_deskew(image)
            deskew_confidence = self.deskew_tool.estimate_skew_confidence(deskewed_image)
            
            logger.info(f"Deskew completed with confidence: {deskew_confidence:.3f}")
            
            # 3. Detect fiducial markers
            markers = self.marker_detector.detect_fiducial_markers(deskewed_image)
            logger.info(f"Detected {len(markers)} fiducial markers")
            
            # 4. Align with template if markers found
            aligned_image = self._align_with_template(deskewed_image, markers, template_config)
            
            # 5. Detect and analyze bubbles
            bubble_result = self.bubble_detector.detect_bubbles(aligned_image, template_config)
            
            logger.info(
                f"Bubble detection completed: {len(bubble_result.answers)} answers, "
                f"confidence: {bubble_result.overall_confidence:.3f}"
            )
            
            return {
                "success": True,
                "deskew_confidence": deskew_confidence,
                "markers_detected": len(markers),
                "answers": bubble_result.answers,
                "bubble_data": [{
                    "question": b.question,
                    "choice": b.choice,
                    "fill_ratio": b.fill_ratio,
                    "filled": b.is_filled,
                    "confidence": b.confidence
                } for b in bubble_result.bubbles],
                "overall_confidence": bubble_result.overall_confidence,
                "processing_time": bubble_result.processing_time,
                "image_quality": self._assess_image_quality(aligned_image)
            }
            
        except ImageProcessingException:
            # Re-raise known exceptions
            raise
        except Exception as e:
            logger.error(f"OMR processing failed: {str(e)}", exc_info=True)
            raise ImageProcessingException(
                message="Lỗi xử lý ảnh OMR",
                error_code="OMR_PROCESSING_ERROR",
                details={"original_error": str(e)}
            )
    
    def _align_with_template(self, image: np.ndarray, markers: List, 
                           template_config: Dict) -> np.ndarray:
        """
        Align image with template using detected markers with error handling
        """
        try:
            template_markers = template_config.get('fiducial_markers', [])
            
            if len(markers) >= 4 and len(template_markers) >= 4:
                # Estimate perspective transform
                M = self.marker_detector.estimate_perspective_transform(markers, template_markers)
                
                if M is not None:
                    # Apply perspective transform
                    aligned = cv2.warpPerspective(
                        image, M, 
                        (template_config['width'], template_config['height']),
                        flags=cv2.INTER_CUBIC,
                        borderMode=cv2.BORDER_REPLICATE
                    )
                    logger.info("Image aligned with template using perspective transform")
                    return aligned
            
            logger.info("Using original image (template alignment not possible)")
            return image
            
        except Exception as e:
            logger.warning(f"Template alignment failed: {e}")
            return image  # Fallback to original image
    
    def _assess_image_quality(self, image: np.ndarray) -> Dict:
        """
        Assess overall image quality for OMR processing with error handling
        """
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Calculate sharpness (variance of Laplacian)
            sharpness = cv2.Laplacian(gray, cv2.CV_64F).var()
            
            # Calculate contrast
            contrast = gray.std()
            
            # Calculate brightness
            brightness = gray.mean()
            
            # Overall quality score
            quality_score = min(sharpness / 1000 + contrast / 50 + (1 - abs(brightness - 127) / 127), 1.0)
            
            quality_level = (
                "excellent" if quality_score > 0.8 else
                "good" if quality_score > 0.6 else
                "fair" if quality_score > 0.4 else "poor"
            )
            
            return {
                "sharpness": sharpness,
                "contrast": contrast,
                "brightness": brightness,
                "quality_score": quality_score,
                "quality_level": quality_level
            }
            
        except Exception as e:
            logger.warning(f"Image quality assessment failed: {e}")
            return {
                "sharpness": 0,
                "contrast": 0,
                "brightness": 0,
                "quality_score": 0,
                "quality_level": "unknown"
            }