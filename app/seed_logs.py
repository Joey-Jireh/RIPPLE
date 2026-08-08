import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timezone
from app.db.database import SessionLocal
from app.db.models import AccessLog

def seed_sample_access_logs():
    db = SessionLocal()
    try:
        # Simulate File 1 downloaded 6 times (should trigger heuristic threshold)[cite: 1]
        for _ in range(6):
            log = AccessLog(
                file_id=1,
                accessed_at=datetime.now(timezone.utc),
                day_of_week=datetime.now(timezone.utc).weekday(),
                hour_of_day=datetime.now(timezone.utc).hour,
                week_of_semester=1
            )
            db.add(log)
        db.commit()
        print("Successfully inserted sample access logs for file_id=1!")
    finally:
        db.close()

if __name__ == "__main__":
    seed_sample_access_logs()