import os
import joblib
import pandas as pd
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from app.db.models import AccessLog, File

MODEL_PATH = os.path.join(os.path.dirname(__file__), "saved_models", "prefetch_model.joblib")

def get_heuristic_prefetch_candidates(db: Session, request_threshold: int = 5) -> list[int]:
    """Identifies files accessed > threshold times in the last 7 days[cite: 1]."""
    seven_days_ago = datetime.now(timezone.utc) - timedelta(days=7)
    logs = db.query(AccessLog.file_id).filter(AccessLog.accessed_at >= seven_days_ago).all()
    
    frequency_map = {}
    for (file_id,) in logs:
        frequency_map[file_id] = frequency_map.get(file_id, 0) + 1
        
    return [file_id for file_id, count in frequency_map.items() if count >= request_threshold]


def _get_current_week_of_semester(now: datetime) -> int:
    """Calculate 1-indexed week of semester based on current ISO calendar week."""
    # Assuming standard 16-week semester cycle
    iso_week = now.isocalendar()[1]
    return ((iso_week - 1) % 16) + 1


def get_ml_prefetch_candidates(db: Session) -> list[int]:
    """Uses trained classifier to predict demand spikes for upcoming hours."""
    if not os.path.exists(MODEL_PATH):
        return []

    model = joblib.load(MODEL_PATH)
    now = datetime.now(timezone.utc)
    
    # Evaluate features for current time window
    current_features = pd.DataFrame([{
        'day_of_week': now.weekday(),
        'hour_of_day': now.hour,
        'week_of_semester': _get_current_week_of_semester(now)
    }])

    prediction = model.predict(current_features)[0]
    
    if prediction == 1:
        # Flag top active files by access count if a spike is predicted
        top_files = (
            db.query(File.id)
            .order_by(File.access_count.desc(), File.id.asc())
            .limit(5)
            .all()
        )
        return [f.id for f in top_files]
    
    return []