"""Staff line detection and classification"""
import cv2
import numpy as np
from typing import List, Dict, Any
from ..utils.logger import setup_logger

logger = setup_logger(__name__)


class StaffDetector:
    """Detect and classify musical staves"""
    
    def __init__(self):
        self.min_staff_height = 50
        self.max_staff_height = 200
    
    def detect(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Detect staves in the image
        
        Args:
            image: Page image as numpy array
            
        Returns:
            List of staff information dictionaries
        """
        staves = []
        
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            
            # Apply binary threshold
            _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
            
            # Detect horizontal lines (staff lines)
            horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (40, 1))
            detect_horizontal = cv2.morphologyEx(binary, cv2.MORPH_OPEN, horizontal_kernel, iterations=2)
            
            # Find contours
            contours, _ = cv2.findContours(detect_horizontal, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Group lines into staves (5 lines per staff)
            staff_lines = []
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                if w > image.shape[1] * 0.5:  # Line spans at least 50% of width
                    staff_lines.append({'y': y, 'x': x, 'w': w, 'h': h})
            
            # Sort by y position
            staff_lines.sort(key=lambda l: l['y'])
            
            # Group into staves
            i = 0
            while i < len(staff_lines) - 4:
                # Check if next 5 lines form a staff
                group = staff_lines[i:i+5]
                y_positions = [line['y'] for line in group]
                
                # Check if lines are evenly spaced
                if self._is_valid_staff(y_positions):
                    staff_top = y_positions[0]
                    staff_bottom = y_positions[-1]
                    staff_height = staff_bottom - staff_top
                    
                    # Detect clef type
                    clef_type = self._detect_clef(image, staff_top, staff_bottom)
                    
                    # Detect if it's part of a grand staff
                    is_grand_staff = self._is_grand_staff(staff_lines, i)
                    
                    staves.append({
                        'top': staff_top,
                        'bottom': staff_bottom,
                        'height': staff_height,
                        'lines': y_positions,
                        'clef': clef_type,
                        'is_grand_staff': is_grand_staff,
                        'line_spacing': (staff_bottom - staff_top) / 4
                    })
                    
                    i += 5
                else:
                    i += 1
            
            logger.info(f"Detected {len(staves)} staves")
            
        except Exception as e:
            logger.error(f"Error detecting staves: {str(e)}")
            raise
        
        return staves
    
    def _is_valid_staff(self, y_positions: List[int]) -> bool:
        """Check if 5 lines form a valid staff"""
        if len(y_positions) != 5:
            return False
        
        # Calculate spacing between lines
        spacings = [y_positions[i+1] - y_positions[i] for i in range(4)]
        avg_spacing = sum(spacings) / len(spacings)
        
        # Check if spacing is consistent (within 20% tolerance)
        for spacing in spacings:
            if abs(spacing - avg_spacing) > avg_spacing * 0.2:
                return False
        
        return True
    
    def _detect_clef(self, image: np.ndarray, staff_top: int, staff_bottom: int) -> str:
        """
        Detect clef type at the beginning of staff
        Returns: 'treble', 'bass', 'alto', or 'tenor'
        """
        # Extract clef region (left side of staff)
        clef_region = image[staff_top:staff_bottom, 0:100]
        
        # Simple heuristic: check vertical position of clef symbol
        # This is a placeholder - real implementation would use template matching or ML
        gray = cv2.cvtColor(clef_region, cv2.COLOR_RGB2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # Count black pixels in different vertical regions
        height = binary.shape[0]
        top_third = np.sum(binary[:height//3]) / 255
        middle_third = np.sum(binary[height//3:2*height//3]) / 255
        bottom_third = np.sum(binary[2*height//3:]) / 255
        
        # Treble clef has more pixels in top region
        # Bass clef has more pixels in bottom region
        if top_third > bottom_third * 1.5:
            return 'treble'
        elif bottom_third > top_third * 1.5:
            return 'bass'
        elif middle_third > max(top_third, bottom_third):
            return 'alto'
        else:
            return 'treble'  # Default
    
    def _is_grand_staff(self, staff_lines: List[Dict], current_index: int) -> bool:
        """Check if current staff is part of a grand staff"""
        # Check if there's another staff close below (within 3x line spacing)
        if current_index + 10 < len(staff_lines):
            current_bottom = staff_lines[current_index + 4]['y']
            next_top = staff_lines[current_index + 5]['y']
            gap = next_top - current_bottom
            
            # If gap is small, likely a grand staff
            return gap < 100
        
        return False
