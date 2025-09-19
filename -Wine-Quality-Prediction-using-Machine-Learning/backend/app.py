# backend/app.py
import os
import joblib
import uvicorn
import numpy as np
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

# Base directory for this file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Candidate locations for model/scaler
MODEL_FILENAMES = ['wine_quality_model.joblib', 'wine_quality_model.pkl']
SCALER_FILENAMES = ['wine_scaler.joblib', 'wine_scaler.pkl']

def find_file_in_locations(filenames, search_dirs):
    for d in search_dirs:
        for f in filenames:
            path = os.path.join(d, f)
            if os.path.isfile(path):
                return path
    return None

# search directories: backend folder and parent (in case project root differs)
SEARCH_DIRS = [BASE_DIR, os.path.join(BASE_DIR, '..')]

MODEL_PATH = find_file_in_locations(MODEL_FILENAMES, SEARCH_DIRS)
SCALER_PATH = find_file_in_locations(SCALER_FILENAMES, SEARCH_DIRS)

model = None
scaler = None

try:
    if MODEL_PATH is None or SCALER_PATH is None:
        raise FileNotFoundError(f"Model file or scaler file not found. Searched: {SEARCH_DIRS}")
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    print(f"Loaded model: {MODEL_PATH}")
    print(f"Loaded scaler: {SCALER_PATH}")
except Exception as e:
    print("Error loading model or scaler:", e)
    # model/scaler remain None, endpoints will return helpful error

# Pydantic model for POST /predict JSON
class WineFeatures(BaseModel):
    features: List[float]

app = FastAPI(title="Wine Quality Predictor")

# Allow cross origin requests (useful during frontend dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change to specific origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend static files. We expect frontend/ directory next to backend/ or at ../frontend
STATIC_DIR_CANDIDATES = [
    os.path.join(BASE_DIR, 'frontend'),
    os.path.join(BASE_DIR, '..', 'frontend')
]
STATIC_DIR = next((d for d in STATIC_DIR_CANDIDATES if os.path.isdir(d)), None)

if STATIC_DIR:
    # mount at root /static
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
else:
    print("Warning: frontend folder not found. Static files won't be served by FastAPI.")

@app.get("/", response_class=HTMLResponse)
async def index():
    # Serve index.html from STATIC_DIR if available
    if STATIC_DIR:
        index_path = os.path.join(STATIC_DIR, "index.html")
        if os.path.isfile(index_path):
            with open(index_path, "r", encoding="utf-8") as f:
                return HTMLResponse(content=f.read(), status_code=200)
    # fallback message
    return HTMLResponse("<h3>Frontend not found. Put frontend files in a 'frontend' folder next to backend.</h3>", status_code=200)

@app.post("/predict")
async def predict(data: WineFeatures):
    if model is None or scaler is None:
        raise HTTPException(status_code=503, detail="Model or scaler not loaded on server.")
    if not isinstance(data.features, list):
        raise HTTPException(status_code=400, detail="features must be a list of 11 numeric values.")
    if len(data.features) != 11:
        raise HTTPException(status_code=400, detail=f"Expected 11 features, received {len(data.features)}.")
    try:
        arr = np.asarray(data.features, dtype=float).reshape(1, -1)
        scaled = scaler.transform(arr)
        pred = model.predict(scaled)
        # If model supports predict_proba, include probability
        proba = None
        if hasattr(model, "predict_proba"):
            proba = model.predict_proba(scaled).tolist()
        label = "Good Quality Wine" if int(pred[0]) == 1 else "Bad Quality Wine"
        return JSONResponse(content={"prediction": label, "raw_prediction": int(pred[0]), "probabilities": proba})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {e}")

# Simple health endpoint
@app.get("/health")
def health():
    ok = model is not None and scaler is not None
    return {"status": "ok" if ok else "model_missing"}

if __name__ == "__main__":
    uvicorn.run("backend.app:app", host="0.0.0.0", port=8000, reload=True)
