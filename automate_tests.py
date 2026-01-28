import requests
import json
import time
import sys

# Configuration
BASE_URL = "http://127.0.0.1:8000"

def print_result(name, passed, output=None):
    if passed:
        print(f"✅ {name}: PASS")
    else:
        print(f"❌ {name}: FAIL")
        if output:
            print(f"   Error: {output}")

def run_test(name, url, method="POST", data=None):
    try:
        if method == "POST":
            response = requests.post(f"{BASE_URL}{url}", json=data)
        else:
            response = requests.get(f"{BASE_URL}{url}")
            
        if response.status_code == 200:
            print_result(name, True)
            return response.json()
        else:
            print_result(name, False, f"Status {response.status_code}")
            print(response.text)
            return None
    except requests.exceptions.ConnectionError:
        print_result(name, False, "Could not connect to server. Is it running?")
        sys.exit(1)
    except Exception as e:
        print_result(name, False, str(e))
        return None

def main():
    print("="*60)
    print("🚀 Starting Automated API Tests")
    print("="*60)
    
    # 1. Health Check
    run_test("Health Check", "/", method="GET")

    # 2. Step 1: OCR
    print("\n[Step 1] Testing OCR...")
    response = run_test("OCR Extraction", "/api/step1/ocr", data={"text": "Book dentist next Friday at 3pm"})
    
    # 3. Step 2: Entity Extraction
    print("\n[Step 2] Testing Entity Extraction...")
    # Use data from step 1 or mock it if step 1 failed
    raw_text = response.get("raw_text") if response else "Book dentist next Friday at 3pm"
    confidence = response.get("confidence") if response else 0.9
    
    response = run_test("Entity Extraction", "/api/step2/extract-entities", 
                       data={"raw_text": raw_text, "confidence": confidence})

    # 4. Step 3: Normalization
    print("\n[Step 3] Testing Normalization...")
    if response and "entities" in response:
        entities = response["entities"]
        conf = response.get("entities_confidence", 0.85)
    else:
        # Fallback for isolated testing
        entities = {"date_phrase": "next Friday", "time_phrase": "3pm", "department": "dentist"}
        conf = 0.9
        
    response = run_test("Date Normalization", "/api/step3/normalize", 
                       data={"entities": entities, "entities_confidence": conf})

    # 5. Step 4: Finalize
    print("\n[Step 4] Testing Finalization...")
    if response and "normalized" in response:
        normalized = response["normalized"]
    else:
        normalized = {"date": "2025-01-31", "time": "15:00", "tz": "Asia/Kolkata"}
        
    run_test("Finalize Appointment", "/api/step4/finalize", 
             data={"entities": entities, "normalized": normalized})

    # 6. Full Pipeline
    print("\n[Full Pipeline] Testing End-to-End...")
    run_test("Full Process", "/api/appointment/process", data={"text": "Book dentist next Friday at 3pm"})
    
    print("\n" + "="*60)
    print("🎉 Testing Complete")
    print("="*60)

if __name__ == "__main__":
    main()
