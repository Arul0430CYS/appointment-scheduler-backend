import os
import json
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

class AIHelper:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            print("WARNING: GROQ_API_KEY not found in environment variables.")
            self.client = None
        else:
            self.client = Groq(api_key=self.api_key)
    
    def extract_entities(self, raw_text: str) -> dict:
        # MOCK MODE: If no API key, return mock data based on simple keywords
        if not self.api_key:
            print("[INFO] No GROQ_API_KEY found. Using MOCK mode for Entity Extraction.")
            mock_entities = {
                "date_phrase": "next Friday",
                "time_phrase": "3pm", 
                "department": "Specialist"
            }
            # Simple keyword matching for better mock experience
            lower_text = raw_text.lower()
            if "dentist" in lower_text: mock_entities["department"] = "dentist"
            if "cardio" in lower_text: mock_entities["department"] = "cardiologist"
            
            return {"entities": mock_entities, "confidence": 0.5}

        prompt = f"""Extract appointment information from this text: "{raw_text}"

Return ONLY a JSON object with these exact fields:
- date_phrase: the exact date phrase from text
- time_phrase: the exact time phrase from text  
- department: the medical department mentioned

Example: {{"date_phrase": "next Friday", "time_phrase": "3pm", "department": "dentist"}}

Return only the JSON, no other text."""
        
        try:
            completion = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                temperature=0.1,
                max_tokens=500
            )
            
            response_text = completion.choices[0].message.content.strip()
            
            if "```" in response_text:
                match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response_text, re.DOTALL)
                if match:
                    response_text = match.group(1)
            
            entities = json.loads(response_text)
            
            filled = sum(1 for v in entities.values() if v and v.strip())
            confidence = round(filled / 3.0 * 0.85, 2)
            
            return {"entities": entities, "confidence": confidence}
        except Exception as e:
            print(f"AI error: {e}")
            return {
                "entities": {"date_phrase": "", "time_phrase": "", "department": ""},
                "confidence": 0.0
            }
    
    def normalize_department(self, department: str) -> str:
        # Note: This method is async in the original code, but Groq call above is synchronous.
        # We can keep this async for compatibility if needed, or make it sync.
        # Since the interface expects async, we'll keep it async but it's just logic now.
        
        mapping = {
            "dentist": "Dentistry",
            "dental": "Dentistry",
            "cardio": "Cardiology",
            "heart": "Cardiology",
            "ortho": "Orthopedics",
            "bone": "Orthopedics",
            "skin": "Dermatology",
            "eye": "Ophthalmology",
            "neuro": "Neurology"
        }
        dept_lower = department.lower().strip()
        if dept_lower in mapping:
            return mapping[dept_lower]
        for key, value in mapping.items():
            if key in dept_lower:
                return value
        return department.title() if department else "General Medicine"

ai_helper = AIHelper()