import os

class Settings:
    MODEL_PATH = os.getenv("MODEL_PATH", "ml/model.pkl")
    MODEL_VERSION = os.getenv("MODEL_VERSION", "v1_xgboost")

settings = Settings()