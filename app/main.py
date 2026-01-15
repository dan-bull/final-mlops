from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator
from pydantic import BaseModel
import joblib
import numpy as np
import os

app = FastAPI()
Instrumentator().instrument(app).expose(app)

# Надійний шлях до моделі
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "model", "model.pkl")
model = joblib.load(MODEL_PATH)

# Визначаємо структуру вхідних даних
class PredictionRequest(BaseModel):
    data: list[float]

def detect_drift(data):
    if np.mean(data) > 10: 
        print("🚨 ALERT: Drift detected!")
        return True
    return False

@app.post("/predict")
async def predict(request: PredictionRequest):
    # Отримуємо дані з моделі Pydantic
    input_data = np.array(request.data).reshape(1, -1)
    
    drift_status = detect_drift(input_data)
    prediction = model.predict(input_data)
    
    return {
        "prediction": prediction.tolist(), 
        "drift": drift_status
    }

@app.get("/health")
def health():
    return {"status": "ok"}