from fastapi import FastAPI
import logging

app = FastAPI(title="CHRONOS Notification Service")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@app.get("/")
def home():
    return {"message": "Notification Service Running"}


@app.post("/notify")
def notify(data: dict):
    """
    Receives actions and sends notifications
    """

    actions = data.get("actions", [])

    for action in actions:
        if action["type"] == "ALERT":
            logger.warning(f"🚨 ALERT: {action['message']}")

        elif action["type"] == "PROCUREMENT":
            logger.info(f"📦 PROCUREMENT: {action['message']}")

        else:
            logger.info("✅ NORMAL: No issues")

    return {
        "status": "notifications_processed",
        "actions_count": len(actions)
    }