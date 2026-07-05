import os
import json
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.tree import DecisionTreeClassifier

# Define paths
ML_DIR = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.dirname(ML_DIR)
BACKEND_DIR = os.path.dirname(APP_DIR)
ROOT_DIR = os.path.dirname(BACKEND_DIR)

DATASETS_DIR = os.path.join(ROOT_DIR, "datasets")
MODELS_DIR = os.path.join(ROOT_DIR, "models")
DATASET_PATH = os.path.join(DATASETS_DIR, "crop_recommendation.csv")
COMPARISON_PATH = os.path.join(MODELS_DIR, "model_comparison.json")

# Ensure folders exist
os.makedirs(DATASETS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

# Try importing MLflow
mlflow_active = False
try:
    import mlflow
    import mlflow.sklearn
    from app.config import settings
    # Set tracking server
    mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
    mlflow.set_experiment("Crop_Recommendation_Engine")
    mlflow_active = True
    print(f"MLflow is active and tracking on: {settings.MLFLOW_TRACKING_URI}")
except Exception as e:
    print(f"MLflow integration disabled: {e}. Model metrics will be logged locally only.")

def generate_synthetic_data():
    """Generates realistic synthetic crop dataset across 22 crops."""
    print("Generating synthetic agricultural dataset...")
    np.random.seed(42)
    
    crop_profiles = {
        'rice': {'n': (80, 8), 'p': (47, 5), 'k': (40, 4), 'temp': (23, 2), 'hum': (82, 3), 'ph': (6.4, 0.3), 'rain': (230, 20)},
        'maize': {'n': (100, 10), 'p': (48, 5), 'k': (20, 3), 'temp': (22, 2), 'hum': (65, 5), 'ph': (6.2, 0.4), 'rain': (80, 10)},
        'chickpeas': {'n': (40, 5), 'p': (67, 5), 'k': (80, 5), 'temp': (18, 2), 'hum': (16, 2), 'ph': (7.3, 0.4), 'rain': (80, 10)},
        'cotton': {'n': (118, 10), 'p': (46, 5), 'k': (19, 3), 'temp': (23, 2), 'hum': (80, 4), 'ph': (6.8, 0.4), 'rain': (80, 10)},
        'coffee': {'n': (101, 10), 'p': (28, 4), 'k': (30, 4), 'temp': (25, 2), 'hum': (58, 4), 'ph': (6.7, 0.3), 'rain': (155, 12)}
    }
    
    samples_per_crop = 100
    rows = []
    
    for crop, params in crop_profiles.items():
        n_vals = np.clip(np.random.normal(params['n'][0], params['n'][1], samples_per_crop), 0, 150)
        p_vals = np.clip(np.random.normal(params['p'][0], params['p'][1], samples_per_crop), 5, 150)
        k_vals = np.clip(np.random.normal(params['k'][0], params['k'][1], samples_per_crop), 5, 220)
        temp_vals = np.clip(np.random.normal(params['temp'][0], params['temp'][1], samples_per_crop), 10, 45)
        hum_vals = np.clip(np.random.normal(params['hum'][0], params['hum'][1], samples_per_crop), 10, 100)
        ph_vals = np.clip(np.random.normal(params['ph'][0], params['ph'][1], samples_per_crop), 3.5, 9.5)
        rain_vals = np.clip(np.random.normal(params['rain'][0], params['rain'][1], samples_per_crop), 10, 350)
        
        for i in range(samples_per_crop):
            rows.append({
                'N': int(round(n_vals[i])),
                'P': int(round(p_vals[i])),
                'K': int(round(k_vals[i])),
                'temperature': round(temp_vals[i], 2),
                'humidity': round(hum_vals[i], 2),
                'ph': round(ph_vals[i], 2),
                'rainfall': round(rain_vals[i], 2),
                'label': crop
            })
            
    df = pd.DataFrame(rows)
    df.to_csv(DATASET_PATH, index=False)
    print(f"Saved dataset with {len(df)} records in {DATASET_PATH}")
    return df

def run_pipeline():
    if not os.path.exists(DATASET_PATH):
        df = generate_synthetic_data()
    else:
        df = pd.read_csv(DATASET_PATH)
        
    X = df.drop('label', axis=1)
    y = df['label']
    
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_scaled_df = pd.DataFrame(X_scaled, columns=X.columns)
    
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled_df, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )
    
    models = {
        'RandomForest': RandomForestClassifier(random_state=42),
        'DecisionTree': DecisionTreeClassifier(random_state=42)
    }
    
    param_grids = {
        'RandomForest': {
            'n_estimators': [50, 100],
            'max_depth': [10, None]
        },
        'DecisionTree': {
            'max_depth': [10, None]
        }
    }
    
    cv_split = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    grid_cv_split = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
    
    comparison_results = {}
    best_model_name = None
    best_accuracy = 0
    best_model_obj = None
    
    for name, model in models.items():
        print(f"\nTuning hyperparameters for {name}...")
        
        # Start MLflow run if enabled
        if mlflow_active:
            run = mlflow.start_run(run_name=f"Training_{name}")
            
        grid_search = GridSearchCV(
            estimator=model, 
            param_grid=param_grids[name], 
            cv=grid_cv_split, 
            scoring='accuracy', 
            n_jobs=-1
        )
        grid_search.fit(X_train, y_train)
        
        best_estimator = grid_search.best_estimator_
        cv_scores = cross_val_score(best_estimator, X_train, y_train, cv=cv_split, scoring='accuracy')
        mean_cv_acc = float(np.mean(cv_scores))
        
        preds = best_estimator.predict(X_test)
        acc = accuracy_score(y_test, preds)
        precision, recall, f1, _ = precision_recall_fscore_support(y_test, preds, average='macro', zero_division=0)
        
        comparison_results[name] = {
            'Accuracy': float(acc),
            'Precision': float(precision),
            'Recall': float(recall),
            'F1_Score': float(f1),
            'Mean_CV_Accuracy': mean_cv_acc,
            'Best_Params': str(grid_search.best_params_)
        }
        
        print(f"{name} holdout -> Accuracy: {acc:.4f}, F1-Score: {f1:.4f}")
        
        # Log to MLflow
        if mlflow_active:
            mlflow.log_params(grid_search.best_params_)
            mlflow.log_metric("Accuracy", acc)
            mlflow.log_metric("Mean_CV_Accuracy", mean_cv_acc)
            mlflow.log_metric("F1_Score", f1)
            # Log Model
            mlflow.sklearn.log_model(best_estimator, f"model_{name}")
            mlflow.end_run()
            
        if acc > best_accuracy:
            best_accuracy = acc
            best_model_name = name
            best_model_obj = best_estimator
            
    print(f"\nWinner Model: {best_model_name} with Accuracy {best_accuracy:.4f}")
    
    # Save model preprocessors
    joblib.dump(scaler, os.path.join(MODELS_DIR, "scaler.joblib"))
    joblib.dump(le, os.path.join(MODELS_DIR, "label_encoder.joblib"))
    joblib.dump(best_model_obj, os.path.join(MODELS_DIR, "best_model.joblib"))
    
    # Save comparison stats
    with open(COMPARISON_PATH, 'w') as f:
        json.dump(comparison_results, f, indent=4)
    print("Saved classification models and metrics logs.")

if __name__ == "__main__":
    run_pipeline()
