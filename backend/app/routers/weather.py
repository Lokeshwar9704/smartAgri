from fastapi import APIRouter, Depends, Query, status
from typing import Dict, Any
from app.auth.helpers import require_farmer
from app.services.weather_service import WeatherService
import app.database.connection as db_conn

router = APIRouter(prefix="/api/weather", tags=["Weather Integration"])

@router.get("/forecast")
async def get_weather_forecast(
    city: str = Query("Hyderabad", description="Target agricultural city location"),
    lat: float = Query(17.3850, description="Latitude coordinate"),
    lon: float = Query(78.4867, description="Longitude coordinate"),
    current_user: dict = Depends(require_farmer)
):
    """Retrieve current microclimate parameters and 7-day agricultural forecasts."""
    weather = await WeatherService.get_weather(lat=lat, lon=lon, city=city)
    return weather

@router.get("/history")
async def get_weather_history(
    city: str = Query("Hyderabad"),
    limit: int = Query(30),
    current_user: dict = Depends(require_farmer)
):
    """Retrieve logged agricultural weather data over time."""
    cursor = db_conn.db["weather_data"].find({"city": city})
    records = await cursor.to_list(length=limit)
    for r in records:
        r["_id"] = str(r["_id"])
    # Sort descending
    records.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
    return records
