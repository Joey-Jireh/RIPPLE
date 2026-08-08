import sys
import os
import random
from datetime import datetime, timedelta, timezone
import numpy as np

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.database import SessionLocal
from app.db.models import AccessLog, File

def generate_synthetic_data(num_files=10, num_days=60):
    db = SessionLocal()
    try:
        # Create 10 dummy files in files table if empty
        if db.query(File).count() == 0:
            for i in range(1, num_files + 1):
                f = File(
                    name=f"Lecture_Note_{i}.pdf",
                    original_url=f"https://example.com/file_{i}.pdf",
                    local_path=f"/cache/file_{i}.pdf",
                    dept="CS",
                    course_code="CS301",
                    file_size=1024 * 1024 * i,
                    content_type="application/pdf",
                    sha256_hash=f"hash_{i}",
                    access_count=0
                )
                db.add(f)
            db.commit()

        start_date = datetime.now(timezone.utc) - timedelta(days=num_days)
        logs = []

        print("Generating realistic synthetic download patterns...")
        for day in range(num_days):
            current_date = start_date + timedelta(days=day)
            day_of_week = current_date.weekday()
            week_of_semester = (day // 7) + 1
            
            # Exam proximity boost (e.g. week 4 and week 8)
            exam_boost = 2.5 if week_of_semester in [4, 8] else 1.0
            daily_downloads = int(random.randint(20, 50) * exam_boost)

            for _ in range(daily_downloads):
                # Weight daytime hours (8 AM - 10 PM)
                hour = random.choices(
                    range(24), 
                    weights=[1]*6 + [3]*2 + [8]*12 + [4]*2 + [1]*2
                )[0]
                
                accessed_at = current_date.replace(hour=hour, minute=random.randint(0, 59))
                file_id = random.choices(range(1, num_files + 1), weights=[10, 8, 5, 3, 2, 1, 1, 1, 1, 1])[0]

                logs.append(AccessLog(
                    file_id=file_id,
                    accessed_at=accessed_at,
                    day_of_week=day_of_week,
                    hour_of_day=hour,
                    week_of_semester=week_of_semester
                ))

        db.bulk_save_objects(logs)
        db.commit()
        print(f"Successfully generated {len(logs)} synthetic access log records across {num_days} days!")
    finally:
        db.close()

if __name__ == "__main__":
    generate_synthetic_data()