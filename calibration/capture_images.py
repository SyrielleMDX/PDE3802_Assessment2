import argparse
import sys
import time
from pathlib import Path

import cv2
import numpy as np

# Parameters
chessboard_size = (9, 6)       
image_width = 640             
image_height = 480
min_move_px = 20            

p = argparse.ArgumentParser()
p.add_argument("--count", type=int, default=25, help="number of images to capture in this run")
p.add_argument("--interval", type=float, default=None,
               help="optional: auto-save every N seconds when the board is detected. "
                    "If omitted, press SPACE to save")
p.add_argument("--device", type=int, default=0, help="camera index (see ls /dev/video* on the Pi)")
p.add_argument("--no-display", action="store_true",
               help="no window (e.g. SSH on the Pi). Needs --interval, stop with Ctrl+C")
args = p.parse_args()

auto_mode = args.interval is not None

if args.no_display and not auto_mode:
    print("[ERROR] --no-display needs --interval (there is no window to press SPACE in).")
    raise SystemExit

image_dir = Path(__file__).parent / "calibration_images"
image_dir.mkdir(parents=True, exist_ok=True)

# Continue numbering after existing images 
existing = [
    int(f.stem.split("_")[1])
    for pattern in ("calibration_*.jpg", "calibration_*.png")
    for f in image_dir.glob(pattern)
]

image_number = max(existing) if existing else 0
if existing:
    print(f"[INFO] {len(existing)} images already in {image_dir.name}. "
          "Delete the folder contents if you want a fresh set.")

# Open camera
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

# Check the camera really gives the requested resolution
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

if auto_mode:
    print(f"[INFO] AUTO mode: saving up to {args.count} images, "
          f"at most one every {args.interval} s, when the board is detected.")
else:
    print(f"[INFO] MANUAL mode: press SPACE to save when the board is detected "
          f"(0/{args.count}).")
print("[INFO] Move and tilt the board between captures.")
print("[INFO] Press Ctrl+C to stop." if args.no_display else "[INFO] Press ESC to stop.")

saved = 0
last_save_time = 0.0
last_corners = None

try:
    while saved < args.count:
        ret, frame = cap.read()

        if not ret:
            print("[ERROR] Failed to capture image.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        found, corners = cv2.findChessboardCorners(
            gray, chessboard_size, None
        )

        # Auto mode: has the board moved since the last saved image?
        moved = True
        if auto_mode and found and last_corners is not None:
            shift = np.mean(np.linalg.norm(corners - last_corners, axis=2))
            moved = shift > min_move_px

        key = -1

        if args.no_display:
            time.sleep(0.02)
        else:
            # Live view
            display = frame.copy()

            if found:
                cv2.drawChessboardCorners(
                    display, chessboard_size, corners, found
                )

            if not found:
                text, colour = "Board not detected", (0, 0, 255)
            elif auto_mode and not moved:
                text, colour = "Move the board to a new position", (0, 165, 255)
            elif auto_mode:
                text, colour = f"Board detected - auto saving ({saved}/{args.count})", (0, 255, 0)
            else:
                text, colour = f"Board detected - SPACE to save ({saved}/{args.count})", (0, 255, 0)

            cv2.putText(
                display,
                text,
                (20, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                colour,
                2
            )

            cv2.imshow("Calibration - Capture", display)
            key = cv2.waitKey(1) & 0xFF

            if key == 27:  # ESC
                print("[INFO] Exiting capture.")
                break

        # Decide whether to save this frame
        save_now = False

        if auto_mode:
            ready = (time.time() - last_save_time) >= args.interval
            save_now = found and ready and moved
        elif key == 32:  # SPACE
            if found:
                save_now = True
            else:
                print("[WARN] Board not detected - image not saved.")

        if save_now:
            image_number += 1
            saved += 1
            image_path = image_dir / f"calibration_{image_number:02d}.jpg"

            cv2.imwrite(str(image_path), frame)   # clean frame, no drawn corners
            last_save_time = time.time()
            last_corners = corners.copy()
            print(f"[INFO] Saved {saved}/{args.count}: {image_path.name}")

    if saved >= args.count:
        print("[INFO] Collected the required images.")

except KeyboardInterrupt:
    print("\n[INFO] Stopped.")

finally:
    cap.release()
    if not args.no_display:
        cv2.destroyAllWindows()

print(f"[INFO] Saved {saved} new images in {image_dir}")