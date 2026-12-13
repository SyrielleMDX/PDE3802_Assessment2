import streamlit as st
import subprocess
import time
import os
import sys

st.set_page_config(page_title="Pose Studio", layout="wide")

# ui folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# buttons action
def get_start_command():
    # TODO: Replace with actual ROS launch or script command
    # Example: return ["ros2", "launch", "object_pose_estimation", "main.launch.py"]
    script_path = os.path.join(BASE_DIR, "..", "arucoTag", "aruco_detect.py")
    return [sys.executable, script_path]

def get_rviz_command():
    # TODO: Replace with actual RViz command
    # Example: return ["rviz2", "-d", os.path.join(BASE_DIR, "..", "rviz", "object_pose.rviz")]
    return ["echo", "Launching RViz placeholder..."]

def get_calibrate_command():
    script_path = os.path.join(BASE_DIR, "..", "calibration", "camera_calibration.py")
    return [sys.executable, script_path]

def get_capture_command():
    script_path = os.path.join(BASE_DIR, "..", "calibration", "capture_images.py")
    return [sys.executable, script_path]

if "data" not in st.session_state:
    st.session_state.data = {
        "camera_status": "Camera - Offline",
        "camera_color": "orange",
        "calib_status": "Calibrated - N/A",
        "calib_color": "orange",
        "ros_status": "ROS - not running",
        "ros_color": "orange",
        "camera_res": "0x0",
        "fps": "0 fps",
        "process": None,
        "objects": {
            "Notebook": {"id": "ArUco id 0", "status": "Not seen", "color": "gray", "dist": "0.00 m"},
            "Storage box": {"id": "ArUco id 1", "status": "Not seen", "color": "gray", "dist": "0.00 m"},
            "Calculator": {"id": "Keypoints", "status": "Not seen", "color": "gray", "dist": "0.00 m"},
            "Mug": {"id": "Keypoints", "status": "Not seen", "color": "gray", "dist": "0.00 m"},
            "Stapler": {"id": "Keypoints", "status": "Not seen", "color": "gray", "dist": "0.00 m"},
        },
        "logs": ["System ready..."]
    }

def add_log(msg):
    timestamp = time.strftime("%H:%M:%S")
    st.session_state.data["logs"].append(f"[{timestamp}] {msg}")
    if len(st.session_state.data["logs"]) > 10:
        st.session_state.data["logs"].pop(0)

query_params = st.query_params
if "action" in query_params:
    action = query_params["action"]
    
    if action == "start":
        if st.session_state.data["process"] is None:
            add_log("Starting detection...")
            cmd = get_start_command()
            st.session_state.data["process"] = subprocess.Popen(cmd)
            st.session_state.data["camera_status"] = "Camera - Online"
            st.session_state.data["camera_color"] = "green"
            
    elif action == "stop":
        if st.session_state.data["process"] is not None:
            add_log("Killing background process...")
            st.session_state.data["process"].terminate()
            st.session_state.data["process"] = None
            st.session_state.data["camera_status"] = "Camera - Offline"
            st.session_state.data["camera_color"] = "orange"
            
    elif action == "rviz":
        add_log("Launching RViz...")
        cmd = get_rviz_command()
        subprocess.Popen(cmd)
        st.session_state.data["ros_status"] = "ROS - running"
        st.session_state.data["ros_color"] = "green"

    elif action == "calibrate":
        add_log("Starting calibration...")
        cmd = get_calibrate_command()
        subprocess.Popen(cmd)

    elif action == "capture":
        add_log("Capturing images...")
        cmd = get_capture_command()
        subprocess.Popen(cmd)

    st.query_params.clear()
    st.rerun()

st.markdown("""
<style>
#MainMenu {visibility: hidden;}
header {visibility: hidden;}
footer {visibility: hidden;}
div[data-testid="stToolbar"] {display: none;}
div[data-testid="stDecoration"] {display: none;}
div[data-testid="stStatusWidget"] {display: none;}

.block-container { padding-top: 1.5rem; padding-bottom: 0rem; padding-left: 1.5rem; padding-right: 1.5rem; max-width: 100%; }
.stApp { background-color: #f4f6f8; }

.topbar { display: flex; justify-content: space-between; align-items: center; padding: 15px 25px; background: white; border-bottom: 1px solid #e2e8f0; border-radius: 12px; margin-bottom: 20px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
.logo-area h1 { font-size: 18px; font-weight: 600; margin: 0; color: black;}
.logo-area p { font-size: 12px; color: #64748b; margin: 0; }

.status-badges { display: flex; gap: 10px; }
.badge { padding: 6px 12px; border-radius: 20px; font-size: 12px; font-weight: 500; border: 1px solid #e2e8f0; background: white; display: flex; align-items: center; gap: 6px; }
.badge-green { color: #059669; }
.badge-orange { color: #d97706; }

.custom-btn { display: flex; align-items: center; width: 100%; padding: 12px 15px; border-radius: 8px; border: 1px solid #e2e8f0; background-color: white; color: #1e293b; cursor: pointer; text-align: left; transition: all 0.2s; margin-bottom: 10px; text-decoration: none !important; }
.custom-btn:hover { background-color: #DCE7BE; border-color: #cbd5e1; }
.custom-btn.primary { background-color: #959D73; color: white; border-color: #959D73; }
.custom-btn.primary:hover { background-color: #DCE7BE; }

.btn-text { display: flex; flex-direction: column; }
.btn-text strong { font-size: 14px; font-weight: 600; margin: 0; line-height: 1.2; color: #183029;}
.btn-text small { font-size: 11px; opacity: 0.8; margin: 0; line-height: 1.2; color: #273019;}

.section-title { font-size: 11px; font-weight: 700; color: #94a3b8; letter-spacing: 0.5px; margin-bottom: 10px; margin-top: 30px; }
.section-title:first-child { margin-top: 0; }

.video-box { background: #14180B; border-radius: 12px; height: 380px; margin-bottom: 15px; }

.object-list { display: flex; flex-direction: column; gap: 10px; margin-top: 15px; }
.object-item { display: flex; align-items: center; padding: 12px; background: #f8fafc; border-radius: 8px; border: 1px solid #f1f5f9; }
.obj-indicator { width: 8px; height: 8px; border-radius: 50%; margin-right: 12px; }
.obj-indicator.green { background: #10b981; }
.obj-indicator.gray { background: #94a3b8; }

.obj-info { flex: 1; }
.obj-info strong { display: block; font-size: 14px; color: #1e293b; margin: 0; }
.obj-info small { font-size: 11px; color: #64748b; margin: 0; }

.obj-status { text-align: right; }
.status-pill { font-size: 11px; font-weight: 600; padding: 3px 8px; border-radius: 12px; display: inline-block; margin-bottom: 4px; }
.status-pill.green { background: #d1fae5; color: #065f46; }
.status-pill.gray { background: #f1f5f9; color: black; }
.obj-status small { display: block; font-size: 11px; color: #64748b; margin: 0; }

.panel-header { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 15px; }
.panel-header h2 { font-size: 16px; font-weight: 600; margin: 0; color: black; }
.fps, .count { font-size: 13px; color: #64748b; margin: 0; }

.activity-log { background: #14180B; border-radius: 12px; padding: 15px 20px; height: 140px; margin-top: 20px; display: flex; flex-direction: column; width: 40%; }
.log-title { font-size: 11px; font-weight: 700; color: white; letter-spacing: 1px; margin-bottom: 10px; }
.log-content { color: #10b981; font-family: 'Courier New', Courier, monospace; font-size: 12px; display: flex; flex-direction: column; gap: 6px; overflow-y: auto; }

div[data-baseweb="select"] > div {
    min-height: 45px !important;
    padding-top: 8px !important;
    padding-bottom: 8px !important;
    border-radius: 8px !important;
    display: flex;
    align-items: center;
    width: 100% !important;
}

div[data-baseweb="select"] span {
    font-size: 20px !important;
}

div[data-testid="stCheckbox"] label p {
    color: black !important;
    font-size: 14px !important;
    font-weight: 500 !important;
}
</style>
""", unsafe_allow_html=True)

d = st.session_state.data

st.markdown(f"""
<div class="topbar">
    <div class="logo-area">
        <h1>Pose Studio</h1>
        <p>PDE3802 - Learning assistant object tracker</p>
    </div>
    <div class="status-badges">
        <span class="badge badge-{d['camera_color']}">{d['camera_status']}</span>
        <span class="badge badge-{d['calib_color']}">{d['calib_status']}</span>
        <span class="badge badge-{d['ros_color']}">{d['ros_status']}</span>
    </div>
</div>
""", unsafe_allow_html=True)

col_left, col_center, col_right = st.columns([1, 2.2, 1.2], gap="large")

with col_left:
    st.markdown('<div class="section-title">RUN</div>', unsafe_allow_html=True)
    st.markdown("""
    <a href="?action=start" class="custom-btn primary" target="_self">
        <div class="btn-text">
            <strong>Start detection</strong>
            <small>Camera, pose and TF frames</small>
        </div>
    </a>
    <a href="?action=rviz" class="custom-btn" target="_self">
        <div class="btn-text">
            <strong>Open RViz</strong>
            <small>3D view of the objects</small>
        </div>
    </a>
    <a href="?action=stop" class="custom-btn" target="_self">
        <div class="btn-text">
            <strong>Stop everything</strong>
            <small>Kill all background processes</small>
        </div>
    </a>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">SETUP</div>', unsafe_allow_html=True)
    st.markdown("""
    <a href="?action=calibrate" class="custom-btn" target="_self">
        <div class="btn-text">
            <strong>Calibrate camera</strong>
            <small>Capture board, compute K</small>
        </div>
    </a>
    <a href="?action=capture" class="custom-btn" target="_self">
        <div class="btn-text">
            <strong>Capture images</strong>
            <small>Photos for training</small>
        </div>
    </a>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">CAMERA SOURCE</div>', unsafe_allow_html=True)
    st.selectbox("Camera Source", ["USB camera (/dev/video0)"], label_visibility="collapsed")

with col_center:
    st.markdown(f"""
    <div class="panel-header">
        <h2>Live view</h2>
        <span class="fps">{d['camera_res']} - {d['fps']}</span>
    </div>
    <div class="video-box" id="video-feed"></div>
    """, unsafe_allow_html=True)
    
    c1, c2, c3 = st.columns(3)
    with c1:
        st.checkbox("Keypoints", value=True)
    with c2:
        st.checkbox("Axes", value=True)
    with c3:
        st.checkbox("Labels", value=True)

with col_right:
    st.markdown(f"""
    <div class="panel-header">
        <h2>Objects</h2>
        <span class="count">{sum(1 for o in d['objects'].values() if o['status'] == 'Tracking')} of 5 tracked</span>
    </div>
    <div class="object-list">
    """, unsafe_allow_html=True)

    for name, obj in d["objects"].items():
        st.markdown(f"""
        <div class="object-item">
            <div class="obj-indicator {obj['color']}"></div>
            <div class="obj-info">
                <strong>{name}</strong>
                <small>{obj['id']}</small>
            </div>
            <div class="obj-status">
                <span class="status-pill {obj['color']}">{obj['status']}</span>
                <small>{obj['dist']}</small>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

log_html = "<br>".join(d["logs"])
st.markdown(f"""
<div class="activity-log">
    <div class="log-title">ACTIVITY</div>
    <div class="log-content">{log_html}</div>
</div>
""", unsafe_allow_html=True)