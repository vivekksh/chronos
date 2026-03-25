from fastapi import FastAPI, HTTPException
import requests
import logging

# ✅ IMPORT MEMORY STORE
from storage.memory_store import (
    store_reconciliation,
    store_forecast,
    store_actions,
    get_all_logs
)

app = FastAPI(title="CHRONOS Orchestrator")

# ==============================
# LOGGING
# ==============================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==============================
# SERVICE URLS
# ==============================

FORECAST_URL = "http://127.0.0.1:8000/predict"
RECON_URL = "http://127.0.0.1:8001/reconcile"
NOTIFICATION_URL = "http://127.0.0.1:8003/notify"


# ==============================
# HEALTH
# ==============================

@app.get("/")
def home():
    return {"message": "Orchestrator Running"}


@app.get("/health")
def health():
    return {"status": "ok"}


# ==============================
# LOG VIEW ENDPOINT (NEW)
# ==============================

@app.get("/logs")
def logs():
    return get_all_logs()


# ==============================
# MAIN PROCESS
# ==============================

@app.post("/process")
def process(data: dict):

    try:
        # -----------------------------
        # CALL RECONCILIATION SERVICE
        # -----------------------------
        recon_response = requests.post(
            RECON_URL,
            json={
                "vision": data["vision"],
                "pos": data["pos"]
            },
            timeout=5
        )

        recon = recon_response.json()

        # -----------------------------
        # CALL FORECAST SERVICE
        # -----------------------------
        forecast_response = requests.post(
            FORECAST_URL,
            json=data["forecast"],
            timeout=5
        )

        forecast = forecast_response.json()

        # ✅ STORE DATA
        store_reconciliation(recon)
        store_forecast(forecast)

    except Exception as e:
        logger.error(f"Service call failed: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to communicate with services"
        )

    # ==============================
    # DECISION ENGINE
    # ==============================

    actions = []

    try:
        # Rule 1: Revenue leakage
        if recon.get("action_required") and recon.get("confidence", 0) > 0.7:
            actions.append({
                "type": "ALERT",
                "message": f"Unbilled items detected: {recon.get('mismatch', {})}"
            })

        # Rule 2: Demand spike
        if forecast.get("predicted_demand", 0) > data["forecast"]["historical_sales"] * 1.2:
            actions.append({
                "type": "PROCUREMENT",
                "message": "High demand expected. Increase stock."
            })

        # Rule 3: No issue
        if not actions:
            actions.append({
                "type": "NONE",
                "message": "All systems normal"
            })

        # ✅ STORE ACTIONS
        store_actions(actions)

    except Exception as e:
        logger.error(f"Decision logic failed: {e}")
        raise HTTPException(
            status_code=500,
            detail="Decision processing failed"
        )

    # ==============================
    # SEND NOTIFICATION
    # ==============================

    try:
        requests.post(
            NOTIFICATION_URL,
            json={"actions": actions},
            timeout=5
        )
    except Exception as e:
        logger.error(f"Notification failed: {e}")

    # ==============================
    # FINAL RESPONSE
    # ==============================

    return {
        "reconciliation": recon,
        "forecast": forecast,
        "actions": actions
    }