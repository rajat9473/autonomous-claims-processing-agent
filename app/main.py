from fastapi import FastAPI, UploadFile, File
import pdfplumber
import re
import os
import tempfile

app = FastAPI(title="Autonomous Claims Processing Agent")

MANDATORY_FIELDS = [
    "policy_number",
    "incident_date",
    "incident_time",
    "location",
    "description",
    "estimated_damage"
]

def extract_text(path):
    if path.endswith(".pdf"):
        text = ""
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text
        return text
    else:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

def find(pattern, text):
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(1).strip() if match else None

def route_claim(data, missing):
    if missing:
        return "Manual Review", "Missing mandatory fields"

    description = data["description"].lower()

    if any(word in description for word in ["fraud", "fake", "staged"]):
        return "Investigation", "Suspicious keywords detected"

    if "injury" in description or "hospital" in description:
        return "Specialist Queue", "Injury-related claim"

    if data["estimated_damage"] < 25000:
        return "Fast Track", "Low claim amount"

    return "Manual Review", "Default routing"

@app.get("/")
def root():
    return {"message": "Claims Agent Running"}

@app.post("/process")
async def process_claim(file: UploadFile = File(...)):
    suffix = os.path.splitext(file.filename)[1]

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        temp_path = tmp.name

    text = extract_text(temp_path)

    extracted = {
        "policy_number": find(r"policy\s*number[:\s]*([A-Z0-9\-]+)", text),
        "incident_date": find(r"incident\s*date[:\s]*([\d\/\-]+)", text),
        "incident_time": find(r"incident\s*time[:\s]*([\d:]+)", text),
        "location": find(r"location[:\s]*([A-Za-z0-9 ,\-]+)", text),
        "description": find(r"description[:\s]*([\s\S]+)", text),
        "estimated_damage": (
            float(find(r"(?:estimate|damage)[:\s]*₹?([\d,]+)", text).replace(",", ""))
            if find(r"(?:estimate|damage)[:\s]*₹?([\d,]+)", text)
            else None
        )
    }

    missing = [field for field in MANDATORY_FIELDS if not extracted[field]]

    route, reason = route_claim(extracted, missing)

    return {
        "extractedFields": extracted,
        "missingFields": missing,
        "recommendedRoute": route,
        "reasoning": reason
    }
