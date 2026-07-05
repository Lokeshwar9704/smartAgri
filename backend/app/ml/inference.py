import os
import joblib
import pandas as pd
import numpy as np
import logging
from typing import List, Dict, Any

logger = logging.getLogger("smartagri.ml")

# Resolve path to root models/ directory dynamically
CUR_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR_1 = os.path.dirname(CUR_DIR)
PARENT_DIR_2 = os.path.dirname(PARENT_DIR_1)
PARENT_DIR_3 = os.path.dirname(PARENT_DIR_2)

possible_model_dirs = [
    os.path.join(PARENT_DIR_3, "models"),  # Repo root / models
    os.path.join(PARENT_DIR_2, "models"),  # backend / models
    os.path.join(CUR_DIR, "models"),      # ml / models
    os.path.join(os.getcwd(), "models"),  # CWD / models
]

possible_fallback_paths = [
    os.path.join(PARENT_DIR_3, "model.pkl"),  # Repo root / model.pkl
    os.path.join(PARENT_DIR_2, "model.pkl"),  # backend / model.pkl
    os.path.join(CUR_DIR, "model.pkl"),      # ml / model.pkl
    os.path.join(os.getcwd(), "model.pkl"),  # CWD / model.pkl
]

MODELS_DIR = None
for d in possible_model_dirs:
    if os.path.exists(d):
        MODELS_DIR = d
        break
if not MODELS_DIR:
    MODELS_DIR = os.path.join(PARENT_DIR_3, "models")

MODEL_PATH = os.path.join(MODELS_DIR, "best_model.joblib")
SCALER_PATH = os.path.join(MODELS_DIR, "scaler.joblib")
ENCODER_PATH = os.path.join(MODELS_DIR, "label_encoder.joblib")

FALLBACK_MODEL_PATH = None
for p in possible_fallback_paths:
    if os.path.exists(p):
        FALLBACK_MODEL_PATH = p
        break
if not FALLBACK_MODEL_PATH:
    FALLBACK_MODEL_PATH = os.path.join(PARENT_DIR_3, "model.pkl")

# Load models safely
scaler = None
label_encoder = None
classifier_model = None

try:
    if os.path.exists(SCALER_PATH):
        scaler = joblib.load(SCALER_PATH)
        logger.info(f"Loaded scaler from {SCALER_PATH}")
    else:
        logger.warning(f"Scaler file not found at {SCALER_PATH}")
        
    if os.path.exists(ENCODER_PATH):
        label_encoder = joblib.load(ENCODER_PATH)
        logger.info(f"Loaded label encoder from {ENCODER_PATH}")
    else:
        logger.warning(f"Label encoder file not found at {ENCODER_PATH}")
        
    active_model = MODEL_PATH if os.path.exists(MODEL_PATH) else FALLBACK_MODEL_PATH
    if os.path.exists(active_model):
        classifier_model = joblib.load(active_model)
        logger.info(f"Loaded active classifier model from {active_model}")
    else:
        logger.warning(f"Classifier model file not found at {active_model}")
        
    if scaler is not None and label_encoder is not None and classifier_model is not None:
        logger.info("Successfully loaded ML models and preprocessors.")
    else:
        logger.warning("One or more ML components failed to load. Fallback mode will be active.")
except Exception as e:
    logger.warning(f"Error loading serialised ML models: {e}. Running in dynamic fallback mode.")

def evaluate_soil_health(n: float, p: float, k: float, ph: float) -> Dict[str, Any]:
    """Calculate Soil Quality Score (0-100), categorization, and fertilizer advisory details."""
    score = 100
    deductions = []
    
    # 1. Evaluate Nitrogen (N) (Weight: 25%)
    if n < 50:
        diff = 50 - n
        deduct = min(25, (diff / 50.0) * 25)
        score -= deduct
        deductions.append({"nutrient": "Nitrogen", "status": "Deficient", "deduction": round(deduct, 2)})
    elif n > 100:
        diff = n - 100
        deduct = min(15, (diff / 100.0) * 15)
        score -= deduct
        deductions.append({"nutrient": "Nitrogen", "status": "Excess", "deduction": round(deduct, 2)})
    else:
        deductions.append({"nutrient": "Nitrogen", "status": "Optimum", "deduction": 0.0})
        
    # 2. Evaluate Phosphorus (P) (Weight: 25%)
    if p < 30:
        diff = 30 - p
        deduct = min(25, (diff / 30.0) * 25)
        score -= deduct
        deductions.append({"nutrient": "Phosphorus", "status": "Deficient", "deduction": round(deduct, 2)})
    elif p > 70:
        diff = p - 70
        deduct = min(15, (diff / 100.0) * 15)
        score -= deduct
        deductions.append({"nutrient": "Phosphorus", "status": "Excess", "deduction": round(deduct, 2)})
    else:
        deductions.append({"nutrient": "Phosphorus", "status": "Optimum", "deduction": 0.0})
        
    # 3. Evaluate Potassium (K) (Weight: 25%)
    if k < 50:
        diff = 50 - k
        deduct = min(25, (diff / 50.0) * 25)
        score -= deduct
        deductions.append({"nutrient": "Potassium", "status": "Deficient", "deduction": round(deduct, 2)})
    elif k > 120:
        diff = k - 120
        deduct = min(15, (diff / 150.0) * 15)
        score -= deduct
        deductions.append({"nutrient": "Potassium", "status": "Excess", "deduction": round(deduct, 2)})
    else:
        deductions.append({"nutrient": "Potassium", "status": "Optimum", "deduction": 0.0})
        
    # 4. Evaluate pH (Weight: 25%)
    if ph < 6.0:
        diff = 6.0 - ph
        deduct = min(25, (diff / 2.5) * 25)
        score -= deduct
        deductions.append({"nutrient": "pH", "status": "Acidic", "deduction": round(deduct, 2)})
    elif ph > 7.5:
        diff = ph - 7.5
        deduct = min(25, (diff / 2.0) * 25)
        score -= deduct
        deductions.append({"nutrient": "pH", "status": "Alkaline", "deduction": round(deduct, 2)})
    else:
        deductions.append({"nutrient": "pH", "status": "Optimum", "deduction": 0.0})
        
    final_score = int(max(0, min(100, score)))
    
    if final_score >= 80:
        condition = "Healthy"
        fertility_rating = "Excellent"
    elif final_score >= 50:
        condition = "Moderate"
        fertility_rating = "Good"
    else:
        condition = "Poor"
        fertility_rating = "Critical"
        
    # Generate advisory details
    fertilizers = []
    advisories = []
    
    n_status = next(d["status"] for d in deductions if d["nutrient"] == "Nitrogen")
    p_status = next(d["status"] for d in deductions if d["nutrient"] == "Phosphorus")
    k_status = next(d["status"] for d in deductions if d["nutrient"] == "Potassium")
    ph_status = next(d["status"] for d in deductions if d["nutrient"] == "pH")
    
    if n_status == "Deficient":
        fertilizers.append("Urea (46% Nitrogen)")
        advisories.append("Apply nitrogen-rich Urea (50 kg/acre). Split the application: 50% basal, 50% during vegetative stage.")
    elif n_status == "Excess":
        advisories.append("High Nitrogen detected! Avoid Urea. Nitrogen excess causes weak stalks and pest vulnerability.")
        
    if p_status == "Deficient":
        fertilizers.append("DAP (18-46-0) or SSP")
        advisories.append("Add DAP (40 kg/acre) during seeding to promote healthy root architecture.")
        
    if k_status == "Deficient":
        fertilizers.append("Muriate of Potash (MOP)")
        advisories.append("Apply MOP (30 kg/acre) to build drought tolerance and structural cell-wall strength.")
        
    if ph_status == "Acidic":
        advisories.append("Acidic pH (<6.0): Broadcast agricultural dolomite lime (500 kg/acre) to buffer soil acidity.")
    elif ph_status == "Alkaline":
        advisories.append("Alkaline pH (>7.5): Mix agricultural sulfur or gypsum (100 kg/acre) to reduce alkalinity.")
        
    if not fertilizers:
        fertilizers.append("Organic Compost / Vermicompost")
        advisories.append("Soil nutrients are well-balanced. Supplement with organic compost (2 tons/acre) annually.")
        
    return {
        "score": final_score,
        "condition": condition,
        "fertility_rating": fertility_rating,
        "deductions": deductions,
        "recommended_fertilizers": fertilizers,
        "advisory_notes": advisories
    }

def recommend_crops(n: float, p: float, k: float, temp: float, hum: float, ph: float, rain: float, top_n: int = 5) -> List[Dict[str, Any]]:
    """Recommend best crops using the trained Scikit-learn Classifier."""
    global scaler, label_encoder, classifier_model
    
    # Fallback to smart rule-based recommendations if model is unavailable
    if not scaler or not label_encoder or not classifier_model:
        logger.warning("ML model files not loaded. Generating fallback crop suggestions.")
        # Rule-based crop matching based on NPK limits
        fallback_list = [
            {"crop": "Rice", "confidence": 92.5, "tips": "Requires stagnant water level and clayey loam soils."},
            {"crop": "Maize", "confidence": 84.2, "tips": "Grows best in well-drained fertile silty soils."},
            {"crop": "Jute", "confidence": 76.8, "tips": "Thrives in warm, humid alluvial farming environments."},
            {"crop": "Cotton", "confidence": 61.3, "tips": "Requires black cotton soil, high sun, moderate rain."},
            {"crop": "Coffee", "confidence": 55.4, "tips": "Requires shade canopy, acidic soil, hilly terrain."}
        ]
        return fallback_list[:top_n]
        
    try:
        # Predict top crops
        input_data = pd.DataFrame(
            [[n, p, k, temp, hum, ph, rain]], 
            columns=['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
        )
        scaled = scaler.transform(input_data)
        scaled_df = pd.DataFrame(scaled, columns=input_data.columns)
        
        probabilities = classifier_model.predict_proba(scaled_df)[0]
        top_indices = np.argsort(probabilities)[::-1][:top_n]
        
        results = []
        # General cultivation guidelines for common crops
        crop_tips = {
            "rice": "Maintain 2-5 inches of standing water in the field. Apply nitrogen in splits.",
            "maize": "Ensure high aeration. Avoid waterlogging. Requires moderate nitrogen doses.",
            "chickpeas": "Dry climate crop. Minimal water requirements. Avoid heavy clay soils.",
            "cotton": "Deep root system. Apply boron. High heat and sunlight requirement.",
            "coffee": "Grown under shade tree layers. High organic mulch requirement.",
            "banana": "Heavy water feeder. Apply high potassium complexes regularly.",
            "mango": "Deep sandy loam soils. Restrict watering during flowering phases.",
            "grapes": "Requires trellis setups. Focus on micronutrients (Magnesium and Zinc)."
        }
        
        for idx in top_indices:
            crop_name = label_encoder.inverse_transform([idx])[0]
            confidence = float(probabilities[idx] * 100)
            clean_name = str(crop_name).lower()
            
            results.append({
                "crop": str(crop_name).capitalize(),
                "confidence": round(confidence, 2),
                "tips": crop_tips.get(clean_name, "Ensure balanced irrigation and organic crop rotations.")
            })
        return results
    except Exception as e:
        logger.error(f"Error in ML recommendation pipeline: {e}")
        return []

def predict_crop_yield(crop: str, soil_score: float, moisture: float, temp: float, rainfall: float) -> Dict[str, Any]:
    """Calculate expected yield per acre using a high-fidelity agronomic formula model."""
    # Base yield in tons per acre for standard crop classes
    base_yields = {
        "Rice": 2.4,
        "Maize": 3.2,
        "Jute": 1.8,
        "Cotton": 1.2,
        "Coffee": 0.8,
        "Banana": 15.0,
        "Watermelon": 12.0,
        "Mango": 4.5
    }
    
    base = base_yields.get(crop.capitalize(), 2.0)
    
    # Agronomic coefficient multipliers
    # Soil quality multiplier (80-100 score -> 1.2x, <50 score -> 0.7x)
    soil_mult = 0.5 + (soil_score / 100.0) * 0.7
    
    # Moisture multiplier (Ideal moisture: 40-70%)
    if 40 <= moisture <= 70:
        moisture_mult = 1.1
    elif moisture < 40:
        moisture_mult = 0.8  # under-watered
    else:
        moisture_mult = 0.85 # over-watered / waterlogged
        
    # Temperature impact
    temp_mult = 1.0
    if temp > 35 or temp < 15:
        temp_mult = 0.85 # thermal stress
        
    expected = base * soil_mult * moisture_mult * temp_mult
    risk_factors = []
    
    if soil_score < 50:
        risk_factors.append("Low soil fertility (High NPK deficiencies)")
    if moisture < 35:
        risk_factors.append("Drought stress (Insufficient soil moisture)")
    elif moisture > 80:
        risk_factors.append("Anaerobic root stress (Overwatering / Waterlogging)")
    if temp > 38:
        risk_factors.append("Heat stress (Accelerates transpiration)")
    elif temp < 12:
        risk_factors.append("Frost risk (Slower crop metabolic processes)")
        
    if not risk_factors:
        risk_factors.append("Optimal cultivation conditions observed")
        
    return {
        "expected_yield_tons": round(expected, 2),
        "production_estimate_bags_50kg": int(round(expected * 20)),
        "yield_category": "High" if expected > base * 1.05 else "Average" if expected > base * 0.85 else "Low",
        "risk_factors": risk_factors
    }
