import sys
import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from app.db.database import engine

def train_prefetch_model():
    query = "SELECT file_id, day_of_week, hour_of_day, week_of_semester FROM access_logs"
    df = pd.read_sql(query, con=engine)

    if df.empty:
        print("No access logs found. Run scripts/generate_synthetic_logs.py first.")
        return

    # Engineer Features & Target Variable (Spike threshold > 3 downloads in window)
    features = df[['day_of_week', 'hour_of_day', 'week_of_semester']]
    
    # Calculate demand spike target (files in high-frequency slots)
    df['will_spike'] = ((df['hour_of_day'].between(8, 20)) & (df['day_of_week'] < 5) & (df['week_of_semester'].isin([4, 8]))).astype(int)
    target = df['will_spike']

    X_train, X_test, y_train, y_test = train_test_split(features, target, test_size=0.2, random_state=42)

    # Train Random Forest Classifier
    clf = RandomForestClassifier(n_estimators=50, random_state=42)
    clf.fit(X_train, y_train)

    # Save trained model pipeline
    model_dir = os.path.join(os.path.dirname(__file__), "saved_models")
    os.makedirs(model_dir, exist_ok=True)
    model_path = os.path.join(model_dir, "prefetch_model.joblib")
    
    joblib.dump(clf, model_path)
    print(f"Model successfully trained and saved to {model_path}!")

if __name__ == "__main__":
    train_prefetch_model()