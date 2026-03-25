from fastapi import FastAPI, HTTPException
from shared.schemas import ForecastInput, ForecastOutput

import joblib
import numpy as np
import os
import logging

from forecast_service.config import settings


# ==============================
# LOGGING SETUP
# ==============================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ==============================
# APP INIT
# ==============================

app = FastAPI(title="CHRONOS Forecast Service")


# ==============================
# MODEL LOADING (SAFE WAY)
# ==============================

model = None


def load_model():
    global model
    try:
        if not os.path.exists(settings.MODEL_PATH):
            raise FileNotFoundError("Model file not found")

        model = joblib.load(settings.MODEL_PATH)
        logger.info("✅ Model loaded successfully")

    except Exception as e:
        logger.error(f"❌ Model loading failed: {e}")
        model = None


# Load model at startup
load_model()


# ==============================
# HEALTH CHECK
# ==============================

@app.get("/")
def home():
    return {"message": "Forecast Service Running"}


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_loaded": model is not None,
        "model_version": settings.MODEL_VERSION
    }


# ==============================
# PREDICTION ENDPOINT
# ==============================

@app.post("/predict", response_model=ForecastOutput)
def predict(data: ForecastInput):

    # 🚨 Fail safely if model not loaded
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Model not available"
        )

    try:
        features = np.array([[
            data.temperature,
            data.rain,
            data.humidity,
            data.day_of_week,
            data.event_flag,
            data.historical_sales
        ]])

        prediction = model.predict(features)[0]

        return ForecastOutput(
            predicted_demand=float(max(0, prediction)),
            confidence=0.75,
            model_version=settings.MODEL_VERSION
        )

    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )