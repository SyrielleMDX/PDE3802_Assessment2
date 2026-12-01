# 3D Pose Estimation

## Project Overview

This project develops a computer vision system using a Raspberry Pi and PiCamera to detect five objects and estimate their 3D poses.

The system uses two different approaches:

* **ArUco-based pose estimation:** for two objects with ArUco markers.
* **Markerless pose estimation:** for three objects without markers.

The estimated poses are published as uniquely named TF frames relative to the camera frame and visualised in RViz.

Project structure

```
PDE3802_Assessment2/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── config/
│   ├── camera_params.yaml
│   └── object_dimensions.yaml
│
├── calibration/
│   ├── capture_images.py
│   └── camera_calibration.py
|
├── rviz/
│   └── object_pose.rviz
│
└── src/
    └── object_pose_estimation/
        ├── package.xml
        ├── setup.py
        ├── setup.cfg
        ├── resource/
        │   └── object_pose_estimation
        │
        └── object_pose_estimation/
            ├── __init__.py
            ├── camera.py
            ├── object_detector.py
            ├── aruco_pose.py
            ├── markerless_pose.py
            ├── pose_publisher.py
            ├── overlay.py
            └── main.py
```

## Requirements

## Installation

## How to run

## Expected output

## Troubleshooting

## Team and Responsibilities
