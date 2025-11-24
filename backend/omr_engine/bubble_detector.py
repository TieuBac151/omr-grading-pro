import cv2
import numpy as np
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class BubbleConfig:
    min_bubble_radius: int = 8
    max_bubble_radius: int = 25
    fill_threshold: float = 0.4
    adaptive_block_size: int = 15
    adaptive_c: int = 5
    morph_kernel_size: int = 2
    confidence_threshold: float = 0.6

@dataclass
class Bubble:
    question: int
    choice: str
    bbox: Tuple[int, int, int, int]  # x, y, w, h
    center: Tuple[float, float]
    fill_ratio: float
    is_filled: bool
    confidence: float

@dataclass
class BubbleDetectionResult:
    bubbles: List[Bubble]
    answers: Dict[int, str]  # question -> chosen answer
    overall_confidence: float
    processing_time: float

class AdvancedBubbleDetector:
    def __init__(self, config: BubbleConfig = None):
        self.config = config or BubbleConfig()
    
    def detect_bubbles(self, image: np.ndarray, template_config: Dict) -> BubbleDetectionResult:
        """
        Advanced bubble detection with multiple validation methods
        """
        import time
        start_time = time.time()
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Multi-stage preprocessing
        preprocessed = self._preprocess_image(gray)
        
        # Detect bubble regions
        bubble_regions = self._detect_bubble_regions(preprocessed, template_config)
        
        # Analyze each bubble
        bubbles = []
        for region in bubble_regions:
            bubble = self._analyze_bubble_region(preprocessed, region, template_config)
            if bubble:
                bubbles.append(bubble)
        
        # Determine answers
        answers = self._determine_answers(bubbles)
        
        # Calculate overall confidence
        overall_confidence = self._calculate_overall_confidence(bubbles)
        
        processing_time = time.time() - start_time
        
        return BubbleDetectionResult(
            bubbles=bubbles,
            answers=answers,
            overall_confidence=overall_confidence,
            processing_time=processing_time
        )
    
    def _preprocess_image(self, gray: np.ndarray) -> np.ndarray:
        """
        Advanced image preprocessing for bubble detection
        """
        # 1. Noise reduction with bilateral filter
        denoised = cv2.bilateralFilter(gray, 9, 75, 75)
        
        # 2. Contrast enhancement using CLAHE
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(denoised)
        
        # 3. Adaptive thresholding
        binary = cv2.adaptiveThreshold(
            enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV, self.config.adaptive_block_size, self.config.adaptive_c
        )
        
        # 4. Morphological operations to clean up
        kernel = np.ones((self.config.morph_kernel_size, self.config.morph_kernel_size), np.uint8)
        cleaned = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
        cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, kernel)
        
        return cleaned
    
    def _detect_bubble_regions(self, binary: np.ndarray, template_config: Dict) -> List[Dict]:
        """
        Detect potential bubble regions using template information
        """
        regions = []
        template_bubbles = template_config.get('bubbles', [])
        
        for bubble_config in template_bubbles:
            x, y, w, h = bubble_config['bbox']
            
            # Expand region slightly to capture entire bubble
            padding = 2
            x = max(0, x - padding)
            y = max(0, y - padding)
            w = min(binary.shape[1] - x, w + 2 * padding)
            h = min(binary.shape[0] - y, h + 2 * padding)
            
            regions.append({
                'question': bubble_config['question'],
                'choice': bubble_config['choice'],
                'bbox': (x, y, w, h),
                'expected_center': bubble_config.get('center', (x + w//2, y + h//2))
            })
        
        return regions
    
    def _analyze_bubble_region(self, binary: np.ndarray, region: Dict, template_config: Dict) -> Optional[Bubble]:
        """
        Analyze a single bubble region with multiple detection methods
        """
        x, y, w, h = region['bbox']
        roi = binary[y:y+h, x:x+w]
        
        if roi.size == 0:
            return None
        
        # Method 1: Fill ratio analysis
        fill_ratio1, confidence1 = self._analyze_fill_ratio(roi)
        
        # Method 2: Contour-based analysis
        fill_ratio2, confidence2 = self._analyze_contour(roi)
        
        # Method 3: Circle detection
        fill_ratio3, confidence3 = self._analyze_circle_detection(roi)
        
        # Combine results with confidence weighting
        fill_ratios = [fill_ratio1, fill_ratio2, fill_ratio3]
        confidences = [confidence1, confidence2, confidence3]
        
        # Weighted average
        total_confidence = sum(confidences)
        if total_confidence > 0:
            weighted_fill_ratio = sum(fr * c for fr, c in zip(fill_ratios, confidences)) / total_confidence
            overall_confidence = total_confidence / len(confidences)
        else:
            weighted_fill_ratio = fill_ratio1
            overall_confidence = confidence1
        
        # Determine if bubble is filled
        is_filled = weighted_fill_ratio > self.config.fill_threshold
        
        # Adjust confidence based on fill ratio proximity to threshold
        threshold_distance = abs(weighted_fill_ratio - self.config.fill_threshold)
        confidence_adjustment = 1.0 - (threshold_distance / 0.5)  # Normalize
        final_confidence = overall_confidence * max(0.5, confidence_adjustment)
        
        return Bubble(
            question=region['question'],
            choice=region['choice'],
            bbox=region['bbox'],
            center=region['expected_center'],
            fill_ratio=weighted_fill_ratio,
            is_filled=is_filled,
            confidence=final_confidence
        )
    
    def _analyze_fill_ratio(self, roi: np.ndarray) -> Tuple[float, float]:
        """
        Analyze bubble using simple fill ratio
        """
        total_pixels = roi.size
        if total_pixels == 0:
            return 0.0, 0.0
        
        filled_pixels = np.sum(roi > 0)
        fill_ratio = filled_pixels / total_pixels
        
        # Confidence based on image quality
        edge_strength = self._calculate_edge_strength(roi)
        confidence = min(edge_strength * 2, 1.0)
        
        return fill_ratio, confidence
    
    def _analyze_contour(self, roi: np.ndarray) -> Tuple[float, float]:
        """
        Analyze bubble using contour detection
        """
        # Find contours
        contours, _ = cv2.findContours(roi, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return 0.0, 0.0
        
        # Find largest contour (assumed to be the bubble)
        largest_contour = max(contours, key=cv2.contourArea)
        contour_area = cv2.contourArea(largest_contour)
        
        # Calculate bounding circle
        (x, y), radius = cv2.minEnclosingCircle(largest_contour)
        circle_area = np.pi * radius * radius
        
        if circle_area == 0:
            return 0.0, 0.0
        
        # Fill ratio based on contour area vs expected circle area
        fill_ratio = contour_area / circle_area
        
        # Calculate circularity
        perimeter = cv2.arcLength(largest_contour, True)
        if perimeter > 0:
            circularity = 4 * np.pi * contour_area / (perimeter * perimeter)
        else:
            circularity = 0
        
        confidence = min(circularity * 1.5, 1.0)
        
        return fill_ratio, confidence
    
    def _analyze_circle_detection(self, roi: np.ndarray) -> Tuple[float, float]:
        """
        Analyze bubble using circle detection
        """
        # Detect circles in the ROI
        circles = cv2.HoughCircles(
            roi, cv2.HOUGH_GRADIENT, dp=1, minDist=10,
            param1=50, param2=20,
            minRadius=self.config.min_bubble_radius,
            maxRadius=self.config.max_bubble_radius
        )
        
        if circles is None:
            return 0.0, 0.0
        
        # Take the most prominent circle
        circle = circles[0][0]
        x, y, radius = circle
        
        # Create mask for the detected circle
        mask = np.zeros(roi.shape, dtype=np.uint8)
        cv2.circle(mask, (int(x), int(y)), int(radius), 255, -1)
        
        # Calculate fill ratio within the circle
        circle_pixels = np.sum(mask > 0)
        if circle_pixels == 0:
            return 0.0, 0.0
        
        filled_in_circle = np.sum(cv2.bitwise_and(roi, roi, mask=mask) > 0)
        fill_ratio = filled_in_circle / circle_pixels
        
        # Confidence based on circle detection quality
        confidence = 0.8  # Base confidence for circle detection
        
        return fill_ratio, confidence
    
    def _calculate_edge_strength(self, image: np.ndarray) -> float:
        """
        Calculate edge strength in the image
        """
        edges = cv2.Canny(image, 50, 150)
        edge_density = np.sum(edges > 0) / edges.size
        return min(edge_density * 10, 1.0)
    
    def _determine_answers(self, bubbles: List[Bubble]) -> Dict[int, str]:
        """
        Determine final answers from bubble detection results
        """
        # Group bubbles by question
        question_bubbles = {}
        for bubble in bubbles:
            if bubble.question not in question_bubbles:
                question_bubbles[bubble.question] = []
            question_bubbles[bubble.question].append(bubble)
        
        answers = {}
        
        for question, q_bubbles in question_bubbles.items():
            # Filter by confidence
            confident_bubbles = [b for b in q_bubbles if b.confidence > self.config.confidence_threshold]
            
            if not confident_bubbles:
                continue
            
            # Find the bubble with highest fill ratio among confident detections
            filled_bubbles = [b for b in confident_bubbles if b.is_filled]
            
            if len(filled_bubbles) == 1:
                # Single filled bubble - this is the answer
                answers[question] = filled_bubbles[0].choice
            elif len(filled_bubbles) > 1:
                # Multiple filled bubbles - choose the one with highest fill ratio
                best_bubble = max(filled_bubbles, key=lambda x: x.fill_ratio)
                answers[question] = best_bubble.choice
            else:
                # No filled bubbles - check if we should mark as unanswered
                # Or choose the bubble with highest fill ratio (if above threshold)
                best_bubble = max(confident_bubbles, key=lambda x: x.fill_ratio)
                if best_bubble.fill_ratio > self.config.fill_threshold * 0.7:
                    answers[question] = best_bubble.choice
        
        return answers
    
    def _calculate_overall_confidence(self, bubbles: List[Bubble]) -> float:
        """
        Calculate overall confidence for the detection
        """
        if not bubbles:
            return 0.0
        
        # Average confidence of all bubbles
        avg_confidence = np.mean([b.confidence for b in bubbles])
        
        # Consider consistency within questions
        question_bubbles = {}
        for bubble in bubbles:
            if bubble.question not in question_bubbles:
                question_bubbles[bubble.question] = []
            question_bubbles[bubble.question].append(bubble)
        
        consistency_scores = []
        for question, q_bubbles in question_bubbles.items():
            if len(q_bubbles) > 1:
                # Check if only one bubble is filled (good) or multiple (bad)
                filled_count = sum(1 for b in q_bubbles if b.is_filled)
                if filled_count == 1:
                    consistency_scores.append(1.0)
                elif filled_count == 0:
                    consistency_scores.append(0.8)  # All empty is acceptable
                else:
                    consistency_scores.append(0.5)  # Multiple filled - ambiguous
            else:
                consistency_scores.append(0.7)  # Single bubble detection
        
        consistency = np.mean(consistency_scores) if consistency_scores else 0.7
        
        # Combine average confidence with consistency
        overall_confidence = (avg_confidence + consistency) / 2
        
        return min(overall_confidence, 1.0)