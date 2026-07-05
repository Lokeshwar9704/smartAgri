import os
import sys
import time
import subprocess
import httpx
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("smartagri.verification")

# Add backend directory to python path to allow direct imports
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend"))

from app.ml.inference import evaluate_soil_health, recommend_crops, predict_crop_yield
from app.services.assistant_service import AssistantService

def run_local_unit_tests():
    logger.info("=== Running local function integration tests ===")
    
    # 1. Test Soil Health
    res_soil = evaluate_soil_health(70, 50, 80, 6.5)
    logger.info(f"Soil Score: {res_soil['score']} | Class: {res_soil['condition']}")
    assert res_soil['score'] > 0
    
    # 2. Test Crop recommendations
    res_crops = recommend_crops(75, 50, 85, 25.0, 78.0, 6.5, 120.0)
    logger.info(f"Top Recommended Crop: {res_crops[0]['crop']}")
    assert len(res_crops) == 5
    
    # 3. Test Yield Predictions
    res_yield = predict_crop_yield("Rice", 80, 55, 26, 150)
    logger.info(f"Expected Yield: {res_yield['expected_yield_tons']} Tons/Acre")
    assert res_yield['expected_yield_tons'] > 0
    
    # 4. Test Assistant chat response
    # Will run in local mock fallback mode if Ollama is down
    import asyncio
    chat_res = asyncio.run(AssistantService.chat("What fertilizer do I need for nitrogen deficiency?", "test_user"))
    logger.info("Chat Assistant Response Sample:")
    logger.info(chat_res[:200] + "...")
    assert "Urea" in chat_res or "context" in chat_res
    
    logger.info("✅ Core ML and Assistant logic checks passed!")
    return True

def run_api_gateway_tests():
    logger.info("\n=== Running API Gateway Endpoints Integration Tests ===")
    
    # 1. Start FastAPI server in background
    cmd = [sys.executable, "-m", "uvicorn", "app.main:asgi_app", "--host", "127.0.0.1", "--port", "8005"]
    backend_cwd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend")
    
    proc = subprocess.Popen(cmd, cwd=backend_cwd)
    
    # Dynamic polling loop to wait for server initialization
    client = httpx.Client(base_url="http://127.0.0.1:8005", timeout=20.0)
    server_online = False
    logger.info("Waiting for FastAPI server to initialize (up to 25s)...")
    
    for attempt in range(25):
        if proc.poll() is not None:
            logger.error("FastAPI server process terminated prematurely.")
            break
        try:
            resp = client.get("/")
            if resp.status_code == 200:
                server_online = True
                logger.info("FastAPI server is online and responding!")
                break
        except httpx.HTTPError:
            time.sleep(1.0)
            
    if not server_online:
        logger.error("FastAPI server failed to start or respond in time.")
        proc.terminate()
        try:
            proc.communicate(timeout=2.0)
        except Exception as e:
            logger.error(f"Could not terminate process: {e}")
        return False
        
    try:
        # Test 1: Register User
        test_username = f"farmer_{int(time.time())}"
        reg_payload = {
            "username": test_username,
            "email": f"{test_username}@farmlink.com",
            "password": "strongpassword123",
            "role": "farmer"
        }
        resp_reg = client.post("/api/auth/register", json=reg_payload)
        logger.info(f"Register User status: {resp_reg.status_code}")
        assert resp_reg.status_code == 201
        
        # Test 2: Login User
        login_payload = {
            "username": test_username,
            "password": "strongpassword123"
        }
        resp_log = client.post("/api/auth/login", json=login_payload)
        logger.info(f"Login User status: {resp_log.status_code}")
        assert resp_log.status_code == 200
        token = resp_log.json()["access_token"]
        
        # Configure auth headers
        headers = {"Authorization": f"Bearer {token}"}
        
        # Test 3: Get Dashboard summary
        resp_dash = client.get("/api/dashboard/summary", headers=headers)
        logger.info(f"Get Dashboard summary status: {resp_dash.status_code}")
        assert resp_dash.status_code == 200
        
        # Test 4: Run Soil Diagnostic
        soil_payload = {"nitrogen": 75, "phosphorus": 45, "potassium": 80, "ph": 6.8}
        resp_soil = client.post("/api/predictions/soil", json=soil_payload, headers=headers)
        logger.info(f"Soil prediction status: {resp_soil.status_code}")
        assert resp_soil.status_code == 200
        
        # Test 5: Run Crop recommendation
        crop_payload = {
            "nitrogen": 75, "phosphorus": 45, "potassium": 80, 
            "temperature": 24.5, "humidity": 80.0, "ph": 6.8, "rainfall": 150.0
        }
        resp_crop = client.post("/api/predictions/crop", json=crop_payload, headers=headers)
        logger.info(f"Crop recommendation status: {resp_crop.status_code}")
        assert resp_crop.status_code == 200
        
        # Test 6: Run Yield Predictor
        yield_payload = {
            "crop": "Rice",
            "soil_score": 85,
            "moisture": 60,
            "temperature": 26,
            "rainfall": 180
        }
        resp_yield = client.post("/api/predictions/yield", json=yield_payload, headers=headers)
        logger.info(f"Yield predictor status: {resp_yield.status_code}")
        assert resp_yield.status_code == 200
        
        # Test 7: Run Irrigation scheduler
        irrig_payload = {
            "soil_moisture": 32,
            "rain_probability": 15,
            "crop_type": "Rice"
        }
        resp_irrig = client.post("/api/predictions/irrigation", json=irrig_payload, headers=headers)
        logger.info(f"Irrigation schedule status: {resp_irrig.status_code}")
        assert resp_irrig.status_code == 200
        
        # Test 8: Chat Assistant query
        chat_payload = {"message": "Is my soil health optimal?"}
        resp_chat = client.post("/api/assistant/chat", json=chat_payload, headers=headers)
        logger.info(f"Chat assistant status: {resp_chat.status_code}")
        assert resp_chat.status_code == 200
        
        # Test 9: Get weather forecast
        resp_weather = client.get("/api/weather/forecast?city=Hyderabad&lat=17.385&lon=78.48", headers=headers)
        logger.info(f"Weather forecast status: {resp_weather.status_code}")
        assert resp_weather.status_code == 200
        
        logger.info("=== ALL API ENDPOINTS PASSED SUCCESSFULLY! ===")
        return True
        
    except AssertionError as e:
        logger.error(f"Integration Check Failed: {e}")
        return False
    finally:
        logger.info("Shutting down background API server...")
        proc.terminate()
        proc.wait()

def run_verification():
    unit_ok = run_local_unit_tests()
    if not unit_ok:
        sys.exit(1)
        
    api_ok = run_api_gateway_tests()
    if not api_ok:
        sys.exit(1)
        
    logger.info("\n🎉 Verification process completed successfully. Platform is ready for production.")
    
if __name__ == "__main__":
    run_verification()
