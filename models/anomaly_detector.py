import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from config.settings import settings

class AdvancedAnomalyDetector:
    def __init__(self):
        self.model = IsolationForest(
            contamination=0.1,
            random_state=42,
            n_estimators=100
        )
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.history = []
        self.anomaly_scores = []
        
    def add_data_point(self, data_point):
        """Add new data point to history"""
        self.history.append(data_point)
        if len(self.history) > 500:
            self.history = self.history[-500:]
    
    def calculate_anomaly_score(self, data_point):
        """Calculate comprehensive anomaly score"""
        if len(self.history) < 30:
            return 0.1, "Initializing", "Collecting baseline data..."
        
        try:
            # Prepare features
            features = self._extract_features(data_point)
            historical_features = [self._extract_features(point) for point in self.history]
            
            # Scale features
            scaled_features = self.scaler.fit_transform(historical_features)
            scaled_current = self.scaler.transform([features])
            
            # Train and predict
            self.model.fit(scaled_features)
            score = self.model.decision_function(scaled_current)[0]
            
            # Convert to 0-1 scale (1 = most anomalous)
            normalized_score = max(0, (1 - score) / 2)
            self.anomaly_scores.append({
                'timestamp': data_point['timestamp'],
                'score': normalized_score
            })
            
            # Determine status and message
            status, message = self._get_status_and_message(normalized_score, data_point)
            
            return normalized_score, status, message
            
        except Exception as e:
            return 0.1, "Error", f"Model error: {str(e)}"
    
    def _extract_features(self, data_point):
        """Extract features including derived metrics - safely handle missing sensors"""
        sensors = ['temperature', 'flow_rate', 'vibration', 'ph', 'pressure', 
                  'conductivity', 'motor_current']
        
        features = []
        for sensor in sensors:
            features.append(data_point.get(sensor, 0))  # Use 0 if sensor missing
        
        # Add derived features only if both sensors exist
        if 'vibration' in data_point and 'motor_current' in data_point:
            features.append(data_point['vibration'] * data_point['motor_current'])  # Vibration-power ratio
        else:
            features.append(0)
            
        if 'flow_rate' in data_point and 'pressure' in data_point:
            features.append(data_point['flow_rate'] / max(0.1, data_point['pressure']))  # Flow efficiency
        else:
            features.append(0)
            
        return features
    
    def _get_status_and_message(self, anomaly_score, data_point):
        """Get status and recommendation message"""
        if anomaly_score >= settings.ANOMALY_THRESHOLDS['critical']:
            status = "CRITICAL"
            if data_point.get('vibration', 0) > 1.0:
                message = "🚨 CRITICAL: High vibration detected. Immediate pump inspection required!"
            elif data_point.get('flow_rate', 0) < 35:
                message = "🚨 CRITICAL: Low flow rate. Check for blockages or pump failure!"
            else:
                message = "🚨 CRITICAL: Multiple sensor anomalies detected!"
                
        elif anomaly_score >= settings.ANOMALY_THRESHOLDS['warning']:
            status = "WARNING"
            if data_point.get('vibration', 0) > 0.8:
                message = "⚠️ WARNING: Elevated vibration. Monitor pump bearings."
            elif data_point.get('motor_current', 0) > 7.0:
                message = "⚠️ WARNING: High motor current. Check pump load."
            else:
                message = "⚠️ WARNING: Early degradation signs detected."
        else:
            status = "NORMAL"
            message = "✅ All systems operating within normal parameters."
            
        return status, message
    
    def estimate_time_to_failure(self, anomaly_score, trend='stable'):
        """Estimate time to failure based on anomaly score and trend"""
        if anomaly_score < 0.4:
            return "> 30 days", "Low risk"
        elif anomaly_score < 0.6:
            return "7-30 days", "Monitor closely"
        elif anomaly_score < 0.8:
            return "1-7 days", "Schedule maintenance"
        else:
            return "< 24 hours", "Immediate action required"
    
    def get_anomaly_trend(self):
        """Calculate trend of anomaly scores"""
        if len(self.anomaly_scores) < 5:
            return 'stable'
        
        recent_scores = [x['score'] for x in self.anomaly_scores[-5:]]
        if len(recent_scores) >= 2:
            trend = np.polyfit(range(len(recent_scores)), recent_scores, 1)[0]
            if trend > 0.01:
                return 'increasing'
            elif trend < -0.01:
                return 'decreasing'
        return 'stable'

# Global instance
detector = AdvancedAnomalyDetector()