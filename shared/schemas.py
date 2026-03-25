from pydantic import BaseModel, Field
from typing import Dict, List
from enum import Enum


# ==============================
# BASE STRUCTURE (used everywhere)
# ==============================

class BaseEvent(BaseModel):
    request_id: str
    timestamp: str
    source: str


# ==============================
# VISION DATA (from CCTV)
# ==============================

class TableObjects(BaseModel):
    table_id: str
    objects: Dict[str, int]   # example: {"beer": 2, "plate": 3}
    confidence: float = Field(ge=0.0, le=1.0)


class VisionEvent(BaseEvent):
    camera_id: str
    tables: List[TableObjects]


# ==============================
# POS DATA (billing system)
# ==============================

class POSData(BaseModel):
    table_id: str
    items_billed: Dict[str, int]
    last_updated: str


# ==============================
# FORECAST INPUT/OUTPUT
# ==============================

class ForecastInput(BaseModel):
    temperature: float
    rain: float
    humidity: float
    day_of_week: int
    event_flag: int
    historical_sales: float


class ForecastOutput(BaseModel):
    predicted_demand: float
    confidence: float
    model_version: str


# ==============================
# RECONCILIATION OUTPUT
# ==============================

class Severity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class Discrepancy(BaseModel):
    table_id: str
    mismatch: Dict[str, int]
    severity: Severity
    confidence: float
    action_required: bool