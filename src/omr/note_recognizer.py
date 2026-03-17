"""Note recognition from staff images"""
import cv2
import numpy as np
from typing import List, Dict, Any
from ..utils.logger import setup_logger

logger = setup_logger(__name__)


class NoteRecognizer:
    """Recognize musical notes from staff"""
    
    def __init__(self):
        self.note_names = ['C', 'D', 'E', 'F', 'G', 'A', 'B']
    
    def recognize(self, image: np.ndarray, staff: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Recognize notes in a staff
        
        Args:
            image: Page image
            staff: Staff information dictionary
            
        Returns:
            List of note dictionaries
        """
        notes = []
        
        try:
            # Extract staff region
            staff_region = image[
                max(0, staff['top'] - 20):staff['bottom'] + 20,
                :
            ]
            
            # Convert to grayscale
            gray = cv2.cvtColor(staff_region, cv2.COLOR_RGB2GRAY)
            _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
            
            # Remove staff lines to isolate note heads
            cleaned = self._remove_staff_lines(binary, staff)
            
            # Find note heads (circular blobs)
            note_heads = self._find_note_heads(cleaned)
            
            # Determine pitch for each note head
            for note_head in note_heads:
                x, y = note_head['x'], note_head['y']
                
                # Calculate pitch based on y position
                pitch_info = self._calculate_pitch(y, staff)
                
                notes.append({
                    'x': x,
                    'y': y,
                    'pitch': pitch_info['pitch'],
                    'octave': pitch_info['octave'],
                    'line_or_space': pitch_info['line_or_space'],
                    'staff_position': pitch_info['staff_position']
                })
            
            # Sort notes by x position (left to right)
            notes.sort(key=lambda n: n['x'])
            
            logger.info(f"Recognized {len(notes)} notes")
            
        except Exception as e:
            logger.error(f"Error recognizing notes: {str(e)}")
            raise
        
        return notes
    
    def _remove_staff_lines(self, binary: np.ndarray, staff: Dict[str, Any]) -> np.ndarray:
        """Remove staff lines to isolate note heads"""
        # Create horizontal kernel
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (20, 1))
        
        # Detect horizontal lines
        horizontal = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=1)
        
        # Subtract lines from original
        cleaned = cv2.subtract(binary, horizontal)
        
        return cleaned
    
    def _find_note_heads(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """Find note head positions"""
        note_heads = []
        
        # Find contours
        contours, _ = cv2.findContours(image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            
            # Filter by size (note heads are typically 50-500 pixels)
            if 50 < area < 500:
                x, y, w, h = cv2.boundingRect(contour)
                
                # Check aspect ratio (note heads are roughly circular)
                aspect_ratio = w / h if h > 0 else 0
                if 0.5 < aspect_ratio < 2.0:
                    note_heads.append({
                        'x': x + w // 2,
                        'y': y + h // 2,
                        'width': w,
                        'height': h
                    })
        
        return note_heads
    
    def _calculate_pitch(self, y: int, staff: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate pitch based on y position within staff
        
        Args:
            y: Y coordinate of note head
            staff: Staff information
            
        Returns:
            Dictionary with pitch information
        """
        line_spacing = staff['line_spacing']
        staff_top = staff['top']
        clef = staff['clef']
        
        # Calculate position relative to staff (0 = bottom line, 8 = top line)
        relative_y = staff['bottom'] - y
        staff_position = relative_y / (line_spacing / 2)
        
        # Determine if on line or space
        line_or_space = 'line' if round(staff_position) % 2 == 0 else 'space'
        
        # Map to pitch based on clef
        pitch_info = self._map_position_to_pitch(staff_position, clef)
        
        return {
            'pitch': pitch_info['pitch'],
            'octave': pitch_info['octave'],
            'line_or_space': line_or_space,
            'staff_position': staff_position
        }
    
    def _map_position_to_pitch(self, position: float, clef: str) -> Dict[str, Any]:
        """Map staff position to pitch name and octave"""
        # Round to nearest line/space
        pos = round(position)
        
        if clef == 'treble':
            # Treble clef: bottom line = E4
            pitches = ['E', 'F', 'G', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'A', 'B', 'C']
            octaves = [4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 5, 6]
        elif clef == 'bass':
            # Bass clef: bottom line = G2
            pitches = ['G', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'A', 'B', 'C', 'D', 'E']
            octaves = [2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4]
        elif clef == 'alto':
            # Alto clef: middle line = C4
            pitches = ['F', 'G', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'A', 'B', 'C', 'D']
            octaves = [3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 5, 5]
        else:  # tenor
            # Tenor clef: second line from top = C4
            pitches = ['D', 'E', 'F', 'G', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'A', 'B']
            octaves = [3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4]
        
        # Clamp position to valid range
        idx = max(0, min(pos, len(pitches) - 1))
        
        return {
            'pitch': pitches[idx],
            'octave': octaves[idx]
        }
