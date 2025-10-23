import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
from config.settings import settings

class WetBenchDataGenerator:
    def __init__(self):
        self.current_state = 'normal'
        self.failure_start_time = None
        self.failure_type = None
        self.data_history = []
        self.operation_hours = 0
        
    def generate_normal_data(self, timestamp):
        """Generate data during normal operation"""
        data = {'timestamp': timestamp, 'status': 'normal'}
        
        for sensor, ranges in settings.NORMAL_RANGES.items():
            # Generate realistic sensor data with some noise
            base_value = (ranges['min'] + ranges['max']) / 2
            noise = np.random.normal(0, (ranges['max'] - ranges['min']) * 0.05)
            value = base_value + noise
            
            # Keep within reasonable bounds
            value = np.clip(value, ranges['min'] * 0.8, ranges['max'] * 1.2)
            data[sensor] = round(value, 3)
            
        return data
    
    def generate_pump_failure_data(self, timestamp, hours_since_failure):
        """Generate data simulating pump bearing failure"""
        data = self.generate_normal_data(timestamp)
        data['status'] = 'degrading'
        data['failure_mode'] = 'pump_bearing'
        
        profile = settings.FAILURE_PROFILES['pump_failure']
        progress = min(1.0, hours_since_failure / profile['duration_hours'])
        
        # Simulate failure progression - ensure sensors exist before modifying
        if 'vibration' in data:
            data['vibration'] += progress * profile['vibration_increase']
            data['vibration'] = max(0.05, data['vibration'])  # Keep positive
        
        if 'flow_rate' in data:
            data['flow_rate'] -= progress * profile['flow_decrease']
            data['flow_rate'] = max(10.0, data['flow_rate'])  # Minimum flow
        
        if 'temperature' in data:
            data['temperature'] += progress * profile['temperature_increase']
        
        if 'motor_current' in data:
            data['motor_current'] += progress * 0.8
        
        # Add instability as failure progresses - only for existing sensors
        instability = progress * 0.3
        for sensor in ['pressure', 'flow_rate', 'vibration']:
            if sensor in data:
                # Ensure we don't add noise to non-existent sensors
                noise = np.random.normal(0, instability)
                data[sensor] += noise
                # Apply bounds after adding noise
                if sensor == 'vibration':
                    data[sensor] = max(0.05, data[sensor])
                elif sensor == 'flow_rate':
                    data[sensor] = max(10.0, data[sensor])
            
        return data
    
    def generate_clogged_filter_data(self, timestamp, hours_since_failure):
        """Generate data simulating clogged filter"""
        data = self.generate_normal_data(timestamp)
        data['status'] = 'degrading'
        data['failure_mode'] = 'clogged_filter'
        
        profile = settings.FAILURE_PROFILES['clogged_filter']
        progress = min(1.0, hours_since_failure / profile['duration_hours'])
        
        # Simulate clog progression - ensure sensors exist before modifying
        if 'flow_rate' in data:
            data['flow_rate'] -= progress * profile['flow_decrease']
            data['flow_rate'] = max(10.0, data['flow_rate'])
        
        if 'pressure' in data:
            data['pressure'] += progress * profile['pressure_increase']
        
        if 'motor_current' in data:
            data['motor_current'] += progress * profile['motor_current_increase']
        
        if 'vibration' in data:
            data['vibration'] += progress * 0.5
            data['vibration'] = max(0.05, data['vibration'])
        
        return data
    
    def trigger_failure(self, failure_type='pump_failure'):
        """Manually trigger a failure scenario"""
        self.current_state = 'degrading'
        self.failure_start_time = datetime.now()
        self.failure_type = failure_type
        
    def get_current_data(self):
        """Get current sensor readings"""
        current_time = datetime.now()
        self.operation_hours += 0.1  # Simulate time passing
        
        # Auto-trigger failure after 2 minutes for demo
        if (self.failure_start_time is None and 
            current_time.minute % 3 == 0 and 
            current_time.second < 10):
            self.trigger_failure('pump_failure')
        
        if self.current_state == 'degrading' and self.failure_start_time:
            hours_since_failure = (current_time - self.failure_start_time).total_seconds() / 3600
            
            if self.failure_type == 'pump_failure':
                data = self.generate_pump_failure_data(current_time, hours_since_failure)
            else:
                data = self.generate_clogged_filter_data(current_time, hours_since_failure)
        else:
            data = self.generate_normal_data(current_time)
        
        # Store in history
        self.data_history.append(data)
        if len(self.data_history) > 1000:
            self.data_history = self.data_history[-1000:]
            
        return data
    
    def get_historical_data(self, hours=24):
        """Generate historical data for analysis"""
        end_time = datetime.now()
        start_time = end_time - timedelta(hours=hours)
        
        historical_data = []
        current_time = start_time
        
        while current_time <= end_time:
            data_point = self.generate_normal_data(current_time)
            historical_data.append(data_point)
            current_time += timedelta(minutes=5)  # 5-minute intervals
            
        return pd.DataFrame(historical_data)

# Global instance
data_gen = WetBenchDataGenerator()