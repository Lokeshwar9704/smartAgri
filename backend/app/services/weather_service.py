import httpx
import json
import logging
from datetime import datetime, timedelta
import app.database.connection as db_conn
from app.config import settings

logger = logging.getLogger("smartagri.weather")

class WeatherService:
    @staticmethod
    async def get_weather(lat: float = 17.3850, lon: float = 78.4867, city: str = "Hyderabad") -> dict:
        """Fetch current weather and 7-day forecast. Caches results in Redis."""
        cache_key = f"weather:{lat}:{lon}"
        
        # 1. Try fetching from Redis Cache
        try:
            cached_data = db_conn.redis_client.get(cache_key)
            if cached_data:
                logger.info(f"Weather cache hit for {lat}, {lon}")
                return json.loads(cached_data)
        except Exception as e:
            logger.warning(f"Error checking weather cache: {e}")
            
        # 2. Try OpenWeatherMap API if API key is set
        weather_payload = None
        if settings.WEATHER_API_KEY:
            try:
                logger.info(f"Fetching live weather from OpenWeatherMap for {lat}, {lon}")
                # Fetching 7-day forecast + current weather
                url = f"https://api.openweathermap.org/data/2.5/onecall?lat={lat}&lon={lon}&exclude=minutely,hourly&appid={settings.WEATHER_API_KEY}&units=metric"
                async with httpx.AsyncClient(timeout=5.0) as client:
                    resp = await client.get(url)
                    if resp.status_code == 200:
                        weather_payload = resp.json()
            except Exception as e:
                logger.error(f"Failed to fetch live weather from OWM API: {e}")

        # 3. Dynamic Mock Fallback (Realistic seasonal weather)
        if not weather_payload:
            logger.info("Generating realistic mock weather metrics.")
            weather_payload = WeatherService._generate_mock_weather(lat, lon, city)
            
        # Save to history log in MongoDB
        try:
            log_record = {
                "city": city,
                "lat": lat,
                "lon": lon,
                "temp": weather_payload["current"]["temp"],
                "humidity": weather_payload["current"]["humidity"],
                "description": weather_payload["current"]["weather"][0]["description"],
                "rain_probability": weather_payload["daily"][0].get("pop", 0) * 100,
                "timestamp": datetime.utcnow().isoformat()
            }
            await db_conn.db["weather_data"].insert_one(log_record)
        except Exception as e:
            logger.error(f"Error logging weather history to MongoDB: {e}")
            
        # 4. Cache in Redis for 1 Hour (3600 seconds)
        try:
            db_conn.redis_client.set(cache_key, json.dumps(weather_payload), ex=3600)
        except Exception as e:
            logger.warning(f"Error writing to weather cache: {e}")
            
        return weather_payload

    @staticmethod
    def _generate_mock_weather(lat: float, lon: float, city: str) -> dict:
        """Helper to create dynamic, structured 7-day mock weather forecast packets."""
        now = datetime.utcnow()
        # Create semi-random values anchored around average tropical agricultural weather
        base_temp = 28.5
        base_humidity = 65.0
        
        current = {
            "dt": int(now.timestamp()),
            "temp": base_temp,
            "feels_like": base_temp + 2.0,
            "pressure": 1012,
            "humidity": base_humidity,
            "dew_point": 21.0,
            "uvi": 8.5,
            "clouds": 40,
            "visibility": 10000,
            "wind_speed": 4.12,
            "wind_deg": 240,
            "weather": [
                {
                    "id": 802,
                    "main": "Clouds",
                    "description": "scattered clouds",
                    "icon": "03d"
                }
            ]
        }
        
        daily = []
        descriptions = [
            ("Rain", "moderate rain", "10d", 0.85),
            ("Clouds", "broken clouds", "04d", 0.15),
            ("Clear", "clear sky", "01d", 0.0),
            ("Rain", "light rain", "10d", 0.60),
            ("Clouds", "few clouds", "02d", 0.05),
            ("Rain", "heavy intensity rain", "09d", 0.95),
            ("Clear", "clear sky", "01d", 0.0)
        ]
        
        for i in range(7):
            day_time = now + timedelta(days=i)
            main_w, desc, icon, pop = descriptions[i % len(descriptions)]
            
            # fluctuate temps slightly
            day_temp = base_temp + (i % 3 - 1) * 1.5
            
            daily.append({
                "dt": int(day_time.timestamp()),
                "temp": {
                    "day": day_temp,
                    "min": day_temp - 5.0,
                    "max": day_temp + 4.0,
                    "night": day_temp - 3.0,
                    "eve": day_temp + 1.0,
                    "morn": day_temp - 2.0
                },
                "humidity": base_humidity + (i % 2) * 8.0,
                "wind_speed": 3.5 + i * 0.2,
                "clouds": 20 + i * 10,
                "pop": pop,  # Probability of precipitation (0.0 to 1.0)
                "weather": [
                    {
                        "id": 500 if "rain" in desc else 800 if "clear" in desc else 801,
                        "main": main_w,
                        "description": desc,
                        "icon": icon
                    }
                ]
            })
            
        return {
            "lat": lat,
            "lon": lon,
            "timezone": "Asia/Kolkata",
            "timezone_offset": 19800,
            "current": current,
            "daily": daily
        }
