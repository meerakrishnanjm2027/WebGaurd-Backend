import joblib
import os
import re
from urllib.parse import urlparse

# 1. Load model globally so it stays in RAM (prevents slow cold starts)
MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'models', 'phishing_model.pkl')

if os.path.exists(MODEL_PATH):
    model = joblib.load(MODEL_PATH)
    MODEL_LOADED = True
    print("✅ ML Model loaded successfully.")
else:
    model = None
    MODEL_LOADED = False
    print("⚠️ Warning: ML model not found at models/phishing_model.pkl. Running in dummy mode for testing.")

def extract_features(url: str):
    """
    Extract features from the URL. 
    TODO: Replace this with the exact feature extraction logic your model was trained on.
    """
    parsed = urlparse(url)
    features = {
        "url_length": len(url),
        "has_ip": 1 if re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', url) else 0,
        "has_https": 1 if parsed.scheme == 'https' else 0,
        "num_dots": url.count('.'),
        "num_slashes": url.count('/'),
    }
    return features

def predict_phishing(url: str):
    features = extract_features(url)
    
    if not MODEL_LOADED:
        # Dummy prediction for testing the pipeline without a real model
        is_phishing = features["has_ip"] == 1 or features["url_length"] > 50
        score = 85.0 if is_phishing else 15.0
        rank = "HIGH" if is_phishing else "LOW"
    else:
        # Real prediction using your trained model
        # Ensure this list matches the exact order of features your model expects
        feature_list = [
            features["url_length"],
            features["has_ip"],
            features["has_https"],
            features["num_dots"],
            features["num_slashes"]
        ]
        
        prediction = model.predict([feature_list])[0]
        # Get probability of the positive class (phishing)
        probability = model.predict_proba([feature_list])[0][1] 
        
        is_phishing = bool(prediction == 1)
        score = round(probability * 100, 2)
        
        if score > 80: rank = "CRITICAL"
        elif score > 60: rank = "HIGH"
        elif score > 30: rank = "MEDIUM"
        else: rank = "LOW"

    return {
        "is_phishing": is_phishing,
        "vulnerability_score": score,
        "risk_rank": rank
    }
