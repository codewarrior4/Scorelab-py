"""Convert notes to solfa notation"""
from typing import List, Dict, Any
from ..utils.logger import setup_logger

logger = setup_logger(__name__)


class SolfaConverter:
    """Convert musical notes to movable-do solfa notation"""
    
    def __init__(self):
        # Scale degree to solfa mapping
        self.solfa_map = {
            1: 'do',
            2: 're',
            3: 'mi',
            4: 'fa',
            5: 'sol',
            6: 'la',
            7: 'ti'
        }
        
        # Chromatic alterations
        self.alterations = {
            'sharp': 'i',
            'flat': 'e'
        }
    
    def convert(self, notes: List[Dict[str, Any]], key_changes: List[Dict[str, Any]], 
                staff: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Convert notes to solfa notation
        
        Args:
            notes: List of recognized notes
            key_changes: List of key changes with positions
            staff: Staff information
            
        Returns:
            List of solfa annotations with positions
        """
        annotations = []
        
        try:
            current_key_idx = 0
            
            for note in notes:
                # Find current key at this position
                while (current_key_idx < len(key_changes) - 1 and 
                       note['x'] >= key_changes[current_key_idx + 1]['position']):
                    current_key_idx += 1
                
                current_key = key_changes[current_key_idx]
                
                # Convert to solfa
                solfa = self._note_to_solfa(note, current_key)
                
                annotations.append({
                    'x': note['x'],
                    'y': note['y'],
                    'solfa': solfa,
                    'original_pitch': note['pitch'],
                    'octave': note['octave']
                })
            
            logger.info(f"Converted {len(annotations)} notes to solfa")
            
        except Exception as e:
            logger.error(f"Error converting to solfa: {str(e)}")
            raise
        
        return annotations
    
    def _note_to_solfa(self, note: Dict[str, Any], key: Dict[str, Any]) -> str:
        """Convert a single note to solfa"""
        pitch = note['pitch']
        
        # Get scale degree for this pitch in current key
        scale_degrees = key['scale_degrees']
        
        if pitch in scale_degrees:
            degree = scale_degrees[pitch]
            solfa = self.solfa_map[degree]
        else:
            # Handle accidentals
            # This is simplified - real implementation would check for sharps/flats
            solfa = 'do'  # Default
        
        return solfa
