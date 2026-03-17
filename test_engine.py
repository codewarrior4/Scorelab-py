#!/usr/bin/env python3
"""
Simple test script for the music processor
"""
import sys
from pathlib import Path
from src.processor import MusicProcessor
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def test_processor():
    """Test the music processor with a sample file"""
    
    # Check if test file exists
    test_file = Path('test_input.pdf')
    
    if not test_file.exists():
        logger.error("Test file 'test_input.pdf' not found")
        logger.info("Please place a music PDF named 'test_input.pdf' in this directory")
        return False
    
    try:
        logger.info("Starting test...")
        
        processor = MusicProcessor()
        result = processor.process('test_input.pdf', 'test_output.pdf')
        
        if result['success']:
            logger.info("✓ Test passed!")
            logger.info(f"Output saved to: test_output.pdf")
            logger.info(f"Processed {result['pages']} pages")
            return True
        else:
            logger.error(f"✗ Test failed: {result.get('error')}")
            return False
            
    except Exception as e:
        logger.error(f"✗ Test failed with exception: {str(e)}", exc_info=True)
        return False


if __name__ == '__main__':
    success = test_processor()
    sys.exit(0 if success else 1)
