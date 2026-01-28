from app.utils.ai_helper import ai_helper

class AppointmentService:
    
    def finalize_appointment(self, entities: dict, normalized: dict) -> dict:
        try:
            # Support 'department' (primary) or 'service' (alias)
            department = entities.get("department") or entities.get("service") or ""
            formal_department = ai_helper.normalize_department(department) 
            
            appointment = {
                "department": formal_department,
                "date": normalized.get("date"),
                "time": normalized.get("time"),
                "tz": normalized.get("tz", "Asia/Kolkata")
            }
            
            return {
                "appointment": appointment,
                "status": "ok"
            }
        except Exception as e:
            print(f"Appointment finalization error: {e}")
            return {
                "status": "error",
                "message": "Could not finalize appointment"
            }

appointment_service = AppointmentService()
