import streamlit as st

st.set_page_config(page_title="Pose Studio", layout="wide")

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
.controls-bar { display: flex; gap: 20px; font-size: 13px; color: #475569; margin-bottom: 10px; }

.object-list { display: flex; flex-direction: column; gap: 10px; margin-top: 15px; }
.object-item { display: flex; align-items: center; padding: 12px; background: #f8fafc; border-radius: 8px; border: 1px solid #f1f5f9; }
.obj-indicator { width: 8px; height: 8px; border-radius: 50%; margin-right: 12px; }
.obj-indicator.green { background: #10b981; }

.obj-info { flex: 1; }
.obj-info strong { display: block; font-size: 14px; color: #1e293b; margin: 0; }
.obj-info small { font-size: 11px; color: #64748b; margin: 0; }

.obj-status { text-align: right; }
.status-pill { font-size: 11px; font-weight: 600; padding: 3px 8px; border-radius: 12px; display: inline-block; margin-bottom: 4px; }
.status-pill.green { background: #d1fae5; color: #065f46; }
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
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="topbar">
    <div class="logo-area">
        <h1>Pose Studio</h1>
        <p>PDE3802 - Learning assistant object tracker</p>
    </div>
    <div class="status-badges">
        <span class="badge badge-green">Camera - USB 640x480</span>
        <span class="badge badge-green">Calibrated - 0.31 px</span>
        <span class="badge badge-green">ROS - running</span>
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
    st.markdown("""
    <div class="panel-header">
        <h2>Live view</h2>
        <span class="fps" id="fps-display">640x480 - 12 fps</span>
    </div>
    <div class="video-box"></div>
    <div class="controls-bar">
        <label><input type="checkbox" checked> Keypoints</label>
        <label><input type="checkbox" checked> Axes</label>
        <label><input type="checkbox" checked> Labels</label>
    </div>
    """, unsafe_allow_html=True)

with col_right:
    st.markdown("""
    <div class="panel-header">
        <h2>Objects</h2>
        <span class="count">5 of 5 tracked</span>
    </div>
    <div class="object-list">
        <div class="object-item">
            <div class="obj-indicator green"></div>
            <div class="obj-info">
                <strong>Notebook</strong>
                <small>ArUco id 0</small>
            </div>
            <div class="obj-status">
                <span class="status-pill green">Tracking</span>
                <small>0.00 m</small>
            </div>
        </div>
        <div class="object-item">
            <div class="obj-indicator green"></div>
            <div class="obj-info">
                <strong>Storage box</strong>
                <small>ArUco id 1</small>
            </div>
            <div class="obj-status">
                <span class="status-pill green">Tracking</span>
                <small>0.00 m</small>
            </div>
        </div>
        <div class="object-item">
            <div class="obj-indicator green"></div>
            <div class="obj-info">
                <strong>Calculator</strong>
                <small>Keypoints</small>
            </div>
            <div class="obj-status">
                <span class="status-pill green">Tracking</span>
                <small>0.00 m</small>
            </div>
        </div>
        <div class="object-item">
            <div class="obj-indicator green"></div>
            <div class="obj-info">
                <strong>Mug</strong>
                <small>Keypoints</small>
            </div>
            <div class="obj-status">
                <span class="status-pill green">Tracking</span>
                <small>0.00 m</small>
            </div>
        </div>
        <div class="object-item">
            <div class="obj-indicator green"></div>
            <div class="obj-info">
                <strong>Stapler</strong>
                <small>Keypoints</small>
            </div>
            <div class="obj-status">
                <span class="status-pill green">Tracking</span>
                <small>0.00 m</small>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("""
<div class="activity-log">
    <div class="log-title">ACTIVITY</div>
    <div class="log-content"></div>
</div>
""", unsafe_allow_html=True)