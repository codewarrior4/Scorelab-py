# ScoreLab Python Engine Setup Guide

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Tesseract OCR (for text recognition)

## Installation

### 1. Install Python Dependencies

```bash
cd scorelab-py
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Install Tesseract OCR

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

### 3. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` if needed to change port or folder paths.

### 4. Create Required Folders

```bash
mkdir -p uploads outputs
```

## Running the Engine

### CLI Mode

```bash
python main.py --input sample.pdf --output sample_solfa.pdf
```

### API Mode

```bash
python api.py
```

The API will be available at `http://localhost:5000`

## Testing

```bash
# Health check
curl http://localhost:5000/health

# Process a file
curl -X POST -F "file=@test.pdf" http://localhost:5000/process
```

## Laravel Integration

Make sure the Python engine is running, then configure Laravel:

1. Add to Laravel `.env`:
```
PYTHON_ENGINE_URL=http://localhost:5000
```

2. Create storage directories:
```bash
cd ../scorelab
php artisan storage:link
mkdir -p storage/app/public/uploads
mkdir -p storage/app/public/outputs
```

3. Access the interface at: `http://your-laravel-app/music-processor`
