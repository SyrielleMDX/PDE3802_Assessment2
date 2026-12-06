import cv2
import numpy as np
import yaml
from pathlib import Path

# Parameters
chessboard_size = (9, 6)
square_size = 0.022  # in metres
expected_size = (640, 480)  
min_images = 10
high_error = 1.0
show_pics = True

base_dir = Path(__file__).resolve().parent.parent
image_dir = Path(__file__).parent / "calibration_images"
yaml_file = base_dir / "config" / "camera_params.yaml"
npz_file = base_dir / "config" / "calib.npz"

# prepare checkerboard points
objp = np.zeros(
    (chessboard_size[0] * chessboard_size[1], 3),
    np.float32
)

objp[:, :2] = np.mgrid[
    0:chessboard_size[0],
    0:chessboard_size[1]
].T.reshape(-1, 2)

objp *= square_size

objpoints = []
imgpoints = []
used_names = []
image_size = None

criteria = (
    cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER,
    30,
    0.001
)

image_paths = (
    sorted(image_dir.glob("calibration_*.jpg"))
    + sorted(image_dir.glob("calibration_*.png"))
)

if not image_paths:
    print("[ERROR] No calibration images found.")
    print("[INFO] Run capture_images.py first.")
    raise SystemExit

# Find checkerboard corners
for image_path in image_paths:
    image = cv2.imread(str(image_path))

    if image is None:
        print(f"[WARN] Could not read {image_path.name}.")
        continue

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    current_size = gray.shape[::-1]

    if image_size is None:
        image_size = current_size
        if image_size != expected_size:
            print(f"[WARN] Images are {image_size[0]}x{image_size[1]}, "
                  f"expected {expected_size[0]}x{expected_size[1]}.")
    elif current_size != image_size:
        print(f"[WARN] Skipping image with different dimensions: {image_path.name}")
        continue

    found, corners = cv2.findChessboardCorners(
        gray, chessboard_size, None
    )

    if found:
        corners_refined = cv2.cornerSubPix(
            gray,
            corners,
            (11, 11),
            (-1, -1),
            criteria
        )

        objpoints.append(objp.copy())
        imgpoints.append(corners_refined)
        used_names.append(image_path.name)

        print(f"[INFO] Corners detected: {image_path.name}")

        if show_pics:
            cv2.drawChessboardCorners(
                image, chessboard_size, corners_refined, found
            )
            cv2.imshow("Chessboard", image)
            cv2.waitKey(300)

    else:
        print(f"[WARN] Corners not detected: {image_path.name}")

cv2.destroyAllWindows()

# calibrate camera
if len(objpoints) < min_images:
    print(f"[ERROR] Only {len(objpoints)} valid images. Capture at least {min_images}.")
    raise SystemExit

print("[INFO] Calibrating camera...")

rep_error, camera_matrix, dist_coeffs, rvecs, tvecs = (
    cv2.calibrateCamera(
        objpoints,
        imgpoints,
        image_size,
        None,
        None
    )
)

print("\n=== Calibration Results ===")
print("Camera Matrix:\n", camera_matrix)
print("Distortion Coefficients:\n", dist_coeffs.ravel())
print(f"Reprojection Error: {rep_error:.4f} pixels")

# find bad images
print("\n=== Error per image ===")
for i in range(len(objpoints)):
    projected, _ = cv2.projectPoints(
        objpoints[i], rvecs[i], tvecs[i], camera_matrix, dist_coeffs
    )
    diff = imgpoints[i].reshape(-1, 2) - projected.reshape(-1, 2)
    error = np.sqrt(np.mean(np.sum(diff ** 2, axis=1)))
    flag = "  <-- consider deleting this image" if error > high_error else ""
    print(f"[INFO] {used_names[i]}: {error:.3f} px{flag}")

if rep_error < 0.5:
    print("\n[INFO] Error below 0.5 px: good.")
elif rep_error < 1.0:
    print("\n[WARN] Error between 0.5 and 1.0 px: acceptable. Delete flagged images or retake for better results.")
else:
    print("\n[WARN] Error above 1.0 px: retake sharper, more varied images.")

# Save calibration parameters
calibration_data = {
    "image_width": int(image_size[0]),
    "image_height": int(image_size[1]),
    "checkerboard_size": list(chessboard_size),
    "square_size_metres": square_size,
    "camera_matrix": camera_matrix.tolist(),
    "distortion_coefficients": dist_coeffs.ravel().tolist(),
    "reprojection_error": float(rep_error)
}

yaml_file.parent.mkdir(parents=True, exist_ok=True)

with open(yaml_file, "w", encoding="utf-8") as file:
    yaml.safe_dump(calibration_data, file, sort_keys=False)

np.savez(
    npz_file,
    K=camera_matrix,
    dist=dist_coeffs,
    width=image_size[0],
    height=image_size[1]
)

print(f"[INFO] Calibration saved to {yaml_file}")
print(f"[INFO] Calibration saved to {npz_file}")

# check if lines are straight after undistortion
if show_pics:
    test_image = cv2.imread(str(image_paths[0]))
    undistorted = cv2.undistort(test_image, camera_matrix, dist_coeffs)
    cv2.imshow("Original | Undistorted (press any key)", np.hstack([test_image, undistorted]))
    cv2.waitKey(0)
    cv2.destroyAllWindows()