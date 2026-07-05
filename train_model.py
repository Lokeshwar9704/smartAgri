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
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASETS_DIR = os.path.join(BASE_DIR, "datasets")
MODELS_DIR = os.path.join(BASE_DIR, "models")
DATASET_PATH = os.path.join(DATASETS_DIR, "crop_recommendation.csv")
COMPARISON_PATH = os.path.join(MODELS_DIR, "model_comparison.json")

# Ensure folders exist
os.makedirs(DATASETS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

# 1. Generate Synthetic Agricultural Dataset (based on real distributions)
def generate_synthetic_data():
    """Generate a realistic dataset for crop recommendation containing 22 crops."""
    print("Generating synthetic crop recommendation dataset...")
    np.random.seed(42)
    
    # Target profiles: Crop Name: N, P, K, Temp, Humidity, pH, Rainfall
    # Format: 'crop_name': { 'n': (mean, std), 'p': (mean, std), 'k': (mean, std), 
    #                        'temp': (mean, std), 'hum': (mean, std), 'ph': (mean, std), 'rain': (mean, std) }
    crop_profiles = {
        'rice': {'n': (80, 8), 'p': (47, 5), 'k': (40, 4), 'temp': (23, 2), 'hum': (82, 3), 'ph': (6.4, 0.3), 'rain': (230, 20)},
        'maize': {'n': (100, 10), 'p': (48, 5), 'k': (20, 3), 'temp': (22, 2), 'hum': (65, 5), 'ph': (6.2, 0.4), 'rain': (80, 10)},
        'chickpeas': {'n': (40, 5), 'p': (67, 5), 'k': (80, 5), 'temp': (18, 2), 'hum': (16, 2), 'ph': (7.3, 0.4), 'rain': (80, 10)},
        'kidneybeans': {'n': (20, 4), 'p': (67, 5), 'k': (20, 3), 'temp': (20, 2), 'hum': (21, 2), 'ph': (5.7, 0.3), 'rain': (105, 10)},
        'pigeonpeas': {'n': (20, 4), 'p': (67, 5), 'k': (20, 3), 'temp': (27, 2), 'hum': (48, 4), 'ph': (5.7, 0.5), 'rain': (145, 15)},
        'mothbeans': {'n': (21, 4), 'p': (48, 5), 'k': (20, 3), 'temp': (28, 2), 'hum': (64, 4), 'ph': (6.8, 0.4), 'rain': (50, 8)},
        'mungbean': {'n': (20, 4), 'p': (48, 5), 'k': (20, 3), 'temp': (28, 2), 'hum': (85, 3), 'ph': (6.7, 0.4), 'rain': (48, 8)},
        'blackgram': {'n': (40, 5), 'p': (67, 5), 'k': (20, 3), 'temp': (29, 2), 'hum': (65, 4), 'ph': (7.1, 0.4), 'rain': (67, 8)},
        'lentil': {'n': (18, 4), 'p': (68, 5), 'k': (19, 3), 'temp': (24, 2), 'hum': (64, 4), 'ph': (6.9, 0.4), 'rain': (45, 8)},
        'pomegranate': {'n': (20, 4), 'p': (18, 3), 'k': (40, 5), 'temp': (22, 2), 'hum': (90, 3), 'ph': (6.4, 0.3), 'rain': (105, 10)},
        'banana': {'n': (100, 10), 'p': (82, 5), 'k': (50, 5), 'temp': (27, 2), 'hum': (80, 4), 'ph': (6.0, 0.3), 'rain': (100, 10)},
        'mango': {'n': (20, 4), 'p': (27, 4), 'k': (30, 4), 'temp': (32, 2), 'hum': (50, 4), 'ph': (5.7, 0.4), 'rain': (95, 10)},
        'grapes': {'n': (23, 4), 'p': (132, 10), 'k': (200, 10), 'temp': (23, 2), 'hum': (81, 3), 'ph': (6.0, 0.3), 'rain': (69, 8)},
        'watermelon': {'n': (99, 10), 'p': (18, 3), 'k': (50, 5), 'temp': (25, 2), 'hum': (85, 3), 'ph': (6.5, 0.3), 'rain': (50, 8)},
        'muskmelon': {'n': (100, 10), 'p': (17, 3), 'k': (50, 5), 'temp': (28, 2), 'hum': (92, 3), 'ph': (6.3, 0.3), 'rain': (24, 5)},
        'apple': {'n': (24, 4), 'p': (134, 10), 'k': (199, 10), 'temp': (22, 2), 'hum': (92, 3), 'ph': (5.9, 0.3), 'rain': (112, 10)},
        'orange': {'n': (19, 4), 'p': (16, 3), 'k': (10, 2), 'temp': (22, 2), 'hum': (92, 3), 'ph': (7.0, 0.3), 'rain': (110, 10)},
        'papaya': {'n': (49, 6), 'p': (59, 5), 'k': (50, 5), 'temp': (33, 2), 'hum': (92, 3), 'ph': (6.7, 0.3), 'rain': (240, 20)},
        'coconut': {'n': (21, 4), 'p': (17, 3), 'k': (30, 4), 'temp': (26, 2), 'hum': (96, 2), 'ph': (6.0, 0.3), 'rain': (220, 15)},
        'cotton': {'n': (118, 10), 'p': (46, 5), 'k': (19, 3), 'temp': (23, 2), 'hum': (80, 4), 'ph': (6.8, 0.4), 'rain': (80, 10)},
        'jute': {'n': (78, 8), 'p': (46, 5), 'k': (40, 5), 'temp': (24, 2), 'hum': (80, 4), 'ph': (6.7, 0.4), 'rain': (175, 15)},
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
    print(f"Dataset successfully saved with {len(df)} records in {DATASET_PATH}")
    return df

# 2. Main Machine Learning Pipeline
def run_pipeline():
    # Load dataset, generate if not present
    if not os.path.exists(DATASET_PATH):
        df = generate_synthetic_data()
    else:
        df = pd.read_csv(DATASET_PATH)
        
    print("Dataset loaded. Splitting and preprocessing...")
    
    # Separate features and target
    X = df.drop('label', axis=1)
    y = df['label']
    
    # Target Encoding
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    
    # Feature Scaling - fitted on DataFrame to retain column names
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_scaled_df = pd.DataFrame(X_scaled, columns=X.columns)
    
    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled_df, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )
    
    # Define candidate models and parameter grids for Hyperparameter Tuning
    models = {}
    param_grids = {}
    
    # Initialize XGBoost if installed, otherwise use Gradient Boosting
    try:
        import xgboost as xgb
        models['XGBoost'] = xgb.XGBClassifier(random_state=42, eval_metric='mlogloss')
        param_grids['XGBoost'] = {
            'n_estimators': [50, 100],
            'learning_rate': [0.1, 0.2],
            'max_depth': [3, 5]
        }
        print("XGBoost is available. Using XGBoost Classifier.")
    except ImportError:
        models['GradientBoosting'] = GradientBoostingClassifier(random_state=42)
        param_grids['GradientBoosting'] = {
            'n_estimators': [50, 100],
            'learning_rate': [0.1, 0.2],
            'max_depth': [3, 5]
        }
        print("XGBoost not found. Falling back to Scikit-Learn Gradient Boosting Classifier.")
        
    models['RandomForest'] = RandomForestClassifier(random_state=42)
    param_grids['RandomForest'] = {
        'n_estimators': [50, 100],
        'max_depth': [10, 20, None],
        'min_samples_split': [2, 5]
    }
    
    models['DecisionTree'] = DecisionTreeClassifier(random_state=42)
    param_grids['DecisionTree'] = {
        'max_depth': [5, 10, 20, None],
        'criterion': ['gini', 'entropy']
    }
    
    # Setup cross validation folds (K-Fold)
    cv_split = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    grid_cv_split = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
    
    comparison_results = {}
    best_model_name = None
    best_accuracy = 0
    best_model_obj = None
    
    for name, model in models.items():
        print(f"\nTuning hyperparameters for {name}...")
        grid_search = GridSearchCV(
            estimator=model, 
            param_grid=param_grids[name], 
            cv=grid_cv_split, 
            scoring='accuracy', 
            n_jobs=-1
        )
        grid_search.fit(X_train, y_train)
        
        best_estimator = grid_search.best_estimator_
        print(f"Best parameters for {name}: {grid_search.best_params_}")
        
        # 5-Fold Stratified Cross-Validation on the best model
        print(f"Running 5-fold cross-validation on {name}...")
        cv_scores = cross_val_score(best_estimator, X_train, y_train, cv=cv_split, scoring='accuracy')
        mean_cv_acc = float(np.mean(cv_scores))
        print(f"Mean 5-fold CV Accuracy: {mean_cv_acc:.4f}")
        
        # Evaluate on the holdout test set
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
        
        # Select overall best model based on holdout Accuracy
        if acc > best_accuracy:
            best_accuracy = acc
            best_model_name = name
            best_model_obj = best_estimator
            
    print(f"\nWinner Model: {best_model_name} with Accuracy {best_accuracy:.4f}")
    
    # Save preprocessing objects
    joblib.dump(scaler, os.path.join(MODELS_DIR, "scaler.joblib"))
    joblib.dump(le, os.path.join(MODELS_DIR, "label_encoder.joblib"))
    print("Saved scaler.joblib and label_encoder.joblib to models/ directory.")
    
    # Save the best model in both locations (models/best_model.joblib and root model.pkl)
    joblib.dump(best_model_obj, os.path.join(MODELS_DIR, "best_model.joblib"))
    joblib.dump(best_model_obj, os.path.join(BASE_DIR, "model.pkl"))
    print(f"Saved best model {best_model_name} to models/best_model.joblib and root model.pkl.")
    
    # Write comparison results to JSON for frontend graphing
    with open(COMPARISON_PATH, 'w') as f:
        json.dump(comparison_results, f, indent=4)
    print(f"Saved comparison results to {COMPARISON_PATH}")

if __name__ == "__main__":
    run_pipeline()
