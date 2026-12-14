import array

import cv2
import numpy as np


# calibration
def load_calibration(path):
    """Load the camera matrix K (3x3) and distortion coefficients.

    Expects a .npz file saved with np.savez(path, K=K, dist=dist).
    Calibrate at the SAME resolution you use at run time (e.g. 640x480).
    """
    data = np.load(path)
    K = np.asarray(data['K'], dtype=np.float64).reshape(3, 3)
    dist = np.asarray(data['dist'], dtype=np.float64).reshape(-1, 1)
    return K, dist
