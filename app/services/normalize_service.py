from datetime import datetime, timedelta
from dateutil import parser
import pytz
import re

class NormalizeService:
    
    def __init__(self):
        self.timezone = pytz.timezone('Asia/Kolkata')
    
    def normalize(self, entities: dict, entities_confidence: float = 0.85) -> dict:
        # Support aliases for better robustness (e.g., from manual tests)
        date_phrase = entities.get("date_phrase") or entities.get("date") or ""
        time_phrase = entities.get("time_phrase") or entities.get("time") or ""
        
        try:
            normalized_date = self._normalize_date(date_phrase)
            if not normalized_date:
                return {
                    "status": "needs_clarification",
                    "message": "Ambiguous or invalid date"
                }
            
            normalized_time = self._normalize_time(time_phrase)
            if not normalized_time:
                return {
                    "status": "needs_clarification",
                    "message": "Ambiguous or invalid time"
                }
            
            confidence = 0.90 if self._is_absolute_date(date_phrase) else 0.75
            confidence = min(confidence, entities_confidence)
            
            return {
                "normalized": {
                    "date": normalized_date,
                    "time": normalized_time,
                    "tz": "Asia/Kolkata"
                },
                "normalization_confidence": round(confidence, 2)
            }
        except Exception as e:
            print(f"Normalization error: {e}")
            return {
                "status": "needs_clarification",
                "message": "Could not parse date or time"
            }
    
    def _normalize_date(self, date_phrase: str) -> str:
        now = datetime.now(self.timezone)
        date_lower = date_phrase.lower().strip()
        
        if "today" in date_lower:
            return now.strftime("%Y-%m-%d")
        
        if "tomorrow" in date_lower:
            return (now + timedelta(days=1)).strftime("%Y-%m-%d")
        
        weekdays = {
            "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
            "friday": 4, "saturday": 5, "sunday": 6
        }
        
        for day_name, day_num in weekdays.items():
            if day_name in date_lower:
                days_ahead = day_num - now.weekday()
                if days_ahead <= 0:
                    days_ahead += 7
                target_date = now + timedelta(days=days_ahead)
                return target_date.strftime("%Y-%m-%d")
        
        try:
            parsed_date = parser.parse(date_phrase, fuzzy=True, default=now)
            return parsed_date.strftime("%Y-%m-%d")
        except:
            return None
    
    def _normalize_time(self, time_phrase: str) -> str:
        time_lower = time_phrase.lower().strip()
        time_lower = time_lower.replace(".", ":").replace(" ", "")
        
        numbers = re.findall(r'\d+', time_phrase)
        if not numbers:
            return None
        
        hour = int(numbers[0])
        minute = int(numbers[1]) if len(numbers) > 1 else 0
        
        if "pm" in time_lower and hour != 12:
            hour += 12
        elif "am" in time_lower and hour == 12:
            hour = 0
        elif hour < 12 and "pm" not in time_lower and "am" not in time_lower:
            # Smart default: If hour is 1-7, assume PM. If 8-11, assume AM. 12 is PM (noon).
            if 1 <= hour <= 7:
                hour += 12
            # 8, 9, 10, 11 are usually AM for medical appointments.
            # 12 without indicator is usually noon (12:00).
        
        if hour < 0 or hour > 23 or minute < 0 or minute > 59:
            return None
        
        return f"{hour:02d}:{minute:02d}"
    
    def _is_absolute_date(self, date_phrase: str) -> bool:
        return bool(re.search(r'\d', date_phrase))

normalize_service = NormalizeService()