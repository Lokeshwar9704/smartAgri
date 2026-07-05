from fastapi import APIRouter, Depends, status
from typing import Dict, Any, List
from app.auth.helpers import require_farmer
import app.database.connection as db_conn
from datetime import datetime

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard Summary"])

@router.get("/summary", response_model=Dict[str, Any])
async def get_dashboard_summary(current_user: dict = Depends(require_farmer)):
    """Aggregate primary database parameters to load the farmer's cockpit summary metrics."""
    user_id = str(current_user["_id"])
    
    # 1. Fetch latest soil report
    latest_soil = await db_conn.db["soil_reports"].find_one(
        {"user_id": user_id},
        sort=[("created_at", -1)]
    )
    if latest_soil:
        latest_soil["_id"] = str(latest_soil["_id"])
        
    # 2. Fetch latest crop recommendation
    latest_crop = await db_conn.db["crop_recommendations"].find_one(
        {"user_id": user_id},
        sort=[("created_at", -1)]
    )
    if latest_crop:
        latest_crop["_id"] = str(latest_crop["_id"])
        
    # 3. Fetch latest yield prediction
    latest_yield = await db_conn.db["yield_predictions"].find_one(
        {"user_id": user_id},
        sort=[("created_at", -1)]
    )
    if latest_yield:
        latest_yield["_id"] = str(latest_yield["_id"])
        
    # 4. Fetch latest irrigation recommendation
    latest_irrigation = await db_conn.db["irrigation_recommendations"].find_one(
        {"user_id": user_id},
        sort=[("created_at", -1)]
    )
    if latest_irrigation:
        latest_irrigation["_id"] = str(latest_irrigation["_id"])
        
    # 5. Fetch disease alerts count (recent 7 days where disease != Healthy Leaf)
    disease_alerts_count = await db_conn.db["disease_reports"].count_documents({
        "user_id": user_id,
        "disease_name": {"$ne": "Healthy Leaf"}
    })
    
    # 6. Fetch latest sensor telemetry from all devices
    cursor = db_conn.db["sensors"].find()
    devices = await cursor.to_list(length=10)
    for dev in devices:
        dev["_id"] = str(dev["_id"])
        
    # Compile dashboard payload
    return {
        "user": {
            "username": current_user["username"],
            "role": current_user["role"]
        },
        "soil_health": latest_soil or {
            "score": 0,
            "condition": "No Data",
            "fertility_rating": "N/A"
        },
        "crop_recommendation": latest_crop or {
            "recommendations": []
        },
        "yield_prediction": latest_yield or {
            "expected_yield_tons": 0.0,
            "production_estimate_bags_50kg": 0,
            "yield_category": "N/A"
        },
        "irrigation": latest_irrigation or {
            "irrigation_required": False,
            "schedule": "No active irrigation schedules registered."
        },
        "disease_alerts_count": disease_alerts_count,
        "active_devices": devices
    }
