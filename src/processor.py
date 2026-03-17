"""
Main Music Processor
Orchestrates the entire pipeline from PDF to annotated PDF
"""
from pathlib import Path
from typing import Dict, Any
from .omr.pdf_reader import PDFReader
from .omr.staff_detector import StaffDetector
from .omr.note_recognizer import NoteRecognizer
from .music.key_detector import KeyDetector
from .music.solfa_converter import SolfaConverter
from .output.pdf_annotator import PDFAnnotator
from .utils.logger import setup_logger

logger = setup_logger(__name__)


class MusicProcessor:
    """Main processor for music notation to solfa conversion"""
    
    def __init__(self):
        self.pdf_reader = PDFReader()
        self.staff_detector = StaffDetector()
        self.note_recognizer = NoteRecognizer()
        self.key_detector = KeyDetector()
        self.solfa_converter = SolfaConverter()
        self.pdf_annotator = PDFAnnotator()
    
    def process(self, input_path: str, output_path: str) -> Dict[str, Any]:
        """
        Process a music PDF and generate solfa-annotated version
        
        Args:
            input_path: Path to input PDF
            output_path: Path to output PDF
            
        Returns:
            Dictionary with processing results
        """
        try:
            logger.info(f"Starting processing: {input_path}")
            
            # Step 1: Read PDF and convert to images
            pages = self.pdf_reader.read(input_path)
            logger.info(f"Loaded {len(pages)} pages")
            
            all_annotations = []
            
            # Step 2: Process each page
            for page_num, page_image in enumerate(pages, 1):
                logger.info(f"Processing page {page_num}/{len(pages)}")
                
                # Detect staves and their types
                staves = self.staff_detector.detect(page_image)
                logger.info(f"Found {len(staves)} staves on page {page_num}")
                
                page_annotations = []
                
                # Process each staff
                for staff_idx, staff in enumerate(staves):
                    logger.info(f"Processing staff {staff_idx + 1}")
                    
                    # Recognize notes
                    notes = self.note_recognizer.recognize(page_image, staff)
                    
                    # Detect key signature and track modulations
                    key_changes = self.key_detector.detect_keys(notes, staff)
                    
                    # Convert to solfa
                    solfa_annotations = self.solfa_converter.convert(
                        notes, key_changes, staff
                    )
                    
                    page_annotations.extend(solfa_annotations)
                
                all_annotations.append({
                    'page': page_num,
                    'annotations': page_annotations
                })
            
            # Step 3: Generate annotated PDF
            self.pdf_annotator.annotate(
                input_path,
                output_path,
                all_annotations
            )
            
            logger.info(f"Processing complete: {output_path}")
            
            return {
                'success': True,
                'pages': len(pages),
                'output': output_path
            }
            
        except Exception as e:
            logger.error(f"Processing failed: {str(e)}", exc_info=True)
            return {
                'success': False,
                'error': str(e)
            }
