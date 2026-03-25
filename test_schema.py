from shared.schemas import VisionEvent

data = {
    "request_id": "abc123",
    "timestamp": "2026-03-25T12:00:00Z",
    "source": "vision",
    "camera_id": "cam_1",
    "tables": [
        {
            "table_id": "T1",
            "objects": {"beer": 2, "plate": 1},
            "confidence": 0.9
        }
    ]
}

event = VisionEvent(**data)

print(event)