import html
import os
import subprocess
import sys
import threading
import time
from collections import deque

import numpy as np
import streamlit as st
from pathlib import Path

st.set_page_config(page_title="Pose Studio", layout="wide")

if tuple(int(x) for x in st.__version__.split(".")[:2]) < (1, 39):
    st.error(f"Streamlit {st.__version__} is too old. Run:  pip install -U streamlit  then restart the app.")
    st.stop()

# config
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCKER_DIR = os.path.expanduser("~/pde3802_docker") # folder with compose.yaml 
CALIB_FILE = os.path.join(BASE_DIR, "src", "pde3802_pose", "config", "calib.npz")
CALIB_DIR = os.path.join(BASE_DIR, "calibration")
RVIZ_CFG = "/root/ros2_ws/src/pde3802_pose/rviz/pose_demo.rviz" # path inside the container

# name, source, TF frame 
OBJECTS = [
    ("Notebook",   "ArUco id 0", "tagged_notebook"),
    ("Clipboard",  "ArUco id 1", "tagged_clipboard"),
    ("Calculator", "Keypoints",  "calculator"),
    ("Mug",        "Keypoints",  "mug"),
    ("Stapler",    "Keypoints",  "stapler"),
]

STREAM_PORT = 8081

# styling
def load_styles():
    css_file = Path(__file__).parent / "UI" / "styles.css"
    with open(css_file, encoding="utf-8") as file:
        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True,
        )


load_styles()

STREAM_CODE = r'''
import threading, time
import cv2, numpy as np, rclpy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from rclpy.node import Node
from sensor_msgs.msg import Image

latest = {"jpg": None}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        last = None
        try:
            while True:
                jpg = latest["jpg"]
                if jpg is not None and jpg is not last:
                    self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: "
                                     + str(len(jpg)).encode() + b"\r\n\r\n" + jpg + b"\r\n")
                    last = jpg
                time.sleep(0.03)
        except Exception:
            pass

class Feed(Node):
    def __init__(self):
        super().__init__("pose_studio_stream")
        self.create_subscription(Image, "/object_pose/image", self.on_image, 1)
    def on_image(self, msg):
        img = np.frombuffer(bytes(msg.data), np.uint8).reshape(msg.height, msg.width, 3)
        ok, jpg = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 80])
        if ok:
            latest["jpg"] = jpg.tobytes()

server = ThreadingHTTPServer(("0.0.0.0", PORT_HERE), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
rclpy.init()
print("Live feed ready on port PORT_HERE", flush=True)
try:
    rclpy.spin(Feed())
except KeyboardInterrupt:
    pass
'''.replace("PORT_HERE", str(STREAM_PORT))

# stops everything started inside container
KILL_CODE = (
    "import os, signal\n"
    "keys = ['pose_demo.launch.py', 'object_pose_node', 'rviz2', 'pose_studio_stream']\n"
    "for p in os.listdir('/proc'):\n"
    "    if not p.isdigit() or int(p) == os.getpid():\n"
    "        continue\n"
    "    try:\n"
    "        if any(k in open('/proc/%s/cmdline' % p).read() for k in keys):\n"
    "            os.kill(int(p), signal.SIGINT)\n"
    "    except Exception:\n"
    "        pass\n"
)


# shared state
class Runtime:
    """Lives across Streamlit reruns: the running processes and the activity log."""

    def __init__(self):
        self.procs = {}                 
        self.logs = deque(maxlen=50)
        self.stream_up = False        
        self.log("System ready.")

    def log(self, msg):
        self.logs.append((time.strftime("%H:%M:%S"), str(msg)))

    def running(self, name):
        p = self.procs.get(name)
        return p is not None and p.poll() is None


@st.cache_resource
def get_runtime():
    return Runtime()


RT = get_runtime()


# running commands
def docker_cmd(shell_cmd):
    """Run a command inside the 'ros' container with ROS"""
    setup = ("source /opt/ros/jazzy/setup.bash; "
             "[ -f /root/ros2_ws/install/setup.bash ] && source /root/ros2_ws/install/setup.bash; ")
    return ["docker", "compose", "exec", "-T", "-e", "PYTHONUNBUFFERED=1", "ros", "bash", "-c", setup + "exec " + shell_cmd]


def gui_env():
    env = dict(os.environ)
    env.setdefault("DISPLAY", ":0")     
    return env


def watch(name, proc):
    """Copy everything the process prints (errors included) into the activity log."""
    for line in proc.stdout:
        line = line.strip()
        if name == "Stream" and "ready" in line:
            RT.stream_up = True
        if line and " t=(" not in line:                      
            RT.log(f"{name}: " + (line.split("]: ", 1)[-1] if "[INFO]" in line else line))
    code = proc.wait()
    if name == "Stream":
        RT.stream_up = False
    if code in (0, -2, -15, 130, 143): # normal exit/stopped
        RT.log(f"{name} stopped.")
    else:
        RT.log(f"{name} stopped with an error (exit code {code}).")


def run(name, cmd, stdin_text=None, **kw):
    if RT.running(name):
        RT.log(f"{name} is already running.")
        return False
    try:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             stdin=subprocess.PIPE if stdin_text else None,
                             text=True, errors="replace", bufsize=1, **kw)
        if stdin_text:                                       
            p.stdin.write(stdin_text)
            p.stdin.close()
    except OSError as e:
        RT.log(f"Could not start {name}: {e}")
        return False
    RT.procs[name] = p
    threading.Thread(target=watch, args=(name, p), daemon=True).start()
    return True


def container_ready():
    """The most common failure: the Docker container is not running."""
    if not os.path.isdir(DOCKER_DIR):
        RT.log(f"Docker folder not found: {DOCKER_DIR}")
        return False
    try:
        r = subprocess.run(["docker", "compose", "ps", "-q", "ros"], cwd=DOCKER_DIR,
                           capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired) as e:
        RT.log(f"Docker problem: {e}")
        return False
    if r.returncode != 0:
        RT.log("Docker error: " + ((r.stderr.strip().splitlines() or [f"exit code {r.returncode}"])[-1]))
        return False
    if not r.stdout.strip():
        RT.log("Container 'ros' is not running. In a terminal: cd ~/pde3802_docker && docker compose up -d")
        return False
    return True


# button actions
def start_detection():
    if RT.running("Detection"):
        RT.log("Detection is already running.")
        return
    RT.log("Starting detection...")
    if container_ready() and run("Detection", docker_cmd("ros2 launch pde3802_pose pose_demo.launch.py rviz:=false"),
                                 cwd=DOCKER_DIR):
        run("Stream", docker_cmd("python3 -u - pose_studio_stream"), stdin_text=STREAM_CODE, cwd=DOCKER_DIR)


def open_rviz():
    if RT.running("RViz"):
        RT.log("RViz is already open.")
        return
    RT.log("Launching RViz...")
    if not container_ready():
        return
    try:                                                 
        r = subprocess.run(["xhost", "+local:"], env=gui_env(), capture_output=True, text=True, timeout=5) # let container use display
        if r.returncode != 0:
            RT.log("xhost: " + (r.stderr.strip() or f"exit code {r.returncode}"))
    except (OSError, subprocess.TimeoutExpired) as e:
        RT.log(f"xhost failed: {e}")
    run("RViz", docker_cmd(f"rviz2 -d {RVIZ_CFG}"), cwd=DOCKER_DIR)


def stop_everything():
    RT.log("Stopping everything...")
    try:
        r = subprocess.run(["docker", "compose", "exec", "-T", "ros", "python3", "-c", KILL_CODE],
                           cwd=DOCKER_DIR, capture_output=True, text=True, timeout=20)
        if r.returncode != 0:
            RT.log("Stop: " + ((r.stderr.strip().splitlines() or [f"exit code {r.returncode}"])[-1]))
    except (OSError, subprocess.TimeoutExpired) as e:
        RT.log(f"Could not stop container processes: {e}")
    for p in RT.procs.values():
        if p.poll() is None:
            p.terminate()
    RT.stream_up = False


def run_script(filename, label):
    if RT.running("Detection"):
        RT.log("Stop detection first: the camera is in use.")
        return
    path = os.path.join(CALIB_DIR, filename)
    if not os.path.exists(path):
        RT.log(f"{filename} not found in calibration/")
        return
    RT.log(label)
    run("Setup", [sys.executable, "-u", path], cwd=CALIB_DIR, env=gui_env())


# display helpers
def calibration_info():
    try:
        d = np.load(CALIB_FILE)
        return f"{int(d['width'])}×{int(d['height'])}"
    except Exception:
        return None


def stream_url():
    """Address of the live feed, as seen from the browser (works from the Pi or from a laptop)."""
    try:
        host = st.context.headers.get("Host") or "localhost"
    except Exception:
        host = "localhost"
    host = "localhost" if "[" in host else host.rsplit(":", 1)[0] if host.count(":") == 1 else host
    return f"http://{host}:{STREAM_PORT}/"


# page parts 
@st.fragment(run_every=1)
def topbar():
    busy = RT.running("Detection") or RT.running("Setup")
    calib = calibration_info()
    cam, cam_c = ("Camera - in use", "green") if busy else ("Camera - idle", "orange")
    cal, cal_c = (f"Calibrated - {calib}", "green") if calib else ("Not calibrated", "orange")
    ros, ros_c = ("ROS - running", "green") if RT.running("Detection") else ("ROS - not running", "orange")
    st.markdown(f"""
    <div class="topbar">
        <div class="logo-area">
            <div class="logo-mark">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#DCE7BE" stroke-width="2" stroke-linecap="round">
                    <path d="M12 12v8M12 12l-7 -4M12 12l7 -4"/>
                </svg>
            </div>
            <div><h1>Pose Studio</h1><p>Ergonomic desk object tracker</p></div>
        </div>
        <div class="status-badges">
            <span class="badge badge-{cam_c}">{cam}</span>
            <span class="badge badge-{cal_c}">{cal}</span>
            <span class="badge badge-{ros_c}">{ros}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


@st.fragment(run_every=1)
def live_view():
    if RT.stream_up:
        inner = f'<img src="{stream_url()}" alt="Live camera feed with detections">'
    elif RT.running("Detection"):
        inner = '<span class="video-empty">Waiting for the camera...</span>'
    else:
        inner = '<span class="video-empty">Press “Start detection” to see the live feed.<br>“Open RViz” shows the 3D frames.</span>'
    st.markdown(f"""
    <div class="panel-header"><h2>Live view</h2><span class="fps">{calibration_info() or "not calibrated"}</span></div>
    <div class="video-box">{inner}</div>
    """, unsafe_allow_html=True)


@st.fragment(run_every=1)
def objects_panel():
    status, color, hint = ("Running", "green", "see RViz") if RT.running("Detection") else ("Idle", "gray", "not started")
    rows = ""
    for name, source, frame in OBJECTS:
        # one unindented line per row: indented HTML is rendered as a code block by markdown
        rows += (f'<div class="object-item"><div class="obj-indicator {color}"></div>'
                 f'<div class="obj-info"><strong>{name}</strong><small>{source} - <code>{frame}</code></small></div>'
                 f'<div class="obj-status"><span class="status-pill {color}">{status}</span><small>{hint}</small></div></div>')
    st.markdown(f"""
    <div class="panel-header"><h2>Objects</h2><span class="count">{len(OBJECTS)} objects</span></div>
    {rows}
    """, unsafe_allow_html=True)


@st.fragment(run_every=1)
def activity():
    lines = ""
    for t, m in list(RT.logs)[-6:]:
        bad = any(w in m.lower() for w in ("error", "not found", "denied", "failed", "cannot", "could not", "not running"))
        lines += f'<div class="{"err" if bad else ""}"><span class="ts">{t}</span>{html.escape(m)}</div>'
    st.markdown(f"""
    <div class="activity-log"><div class="log-title">ACTIVITY</div><div class="log-content">{lines}</div></div>
    """, unsafe_allow_html=True)


# layout
topbar()

col_left, col_center, col_right = st.columns([1, 2.4, 1.3], gap="medium")

with col_left:
    with st.container(key="card_left"):
        st.markdown('<div class="section-title first">RUN</div>', unsafe_allow_html=True)
        if st.button("Start detection\n\nCamera, pose and TF frames", key="start", type="primary", use_container_width=True):
            start_detection()
        if st.button("Open RViz\n\n3D view of the objects", key="rviz", use_container_width=True):
            open_rviz()
        if st.button("Stop everything\n\nKill all background processes", key="stop", use_container_width=True):
            stop_everything()

        st.markdown('<div class="section-title">SETUP</div>', unsafe_allow_html=True)
        if st.button("Calibrate camera\n\nCapture board, compute K", key="calibrate", use_container_width=True):
            run_script("camera_calibration.py", "Starting calibration...")
        if st.button("Capture images\n\nPhotos for calibration", key="capture", use_container_width=True):
            run_script("capture_images.py", "Starting image capture...")

        st.markdown('<div class="section-title">CAMERA SOURCE</div>', unsafe_allow_html=True)
        st.selectbox("Camera source", ["USB camera (/dev/video0)"], label_visibility="collapsed")

with col_center:
    with st.container(key="card_center"):
        live_view()

with col_right:
    with st.container(key="card_right"):
        objects_panel()

activity()