import streamlit as st
import pandas as pd
import time
from datetime import datetime

# Import our modules
from config.settings import settings
from data.generator import data_gen
from data.batch_logger import BatchLogger
from models.anomaly_detector import detector
from utils.visualization import create_simple_sensor_chart, create_anomaly_gauge, create_trend_chart, create_maintenance_prediction_card, create_batch_operations_chart
from utils.prediction import HealthPredictor

# Initialize components
batch_logger = BatchLogger()
health_predictor = HealthPredictor()

# Page configuration
st.set_page_config(
    page_title="WetBench Guardian",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Simple, clean CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    .status-box {
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        text-align: center;
        font-weight: bold;
        font-size: 1.2rem;
    }
    .status-normal { background-color: #d4edda; color: #155724; border: 2px solid #28a745; }
    .status-warning { background-color: #fff3cd; color: #856404; border: 2px solid #ffc107; }
    .status-critical { background-color: #f8d7da; color: #721c24; border: 2px solid #dc3545; }
    .sensor-value {
        background: white;
        padding: 0.5rem;
        margin: 0.2rem;
        border-radius: 5px;
        border-left: 4px solid #1f77b4;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'data_history' not in st.session_state:
    st.session_state.data_history = []
if 'last_update' not in st.session_state:
    st.session_state.last_update = datetime.now()
if 'auto_refresh' not in st.session_state:
    st.session_state.auto_refresh = True
if 'last_batch_log' not in st.session_state:
    st.session_state.last_batch_log = datetime.now()

# Header
st.markdown('<div class="main-header">🔬 WetBench Guardian</div>', unsafe_allow_html=True)
st.markdown("### Predictive Maintenance for Semiconductor Wet Benches")

# Simple sidebar
with st.sidebar:
    st.header("⚙️ Controls")
    
    refresh_rate = st.slider("Refresh (seconds)", 2, 30, 5)
    st.session_state.auto_refresh = st.checkbox("Auto Refresh", value=True)
    
    if st.button("🔄 Refresh Now"):
        st.rerun()
    
    st.header("🔧 Test Scenarios")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🚨 Pump Failure"):
            data_gen.trigger_failure('pump_failure')
            st.success("Pump failure started!")
    with col2:
        if st.button("💧 Clogged Filter"):
            data_gen.trigger_failure('clogged_filter')
            st.success("Clogged filter started!")
    
    if st.button("✅ Back to Normal"):
        data_gen.current_state = 'normal'
        data_gen.failure_start_time = None
        st.success("System reset!")

# Main dashboard - Simple layout
def update_dashboard():
    # Get current data
    current_data = data_gen.get_current_data()
    
    # Add to history
    st.session_state.data_history.append(current_data)
    if len(st.session_state.data_history) > 50:
        st.session_state.data_history = st.session_state.data_history[-50:]
    
    # Calculate anomaly score
    detector.add_data_point(current_data)
    anomaly_score, status, message = detector.calculate_anomaly_score(current_data)
    time_to_failure, ttf_risk = detector.estimate_time_to_failure(anomaly_score)
    
    # Update health predictor
    health_predictor.add_anomaly_score(anomaly_score, datetime.now())
    next_maintenance, confidence = health_predictor.predict_next_maintenance()
    
    # Log batch operation (every 30 seconds for demo)
    current_time = datetime.now()
    if (current_time - st.session_state.last_batch_log).total_seconds() > 30:
        batch_logger.log_batch_operation(current_data)
        st.session_state.last_batch_log = current_time
    
    # Update timestamp
    st.session_state.last_update = current_time
    
    # Create DataFrame
    df = pd.DataFrame(st.session_state.data_history)
    
    # SIMPLE LAYOUT: Top row with status and key metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        status_class = f"status-{status.lower()}" if status in ['NORMAL', 'WARNING'] else "status-critical"
        st.markdown(f'<div class="status-box {status_class}">🔔 {status}</div>', unsafe_allow_html=True)
    
    with col2:
        st.metric("Anomaly Score", f"{anomaly_score:.3f}")
    
    with col3:
        st.metric("Time to Failure", time_to_failure)
    
    with col4:
        st.metric("Risk Level", ttf_risk)
        
    with col5:
        if next_maintenance != "Collecting data...":
            days_until = (datetime.strptime(next_maintenance, "%Y-%m-%d") - datetime.now()).days
            st.metric("Days to Maintenance", days_until)
        else:
            st.metric("Days to Maintenance", "N/A")
    
    # Main charts - 3-column layout
    col_left, col_mid, col_right = st.columns([5, 3, 4])
    
    with col_left:
        # Sensor chart
        st.subheader("📊 Sensor Readings")
        sensor_fig = create_simple_sensor_chart(df, status)
        st.plotly_chart(sensor_fig, use_container_width=True)
        
        # Batch operations
        st.subheader("📦 Recent Batch Operations")
        batch_fig = create_batch_operations_chart(batch_logger.get_recent_batches(20))
        st.plotly_chart(batch_fig, use_container_width=True)
    
    with col_mid:
        # Anomaly gauge
        st.subheader("🚨 Risk Assessment")
        gauge_fig = create_anomaly_gauge(anomaly_score, status)
        st.plotly_chart(gauge_fig, use_container_width=True)
        
        # Maintenance prediction
        st.subheader("🤖 AI Health Prediction")
        maintenance_fig = create_maintenance_prediction_card(next_maintenance, confidence)
        st.plotly_chart(maintenance_fig, use_container_width=True)
        
        # Trend chart
        st.subheader("📈 Anomaly Trend")
        trend_fig = create_trend_chart(detector.anomaly_scores)
        st.plotly_chart(trend_fig, use_container_width=True)
    
    with col_right:
        # Current values
        st.subheader("🔍 Current Values")
        for sensor, ranges in settings.NORMAL_RANGES.items():
            if sensor in current_data and sensor != 'timestamp':
                value = current_data[sensor]
                st.markdown(f'<div class="sensor-value">'
                           f'<b>{sensor.replace("_", " ").title()}:</b> {value:.2f} {ranges["unit"]}'
                           f'</div>', unsafe_allow_html=True)
        
        # Actions
        st.subheader("⚡ Actions")
        if status == "CRITICAL":
            st.error("🚨 STOP PROCESS\nImmediate pump inspection required!")
        elif status == "WARNING":
            st.warning("⚠️ Schedule maintenance within 7 days")
        else:
            st.success("✅ All systems normal")
        
        # Export section
        st.subheader("📤 Export Data")
        
        # Maintenance log export
        maintenance_log = {
            'timestamp': [datetime.now()],
            'status': [status],
            'anomaly_score': [anomaly_score],
            'time_to_failure': [time_to_failure],
            'predicted_maintenance': [next_maintenance],
            'recommendation': [message]
        }
        maintenance_df = pd.DataFrame(maintenance_log)
        
        st.download_button(
            label="📄 Download Maintenance Log",
            data=maintenance_df.to_csv(index=False),
            file_name=f"maintenance_log_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv"
        )
        
        # Batch log export
        batch_df = batch_logger.export_batch_log()
        if not batch_df.empty:
            st.download_button(
                label="📦 Download Batch Log",
                data=batch_df.to_csv(index=False),
                file_name=f"batch_log_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv"
            )

# Auto-refresh logic
if st.session_state.auto_refresh:
    time_since_update = (datetime.now() - st.session_state.last_update).total_seconds()
    if time_since_update >= refresh_rate:
        update_dashboard()
        time.sleep(0.1)
else:
    update_dashboard()

# Initial call
if not st.session_state.data_history:
    update_dashboard()

# Footer
st.markdown("---")
st.markdown("*WetBench Guardian v1.0 - Predictive Maintenance Demo*")