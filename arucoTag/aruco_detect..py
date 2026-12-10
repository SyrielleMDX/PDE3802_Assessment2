import argparse
import sys
import time
from pathlib import Path

import cv2
import numpy as np

dict_id = cv2.aruco.DICT_4X4_50
marker_lengths = {
    0: 0.074,
    1: 0.074
}
image_width  = 640
image_height = 480
base_dir = Path(__file__).resolve().parent
calib_file = base_dir/"calib.npz"

p = argparse.ArgumentParser()
p.add_argument("--device", type=int, default=0, help="camera index (see ls /dev/video* on the Pi)")
p.add_argument("--no-display", action="store_true", help="no window (e.g. SSH on the Pi), stop with Ctrl+C")
args = p.parse_args()

def make_detector(dict_id=dict_id):
    d = cv2.aruco.getPredefinedDictionary(dict_id)
    p = cv2.aruco.DetectorParameters()
    return cv2.aruco.ArucoDetector(d, p)

def load_calibration(path=calib_file):
    data = np.load(path)
    K    = data["K"]
    dist = data["dist"]
    print(f"[INFO] Calibration loaded: K shape {K.shape},"
        f"image {int(data['width'])}x{int(data['height'])}")
    return K, dist

def marker_object_points(L):
    return np.array([[-L/2,  L/2, 0],
                    [ L/2,  L/2, 0],
                    [ L/2, -L/2, 0],
                    [-L/2, -L/2, 0]], dtype=np.float32)

def estimate_pose(image_points, K, dist, L):
    obj = marker_object_points(L)
    ok, rvec, tvec = cv2.solvePnP(
        obj, image_points, K, dist,
        flags=cv2.SOLVEPNP_IPPE_SQUARE)
    if not ok:
        return None
    proj, _ = cv2.projectPoints(obj, rvec, tvec, K, dist)
    err = np.linalg.norm(proj.reshape(-1, 2) - image_points, axis=1).mean()
    return rvec, tvec, err

def run():
    detector = make_detector()
    K, dist  = load_calibration()

    if sys.platform.startswith("linux"):
        cap = cv2.VideoCapture(args.device, cv2.CAP_V4L2)
    else:
        cap = cv2.VideoCapture(args.device)

    if not cap.isOpened():
        print("[ERROR] Could not open the camera.")
        print("[INFO] On the Pi, check: ls /dev/video*  and that nothing else is using the camera.")
        raise SystemExit

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, image_width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, image_height)

    ret, frame = cap.read()
    if not ret:
        print("[ERROR] Could not read a frame from the camera.")
        cap.release()
        raise SystemExit

    actual_height, actual_width = frame.shape[:2]
    print(f"[INFO] Camera resolution: {actual_width}x{actual_height}")
    if (actual_width, actual_height) != (image_width, image_height):
        print(f"[ERROR] Expected {image_width}x{image_height}. "
            "Calibration must use the same resolution as the live system.")
        cap.release()
        raise SystemExit

    print("[INFO] ArUco detection running. Press ESC to stop.")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("[ERROR] Failed to capture image.")
                break

            corners, ids, _ = detector.detectMarkers(frame)

            if ids is not None:
                cv2.aruco.drawDetectedMarkers(frame, corners, ids)

                for pts, mid in zip(corners, ids.flatten()):
                    mid = int(mid)
                    L = marker_lengths.get(mid)
                    if L is None:
                        continue

                    ip = pts.reshape(4, 2).astype(np.float32)
                    pose = estimate_pose(ip, K, dist, L)
                    if pose is None:
                        continue
                    rvec, tvec, reproj = pose

                    cv2.drawFrameAxes(frame, K, dist, rvec, tvec, L / 2)

                    x, y, z = tvec.ravel()
                    cv2.putText(
                        frame,
                        f"ID {mid}  X={x:+.3f} Y={y:+.3f} Z={z:+.3f} m  "
                        f"reproj={reproj:.2f}px",
                        (10, 30 + 30 * mid),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                        (0, 255, 0), 2)
                    print(f"ID {mid}: tvec=({x:.3f},{y:.3f},{z:.3f}) m "
                        f"reproj={reproj:.2f}px")

            if args.no_display:
                cv2.waitKey(1)
            else:
                cv2.imshow("ArUco — ESC to quit", frame)
                if (cv2.waitKey(1) & 0xFF) == 27:   # ESC
                    print("[INFO] Exiting.")
                    break

    except KeyboardInterrupt:
        print("\n[INFO] Stopped.")

    finally:
        cap.release()
        if not args.no_display:
            cv2.destroyAllWindows()


if __name__ == "__main__":
    run()