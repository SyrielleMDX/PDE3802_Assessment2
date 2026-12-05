import cv2
import numpy as np
from pathlib import Path

# Parameters
chessboard_size = (9, 6)
max_frames = 20

image_dir = Path(__file__).parent / "calibration_images"
image_dir.mkdir(parents=True, exist_ok=True)

image_count = len(list(image_dir.glob("calibration_*.jpg")))

if image_count >= max_frames:
    print("[INFO] 20 images already exist. Remove old images to capture a new set.")
    raise SystemExit

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("[ERROR] Could not open the camera.")
    raise SystemExit

print("[INFO] Press SPACE to capture when corners are detected.")
print("[INFO] Press ESC to quit.")

try:
    while image_count < max_frames:
        ret, frame = cap.read()

        if not ret:
            print("[ERROR] Failed to capture image.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        found, corners = cv2.findChessboardCorners(
            gray, chessboard_size, None
        )

        if found:
            cv2.drawChessboardCorners(
                frame, chessboard_size, corners, found
            )

            cv2.putText(
                frame,
                f"Corners found - SPACE to save ({image_count}/{max_frames})",
                (20, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

        cv2.imshow("Calibration - Webcam", frame)
        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            print("[INFO] Exiting capture.")
            break

        elif key == 32 and found:
            image_count += 1
            image_path = image_dir / f"calibration_{image_count:02d}.jpg"

            cv2.imwrite(str(image_path), gray)
            print(f"[INFO] Image {image_count} saved.")

    if image_count >= max_frames:
        print("[INFO] Collected the required images.")

finally:
    cap.release()
    cv2.destroyAllWindows()