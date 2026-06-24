"""
Generates synthetic access log data for initial ML model training.
Simulates realistic student behaviour patterns:
- High access Mon-Fri 8am-6pm
- Spikes in weeks 6-7 and 13-14 (mid-semester and end of semester exams)
"""
import random
import pandas as pd

def generate(n_records=5000, n_files=50) -> pd.DataFrame:
    records = []
    for _ in range(n_records):
        file_id = random.randint(1, n_files)
        day = random.choices(range(7), weights=[3,3,3,3,3,1,1])[0]  # weekdays more likely
        hour = random.choices(range(24), weights=[
            1,1,1,1,1,1,2,3,5,5,5,5,4,4,5,5,5,4,3,2,2,2,1,1])[0]
        week = random.randint(1, 15)
        near_exam = 1 if week in (6, 7, 13, 14, 15) else 0
        spike = 1 if (near_exam and day < 5 and 8 <= hour <= 20) else 0
        records.append([file_id, day, hour, week, near_exam, spike])
    return pd.DataFrame(records, columns=[
        "file_id","day_of_week","hour_of_day","week_of_semester","near_exam","spike"])

if __name__ == "__main__":
    df = generate()
    df.to_csv("synthetic_access_logs.csv", index=False)
    print(f"Generated {len(df)} records")
