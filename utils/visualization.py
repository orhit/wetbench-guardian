import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime

def create_simple_sensor_chart(df, status):
    """Create a simple, clean single chart with all sensors"""
    if df.empty or 'timestamp' not in df.columns:
        fig = go.Figure()
        fig.update_layout(
            title="📊 Waiting for sensor data...",
            height=400,
            showlegend=False
        )
        return fig
    
    fig = go.Figure()
    
    # Define simple colors and clear names
    sensors = [
        ('temperature', 'Temperature (°C)', 'red'),
        ('flow_rate', 'Flow Rate (L/min)', 'blue'),
        ('vibration', 'Vibration (mm/s)', 'orange'),
        ('pressure', 'Pressure (bar)', 'green'),
        ('motor_current', 'Motor Current (A)', 'purple')
    ]
    
    # Add each sensor as a separate line
    for sensor, name, color in sensors:
        if sensor in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df['timestamp'],
                    y=df[sensor],
                    name=name,
                    line=dict(color=color, width=2),
                    mode='lines'
                )
            )
    
    # Update layout for clarity
    fig.update_layout(
        title=f"🔄 Live Sensor Data - Status: {status}",
        xaxis_title="Time",
        yaxis_title="Sensor Values",
        height=400,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        margin=dict(t=80, b=50, l=50, r=50)
    )
    
    return fig

def create_anomaly_gauge(anomaly_score, status):
    """Create a simple gauge showing anomaly level"""
    # Color based on status
    status_colors = {
        'NORMAL': 'green',
        'WARNING': 'orange', 
        'CRITICAL': 'red'
    }
    gauge_color = status_colors.get(status, 'gray')
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=anomaly_score * 100,
        title={'text': f"🚨 ANOMALY LEVEL<br>{status}", 'font': {'size': 18}},
        number={'suffix': '%', 'font': {'size': 24}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1},
            'bar': {'color': gauge_color},
            'steps': [
                {'range': [0, 40], 'color': 'lightgreen'},
                {'range': [40, 70], 'color': 'yellow'},
                {'range': [70, 100], 'color': 'lightcoral'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': anomaly_score * 100
            }
        }
    ))
    
    fig.update_layout(height=300, margin=dict(t=50, b=20, l=20, r=20))
    return fig

def create_trend_chart(anomaly_scores):
    """Create a simple trend chart for anomaly scores"""
    if not anomaly_scores:
        fig = go.Figure()
        fig.update_layout(
            title="📈 Anomaly Trend - Collecting data...",
            height=250,
            showlegend=False
        )
        return fig
    
    scores_df = pd.DataFrame(anomaly_scores)
    
    fig = go.Figure()
    
    fig.add_trace(
        go.Scatter(
            x=scores_df['timestamp'],
            y=scores_df['score'],
            name='Anomaly Score',
            line=dict(color='black', width=3),
            mode='lines+markers'
        )
    )
    
    # Add simple colored background for thresholds
    fig.add_hrect(y0=0.7, y1=1.0, fillcolor="red", opacity=0.2, line_width=0)
    fig.add_hrect(y0=0.4, y1=0.7, fillcolor="orange", opacity=0.2, line_width=0)
    fig.add_hrect(y0=0.0, y1=0.4, fillcolor="green", opacity=0.2, line_width=0)
    
    fig.update_layout(
        title="📈 Anomaly Score Trend",
        xaxis_title="Time",
        yaxis_title="Anomaly Score (0-1)",
        yaxis_range=[0, 1],
        height=250,
        showlegend=False,
        margin=dict(t=50, b=50, l=50, r=50)
    )
    
    return fig

def create_maintenance_prediction_card(next_maintenance, confidence):
    """Create a simple card showing maintenance prediction"""
    if next_maintenance == "Collecting data...":
        fig = go.Figure(go.Indicator(
            mode="number",
            value=0,
            number={"suffix": " days", "font": {"size": 24}},
            title={"text": "🛠️ Next Maintenance<br>Collecting data...", 'font': {'size': 14}},
            domain={'x': [0, 1], 'y': [0, 1]}
        ))
        fig.update_layout(height=200, margin=dict(l=20, r=20, t=50, b=20))
        return fig
    
    days_until = (datetime.strptime(next_maintenance, "%Y-%m-%d") - datetime.now()).days
    
    if days_until <= 7:
        color = "lightcoral"
        urgency = "URGENT"
    elif days_until <= 30:
        color = "lightyellow" 
        urgency = "SOON"
    else:
        color = "lightgreen"
        urgency = "SCHEDULED"
    
    fig = go.Figure(go.Indicator(
        mode="number+delta",
        value=days_until,
        number={"suffix": " days", "font": {"size": 24}},
        delta={'position': "bottom", 'reference': 30, 'relative': False},
        title={"text": f"🛠️ Next Maintenance<br>{next_maintenance}<br>{urgency}<br>Confidence: {confidence}", 'font': {'size': 14}},
        domain={'x': [0, 1], 'y': [0, 1]}
    ))
    
    fig.update_layout(
        height=200,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor=color,
    )
    
    return fig

def create_batch_operations_chart(batch_data):
    """Create a simple chart showing recent batch operations"""
    if not batch_data:
        fig = go.Figure()
        fig.update_layout(
            title="📦 No batch data yet...",
            height=300,
            showlegend=False
        )
        return fig
    
    df = pd.DataFrame(batch_data)
    
    fig = px.scatter(df, 
                    x='timestamp', 
                    y='avg_temperature',
                    size='wafers_processed',
                    color='recipe',
                    title='📦 Recent Batch Operations',
                    hover_data=['avg_ph', 'avg_flow_rate', 'duration_minutes'])
    
    fig.update_layout(height=300, showlegend=True)
    return fig