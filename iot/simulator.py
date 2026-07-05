import time
import json
import random
import logging
import paho.mqtt.client as mqtt

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("smartagri.iot_simulator")

MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC = "farm/sensors/ESP32_SOIL_001"

def simulate_sensor_readings():
    """Generates random fluctuated agronomy metrics."""
    return {
        "device_id": "ESP32_SOIL_001",
        "nitrogen": round(random.uniform(60, 95), 1),
        "phosphorus": round(random.uniform(40, 60), 1),
        "potassium": round(random.uniform(70, 100), 1),
        "temperature": round(random.uniform(22.0, 31.0), 2),
        "humidity": round(random.uniform(55.0, 85.0), 2),
        "ph": round(random.uniform(6.0, 7.3), 2),
        "rainfall": round(random.uniform(80.0, 200.0), 2)
    }

def run():
    client = mqtt.Client()
    
    logger.info(f"Connecting to MQTT Broker at {MQTT_BROKER}:{MQTT_PORT}...")
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        logger.info("Successfully connected! Initializing periodic updates stream...")
    except Exception as e:
        logger.error(f"MQTT Broker connection failed: {e}. Make sure Docker Compose / Mosquitto is active.")
        return

    client.loop_start()

    try:
        while True:
            payload = simulate_sensor_readings()
            json_str = json.dumps(payload)
            
            logger.info(f"Publishing telemetry to {MQTT_TOPIC} -> {json_str}")
            client.publish(MQTT_TOPIC, json_str)
            
            time.sleep(5) # publish telemetry every 5 seconds
    except KeyboardInterrupt:
        logger.info("Simulator terminated by operator.")
    finally:
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    run()
