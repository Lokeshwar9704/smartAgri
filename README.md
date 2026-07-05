# SmartAgri: Production-Grade Smart Agriculture Platform

SmartAgri is a production-level, containerized precision agriculture platform. Leveraging IoT telemetry streams, machine learning classification, OpenCV image scanning, and LangChain conversational RAG, it supports farmers and agricultural managers in monitoring soil health parameters, predicting crop yields, identifying foliage leaf diseases, and automating drip irrigation schedules.

---

## 📁 Repository Structure

```
project/
├── backend/
│   ├── app/
│   │   ├── auth/             # JWT encryption & Password verification
│   │   ├── database/         # MongoDB Atlas (Motor) & Redis caching clients
│   │   ├── routers/          # API Routers (Auth, Predictions, Telemetry, Weather, Chat)
│   │   ├── schemas/          # Pydantic validation schemas
│   │   ├── ml/               # Scikit-learn Random Forest, Yield, and OpenCV Leaf Analysis
│   │   ├── services/         # MQTT subscriber background task, Weather, LangChain RAG
│   │   ├── config.py         # Pydantic base settings
│   │   └── main.py           # FastAPI server & Socket.IO mounting wrapper
│   ├── requirements.txt      # Python library dependencies
│   └── Dockerfile            # FastAPI backend container
│
├── frontend/
│   ├── src/
│   │   ├── components/       # Frosted glass sidebar and layouts
│   │   ├── context/          # React Auth context
│   │   ├── pages/            # Views (Dashboard, Prediction Forms, Leaf Scan, Weather, AI Chat, Admin)
│   │   ├── services/         # Axios and Socket.IO client connectors
│   │   ├── App.tsx           # Route gates definition
│   │   └── main.tsx          # App bootstrapper
│   ├── package.json          # React, Tailwind, and Recharts dependencies
│   ├── tailwind.config.js    # Styling configurations
│   ├── postcss.config.js     # PostCSS setup
│   └── Dockerfile            # Nginx React webserver container
│
├── iot/
│   ├── esp32_mqtt.ino        # ESP32 C++ hardware broker publisher
│   └── simulator.py          # Python MQTT telemetry node simulator
│
├── mlops/
│   ├── dvc.yaml              # DVC dataset pipeline configuration
│   └── mlflow_tracking.py    # Experiments logging metrics
│
├── docker-compose.yml        # Orchestrates Mongo, Redis, Mosquitto, API, Nginx Proxy
├── mosquitto.conf            # Mosquitto MQTT server settings
├── nginx.conf                # Reverse proxy mapping ports
└── README.md                 # Project manual
```

---

## 🚀 Quick Start (Production Setup)

Follow these steps to deploy the entire containerized architecture:

### Prerequisites
- Install **Docker** and **Docker Compose**.
- Install **Python 3.12** and **Node.js 20+** (if executing local developer configurations).

### Setup Environment
Create a `.env` configuration file in the root workspace folder:
```env
MONGO_URI=mongodb://mongodb:27017
REDIS_HOST=redis
REDIS_PORT=6379
MQTT_BROKER_HOST=mosquitto
MQTT_BROKER_PORT=1883
JWT_SECRET_KEY=7db5bc78c2e646fd1b22e1de2fbf24e9ad2ff7b5fa3efb27e85c2c4d62a74c10
WEATHER_API_KEY=your_openweathermap_api_key_here
OLLAMA_HOST=http://host.docker.internal:11434
```

### Launch Container Cluster
Spin up all services (MongoDB, Redis, Mosquitto, FastAPI backend, React UI, and Nginx reverse proxy):
```bash
docker compose up --build -d
```
The application will boot and compile. Access the web dashboard by navigating to `http://localhost`.

---

## ⚡ Developer Installation & Local Running

If running outside Docker containers:

### 1. Model Training & Database Initialization
Install requirements and train the ML classifiers:
```bash
cd backend
pip install -r requirements.txt
python app/ml/train_model.py
```
This generates `best_model.joblib`, `scaler.joblib`, and `label_encoder.joblib` inside the `models/` directory.

### 2. Start Backend API Gateway
```bash
# From the backend directory
python main.py
```
Uvicorn will expose port `8000`. Navigate to `http://localhost:8000/docs` to examine the OpenAPI Swagger definitions.

### 3. Start Frontend Web Server
```bash
cd ../frontend
npm install
npm run dev
```
Vite will expose the dev server on port `5173`. Open `http://localhost:5173` in your browser.

### 4. Run Telemetry Simulator
```bash
# In a new terminal window
cd ../iot
pip install paho-mqtt
python simulator.py
```
The simulator publishes soil telemetry data packets to the MQTT broker, triggering real-time charts rendering updates in the React frontend!

---

## 📡 API Endpoints Summary

### Authentication (`/api/auth`)
- `POST /register`: Enroll user account details.
- `POST /login`: Log in credentials, return JWT access tokens.
- `GET /me`: Fetch authenticated profile credentials.

### Predictions (`/api/predictions`)
- `POST /soil`: Compiles soil quality score metrics and fertilizer advisory.
- `POST /crop`: Runs ML Random Forest to recommend crop suitability ranks.
- `POST /yield`: Formulates agricultural tons/acre production yield estimates.
- `POST /irrigation`: Advises active water scheduling quantities.

### Leaf Scan Disease Detector (`/api/disease`)
- `POST /detect`: Accepts uploaded leaf photo files, outlines necrotic spots with bounding boxes, calculates infection severity percentages, and outlines remedy actions.

### AI Farming Agent (`/api/assistant`)
- `POST /chat`: RAG chatbot using LangChain and local vector document retrievals.
- `GET /history`: Fetch previous conversational query histories.

### Administrative Console (`/api/admin`)
- `GET /users`: List registered nodes.
- `DELETE /users/{username}`: Terminate a user account.
- `GET /analytics`: Database volumes counters, API request rates.
- `GET /models`: MLflow comparisons on RandomForest, XGBoost, and DecisionTree.
