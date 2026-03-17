"""PDF annotation with solfa notations"""
import fitz  # PyMuPDF
from typing import List, Dict, Any
from ..utils.logger import setup_logger

logger = setup_logger(__name__)


class PDFAnnotator:
    """Annotate PDF with solfa notations"""
    
    def __init__(self):
        self.font_size = 10
        self.font_color = (0, 0, 1)  # Blue
    
    def annotate(self, input_path: str, output_path: str, 
                 annotations: List[Dict[str, Any]]) -> None:
        """
        Add solfa annotations to PDF
        
        Args:
            input_path: Original PDF path
            output_path: Output PDF path
            annotations: List of page annotations
        """
        try:
            doc = fitz.open(input_path)
            
            for page_data in annotations:
                page_num = page_data['page'] - 1
                page = doc[page_num]
                
                for annotation in page_data['annotations']:
                    # Calculate position (above the note)
                    x = annotation['x']
                    y = annotation['y'] - 15  # Offset above note
                    
                    solfa_text = annotation['solfa']
                    
                    # Add text annotation
                    point = fitz.Point(x, y)
                    page.insert_text(
                        point,
                        solfa_text,
                        fontsize=self.font_size,
                        color=self.font_color
                    )
                
                logger.info(f"Annotated page {page_num + 1}")
            
            # Save annotated PDF
            doc.save(output_path)
            doc.close()
            
            logger.info(f"Saved annotated PDF: {output_path}")
            
        except Exception as e:
            logger.error(f"Error annotating PDF: {str(e)}")
            raise
