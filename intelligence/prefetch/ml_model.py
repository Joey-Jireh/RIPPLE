"""
ML pre-fetch layer:
A time-series classifier trained on access_logs.
Features: day_of_week, hour_of_day, week_of_semester, proximity_to_exam.
Predicts demand spikes 24-48 hours ahead and schedules pre-fetches.
"""
from sklearn.ensemble import RandomForestClassifier
import joblib
import os

MODEL_PATH = os.getenv("ML_MODEL_PATH", "./prefetch/model.pkl")

def train(X, y):
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)
    joblib.dump(model, MODEL_PATH)
    return model

def predict(features: list) -> bool:
    """Return True if a demand spike is predicted for the given feature vector."""
    model = joblib.load(MODEL_PATH)
    return bool(model.predict([features])[0])
