from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, status
from typing import Dict, Any
from app.auth.helpers import get_current_user, require_farmer
from app.ml.disease_detection import detect_disease
import app.database.connection as db_conn
from datetime import datetime

router = APIRouter(prefix="/api/disease", tags=["Disease Detection"])

@router.post("/detect")
async def upload_and_detect_disease(
    file: UploadFile = File(...),
    current_user: dict = Depends(require_farmer)
):
    """Upload a plant leaf image to identify diseases, get severity, bounding boxes, and treatment plans."""
    allowed_extensions = [".jpg", ".jpeg", ".png", ".webp"]
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format. Please upload one of: {allowed_extensions}"
        )
        
    try:
        file_bytes = await file.read()
        
        # Run detection pipeline (OpenCV contour + thresholding fallback)
        result = detect_disease(file_bytes, file.filename)
        
        # Insert report card into MongoDB
        report = {
            "user_id": str(current_user["_id"]),
            "filename": file.filename,
            "disease_name": result["disease_name"],
            "confidence": result["confidence"],
            "severity": result["severity"],
            "severity_pct": result["severity_pct"],
            "treatment": result["treatment"],
            "risk_level": result["risk_level"],
            "bounding_boxes": result["bounding_boxes"],
            "analyzed_image_url": result["analyzed_image_url"],
            "created_at": datetime.utcnow().isoformat()
        }
        
        insert_res = await db_conn.db["disease_reports"].insert_one(report)
        report["_id"] = str(insert_res.inserted_id)
        
        # Also trigger a dashboard notification event if Socket.IO is online
        from app.services.mqtt_service import sio_instance
        if sio_instance and result["disease_name"] != "Healthy Leaf":
            await sio_instance.emit("notification", {
                "type": "disease_alert",
                "title": f"Disease Detected: {result['disease_name']}",
                "message": f"Crop leaf exhibits {result['severity']} infection. Immediate action advised.",
                "timestamp": datetime.utcnow().isoformat()
            })
            
        return report
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Disease analysis failed: {str(e)}"
        )
        
import os
