# Step-by-Step Backend Process

This document explains the internal workflow of the Appointment Scheduler Backend.

## 1. Input Processing (OCR)
The system accepts either raw text or an image.
- **Text Input**: Directly passed to the entity extractor.
- **Image Input**: Processed via Tesseract OCR to extract raw text content.

## 2. Entity Extraction
The raw text is sent to the **Groq API** (Llama 3 model). The AI identifies three key components:
- `service` / `department` (e.g., "Dentist")
- `date` phrase (e.g., "next Friday")
- `time` phrase (e.g., "3 pm")

## 3. Normalization
The extracted phrases are converted into standardized formats using `NormalizeService`:
- Uses `dateutil` and `pytz` for timezone-aware (Asia/Kolkata) calculations.
- Converts relative dates like "tomorrow" or "next Friday" into absolute ISO dates (YYYY-MM-DD).
- Normalizes time into 24-hour format (HH:MM).

## 4. Finalization
The `AppointmentService` combines the entities and normalized data.
- It performs a final check on the department name using `ai_helper`.
- Returns a structured JSON object ready for database insertion or scheduling.

## Local Demo via Ngrok
To share your local server with others:
1. Install [ngrok](https://ngrok.com/).
2. Run your server: `python server.py`.
3. In a new terminal, run: `ngrok http 8000`.
4. Copy the public URL provided by ngrok.
