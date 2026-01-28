import pytesseract
from PIL import Image
import io
import re

class OCRService:
    
    def extract_from_text(self, text: str) -> dict:
        return {
            "raw_text": text.strip(),
            "confidence": 0.90
        }
    
    def extract_from_image(self, image_bytes: bytes) -> dict:
        try:
            image = Image.open(io.BytesIO(image_bytes))
            image = image.convert('L')
            
            ocr_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            confidences = [int(conf) for conf in ocr_data['conf'] if int(conf) > 0]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            raw_text = pytesseract.image_to_string(image).strip()
            raw_text = self._clean_ocr_text(raw_text)
            
            return {
                "raw_text": raw_text,
                "confidence": round(avg_confidence / 100.0, 2)
            }
        except pytesseract.TesseractNotFoundError:
            print("OCR Error: Tesseract not found. Please install Tesseract-OCR.")
            return {
                "raw_text": "[Warning: Tesseract OCR not installed on server. Image text extraction skipped.]", 
                "confidence": 0.0
            }
        except Exception as e:
            print(f"OCR Error: {e}")
            return {"raw_text": "", "confidence": 0.0}
    
    def _clean_ocr_text(self, text: str) -> str:
        replacements = {'nxt': 'next', 'bk': 'book', '@': 'at'}
        cleaned = text
        for old, new in replacements.items():
            cleaned = re.sub(r'\b' + old + r'\b', new, cleaned, flags=re.IGNORECASE)
        return cleaned

ocr_service = OCRService()