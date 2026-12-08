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
p.add_argument("--mode", choices=["calibration", "capture"], default="calibration",
               help="calibration (default): saves only when the chessboard is detected. "
                    "capture: saves any frame, no board detection (e.g. object dataset)")
p.add_argument("--out", default=None,
               help="folder to save images in (default: calibration_images next to this script)")
p.add_argument("--name", default="image",
               help="capture mode: filename prefix, e.g. mug -> mug_001.jpg")
p.add_argument("--count", type=int, default=None,
               help="number of images to save in this run (default: 25 calibration, 100 capture)")
p.add_argument("--interval", type=float, default=None,
               help="optional: auto-save every N seconds. If omitted, press SPACE to save")
p.add_argument("--device", type=int, default=0, help="camera index (see ls /dev/video* on the Pi)")
p.add_argument("--no-display", action="store_true",
               help="no window (e.g. SSH on the Pi). Needs --interval, stop with Ctrl+C")
args = p.parse_args()

calibration_mode = args.mode == "calibration"
auto_mode = args.interval is not None

if args.count is None:
    args.count = 25 if calibration_mode else 100

if args.no_display and not auto_mode:
    print("[ERROR] --no-display needs --interval (there is no window to press SPACE in).")
    raise SystemExit

# Output folder and filename prefix
default_dir = Path(__file__).parent / "calibration_images"
image_dir = Path(args.out).expanduser() if args.out else default_dir
prefix = "calibration" if calibration_mode else args.name

if not calibration_mode and args.out is None:
    print("[WARN] Capture mode without --out: saving to calibration_images. "
          "Use --out to choose a folder for your object images.")
if calibration_mode and args.out is not None:
    print("[WARN] calibration.py must read the same folder you pass to --out.")

image_dir.mkdir(parents=True, exist_ok=True)

# Continue numbering after existing images with the same prefix (never overwrite)
existing = []
for pattern in (f"{prefix}_*.jpg", f"{prefix}_*.png"):
    for f in image_dir.glob(pattern):
        suffix = f.stem.rsplit("_", 1)[-1]
        if suffix.isdigit():
            existing.append(int(suffix))

image_number = max(existing) if existing else 0
if existing:
    print(f"[INFO] {len(existing)} '{prefix}' images already in {image_dir}.")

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

# check if resolution is correct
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

print(f"[INFO] Mode: {args.mode}. Saving to {image_dir}")
if calibration_mode:
    if auto_mode:
        print(f"[INFO] AUTO: saving up to {args.count} images, at most one every "
              f"{args.interval} s, when the board is detected.")
    else:
        print(f"[INFO] MANUAL: press SPACE to save when the board is detected (0/{args.count}).")
    print("[INFO] Move and tilt the board between captures.")
else:
    if auto_mode:
        print(f"[INFO] AUTO: saving {args.count} images, one every {args.interval} s.")
    else:
        print(f"[INFO] MANUAL: press SPACE to save (0/{args.count}).")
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

        # board detection
        found, corners = False, None
        if calibration_mode:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            found, corners = cv2.findChessboardCorners(
                gray, chessboard_size, None
            )

        # check for board movement 
        moved = True
        if calibration_mode and auto_mode and found and last_corners is not None:
            shift = np.mean(np.linalg.norm(corners - last_corners, axis=2))
            moved = shift > min_move_px

        key = -1

        if args.no_display:
            time.sleep(0.02)
        else:
            # live view
            display = frame.copy()

            if calibration_mode:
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
            else:
                if auto_mode:
                    text = f"Auto capture every {args.interval} s ({saved}/{args.count})"
                else:
                    text = f"SPACE to save ({saved}/{args.count})"
                colour = (0, 255, 0)

            cv2.putText(
                display,
                text,
                (20, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                colour,
                2
            )

            cv2.imshow("Capture", display)
            key = cv2.waitKey(1) & 0xFF

            if key == 27:  # ESC
                print("[INFO] Exiting capture.")
                break

        # decide saving frame
        board_ok = found or not calibration_mode   # no board needed for capture mode
        save_now = False

        if auto_mode:
            ready = (time.time() - last_save_time) >= args.interval
            save_now = ready and moved and board_ok
        elif key == 32:  # SPACE
            if board_ok:
                save_now = True
            else:
                print("[WARN] Board not detected - image not saved.")

        if save_now:
            image_number += 1
            saved += 1
            image_path = image_dir / f"{prefix}_{image_number:03d}.jpg"

            cv2.imwrite(str(image_path), frame)   # clean frames 
            last_save_time = time.time()
            if corners is not None:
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