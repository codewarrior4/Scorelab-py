"""PDF reading and image conversion"""
import fitz  # PyMuPDF
import numpy as np
from PIL import Image
from typing import List
from ..utils.logger import setup_logger

logger = setup_logger(__name__)


class PDFReader:
    """Read PDF and convert pages to images"""
    
    def __init__(self, dpi: int = 300):
        self.dpi = dpi
        self.zoom = dpi / 72  # PDF default is 72 DPI
    
    def read(self, pdf_path: str) -> List[np.ndarray]:
        """
        Read PDF and convert each page to image
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of page images as numpy arrays
        """
        pages = []
        
        try:
            doc = fitz.open(pdf_path)
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Render page to image
                mat = fitz.Matrix(self.zoom, self.zoom)
                pix = page.get_pixmap(matrix=mat)
                
                # Convert to PIL Image then numpy array
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                img_array = np.array(img)
                
                pages.append(img_array)
                logger.info(f"Loaded page {page_num + 1}/{len(doc)}")
            
            doc.close()
            
        except Exception as e:
            logger.error(f"Error reading PDF: {str(e)}")
            raise
        
        return pages
