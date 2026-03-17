# ScoreLab Python Engine

AI-powered music notation to solfa transcription engine that converts standard musical notation PDFs into solfa notation (do, re, mi, fa, sol, la, ti).

## Features

### Core Capabilities
- **Optical Music Recognition (OMR)** - Scans and recognizes musical notation from PDF files
- **SATB Voice Support** - Handles Soprano, Alto, Tenor, and Bass voice parts
- **All Clef Types** - Supports treble, bass, alto, and tenor clefs
- **Grand Staff Detection** - Automatically identifies and processes grand staff layouts
- **Key Signature Detection** - Recognizes key signatures at the beginning of staves
- **Modulation Tracking** - Detects and handles key changes mid-staff
- **Movable-Do System** - Uses movable-do solfa where "do" changes with the key
- **PDF Annotation** - Adds solfa notations directly onto the original PDF

### Technical Stack
- **PDF Processing**: PyMuPDF, pdf2image, Pillow
- **Image Analysis**: OpenCV, NumPy, scikit-image
- **Music Theory**: music21
- **OCR**: Tesseract
- **API Framework**: Flask with CORS support

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Tesseract OCR (for optical character recognition)

### Installing Tesseract

**macOS:**
```bash
brew install tesseract
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:**
Download from: https://github.com/UB-Mannheim/tesseract/wiki

## Installation

1. **Clone or navigate to the project:**
```bash
cd scorelab-py
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment:**
```bash
cp .env.example .env
```

5. **Create required directories:**
```bash
mkdir -p uploads outputs
```

## Usage

### CLI Mode

Process a single PDF file directly from the command line:

```bash
python main.py --input score.pdf --output score_solfa.pdf
```

**Options:**
- `--input, -i` - Input PDF file path (required)
- `--output, -o` - Output PDF file path (required)
- `--verbose, -v` - Enable verbose logging

**Example:**
```bash
python main.py -i examples/hymn.pdf -o examples/hymn_solfa.pdf -v
```

### API Mode

Run as a Flask API server for integration with other applications:

```bash
python api.py
```

The API will be available at `http://localhost:5000`

## API Endpoints

### Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "ok",
  "service": "scorelab-engine"
}
```

### Process Music PDF
```http
POST /process
Content-Type: multipart/form-data
```

**Parameters:**
- `file` - PDF file (required, max 10MB)

**Response:**
```json
{
  "success": true,
  "filename": "solfa_score.pdf",
  "pages": 3,
  "message": "Processing completed successfully"
}
```

### Download Processed File
```http
GET /download/<filename>
```

**Response:** PDF file download

## Configuration

Edit `.env` file to customize settings:

```env
FLASK_ENV=development          # development or production
FLASK_PORT=5000               # API server port
UPLOAD_FOLDER=./uploads       # Temporary upload directory
OUTPUT_FOLDER=./outputs       # Processed files directory
MAX_FILE_SIZE=10485760        # Max file size in bytes (10MB)
```

## Project Structure

```
scorelab-py/
├── api.py                    # Flask API server
├── main.py                   # CLI entry point
├── requirements.txt          # Python dependencies
├── .env                      # Environment configuration
├── src/
│   ├── processor.py          # Main processing orchestrator
│   ├── omr/                  # Optical Music Recognition
│   │   ├── pdf_reader.py     # PDF to image conversion
│   │   ├── staff_detector.py # Staff line detection
│   │   └── note_recognizer.py # Note recognition
│   ├── music/                # Music theory modules
│   │   ├── key_detector.py   # Key signature detection
│   │   └── solfa_converter.py # Note to solfa conversion
│   ├── output/               # Output generation
│   │   └── pdf_annotator.py  # PDF annotation
│   └── utils/                # Utilities
│       └── logger.py         # Logging configuration
├── uploads/                  # Temporary uploads (created at runtime)
└── outputs/                  # Processed files (created at runtime)
```

## Testing

### Quick Test
```bash
# Place a test PDF in the directory
python test_engine.py
```

### API Test
```bash
# Start the API server
python api.py

# In another terminal, test the health endpoint
curl http://localhost:5000/health

# Test file processing
curl -X POST -F "file=@test.pdf" http://localhost:5000/process
```

## Laravel Integration

This Python engine is designed to work with the ScoreLab Laravel application.

1. **Start the Python engine:**
```bash
python api.py
```

2. **Configure Laravel** (in `scorelab/.env`):
```env
PYTHON_ENGINE_URL=http://localhost:5000
```

3. **Access the web interface:**
Navigate to `http://your-laravel-app/music-processor`

## How It Works

1. **PDF Reading** - Converts PDF pages to high-resolution images (300 DPI)
2. **Staff Detection** - Identifies staff lines and determines clef types
3. **Note Recognition** - Locates and identifies individual notes
4. **Key Detection** - Analyzes key signatures and tracks modulations
5. **Solfa Conversion** - Converts notes to movable-do solfa based on current key
6. **PDF Annotation** - Adds solfa text above each note in the original PDF

## Limitations & Future Improvements

**Current Limitations:**
- Works best with computer-engraved scores (not handwritten)
- Simplified OMR - may require refinement for complex layouts
- Basic modulation detection - can be enhanced with more sophisticated algorithms

**Planned Improvements:**
- Machine learning-based note recognition
- Support for more complex rhythmic patterns
- Chord recognition and analysis
- Multiple output formats (MusicXML, MIDI)
- Batch processing capabilities

## Troubleshooting

**Issue: "Tesseract not found"**
- Ensure Tesseract is installed and in your PATH
- On macOS: `brew install tesseract`

**Issue: "Module not found"**
- Activate virtual environment: `source venv/bin/activate`
- Reinstall dependencies: `pip install -r requirements.txt`

**Issue: "Processing failed"**
- Check PDF is not corrupted
- Ensure PDF contains actual music notation (not just images)
- Try with a cleaner, computer-engraved score first

## Contributing

This is an active development project. Contributions welcome for:
- Improved OMR accuracy
- Additional clef support
- Better modulation detection
- Performance optimizations

## License

MIT License - See LICENSE file for details
