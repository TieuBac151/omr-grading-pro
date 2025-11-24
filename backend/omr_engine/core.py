import cv2
import numpy as np
import logging
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import json

logger = logging.getLogger(__name__)

@dataclass
class OMRConfig:
    bubble_min_radius: int = 10
    bubble_max_radius: int = 30
    confidence_threshold: float = 0.7
    deskew_enabled: bool = True
    auto_crop: bool = True

class OMRProcessor:
    def __init__(self, config: OMRConfig = None):
        self.config = config or OMRConfig()
        self.detector = BubbleDetector(config)
        self.deskew = DeskewTool()
        self.validator = TemplateValidator()
    
    def process_image(self, image_path: str, template_config: Dict) -> Dict:
        """
        Process single image with OMR
        """
        try:
            # 1. Load and preprocess image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Cannot load image from {image_path}")
            
            # 2. Auto deskew
            if self.config.deskew_enabled:
                image = self.deskew.auto_deskew(image)
            
            # 3. Detect paper boundaries
            corners = self.detector.detect_paper_boundaries(image)
            if corners is not None:
                image = self.detector.four_point_transform(image, corners)
            
            # 4. Align with template using fiducial markers
            aligned_image = self.align_with_template(image, template_config)
            
            # 5. Detect and recognize bubbles
            results = self.detector.detect_bubbles(aligned_image, template_config)
            
            return {
                "success": True,
                "answers": results.answers,
                "confidence": results.confidence,
                "processed_image": aligned_image,
                "bubble_data": results.bubble_data
            }
            
        except Exception as e:
            logger.error(f"OMR processing failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "answers": {},
                "confidence": 0.0
            }
    
    def align_with_template(self, image: np.ndarray, template_config: Dict) -> np.ndarray:
        """
        Align image with template using fiducial markers
        """
        markers = self.detector.find_fiducial_markers(image)
        expected_markers = template_config.get('fiducial_markers', [])
        
        if len(markers) >= 4 and len(expected_markers) >= 4:
            # Perform perspective transform
            src_points = np.float32(markers[:4])
            dst_points = np.float32(expected_markers[:4])
            
            M = cv2.getPerspectiveTransform(src_points, dst_points)
            aligned = cv2.warpPerspective(
                image, M, 
                (template_config['width'], template_config['height'])
            )
            return aligned
        
        return image  # Return original if alignment fails