import cv2
import numpy as np
import logging
from typing import Tuple, Optional, List
from dataclasses import dataclass
import math

logger = logging.getLogger(__name__)

@dataclass
class DeskewConfig:
    min_angle: float = -10.0
    max_angle: float = 10.0
    angle_step: float = 0.1
    canny_threshold1: int = 50
    canny_threshold2: int = 150
    hough_threshold: int = 100
    min_line_length: int = 50
    max_line_gap: int = 10

class AdvancedDeskewTool:
    def __init__(self, config: DeskewConfig = None):
        self.config = config or DeskewConfig()
    
    def auto_deskew(self, image: np.ndarray) -> np.ndarray:
        """
        Auto deskew using multiple methods for best accuracy
        """
        try:
            # Method 1: Hough Line Transform (primary)
            angle1 = self._detect_angle_hough(image)
            
            # Method 2: Projection Profile Analysis (backup)
            angle2 = self._detect_angle_projection(image)
            
            # Method 3: Contour-based detection
            angle3 = self._detect_angle_contour(image)
            
            # Choose the most reliable angle
            final_angle = self._select_best_angle([angle1, angle2, angle3])
            
            if abs(final_angle) > 0.1:  # Only rotate if significant angle
                return self._rotate_image(image, final_angle)
            
            return image
            
        except Exception as e:
            logger.warning(f"Auto deskew failed: {e}, using original image")
            return image
    
    def _detect_angle_hough(self, image: np.ndarray) -> float:
        """
        Detect skew angle using Hough Line Transform
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply noise reduction
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Edge detection with adaptive thresholding
        edges = cv2.Canny(blur, self.config.canny_threshold1, 
                         self.config.canny_threshold2)
        
        # Dilate edges to connect broken lines
        kernel = np.ones((3, 3), np.uint8)
        edges = cv2.dilate(edges, kernel, iterations=1)
        
        # Detect lines using HoughLinesP
        lines = cv2.HoughLinesP(
            edges, 1, np.pi/180, threshold=self.config.hough_threshold,
            minLineLength=self.config.min_line_length, 
            maxLineGap=self.config.max_line_gap
        )
        
        if lines is None:
            return 0.0
        
        angles = []
        for line in lines:
            x1, y1, x2, y2 = line[0]
            angle = math.degrees(math.atan2(y2 - y1, x2 - x1))
            
            # Filter angles to consider only near-horizontal lines
            if abs(angle) < 45:  # Horizontal lines
                angles.append(angle)
        
        if not angles:
            return 0.0
        
        # Use median for robustness against outliers
        return np.median(angles)
    
    def _detect_angle_projection(self, image: np.ndarray) -> float:
        """
        Detect skew angle using projection profile analysis
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Binarize image
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        best_angle = 0.0
        best_variance = 0.0
        
        # Test different angles
        for angle in np.arange(self.config.min_angle, self.config.max_angle, self.config.angle_step):
            rotated = self._rotate_image(binary, angle)
            
            # Calculate horizontal projection
            projection = np.sum(rotated, axis=1)
            variance = np.var(projection)
            
            if variance > best_variance:
                best_variance = variance
                best_angle = angle
        
        return best_angle
    
    def _detect_angle_contour(self, image: np.ndarray) -> float:
        """
        Detect skew angle using contour analysis
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return 0.0
        
        # Find the largest contour (assumed to be paper boundary)
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Get minimum area rectangle
        rect = cv2.minAreaRect(largest_contour)
        angle = rect[2]
        
        # Adjust angle based on rectangle orientation
        if angle < -45:
            angle += 90
        elif angle > 45:
            angle -= 90
        
        return angle
    
    def _select_best_angle(self, angles: List[float]) -> float:
        """
        Select the most reliable angle from multiple detection methods
        """
        # Filter out None values and extreme outliers
        valid_angles = [angle for angle in angles if angle is not None and abs(angle) < 45]
        
        if not valid_angles:
            return 0.0
        
        # Use weighted average, giving more weight to consistent angles
        angle_counts = {}
        for angle in valid_angles:
            rounded = round(angle, 1)
            angle_counts[rounded] = angle_counts.get(rounded, 0) + 1
        
        # Find the most frequent angle
        if angle_counts:
            best_angle = max(angle_counts, key=angle_counts.get)
            return best_angle
        
        return np.median(valid_angles)
    
    def _rotate_image(self, image: np.ndarray, angle: float) -> np.ndarray:
        """
        Rotate image by specified angle with border replication
        """
        if abs(angle) < 0.1:
            return image
        
        (h, w) = image.shape[:2]
        center = (w // 2, h // 2)
        
        # Calculate rotation matrix
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        
        # Calculate new image dimensions
        cos = np.abs(M[0, 0])
        sin = np.abs(M[0, 1])
        
        new_w = int((h * sin) + (w * cos))
        new_h = int((h * cos) + (w * sin))
        
        # Adjust rotation matrix for new dimensions
        M[0, 2] += (new_w / 2) - center[0]
        M[1, 2] += (new_h / 2) - center[1]
        
        # Perform rotation with border replication
        rotated = cv2.warpAffine(
            image, M, (new_w, new_h),
            flags=cv2.INTER_CUBIC,
            borderMode=cv2.BORDER_REPLICATE
        )
        
        return rotated
    
    def manual_adjust(self, image: np.ndarray, angle: float) -> np.ndarray:
        """
        Manual rotation adjustment with preview capability
        """
        return self._rotate_image(image, angle)
    
    def estimate_skew_confidence(self, image: np.ndarray) -> float:
        """
        Estimate confidence in detected skew angle
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        # Calculate edge density
        edge_density = np.sum(edges > 0) / edges.size
        
        # Detect lines
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=50, 
                               minLineLength=30, maxLineGap=10)
        
        if lines is None:
            return 0.0
        
        # Calculate line consistency
        angles = []
        for line in lines:
            x1, y1, x2, y2 = line[0]
            angle = math.degrees(math.atan2(y2 - y1, x2 - x1))
            if abs(angle) < 45:
                angles.append(angle)
        
        if not angles:
            return 0.0
        
        # Confidence based on angle consistency and edge density
        angle_std = np.std(angles)
        consistency = 1.0 / (1.0 + angle_std)  # Higher std = lower confidence
        confidence = edge_density * consistency
        
        return min(confidence, 1.0)