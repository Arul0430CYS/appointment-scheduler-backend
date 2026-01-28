from app.utils.ai_helper import ai_helper

class EntityService:
    
    def extract_entities(self, raw_text: str, ocr_confidence: float = 0.9) -> dict:
        result = ai_helper.extract_entities(raw_text)
        
        entities = result["entities"]
        ai_confidence = result["confidence"]
        
        final_confidence = min(ai_confidence, ocr_confidence)
        
        if not entities.get("date_phrase") or not entities.get("time_phrase"):
            return {
                "status": "needs_clarification",
                "message": "Could not extract date or time from the input"
            }
        
        if not entities.get("department"):
            return {
                "status": "needs_clarification",
                "message": "Could not identify the medical department"
            }
        
        return {
            "entities": entities,
            "entities_confidence": round(final_confidence, 2)
        }

entity_service = EntityService()