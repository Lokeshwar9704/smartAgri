from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import Dict, Any, List
from app.auth.helpers import require_farmer
from app.ml.inference import evaluate_soil_health, recommend_crops, predict_crop_yield
import app.database.connection as db_conn
from datetime import datetime

router = APIRouter(prefix="/api/predictions", tags=["Predictions Engine"])

class SoilInput(BaseModel):
    nitrogen: float = Field(..., ge=0, le=150)
    phosphorus: float = Field(..., ge=0, le=150)
    potassium: float = Field(..., ge=0, le=250)
    ph: float = Field(..., ge=3.0, le=10.0)

class CropInput(BaseModel):
    nitrogen: float = Field(..., ge=0, le=150)
    phosphorus: float = Field(..., ge=0, le=150)
    potassium: float = Field(..., ge=0, le=250)
    temperature: float = Field(..., ge=0, le=50)
    humidity: float = Field(..., ge=0, le=100)
    ph: float = Field(..., ge=3.0, le=10.0)
    rainfall: float = Field(..., ge=0, le=400)

class YieldInput(BaseModel):
    crop: str = Field(..., min_length=2)
    soil_score: float = Field(..., ge=0, le=100)
    moisture: float = Field(..., ge=0, le=100)
    temperature: float = Field(..., ge=0, le=50)
    rainfall: float = Field(..., ge=0, le=400)

class IrrigationInput(BaseModel):
    soil_moisture: float = Field(..., ge=0, le=100)
    rain_probability: float = Field(..., ge=0, le=100)
    crop_type: str = Field(..., min_length=2)

@router.post("/soil")
async def predict_soil_health(
    payload: SoilInput,
    current_user: dict = Depends(require_farmer)
):
    """Diagnose soil nutrient levels. Calculates composite Soil Quality Score (0-100), classifications, and fertilizers."""
    user_id = str(current_user["_id"])
    
    result = evaluate_soil_health(
        n=payload.nitrogen,
        p=payload.phosphorus,
        k=payload.potassium,
        ph=payload.ph
    )
    
    report = {
        "user_id": user_id,
        "nitrogen": payload.nitrogen,
        "phosphorus": payload.phosphorus,
        "potassium": payload.potassium,
        "ph": payload.ph,
        "score": result["score"],
        "condition": result["condition"],
        "fertility_rating": result["fertility_rating"],
        "deductions": result["deductions"],
        "recommended_fertilizers": result["recommended_fertilizers"],
        "advisory_notes": result["advisory_notes"],
        "created_at": datetime.utcnow().isoformat()
    }
    
    insert_res = await db_conn.db["soil_reports"].insert_one(report)
    report["_id"] = str(insert_res.inserted_id)
    return report

@router.post("/crop")
async def get_crop_recommendation(
    payload: CropInput,
    current_user: dict = Depends(require_farmer)
):
    """Predict top 5 suitable crops based on soil composition and weather conditions using ML models."""
    user_id = str(current_user["_id"])
    
    recommendations = recommend_crops(
        n=payload.nitrogen,
        p=payload.phosphorus,
        k=payload.potassium,
        temp=payload.temperature,
        hum=payload.humidity,
        ph=payload.ph,
        rain=payload.rainfall
    )
    
    record = {
        "user_id": user_id,
        "inputs": payload.dict(),
        "recommendations": recommendations,
        "created_at": datetime.utcnow().isoformat()
    }
    
    insert_res = await db_conn.db["crop_recommendations"].insert_one(record)
    record["_id"] = str(insert_res.inserted_id)
    return record

@router.post("/yield")
async def predict_yield(
    payload: YieldInput,
    current_user: dict = Depends(require_farmer)
):
    """Predict crop yield (tons/acre) and flag potential crop stress risks."""
    user_id = str(current_user["_id"])
    
    result = predict_crop_yield(
        crop=payload.crop,
        soil_score=payload.soil_score,
        moisture=payload.moisture,
        temp=payload.temperature,
        rainfall=payload.rainfall
    )
    
    record = {
        "user_id": user_id,
        "crop": payload.crop,
        "soil_score": payload.soil_score,
        "moisture": payload.moisture,
        "temperature": payload.temperature,
        "rainfall": payload.rainfall,
        **result,
        "created_at": datetime.utcnow().isoformat()
    }
    
    insert_res = await db_conn.db["yield_predictions"].insert_one(record)
    record["_id"] = str(insert_res.inserted_id)
    return record

@router.post("/irrigation")
async def get_irrigation_recommendation(
    payload: IrrigationInput,
    current_user: dict = Depends(require_farmer)
):
    """Determine crop irrigation needs based on active soil moisture sensors and forecasted rainfall probabilities."""
    user_id = str(current_user["_id"])
    moisture = payload.soil_moisture
    rain_prob = payload.rain_probability
    crop = payload.crop_type.capitalize()
    
    irrigation_required = True
    water_quantity = 5000  # Default base (liters per acre)
    schedule = "Morning cycle (06:00 AM) to minimize evaporation losses."
    
    # 1. Evaluate water requirements based on crop species
    if crop in ["Rice", "Banana"]:
        water_quantity = 8500
    elif crop in ["Chickpeas", "Watermelon", "Mango"]:
        water_quantity = 3000
        
    # 2. Logic decision metrics
    if moisture > 65:
        irrigation_required = False
        schedule = "Soil moisture is optimal. Delay irrigation."
    elif rain_prob > 80:
        irrigation_required = False
        schedule = "High rain probability (>80%) forecast today. Delay irrigation."
    elif moisture < 35:
        # Severe water deficiency, increase quantity
        water_quantity = int(water_quantity * 1.3)
        schedule = "Critical soil dryness detected. Run immediate drip cycle."
    elif rain_prob > 40:
        # Moderate rain probability, decrease quantity
        water_quantity = int(water_quantity * 0.6)
        schedule = "Light rain expected. Run partial (60%) drip cycle."
        
    record = {
        "user_id": user_id,
        "soil_moisture": moisture,
        "rain_probability": rain_prob,
        "crop_type": crop,
        "irrigation_required": irrigation_required,
        "water_quantity_liters": water_quantity if irrigation_required else 0,
        "schedule": schedule,
        "created_at": datetime.utcnow().isoformat()
    }
    
    insert_res = await db_conn.db["irrigation_recommendations"].insert_one(record)
    record["_id"] = str(insert_res.inserted_id)
    return record
