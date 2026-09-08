import numpy as np

try:
    from sklearn.ensemble import RandomForestClassifier
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False

# Global ML Model Instance
_model = None

def train_or_get_model():
    """Initializes and trains a Random Forest Classifier on synthetic label compliance features."""
    global _model
    if _model is not None:
        return _model

    if not HAS_SKLEARN:
        return None

    # Feature matrix: [missing_count, found_count, ocr_confidence (0-1), prev_violations]
    X_train = np.array([
        [0, 6, 0.95, 0], # Low
        [0, 6, 0.90, 1], # Low
        [1, 5, 0.85, 0], # Medium
        [1, 5, 0.75, 2], # Medium
        [2, 4, 0.70, 1], # High
        [3, 3, 0.60, 3], # High
        [4, 2, 0.50, 4], # High
        [5, 1, 0.40, 5], # High
    ])

    # Target: 0 = Low Risk, 1 = Medium Risk, 2 = High Risk
    y_train = np.array([0, 0, 1, 1, 2, 2, 2, 2])

    rf = RandomForestClassifier(n_estimators=20, random_state=42)
    rf.fit(X_train, y_train)

    _model = rf
    return _model

def predict_risk(missing_count, found_count, ocr_confidence=0.90, prev_violations=0):
    """
    Predicts Risk Score and Risk Level using Random Forest.
    Returns (risk_level, risk_score)
    """
    model = train_or_get_model()

    if model is not None:
        try:
            features = np.array([[missing_count, found_count, ocr_confidence, prev_violations]])
            probs = model.predict_proba(features)[0]
            # Weighted risk score formula: P(Medium)*0.5 + P(High)*1.0
            risk_score = float(probs[1] * 0.5 + probs[2] * 1.0) if len(probs) == 3 else float(probs[-1])
        except Exception as e:
            print(f"ML Prediction Warning: {e}")
            risk_score = round(missing_count / 6.0, 2)
    else:
        # Fallback calculation if scikit-learn is missing
        risk_score = round(missing_count / 6.0, 2)

    # Adjust risk score based on missing count
    if missing_count == 0:
        risk_score = min(risk_score, 0.20)
        risk_level = "🟢 Low Risk"
    elif missing_count == 1:
        risk_score = max(0.35, min(risk_score, 0.65))
        risk_level = "🟡 Medium Risk"
    else:
        risk_score = max(0.70, risk_score)
        risk_level = "🔴 High Risk"

    return risk_level, round(risk_score, 2)
