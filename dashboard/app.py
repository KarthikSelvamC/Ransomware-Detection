import streamlit as st
import pandas as pd
import json
import os
import time
from datetime import datetime
import matplotlib.pyplot as plt

# ==============================
# PATHS
# ==============================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_FILE = os.path.join(BASE_DIR, "config/system_config.json")
LOG_DIR = os.path.join(BASE_DIR, "logs")
BACKUP_DIR = os.path.join(BASE_DIR, "backups")

ACTIVITY_LOG = os.path.join(LOG_DIR, "file_activity_log.csv")
RISK_LOG = os.path.join(LOG_DIR, "risk_events.csv")
METRICS_LOG = os.path.join(LOG_DIR, "response_metrics.csv")
ENTROPY_LOG = os.path.join(LOG_DIR, "entropy_alerts.csv")

# ==============================
# UI CONFIG
# ==============================
st.set_page_config(page_title="REDS", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;700&display=swap');
    
    .stApp { background-color: #0b0e14; color: #e0e6ed; font-family: 'Outfit', sans-serif; }
    
    /* KPI Metric Styling */
    div[data-testid="stMetric"] {
        background: rgba(23, 28, 41, 0.7);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 20px !important;
        box-shadow: 0 4px 20px rgba(0,0,0,0.5);
    }
    
    .status-badge {
        padding: 5px 15px;
        border-radius: 20px;
        font-weight: bold;
        text-transform: uppercase;
        font-size: 12px;
    }
    .safe { color: #00e676; border: 1px solid #00e676; background: rgba(0,230,118,0.1); }
    .critical { color: #ff4b4b; border: 1px solid #ff4b4b; background: rgba(255,75,75,0.1); animation: pulse 1s infinite; }
    
    @keyframes pulse { 0% { opacity: 1; } 50% { opacity: 0.5; } 100% { opacity: 1; } }
</style>
""", unsafe_allow_html=True)

# ==============================
# DATA LOADERS
# ==============================
def load_sys_config():
    with open(CONFIG_FILE, 'r') as f:
        return json.load(f)

def save_sys_config(config):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=2)

def get_df(path):
    if os.path.exists(path) and os.path.getsize(path) > 32:
        return pd.read_csv(path)
    return pd.DataFrame()

# ==============================
# SIDEBAR CONTROLS
# ==============================
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3649/3649460.png", width=80)
    st.title("REWS CONTROL")
    st.markdown("---")
    
    config = load_sys_config()
    
    st.subheader("⚙️ System Tuning")
    entropy_val = st.slider("Entropy Threshold", 4.0, 8.5, float(config.get("entropy_threshold", 7.5)))
    burst_val = st.slider("Burst Threshold", 2, 50, int(config.get("burst_threshold", 5)))
    scan_val = st.select_slider("Scan Interval (ms)", options=[100, 500, 1000, 2000, 5000], value=int(config.get("scan_interval_ms", 1000)))
    auto_res = st.toggle("Auto Response", value=config.get("auto_response", True))
    
    if (entropy_val != config["entropy_threshold"] or burst_val != config["burst_threshold"] or 
        scan_val != config["scan_interval_ms"] or auto_res != config["auto_response"]):
        config.update({"entropy_threshold": entropy_val, "burst_threshold": burst_val, "scan_interval_ms": scan_val, "auto_response": auto_res})
        save_sys_config(config)
        st.toast("Configuration Updated", icon="✅")

    st.markdown("---")
    st.subheader("🛠️ Maintenance")
    if st.button("Purge Telemetry Logs", width='stretch'):
        headers = {
            ACTIVITY_LOG: "timestamp,event_type,src_path\n",
            ENTROPY_LOG: "timestamp,file_path,entropy\n",
            RISK_LOG: "Time,Day,Event Type,File,Risk\n",
            METRICS_LOG: "timestamp,response_time_ms,risk_level\n"
        }
        for f, h in headers.items():
            if os.path.exists(f):
                with open(f, 'w') as file: file.write(h)
        st.rerun()

# ==============================
# MAIN PAGE
# ==============================
activity_df = get_df(ACTIVITY_LOG)
risk_df = get_df(RISK_LOG)
if not risk_df.empty and "Time" in risk_df.columns:
    risk_df = risk_df.sort_values("Time", ascending=False)
metrics_df = get_df(METRICS_LOG)

# Header Section
col_h1, col_h2 = st.columns([4, 1])
with col_h1:
    st.title("🛡️ REWS")
    st.markdown("##### Enterprise-Grade Behavioral EDR Command & Control")
with col_h2:
    status = "safe" if risk_df.empty or (datetime.now() - pd.to_datetime(risk_df.iloc[0]['Time'])).total_seconds() > 30 else "critical"
    status_text = "SECURED" if status == "safe" else "THREAT NEUTRALIZED"
    st.markdown(f"<br><div class='status-badge {status}'>{status_text}</div>", unsafe_allow_html=True)

# KPI Row
k1, k2, k3, k4 = st.columns(4)
r_time = metrics_df['response_time_ms'].iloc[-1] if not metrics_df.empty else 0
k1.metric("Live Activity (10s)", len(activity_df[pd.to_datetime(activity_df['timestamp']) > (datetime.now() - pd.Timedelta(seconds=10))]) if not activity_df.empty else 0)
k2.metric("Risk Detections", len(risk_df))
k3.metric("Avg Response Time", f"{r_time:.1f}ms" if r_time > 0 else "N/A")
k4.metric("Protection Mode", config.get("protection_mode", "ACTIVE-KILL"))

st.markdown("<br>", unsafe_allow_html=True)

# Main Grid
c_left, c_right = st.columns([2, 1])

with c_left:
    st.subheader("🔥 REAL-TIME LOG CORRELATION")
    if not activity_df.empty:
        # Scrolling Live Telemetry (Tail up)
        st.dataframe(activity_df.tail(20).iloc[::-1], height=350, width='stretch')
    else:
        st.info("System initializing... Waiting for telemetry.")

with c_right:
    st.subheader("🧠 RISK INSPECTOR")
    if not risk_df.empty:
        st.dataframe(risk_df.head(10), height=350, width='stretch')
    else:
        st.success("Analysis clean. No risk events detected.")

# Visualizations Row
st.markdown("---")
v1, v2 = st.columns(2)

with v1:
    st.subheader("📉 SYSTEM LOAD & ENTROPY SPIKES")
    if not activity_df.empty:
        # Simple plot for proof-of-concept charts
        chart_data = activity_df.tail(50).groupby('timestamp').size()
        st.line_chart(chart_data, color="#00f2ff")
    else:
        st.caption("Awaiting sufficient data for analytics...")

with v2:
    st.subheader("🚀 MITIGATION PERFORMANCE")
    if not metrics_df.empty:
        st.area_chart(metrics_df.tail(20), x="timestamp", y="response_time_ms", color="#ff4b4b")
    else:
        st.caption("No mitigation events recorded.")

# Footer
st.markdown("---")
f1, f2, f3 = st.columns(3)
f1.caption(f"Polling: {datetime.now().strftime('%H:%M:%S')} | v2.5.0 Stable")
f2.caption(f"Active Sandbox: ransomware_test")
f3.markdown("<div style='text-align: right; color: #444;'>REDS PROPRIETARY SYSTEM</div>", unsafe_allow_html=True)

# REFRESH
time.sleep(1)
st.rerun()
