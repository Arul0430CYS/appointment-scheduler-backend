# ============================================================
# CREATOR: Arulkumar.s
# CONTACT: arulcys03@gmail.com
# PROJECT: AI-Powered Appointment Scheduler Backend
# ============================================================

from fastapi import FastAPI, Request, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ============================================================
# IMPORT SERVICES
# ============================================================
from app.services.ocr_service import OCRService
from app.services.entity_service import EntityService
from app.services.normalize_service import NormalizeService
from app.services.appointment_service import AppointmentService

# ============================================================
# INITIALIZE SERVICES
# ============================================================
ocr_service = OCRService()
entity_service = EntityService()
normalize_service = NormalizeService()
appointment_service = AppointmentService()

# ============================================================
# CREATE FASTAPI APP
# ============================================================
app = FastAPI(
    title="AI-Powered Appointment Scheduler API v2.0",
    version="2.0"
)

# ============================================================
# ENABLE CORS
# ============================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# GLOBAL EXCEPTION HANDLER
# ============================================================
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": str(exc)
        }
    )

# ============================================================
# HEALTH CHECK
# ============================================================
@app.get("/")
async def health_check():
    return {
        "status": "running",
        "message": "AI-Powered Appointment Scheduler API v2.0 (FastAPI + Groq)",
        "endpoints": {
            "health": "GET /",
            "step1_text": "POST /api/step1/ocr",
            "step1_image": "POST /api/step1/ocr-image",
            "step2": "POST /api/step2/extract-entities",
            "step3": "POST /api/step3/normalize",
            "step4": "POST /api/step4/finalize",
            "pipeline": "POST /api/appointment/process",
            "pipeline_image": "POST /api/appointment/process-image"
        }
    }

# ============================================================
# STEP 1: OCR (TEXT)
# ============================================================
@app.post("/api/step1/ocr")
async def step1_ocr_text(request: Request):
    data = await request.json()
    text = data.get("text", "").strip()

    if not text:
        raise HTTPException(status_code=400, detail="Text input is required")

    return ocr_service.extract_from_text(text)

# ============================================================
# STEP 1: OCR (IMAGE)
# ============================================================
@app.post("/api/step1/ocr-image")
async def step1_ocr_image(file: UploadFile = File(...)):
    image_bytes = await file.read()
    result = ocr_service.extract_from_image(image_bytes)

    if result.get("confidence", 0) < 0.5:
        return JSONResponse(
            status_code=400,
            content={
                "status": "low_confidence",
                "message": "OCR confidence too low. Please upload a clearer image.",
                "confidence": result["confidence"]
            }
        )

    return result

# ============================================================
# STEP 2: ENTITY EXTRACTION
# ============================================================
@app.post("/api/step2/extract-entities")
async def step2_extract_entities(request: Request):
    data = await request.json()
    raw_text = data.get("raw_text", "").strip()
    confidence = data.get("confidence", 0.9)

    if not raw_text:
        raise HTTPException(status_code=400, detail="raw_text is required")

    result = entity_service.extract_entities(raw_text, confidence)

    if result.get("status") == "needs_clarification":
        return JSONResponse(status_code=400, content=result)

    return result

# ============================================================
# STEP 3: NORMALIZATION
# ============================================================
@app.post("/api/step3/normalize")
async def step3_normalize(request: Request):
    data = await request.json()
    entities = data.get("entities", {})
    confidence = data.get("entities_confidence", 0.85)

    if not entities:
        raise HTTPException(status_code=400, detail="entities are required")

    result = normalize_service.normalize(entities, confidence)

    if result.get("status") == "needs_clarification":
        return JSONResponse(status_code=400, content=result)

    return result

# ============================================================
# STEP 4: FINALIZE APPOINTMENT
# ============================================================
@app.post("/api/step4/finalize")
async def step4_finalize(request: Request):
    data = await request.json()
    entities = data.get("entities", {})
    normalized = data.get("normalized", {})

    if not entities or not normalized:
        raise HTTPException(
            status_code=400,
            detail="Both entities and normalized data are required"
        )

    result = appointment_service.finalize_appointment(entities, normalized)

    if result.get("status") == "error":
        return JSONResponse(status_code=400, content=result)

    return result

# ============================================================
# FULL PIPELINE (TEXT)
# ============================================================
@app.post("/api/appointment/process")
async def process_appointment_text(request: Request):
    data = await request.json()
    text = data.get("text", "").strip()

    if not text:
        raise HTTPException(status_code=400, detail="Text is required")

    step1 = ocr_service.extract_from_text(text)
    step2 = entity_service.extract_entities(step1["raw_text"], step1["confidence"])

    if step2.get("status") == "needs_clarification":
        return JSONResponse(status_code=400, content=step2)

    step3 = normalize_service.normalize(
        step2["entities"],
        step2["entities_confidence"]
    )

    if step3.get("status") == "needs_clarification":
        return JSONResponse(status_code=400, content=step3)

    step4 = appointment_service.finalize_appointment(
        step2["entities"],
        step3["normalized"]
    )

    return {
        "step1_ocr": step1,
        "step2_entities": step2,
        "step3_normalized": step3,
        "step4_final": step4
    }

# ============================================================
# FULL PIPELINE (IMAGE)
# ============================================================
@app.post("/api/appointment/process-image")
async def process_appointment_image(file: UploadFile = File(...)):
    image_bytes = await file.read()
    step1 = ocr_service.extract_from_image(image_bytes)

    if step1.get("confidence", 0) < 0.5:
        return JSONResponse(
            status_code=400,
            content={
                "status": "low_confidence",
                "message": "OCR confidence too low",
                "confidence": step1["confidence"]
            }
        )

    step2 = entity_service.extract_entities(step1["raw_text"], step1["confidence"])

    if step2.get("status") == "needs_clarification":
        return JSONResponse(status_code=400, content=step2)

    step3 = normalize_service.normalize(
        step2["entities"],
        step2["entities_confidence"]
    )

    if step3.get("status") == "needs_clarification":
        return JSONResponse(status_code=400, content=step3)

    step4 = appointment_service.finalize_appointment(
        step2["entities"],
        step3["normalized"]
    )

    return {
        "step1_ocr": step1,
        "step2_entities": step2,
        "step3_normalized": step3,
        "step4_final": step4
    }

# ============================================================
# UVICORN ENTRY POINT
# ============================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "server:app",
        host="127.0.0.1",
        port=int(os.getenv("PORT", 8000)),
        reload=True
    )

