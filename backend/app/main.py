import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import socketio

from app.config import settings
from app.database.connection import init_db
from app.services.mqtt_service import start_mqtt_listener
from app.routers import auth, dashboard, predictions, disease, weather, iot, assistant, admin

# Setup logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("smartagri.main")

# Initialize socketio server
sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*")

# Create FastAPI App
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Production-grade AI-powered Precision Agriculture Platform Gateway API.",
    version="1.0.0"
)

# CORS Policy configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(predictions.router)
app.include_router(disease.router)
app.include_router(weather.router)
app.include_router(iot.router)
app.include_router(assistant.router)
app.include_router(admin.router)

# Mount static folder for OpenCV diagnostic leaf uploads
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(BASE_DIR, "static")
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Bind FastAPI lifecycle events
@app.on_event("startup")
async def startup_event():
    logger.info("Initializing database connections...")
    await init_db()
    
    logger.info("Starting background MQTT Telemetry subscriber listener...")
    start_mqtt_listener(sio)

@app.get("/")
def read_root():
    return {"message": f"Welcome to the {settings.PROJECT_NAME} Gateway API. Check /docs for Swagger."}

# Socket.IO Event Handlers
@sio.event
async def connect(sid, environ):
    logger.info(f"Socket.IO client connected: {sid}")

@sio.event
async def disconnect(sid):
    logger.info(f"Socket.IO client disconnected: {sid}")

@sio.event
async def test_message(sid, data):
    logger.info(f"Received message from client {sid}: {data}")
    await sio.emit("response", {"data": "Connection Verified!"}, room=sid)

# Wrap FastAPI application inside Socket.IO ASGI wrapper app
asgi_app = socketio.ASGIApp(sio, app)
