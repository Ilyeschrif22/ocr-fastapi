from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.responses import JSONResponse
import pytesseract
from PIL import Image
import cv2
import numpy as np
import io
import time

app = FastAPI(
    title="OCR API",
    description="Extract text from images using Tesseract OCR",
    version="1.0.0"
)

SUPPORTED_LANGS = {"eng", "ara", "fra", "deu", "spa", "ita", "por", "rus", "chi_sim", "jpn"}
SUPPORTED_FORMATS = {"image/jpeg", "image/png", "image/bmp", "image/tiff", "image/webp"}


def preprocess_image(image_bytes: bytes) -> Image.Image:
    np_arr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Could not decode image")

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    denoised = cv2.fastNlMeansDenoising(gray, h=10)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)
    _, binary = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    return Image.fromarray(binary)


@app.get("/")
def root():
    return {
        "service": "OCR API",
        "version": "1.0.0",
        "endpoints": {
            "POST /ocr": "Extract text from an image",
            "GET  /languages": "List supported languages",
            "GET  /health": "Health check"
        }
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/languages")
def languages():
    return {
        "supported_languages": {
            "eng": "English",
            "ara": "Arabic",
            "fra": "French",
            "deu": "German",
            "spa": "Spanish",
            "ita": "Italian",
            "por": "Portuguese",
            "rus": "Russian",
            "chi_sim": "Chinese Simplified",
            "jpn": "Japanese"
        },
        "note": "Combine languages with '+', e.g. 'eng+ara'"
    }


@app.post("/ocr")
async def ocr(
    file: UploadFile = File(...),
    lang: str = Query(default="eng", description="Language code, e.g. 'eng', 'ara', 'eng+ara'"),
    preprocess: bool = Query(default=True, description="Apply image enhancement before OCR")
):
    # Validate content type
    if file.content_type not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type '{file.content_type}'. Supported: {', '.join(SUPPORTED_FORMATS)}"
        )

    # Validate language
    requested_langs = set(lang.split("+"))
    invalid = requested_langs - SUPPORTED_LANGS
    if invalid:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported language(s): {', '.join(invalid)}. Use GET /languages to see supported ones."
        )

    image_bytes = await file.read()

    # Size check (10MB max)
    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image too large. Max size is 10MB.")

    try:
        start = time.time()

        if preprocess:
            img = preprocess_image(image_bytes)
        else:
            img = Image.open(io.BytesIO(image_bytes))

        config = "--psm 3 --oem 3"
        raw_text = pytesseract.image_to_string(img, lang=lang, config=config)

        elapsed = round(time.time() - start, 3)

        lines = [l for l in raw_text.splitlines() if l.strip()]
        word_count = len(raw_text.split())
        char_count = len(raw_text.strip())

        return JSONResponse(content={
            "success": True,
            "text": raw_text.strip(),
            "lines": lines,
            "metadata": {
                "filename": file.filename,
                "language": lang,
                "preprocessing": preprocess,
                "word_count": word_count,
                "char_count": char_count,
                "line_count": len(lines),
                "processing_time_seconds": elapsed
            }
        })

    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR failed: {str(e)}")
