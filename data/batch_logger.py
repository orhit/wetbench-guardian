import pandas as pd
from datetime import datetime, timedelta
import random

class BatchLogger:
    def __init__(self):
        self.batch_history = []
        self.batch_counter = 1000
        self.recipes = ['SC1_Clean', 'DHF_Etch', 'RCA_Clean', 'SPM_Clean']
        
    def log_batch_operation(self, sensor_data):
        """Log a batch operation with average sensor readings"""
        batch_data = {
            'batch_id': f"BATCH_{self.batch_counter}",
            'timestamp': datetime.now(),
            'recipe': random.choice(self.recipes),
            'duration_minutes': random.randint(15, 45),
            'wafers_processed': random.randint(12, 25),
            'avg_temperature': sensor_data.get('temperature', 0),
            'avg_ph': sensor_data.get('ph', 0),
            'avg_flow_rate': sensor_data.get('flow_rate', 0),
            'status': 'COMPLETED'
        }
        
        self.batch_history.append(batch_data)
        self.batch_counter += 1
        
        # Keep only last 50 batches
        if len(self.batch_history) > 50:
            self.batch_history = self.batch_history[-50:]
            
        return batch_data
    
    def get_recent_batches(self, count=10):
        """Get recent batch operations"""
        return self.batch_history[-count:] if self.batch_history else []
    
    def export_batch_log(self):
        """Export batch log as DataFrame"""
        return pd.DataFrame(self.batch_history)