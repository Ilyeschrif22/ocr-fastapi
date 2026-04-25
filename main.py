from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.responses import JSONResponse
import pytesseract
from PIL import Image
import cv2
import numpy as np
import io
import time

app = FastAPI(title="OCR API", version="1.0.0")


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


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ocr")
async def ocr(file: UploadFile = File(...)):
    if file.content_type not in {"image/jpeg", "image/png", "image/bmp", "image/tiff"}:
        raise HTTPException(status_code=415, detail="Unsupported file type")

    image_bytes = await file.read()

    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image too large. Max 10MB.")

    try:
        start = time.time()
        img = preprocess_image(image_bytes)
        text = pytesseract.image_to_string(img, lang="eng", config="--psm 3 --oem 3").strip()
        lines = [l for l in text.splitlines() if l.strip()]

        return JSONResponse(content={
            "success": True,
            "text": text,
            "lines": lines,
            "metadata": {
                "filename": file.filename,
                "word_count": len(text.split()),
                "line_count": len(lines),
                "processing_time_seconds": round(time.time() - start, 3)
            }
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR failed: {str(e)}")