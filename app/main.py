from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.database import supabase
from app.ml_model import predict_phishing, MODEL_LOADED
import os


app = FastAPI(title="Phishing & Vulnerability ML API")

# CORS setup - Add your Vercel frontend URL here
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5173")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request/response validation
class ScanRequest(BaseModel):
    url: str
    user_id: str

class ScanResponse(BaseModel):
    status: str
    data: dict

@app.get("/health")
def health_check():
    return {"status": "healthy", "model_loaded": MODEL_LOADED}

@app.post("/api/scan", response_model=ScanResponse)
async def scan_url(payload: ScanRequest):
    url = payload.url
    user_id = payload.user_id

    if not url or not user_id:
        raise HTTPException(status_code=400, detail="URL and User ID are required")

    # 1. Run ML Classifier
    try:
        prediction = predict_phishing(url)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ML Prediction failed: {str(e)}")

    # 2. Save to Supabase
    scan_data = {
        "user_id": user_id,
        "target_url": url,
        "is_phishing": prediction["is_phishing"],
        "vulnerability_score": prediction["vulnerability_score"],
        "risk_rank": prediction["risk_rank"]
    }

    try:
        supabase.table("scans").insert(scan_data).execute()
    except Exception as e:
        # Log error but still return prediction to user so the UI doesn't hang
        print(f"Database insert failed: {str(e)}")

    return {"status": "success", "data": prediction}
