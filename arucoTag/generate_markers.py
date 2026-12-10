import cv2

DICT_ID   = cv2.aruco.DICT_4X4_50
MARKERS   = [(0, "aruco_0.png"), (1, "aruco_1.png")]
SIZE_PX   = 600      # black square render size
BORDER_PX = 60       # white zone 

for mid, fname in MARKERS:
    d = cv2.aruco.getPredefinedDictionary(DICT_ID)
    img = cv2.aruco.generateImageMarker(d, mid, SIZE_PX)
    img = cv2.copyMakeBorder(
        img, BORDER_PX, BORDER_PX, BORDER_PX, BORDER_PX,
        cv2.BORDER_CONSTANT, value=255)
    cv2.imwrite(fname, img)
    print(f"saved {fname}")

print("\nMeasure the BLACK square only.")