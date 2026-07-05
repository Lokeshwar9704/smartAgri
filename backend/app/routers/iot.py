from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Dict, Any
from app.auth.helpers import get_current_user, require_farmer
import app.database.connection as db_conn
from datetime import datetime

router = APIRouter(prefix="/api/iot", tags=["IoT Telemetry"])

@router.get("/devices", response_model=List[Dict[str, Any]])
async def get_devices(current_user: dict = Depends(require_farmer)):
    """Retrieve list of all active sensor nodes and their current online status."""
    cursor = db_conn.db["sensors"].find()
    devices = await cursor.to_list(length=100)
    for dev in devices:
        dev["_id"] = str(dev["_id"])
    return devices

@router.get("/history/{device_id}", response_model=List[Dict[str, Any]])
async def get_device_history(device_id: str, limit: int = 50, current_user: dict = Depends(require_farmer)):
    """Fetch chronological historical sensor data logged from a specific ESP32 node."""
    cursor = db_conn.db["sensor_readings"].find({"device_id": device_id})
    # Since we want recent readings, we sort by date. Motor does this via cursor adjustments
    # If using MockDatabase it supports to_list, but if MongoDB is active we can sort.
    # To support both, we can sort the list in python or database if active
    readings = await cursor.to_list(length=limit)
    for rd in readings:
        rd["_id"] = str(rd["_id"])
    # Sort descending by date
    readings.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    return readings[:limit]

@router.post("/telemetry", status_code=status.HTTP_201_CREATED)
async def post_telemetry_reading(payload: Dict[str, Any]):
    """REST API endpoint for direct HTTP telemetry postings (alternative to MQTT)."""
    required = ["device_id", "nitrogen", "phosphorus", "potassium", "temperature", "humidity", "ph", "rainfall"]
    if not all(k in payload for k in required):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Telemetry payload missing required parameters: {required}"
        )
        
    reading = {
        "device_id": str(payload["device_id"]),
        "nitrogen": float(payload["nitrogen"]),
        "phosphorus": float(payload["phosphorus"]),
        "potassium": float(payload["potassium"]),
        "temperature": float(payload["temperature"]),
        "humidity": float(payload["humidity"]),
        "ph": float(payload["ph"]),
        "rainfall": float(payload["rainfall"]),
        "created_at": datetime.utcnow().isoformat()
    }
    
    await db_conn.db["sensor_readings"].insert_one(reading)
    
    await db_conn.db["sensors"].update_one(
        {"device_id": reading["device_id"]},
        {
            "$set": {
                "status": "Online",
                "last_reading": reading,
                "updated_at": datetime.utcnow().isoformat()
            }
        },
        upsert=True
    )
    
    # Broadcast to Socket.IO clients if imported
    from app.services.mqtt_service import sio_instance
    if sio_instance:
        await sio_instance.emit("telemetry_update", reading)
        
    return {"message": "Telemetry logged successfully", "device_id": reading["device_id"]}
