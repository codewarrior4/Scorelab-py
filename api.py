#!/usr/bin/env python3
"""
ScoreLab Python Engine - Flask API
"""
import os
from pathlib import Path
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from src.processor import MusicProcessor
from src.utils.logger import setup_logger

load_dotenv()

app = Flask(__name__)
CORS(app)

logger = setup_logger(__name__)

# Configuration
UPLOAD_FOLDER = Path(os.getenv('UPLOAD_FOLDER', './uploads'))
OUTPUT_FOLDER = Path(os.getenv('OUTPUT_FOLDER', './outputs'))
MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 10485760))  # 10MB

UPLOAD_FOLDER.mkdir(exist_ok=True)
OUTPUT_FOLDER.mkdir(exist_ok=True)

app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() == 'pdf'


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'service': 'scorelab-engine'})


@app.route('/process', methods=['POST'])
def process_score():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Only PDF files are allowed'}), 400
    
    try:
        filename = secure_filename(file.filename)
        input_path = UPLOAD_FOLDER / filename
        output_filename = f"solfa_{filename}"
        output_path = OUTPUT_FOLDER / output_filename
        
        file.save(input_path)
        logger.info(f"Processing file: {filename}")
        
        processor = MusicProcessor()
        result = processor.process(str(input_path), str(output_path))
        
        # Clean up input file
        input_path.unlink()
        
        if result['success']:
            return jsonify({
                'success': True,
                'filename': output_filename,
                'pages': result['pages'],
                'message': 'Processing completed successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': result.get('error', 'Processing failed')
            }), 500
            
    except Exception as e:
        logger.error(f"Error processing file: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/download/<filename>', methods=['GET'])
def download_file(filename):
    try:
        file_path = OUTPUT_FOLDER / secure_filename(filename)
        if not file_path.exists():
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        logger.error(f"Error downloading file: {str(e)}")
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    port = int(os.getenv('FLASK_PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=os.getenv('FLASK_ENV') == 'development')
