#!/usr/bin/env python3
"""
ScoreLab Python Engine - Main CLI Entry Point
"""
import argparse
import sys
from pathlib import Path
from src.processor import MusicProcessor
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description='Convert music notation PDF to solfa notation'
    )
    parser.add_argument(
        '--input', '-i',
        required=True,
        help='Input PDF file path'
    )
    parser.add_argument(
        '--output', '-o',
        required=True,
        help='Output PDF file path'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    if not input_path.exists():
        logger.error(f"Input file not found: {input_path}")
        sys.exit(1)
    
    try:
        logger.info(f"Processing: {input_path}")
        processor = MusicProcessor()
        result = processor.process(str(input_path), str(output_path))
        
        if result['success']:
            logger.info(f"Success! Output saved to: {output_path}")
            logger.info(f"Processed {result['pages']} pages")
        else:
            logger.error(f"Processing failed: {result.get('error', 'Unknown error')}")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"Error: {str(e)}", exc_info=args.verbose)
        sys.exit(1)


if __name__ == '__main__':
    main()
