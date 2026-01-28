# AI-Powered Appointment Scheduler Backend

A FastAPI-based backend service that parses natural language or document-based appointment requests into structured scheduling data. Features OCR, Entity Extraction (Groq/Llama3), and Date Normalization.

## Quick Start (Windows Setup & Test)

Follow these steps to set up and test the backend on your local machine.

### STEP 0: CHECK PYTHON VERSION (3.11.x REQUIRED)
```powershell
python --version
```

### STEP 1: NAVIGATE TO PROJECT DIRECTORY
```powershell
cd C:\Users\arulk\Desktop\appointment-scheduler-backend
```

### STEP 2: CREATE VIRTUAL ENVIRONMENT
```powershell
python -m venv venv
```

### STEP 3: FIX POWERSHELL EXECUTION POLICY (ONE TIME)
```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

### STEP 4: ACTIVATE VIRTUAL ENVIRONMENT
```powershell
.\venv\Scripts\activate
```

### STEP 5: UPGRADE PIP
```powershell
python -m pip install --upgrade pip
```

### STEP 6: INSTALL DEPENDENCIES
```powershell
pip install -r requirements.txt
```

### STEP 7: START SERVER
```powershell
python server.py
```

---

## API Testing (using curl.exe)

Once the server is running, you can test the endpoints using the following commands.

### STEP 8: OCR (TEXT)
```powershell
curl.exe --% -X POST http://127.0.0.1:8000/api/step1/ocr -H "Content-Type: application/json" -d "{\"text\":\"book dentist nxt Friday @ 3 pm\"}"
```

### STEP 9: ENTITY EXTRACTION
```powershell
curl.exe --% -X POST http://127.0.0.1:8000/api/step2/extract-entities -H "Content-Type: application/json" -d "{\"raw_text\":\"book dentist nxt Friday @ 3 pm\", \"confidence\":0.9}"
```

### STEP 10: NORMALIZE
```powershell
curl.exe --% -X POST http://127.0.0.1:8000/api/step3/normalize -H "Content-Type: application/json" -d "{\"entities\":{\"service\":\"dentist\", \"date\":\"next Friday\", \"time\":\"3 pm\"}, \"entities_confidence\":0.85}"
```

### STEP 11: FINALIZE
```powershell
curl.exe --% -X POST http://127.0.0.1:8000/api/step4/finalize -H "Content-Type: application/json" -d "{\"entities\":{\"service\":\"dentist\", \"date\":\"next Friday\", \"time\":\"3 pm\"}, \"normalized\":{\"date\":\"2026-01-30\", \"time\":\"15:00:00\"}}"
```

---

## Architecture
- **FastAPI**: Modern, high-performance web framework.
- **Groq/Llama 3**: AI-powered entity extraction and normalization logic.
- **Tesseract OCR**: Robust text extraction from images.
- **Service-Oriented Design**: Modular services for OCR, Entities, Normalization, and Scheduling.

## Prerequisites
- Python 3.11+
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) (Added to System PATH)
- Groq API Key (Set in `.env`)
