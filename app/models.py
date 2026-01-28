from pydantic import BaseModel
from typing import Optional, Dict

# Step 1: OCR Response
class OCRResponse(BaseModel):
    raw_text: str
    confidence: float

# Step 2: Entity Extraction
class Entities(BaseModel):
    date_phrase: str
    time_phrase: str
    department: str

class EntityResponse(BaseModel):
    entities: Entities
    entities_confidence: float

# Step 3: Normalization
class Normalized(BaseModel):
    date: str
    time: str
    tz: str

class NormalizeResponse(BaseModel):
    normalized: Normalized
    normalization_confidence: float

# Step 4: Final Appointment
class Appointment(BaseModel):
    department: str
    date: str
    time: str
    tz: str

class AppointmentResponse(BaseModel):
    appointment: Appointment
    status: str

# Error/Guardrail Response
class GuardrailResponse(BaseModel):
    status: str
    message: Optional[str] = None
    reason: Optional[str] = None

# Input Models
class TextInput(BaseModel):
    text: str

class EntityInput(BaseModel):
    raw_text: str
    confidence: Optional[float] = 0.9

class NormalizeInput(BaseModel):
    entities: Dict[str, str]
    entities_confidence: Optional[float] = 0.85