# Configuration settings
import os
from datetime import timedelta

class Settings:
    # ... existing settings ...
    
    # Optional: Live API configuration
    LIVE_API_CONFIG = {
        'enabled': False,  # Set to True to use live data
        'api_url': 'https://api.example.com/sensors',
        'api_key': 'your_api_key_here',
        'poll_interval': 10  # seconds
    }    
    # App settings
    APP_NAME = "WetBench Guardian"
    APP_VERSION = "1.0.2"
    REFRESH_RATE = 10  # seconds
    
    # Data generation settings
    NORMAL_RANGES = {
        'temperature': {'min': 22.0, 'max': 25.0, 'unit': '°C'},
        'flow_rate': {'min': 45.0, 'max': 55.0, 'unit': 'L/min'},
        'vibration': {'min': 0.1, 'max': 0.5, 'unit': 'mm/s'},
        'ph': {'min': 6.8, 'max': 7.2, 'unit': 'pH'},
        'pressure': {'min': 2.5, 'max': 3.5, 'unit': 'bar'},
        'conductivity': {'min': 25.0, 'max': 75.0, 'unit': 'μS/cm'},
        'motor_current': {'min': 4.5, 'max': 6.5, 'unit': 'A'}
    }
    
    # Anomaly detection thresholds
    ANOMALY_THRESHOLDS = {
        'warning': 0.4,
        'critical': 0.7
    }
    
    # Failure simulation
    FAILURE_PROFILES = {
        'pump_failure': {
            'vibration_increase': 2.0,
            'flow_decrease': 15.0,
            'temperature_increase': 8.0,
            'duration_hours': 24
        },
        'clogged_filter': {
            'flow_decrease': 20.0,
            'pressure_increase': 1.5,
            'motor_current_increase': 1.2,
            'duration_hours': 48
        }
    }

settings = Settings()