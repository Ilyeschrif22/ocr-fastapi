# OCR API

Extract text from images via a simple REST API powered by FastAPI + Tesseract.

## Setup

```bash
# Install system dependency
sudo apt install tesseract-ocr tesseract-ocr-ara

# Create and activate venv
python3 -m venv venv
source venv/bin/activate

# Install Python packages
pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload
```

API is live at: http://127.0.0.1:8000
Interactive docs: http://127.0.0.1:8000/docs

## Endpoints

| Method | Endpoint     | Description                  |
|--------|-------------|------------------------------|
| GET    | /           | API info                     |
| GET    | /health     | Health check                 |
| GET    | /languages  | List supported languages     |
| POST   | /ocr        | Extract text from image      |

## Usage Examples

### curl
```bash
# English
curl -X POST "http://localhost:8000/ocr" \
  -F "file=@image.png"

# Arabic
curl -X POST "http://localhost:8000/ocr?lang=ara" \
  -F "file=@image.png"

# Arabic + English mixed
curl -X POST "http://localhost:8000/ocr?lang=ara+eng" \
  -F "file=@image.png"

# Without preprocessing
curl -X POST "http://localhost:8000/ocr?preprocess=false" \
  -F "file=@image.png"
```

### Python requests
```python
import requests

with open("image.png", "rb") as f:
    response = requests.post(
        "http://localhost:8000/ocr",
        files={"file": f},
        params={"lang": "eng"}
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
    "language": "eng",
    "preprocessing": true,
    "word_count": 42,
    "char_count": 230,
    "line_count": 3,
    "processing_time_seconds": 0.312
  }
}
```
