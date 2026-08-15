import json
from datetime import datetime

def analyze_vitals(bp, heart_rate):
    bp_status = "Normal"
    heart_status = "Normal"

    if bp > 140:
        bp_status = "High"
    elif bp < 90:
        bp_status = "Low"

    if heart_rate > 100:
        heart_status = "High"
    elif heart_rate < 60:
        heart_status = "Low"

    record = {
        "bp": bp,
        "heart_rate": heart_rate,
        "bp_status": bp_status,
        "heart_status": heart_status,
        "timestamp": str(datetime.now())
    }

    with open("health_record.json", "a") as f:
        f.write(json.dumps(record) + "\n")

    return record
