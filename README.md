# OCR API (Optical Character Recognition)

Extract text from images via a simple REST API powered by FastAPI + Tesseract.

## Setup

```bash
# Install system dependency
sudo apt install tesseract-ocr

# Create and activate venv
python3 -m venv venv
source venv/bin/activate

# Install Python packages
pip install -r requirements.txt
```

## Run

```bash
python -m uvicorn main:app --reload
```

API is live at: http://127.0.0.1:8000  
Interactive docs: http://127.0.0.1:8000/docs

## Endpoints

| Method | Endpoint | Description             |
|--------|----------|-------------------------|
| GET    | /health  | Health check            |
| POST   | /ocr     | Extract text from image |

## Usage Examples

### curl

```bash
curl -X POST "http://localhost:8000/ocr" -F "file=@image.png"
```

### Python requests

```python
import requests

with open("image.png", "rb") as f:
    response = requests.post(
        "http://localhost:8000/ocr",
        files={"file": f}
    )

data = response.json()
print(data["text"])
print(data["metadata"])
```

## Response Format

```json
{
  "success": true,
  "text": "Full extracted text here...",
  "lines": ["line one", "line two", "line three"],
  "metadata": {
    "filename": "image.png",
    "word_count": 42,
    "line_count": 3,
    "processing_time_seconds": 0.312
  }
}
```
