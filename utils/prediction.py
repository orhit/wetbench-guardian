import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression

class HealthPredictor:
    def __init__(self):
        self.anomaly_history = []
        
    def add_anomaly_score(self, score, timestamp):
        """Add anomaly score to history"""
        self.anomaly_history.append({
            'timestamp': timestamp,
            'score': score
        })
        # Keep only last 100 points
        if len(self.anomaly_history) > 100:
            self.anomaly_history = self.anomaly_history[-100:]
    
    def predict_next_maintenance(self):
        """Predict next maintenance date using simple linear regression"""
        if len(self.anomaly_history) < 10:
            return "Collecting data...", "N/A"
        
        # Prepare data for regression
        df = pd.DataFrame(self.anomaly_history)
        df['time_index'] = range(len(df))
        
        # Simple linear regression on anomaly trend
        X = df[['time_index']]
        y = df['score']
        
        model = LinearRegression()
        model.fit(X, y)
        
        # Predict when anomaly score will reach critical threshold (0.7)
        critical_threshold = 0.7
        if model.coef_[0] <= 0:
            # If trend is flat or decreasing, predict far future
            days_until_maintenance = 90
        else:
            # Calculate days until critical threshold
            current_score = y.iloc[-1]
            days_until_maintenance = (critical_threshold - current_score) / (model.coef_[0] * 24)
            days_until_maintenance = max(1, min(90, days_until_maintenance))  # Clamp between 1-90 days
        
        next_maintenance = datetime.now() + timedelta(days=days_until_maintenance)
        
        confidence = "High" if len(self.anomaly_history) > 20 else "Medium"
        
        return next_maintenance.strftime("%Y-%m-%d"), confidence