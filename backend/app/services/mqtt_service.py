import json
import logging
import threading
from datetime import datetime
import paho.mqtt.client as mqtt
from app.config import settings
import app.database.connection as db_conn

logger = logging.getLogger("smartagri.mqtt")
sio_instance = None  # Will be set from main.py

def set_sio_instance(sio):
    global sio_instance
    sio_instance = sio

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        logger.info(f"Connected successfully to MQTT Broker at {settings.MQTT_BROKER_HOST}")
        client.subscribe(settings.MQTT_TELEMETRY_TOPIC)
        logger.info(f"Subscribed to topic: {settings.MQTT_TELEMETRY_TOPIC}")
    else:
        logger.error(f"Failed to connect to MQTT Broker, return code: {rc}")

def on_message(client, userdata, msg):
    try:
        payload_str = msg.payload.decode("utf-8")
        logger.info(f"Received MQTT message on {msg.topic}: {payload_str}")
        
        payload = json.loads(payload_str)
        
        # Verify telemetry parameters
        required = ["device_id", "nitrogen", "phosphorus", "potassium", "temperature", "humidity", "ph", "rainfall"]
        if not all(k in payload for k in required):
            logger.warning("Telemetry payload missing required keys. Skipping logging.")
            return

        device_id = str(payload["device_id"])
        
        # Structure the sensor reading
        reading = {
            "device_id": device_id,
            "nitrogen": float(payload["nitrogen"]),
            "phosphorus": float(payload["phosphorus"]),
            "potassium": float(payload["potassium"]),
            "temperature": float(payload["temperature"]),
            "humidity": float(payload["humidity"]),
            "ph": float(payload["ph"]),
            "rainfall": float(payload["rainfall"]),
            "created_at": datetime.utcnow().isoformat()
        }
        
        # Log to MongoDB in a non-blocking way (spawns async task or writes mock)
        # Note: Since this callback runs in paho-mqtt client thread, we run the insert using asyncio
        loop = asyncio.get_event_loop()
        if loop.is_running():
            loop.create_task(save_and_broadcast(reading))
        else:
            # Fallback for sync or non-loop environments
            asyncio.run(save_and_broadcast(reading))
            
    except Exception as e:
        logger.error(f"Error handling MQTT telemetry message: {e}")

async def save_and_broadcast(reading):
    try:
        # Save to database
        await db_conn.db["sensor_readings"].insert_one(reading)
        
        # Update devices tracking collection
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
        
        # Broadcast via WebSockets Socket.IO
        if sio_instance:
            await sio_instance.emit("telemetry_update", reading)
            logger.info(f"Broadcasted live sensor telemetry for {reading['device_id']}")
    except Exception as e:
        logger.error(f"Error in save and broadcast task: {e}")

# Import asyncio here to avoid conflicts in main body
import asyncio

def start_mqtt_listener(sio):
    """Starts the MQTT telemetry client listener in a background daemon thread."""
    set_sio_instance(sio)
    
    def mqtt_thread():
        client = mqtt.Client()
        client.on_connect = on_connect
        client.on_message = on_message
        
        try:
            logger.info(f"Attempting background MQTT connection to {settings.MQTT_BROKER_HOST}:{settings.MQTT_BROKER_PORT}...")
            client.connect(settings.MQTT_BROKER_HOST, settings.MQTT_BROKER_PORT, 60)
            client.loop_forever()
        except Exception as e:
            logger.warning(f"Could not initialize background MQTT Listener: {e}. Live physical IoT integrations disabled.")
            
    t = threading.Thread(target=mqtt_thread, daemon=True)
    t.start()
