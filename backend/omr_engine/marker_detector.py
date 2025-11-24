import cv2
import numpy as np
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class MarkerConfig:
    min_marker_area: int = 100
    max_marker_area: int = 5000
    aspect_ratio_range: Tuple[float, float] = (0.8, 1.2)
    solidity_threshold: float = 0.9
    aruco_dict_type: int = cv2.aruco.DICT_4X4_50
    contour_approximation: int = cv2.CHAIN_APPROX_SIMPLE

@dataclass
class FiducialMarker:
    id: Optional[int]
    center: Tuple[float, float]
    corners: np.ndarray
    type: str  # 'aruco', 'circle', 'rectangle'
    confidence: float

class AdvancedMarkerDetector:
    def __init__(self, config: MarkerConfig = None):
        self.config = config or MarkerConfig()
        self.aruco_dict = cv2.aruco.getPredefinedDictionary(self.config.aruco_dict_type)
        self.aruco_params = cv2.aruco.DetectorParameters()
    
    def detect_fiducial_markers(self, image: np.ndarray) -> List[FiducialMarker]:
        """
        Detect multiple types of fiducial markers with high accuracy
        """
        markers = []
        
        # Method 1: Aruco Markers (most reliable)
        aruco_markers = self._detect_aruco_markers(image)
        markers.extend(aruco_markers)
        
        # Method 2: Geometric shapes (circles, squares)
        geometric_markers = self._detect_geometric_markers(image)
        markers.extend(geometric_markers)
        
        # Method 3: Custom template matching
        template_markers = self._detect_template_markers(image)
        markers.extend(template_markers)
        
        # Sort by confidence and remove duplicates
        markers = self._filter_duplicate_markers(markers)
        markers.sort(key=lambda x: x.confidence, reverse=True)
        
        return markers[:4]  # Return top 4 most confident markers
    
    def _detect_aruco_markers(self, image: np.ndarray) -> List[FiducialMarker]:
        """
        Detect Aruco markers with sub-pixel accuracy
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Detect markers
        corners, ids, _ = cv2.aruco.detectMarkers(
            gray, self.aruco_dict, parameters=self.aruco_params
        )
        
        markers = []
        if ids is not None:
            for i, marker_id in enumerate(ids):
                corner_points = corners[i][0]
                
                # Calculate center with sub-pixel accuracy
                center = np.mean(corner_points, axis=0)
                
                # Refine corner locations
                winSize = (5, 5)
                zeroZone = (-1, -1)
                criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.001)
                refined_corners = cv2.cornerSubPix(
                    gray, corner_points.astype(np.float32), 
                    winSize, zeroZone, criteria
                )
                
                marker = FiducialMarker(
                    id=int(marker_id[0]),
                    center=(float(center[0]), float(center[1])),
                    corners=refined_corners,
                    type='aruco',
                    confidence=0.95  # High confidence for Aruco
                )
                markers.append(marker)
        
        return markers
    
    def _detect_geometric_markers(self, image: np.ndarray) -> List[FiducialMarker]:
        """
        Detect geometric shapes (circles, squares) as fiducial markers
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply bilateral filter to reduce noise while preserving edges
        filtered = cv2.bilateralFilter(gray, 9, 75, 75)
        
        markers = []
        
        # Detect circles
        circles = self._detect_circles(filtered)
        markers.extend(circles)
        
        # Detect squares/rectangles
        squares = self._detect_squares(filtered)
        markers.extend(squares)
        
        return markers
    
    def _detect_circles(self, gray: np.ndarray) -> List[FiducialMarker]:
        """
        Detect circles using HoughCircles with adaptive parameters
        """
        # Apply adaptive thresholding
        binary = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY_INV, 11, 2
        )
        
        # Remove small noise
        kernel = np.ones((3, 3), np.uint8)
        binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
        
        # Detect circles with multiple parameter sets for robustness
        circles_list = []
        
        # Try different parameter combinations
        param_sets = [
            {'dp': 1, 'minDist': 30, 'param1': 50, 'param2': 30, 'minRadius': 10, 'maxRadius': 30},
            {'dp': 1, 'minDist': 50, 'param1': 100, 'param2': 40, 'minRadius': 8, 'maxRadius': 40},
            {'dp': 1.2, 'minDist': 40, 'param1': 80, 'param2': 35, 'minRadius': 12, 'maxRadius': 35}
        ]
        
        for params in param_sets:
            circles = cv2.HoughCircles(
                binary, cv2.HOUGH_GRADIENT,
                dp=params['dp'],
                minDist=params['minDist'],
                param1=params['param1'],
                param2=params['param2'],
                minRadius=params['minRadius'],
                maxRadius=params['maxRadius']
            )
            
            if circles is not None:
                circles_list.extend(circles[0])
        
        markers = []
        for circle in circles_list:
            x, y, radius = circle
            confidence = self._calculate_circle_confidence(gray, (x, y), radius)
            
            if confidence > 0.7:
                # Create corner points for perspective transform
                corners = np.array([
                    [x - radius, y - radius],
                    [x + radius, y - radius],
                    [x + radius, y + radius],
                    [x - radius, y + radius]
                ], dtype=np.float32)
                
                marker = FiducialMarker(
                    id=None,
                    center=(float(x), float(y)),
                    corners=corners,
                    type='circle',
                    confidence=confidence
                )
                markers.append(marker)
        
        return markers
    
    def _detect_squares(self, gray: np.ndarray) -> List[FiducialMarker]:
        """
        Detect squares and rectangles using contour analysis
        """
        # Apply Canny edge detection
        edges = cv2.Canny(gray, 50, 150)
        
        # Dilate to close gaps
        kernel = np.ones((3, 3), np.uint8)
        edges = cv2.dilate(edges, kernel, iterations=1)
        
        # Find contours
        contours, _ = cv2.findContours(
            edges, cv2.RETR_LIST, self.config.contour_approximation
        )
        
        markers = []
        for contour in contours:
            # Approximate contour
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)
            
            # Check if it's a quadrilateral
            if len(approx) == 4:
                area = cv2.contourArea(approx)
                perimeter = cv2.arcLength(approx, True)
                
                # Check area constraints
                if not (self.config.min_marker_area <= area <= self.config.max_marker_area):
                    continue
                
                # Check aspect ratio
                rect = cv2.minAreaRect(approx)
                width, height = rect[1]
                if width == 0 or height == 0:
                    continue
                
                aspect_ratio = max(width, height) / min(width, height)
                if not (self.config.aspect_ratio_range[0] <= aspect_ratio <= self.config.aspect_ratio_range[1]):
                    continue
                
                # Check solidity (convexity)
                hull = cv2.convexHull(approx)
                hull_area = cv2.contourArea(hull)
                if hull_area == 0:
                    continue
                
                solidity = area / hull_area
                if solidity < self.config.solidity_threshold:
                    continue
                
                # Calculate confidence
                confidence = self._calculate_square_confidence(approx, gray)
                
                if confidence > 0.6:
                    center = np.mean(approx, axis=0)[0]
                    
                    marker = FiducialMarker(
                        id=None,
                        center=(float(center[0]), float(center[1])),
                        corners=approx.astype(np.float32),
                        type='rectangle',
                        confidence=confidence
                    )
                    markers.append(marker)
        
        return markers
    
    def _detect_template_markers(self, image: np.ndarray) -> List[FiducialMarker]:
        """
        Detect markers using template matching (for custom markers)
        """
        # This can be extended with custom template images
        # For now, return empty list - can be implemented based on specific needs
        return []
    
    def _calculate_circle_confidence(self, gray: np.ndarray, center: Tuple[float, float], radius: float) -> float:
        """
        Calculate confidence for circle detection
        """
        x, y = int(center[0]), int(center[1])
        r = int(radius)
        
        # Create mask for the circle
        mask = np.zeros(gray.shape, dtype=np.uint8)
        cv2.circle(mask, (x, y), r, 255, -1)
        
        # Calculate edge strength along circle perimeter
        edges = cv2.Canny(gray, 50, 150)
        circle_edges = cv2.bitwise_and(edges, edges, mask=mask)
        
        # Calculate edge density in the circle area
        edge_density = np.sum(circle_edges > 0) / (2 * np.pi * r) if r > 0 else 0
        
        # Calculate circularity using Hu moments
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            contour = contours[0]
            area = cv2.contourArea(contour)
            perimeter = cv2.arcLength(contour, True)
            
            if perimeter > 0:
                circularity = 4 * np.pi * area / (perimeter * perimeter)
            else:
                circularity = 0
        else:
            circularity = 0
        
        confidence = (edge_density + circularity) / 2
        return min(confidence, 1.0)
    
    def _calculate_square_confidence(self, corners: np.ndarray, gray: np.ndarray) -> float:
        """
        Calculate confidence for square detection
        """
        # Check angle accuracy (should be close to 90 degrees)
        angles = []
        for i in range(4):
            p1 = corners[i][0]
            p2 = corners[(i + 1) % 4][0]
            p3 = corners[(i + 2) % 4][0]
            
            v1 = p1 - p2
            v2 = p3 - p2
            
            if np.linalg.norm(v1) == 0 or np.linalg.norm(v2) == 0:
                continue
            
            cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
            angle = np.degrees(np.arccos(np.clip(cos_angle, -1, 1)))
            angles.append(angle)
        
        if not angles:
            return 0.0
        
        # Calculate angle deviation from 90 degrees
        angle_errors = [abs(angle - 90) for angle in angles]
        angle_confidence = 1.0 - (np.mean(angle_errors) / 90)
        
        # Check edge strength
        mask = np.zeros(gray.shape, dtype=np.uint8)
        cv2.fillPoly(mask, [corners.astype(np.int32)], 255)
        
        edges = cv2.Canny(gray, 50, 150)
        square_edges = cv2.bitwise_and(edges, edges, mask=mask)
        edge_confidence = np.sum(square_edges > 0) / cv2.arcLength(corners, True)
        
        final_confidence = (angle_confidence + edge_confidence) / 2
        return min(final_confidence, 1.0)
    
    def _filter_duplicate_markers(self, markers: List[FiducialMarker], distance_threshold: float = 20.0) -> List[FiducialMarker]:
        """
        Remove duplicate markers that are too close to each other
        """
        filtered = []
        
        for marker in markers:
            is_duplicate = False
            
            for existing in filtered:
                distance = np.linalg.norm(
                    np.array(marker.center) - np.array(existing.center)
                )
                
                if distance < distance_threshold:
                    # Keep the marker with higher confidence
                    if marker.confidence > existing.confidence:
                        filtered.remove(existing)
                        filtered.append(marker)
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                filtered.append(marker)
        
        return filtered
    
    def estimate_perspective_transform(self, markers: List[FiducialMarker], 
                                     template_markers: List[Tuple[float, float]]) -> Optional[np.ndarray]:
        """
        Estimate perspective transform from detected markers to template markers
        """
        if len(markers) < 4 or len(template_markers) < 4:
            return None
        
        # Sort markers by confidence and take top 4
        sorted_markers = sorted(markers, key=lambda x: x.confidence, reverse=True)[:4]
        
        src_points = np.float32([marker.center for marker in sorted_markers])
        dst_points = np.float32(template_markers[:4])
        
        try:
            # Calculate homography matrix
            M, mask = cv2.findHomography(src_points, dst_points, cv2.RANSAC, 5.0)
            return M
        except Exception as e:
            logger.warning(f"Perspective transform estimation failed: {e}")
            return None