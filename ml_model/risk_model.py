import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import pickle
import os

def train_model():
    # Zyada realistic training data
    X = [
        # [pending_tasks, days_left, team_size, completion%, budget_used%, overdue_tasks]
        [1, 60, 8, 90, 20, 0],   # Low
        [2, 45, 6, 80, 30, 0],   # Low
        [1, 50, 10, 95, 15, 0],  # Low
        [2, 30, 5, 70, 40, 0],   # Low
        [3, 25, 4, 60, 50, 1],   # Medium
        [4, 20, 4, 55, 55, 1],   # Medium
        [5, 15, 3, 45, 60, 2],   # Medium
        [4, 18, 5, 50, 58, 1],   # Medium
        [6, 10, 3, 35, 70, 3],   # Medium
        [5, 12, 4, 40, 65, 2],   # Medium
        [7, 7, 2, 25, 80, 4],    # High
        [8, 5, 2, 20, 85, 5],    # High
        [9, 3, 2, 10, 90, 6],    # High
        [10, 2, 1, 5, 95, 7],    # High
        [8, 4, 2, 15, 88, 5],    # High
        [7, 6, 3, 20, 82, 4],    # High
    ]

    y = [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2]
    # 0=Low, 1=Medium, 2=High

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=5,
        random_state=42
    )
    model.fit(X_scaled, y)

    model_path = os.path.join(os.path.dirname(__file__), 'risk_model.pkl')
    scaler_path = os.path.join(os.path.dirname(__file__), 'scaler.pkl')

    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    with open(scaler_path, 'wb') as f:
        pickle.dump(scaler, f)

    print("✅ ML Model trained and saved!")
    return model, scaler

def predict_risk(pending_tasks, days_remaining, team_size, completion_percent, budget_used=50, overdue_tasks=0):
    model_path = os.path.join(os.path.dirname(__file__), 'risk_model.pkl')
    scaler_path = os.path.join(os.path.dirname(__file__), 'scaler.pkl')

    if not os.path.exists(model_path):
        model, scaler = train_model()
    else:
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
        with open(scaler_path, 'rb') as f:
            scaler = pickle.load(f)

    features = [[pending_tasks, days_remaining, team_size, completion_percent, budget_used, overdue_tasks]]
    features_scaled = scaler.transform(features)
    prediction = model.predict(features_scaled)
    probability = model.predict_proba(features_scaled)[0]

    labels = {0: 'Low Risk', 1: 'Medium Risk', 2: 'High Risk'}
    confidence = round(max(probability) * 100, 1)

    return labels[prediction[0]], confidence