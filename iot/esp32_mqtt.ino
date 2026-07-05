#include <WiFi.h>
#include <PubSubClient.h> // PubSubClient library by Nick O'Leary
#include <ArduinoJson.h>  // ArduinoJson library by Benoit Blanchon

// WiFi settings
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// MQTT settings
const char* mqttServer = "192.168.1.50"; // Replace with your host Nginx/Mosquitto server IP
const int mqttPort = 1883;
const char* mqttTopic = "farm/sensors/ESP32_SOIL_001";

WiFiClient espClient;
PubSubClient client(espClient);

void setup_wifi() {
  delay(10);
  Serial.print("Connecting to WiFi: ");
  Serial.println(ssid);
  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWiFi connected successfully!");
  Serial.print("IP address: ");
  Serial.println(WiFi.localIP());
}

void reconnect() {
  while (!client.connected()) {
    Serial.print("Attempting MQTT connection...");
    String clientId = "ESP32Client-";
    clientId += String(random(0xffff), HEX);
    
    if (client.connect(clientId.c_str())) {
      Serial.println("connected to MQTT broker!");
    } else {
      Serial.print("failed, rc=");
      Serial.print(client.state());
      Serial.println(" retrying in 5 seconds...");
      delay(5000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  setup_wifi();
  client.setServer(mqttServer, mqttPort);
}

void loop() {
  if (!client.connected()) {
    reconnect();
  }
  client.loop();

  // Publish telemetry every 30 seconds
  static unsigned long lastMsg = 0;
  unsigned long now = millis();
  
  if (now - lastMsg > 30000) {
    lastMsg = now;

    // Simulate sensor readings (replace with actual digitalRead/analogRead sensor interfaces)
    float temp = 24.0 + (random(0, 100) / 10.0);
    float hum = 60.0 + (random(0, 300) / 10.0);
    float ph = 6.0 + (random(0, 15) / 10.0);
    float rain = random(50, 250);
    float n = random(40, 110);
    float p = random(30, 80);
    float k = random(40, 140);

    // Structure JSON payload
    StaticJsonDocument<256> doc;
    doc["device_id"] = "ESP32_SOIL_001";
    doc["nitrogen"] = n;
    doc["phosphorus"] = p;
    doc["potassium"] = k;
    doc["temperature"] = temp;
    doc["humidity"] = hum;
    doc["ph"] = ph;
    doc["rainfall"] = rain;

    String jsonString;
    serializeJson(doc, jsonString);

    Serial.print("Publishing telemetry: ");
    Serial.println(jsonString);
    
    client.publish(mqttTopic, jsonString.c_str());
  }
}
