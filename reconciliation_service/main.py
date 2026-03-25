from fastapi import FastAPI
from shared.schemas import VisionEvent, POSData, Discrepancy, Severity

app = FastAPI(title="CHRONOS Reconciliation Service")


@app.get("/")
def home():
    return {"message": "Reconciliation Service Running"}


@app.post("/reconcile")
def reconcile(vision: VisionEvent, pos: POSData):
    """
    Compare vision vs POS and find mismatches
    """

    mismatches = {}

    # Get first table from vision (simplified for now)
    table = vision.tables[0]

    for item, count in table.objects.items():
        billed = pos.items_billed.get(item, 0)

        if count > billed:
            mismatches[item] = count - billed

    severity = Severity.LOW

    if sum(mismatches.values()) >= 3:
        severity = Severity.HIGH
    elif sum(mismatches.values()) > 0:
        severity = Severity.MEDIUM

    return Discrepancy(
        table_id=table.table_id,
        mismatch=mismatches,
        severity=severity,
        confidence=table.confidence,
        action_required=len(mismatches) > 0
    )