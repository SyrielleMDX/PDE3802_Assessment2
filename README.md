# 3D Pose Estimation

## 1. Project Overview

This project develops a computer vision system using a Raspberry Pi and PiCamera to detect five objects and estimate their 3D poses.

The system uses two different approaches:

* **ArUco-based pose estimation:** for two objects with ArUco markers.
* **Markerless pose estimation:** for three objects without markers (YOLO-pose keypoints + `solvePnP`).for three objects without marker

The estimated poses are published as uniquely named TF frames relative to the camera frame and visualised in RViz.

| Object     | Method                       | TF frame             |
| ---------- | ---------------------------- | -------------------- |
| Notebook   | ArUco id 0 (`DICT_4X4_50`) | `tagged_notebook`  |
| Clipboard  | ArUco id 1 (`DICT_4X4_50`) | `tagged_clipboard` |
| Calculator | YOLO-pose keypoints          | `calculator`       |
| Mug        | YOLO-pose keypoints          | `mug`              |
| Stapler    | YOLO-pose keypoints          | `stapler`          |

## 2. Project structure

```
PDE3802_Assessment2/
├── README.md
├── Demo_video.mp4
├── PDE3802_Assessment2_Presentation.pptx
├── app.py
├── .gitignore
│
├── assets/
│
├── calibration/
│   ├── capture_images.py
│   └── camera_calibration.py
│
├── dataset/
│   ├── train/
│   │   ├── images/
│   │   └── labels/
│   ├── valid/
│   │   ├── images/
│   │   └── labels/
│   └── test/
│       ├── images/
│       └── labels/
│
├── notebook/
│   └── pipeline.ipynb
│
├── runs/
│   └── pose/
│       ├── train/
│       │   └── weights/
│       │       └── best_ncnn_model/
│       ├── val/
│       └── test/
│
├── ui/
│   └── styles.css
│
└── src/
    └── pde3802_pose/
        ├── package.xml
        ├── setup.py
        ├── setup.cfg
        │
        ├── resource/
        │   └── pde3802_pose
        │
        ├── config/
        │   ├── objects.yaml
        │   └── calib.npz
        │
        ├── launch/
        │
        ├── models/
        │   ├── best.pt
        │   └── best_ncnn_model/
        │
        ├── rviz/
        │   └── pose_demo.rviz
        │
        └── pde3802_pose/
            ├── __init__.py
            ├── object_pose_node.py
            └── pose_utils.py
```

**Main components**

| Component               | Purpose                                                                                                   |
| ----------------------- | --------------------------------------------------------------------------------------------------------- |
| `object_pose_node.py` | Captures camera images, detects objects, estimates poses and publishes the annotated image and TF frames. |
| `pose_utils.py`       | Contains helper functions for pose estimation and related calculations.                                   |
| `objects.yaml`        | Configures the camera, ArUco markers, markerless model, object keypoints and pose-estimation thresholds.  |
| `calib.npz`           | Stores the calibrated camera matrix and distortion coefficients.                                          |
| `best.pt`             | Trained YOLO pose model in PyTorch format.                                                                |
| `best_ncnn_model/`    | Exported model used for markerless inference on the Raspberry Pi.                                         |
| `pose_demo.launch.py` | Launches the ROS 2 pose-estimation system and its configured components.                                  |
| `pose_demo.rviz`      | RViz configuration for viewing the camera image and estimated coordinate frames.                          |
| `calibration/`        | Scripts for capturing calibration images and calculating camera calibration parameters.                   |
| `dataset/`            | Training, validation and testing images and labels for the markerless keypoint model.                     |
| `app.py`              | Streamlit interface for Pose Studio.                                                                      |

The Docker Compose configuration used to run ROS 2 on the Raspberry Pi is maintained separately in the development environment.

## 3. Requirements

### Hardware

- Raspberry Pi 4.
- PiCamera
- Compatible Raspberry Pi power supply.
- microSD card with the operating system and required environment installed
- Monitor, keyboard and mouse (for direct Raspberry Pi access).

### Experimental Setup

* Tagged notebook and tagged clipboard with ArUco markers attached.
* Calculator.
* Mug.
* Stapler.

### Software

- Ubuntu/Linux environment compatible with the project's ROS 2 setup.
- ROS 2 Jazzy.
- Docker and Docker Compose.
- Python 3.
- OpenCV with ArUco support.
- NumPy and PyYAML.
- Ultralytics-compatible YOLO pose model support and the NCNN runtime used by the deployed model.
- RViz2 and the ROS 2 TF tools.
- Streamlit for the Pose Studio interface.

The Raspberry Pi deployment uses a Docker container to provide the ROS 2 environment. Python dependencies should be installed in the environment used to execute the node.

## 4. Installation and Setup

### 4.1 Clone the repository

On the development computer, clone the repository:

```bash

git clone https://github.com/SyrielleMDX/PDE3802_Assessment2.git
cd PDE3802_Assessment2
```

### 4.2 Prepare the ROS 2 workspace

The package must be available inside the ROS 2 workspace used by the Docker container.

For the existing development setup, the workspace is located at `/root/ros2_ws` inside the container. Ensure the repository's ROS package is placed or mounted at:

```text
/root/ros2_ws/src/pde3802_pose/
```

The directory must contain `package.xml`, `setup.py`, the Python package, configuration, launch files and required model assets.

If using a fresh environment, configure Docker Compose to mount the package into the workspace before continuing. The existing development environment uses the `ros_dev` container.

### 4.3 Install dependencies

Install the ROS 2 dependencies required by the package and ensure the Python dependencies used by the node are available.

For an Ubuntu-based ROS 2 environment:

```bash
sudo apt update
sudo apt install -y \
  ros-jazzy-rviz2 \
  ros-jazzy-tf2-tools \
  python3-opencv \
  python3-numpy \
  python3-yaml
```

Install any additional model-runtime dependencies required by the deployed NCNN model in the appropriate Python environment.

If dependencies are already installed in the provided Docker image, this step may not be necessary.

### 4.4 Check the configuration

Before launching the system, verify the following files:

- `config/objects.yaml`
- `config/calib.npz`
- `models/best_ncnn_model/`

The configuration should match the deployed camera resolution and object setup.

The current configuration uses:

- Camera resolution: 640 × 480 pixels.
- Target camera rate: 15 FPS.
- ArUco dictionary: `DICT_4X4_50`.
- ArUco marker length: 0.074 m.
- Markerless detection confidence threshold: 0.5.
- Keypoint confidence threshold: 0.5.

The camera calibration file contains the camera matrix (`K`), distortion coefficients (`dist`) and calibration image dimensions. Use calibration parameters corresponding to the camera and resolution used for the deployment.

**Important:** The deployed model, configuration file and calibration file must be accessible at the paths expected by the ROS 2 package.

## How to run

### 5.1 Start the Docker environment

On the Raspberry Pi, open a terminal and navigate to the directory containing the existing Docker Compose configuration:

```bash
cd ~/pde3802_docker
docker compose up -d
```

Check that the ROS container is running:

```bash
docker compose ps
```

Open a shell in the ROS container:

```bash
docker compose exec ros_dev bash
```

If the Compose service is named `ros` rather than `ros_dev`, use the service name configured in `docker-compose.yml`.

### 5.2 Build the ROS 2 package

Inside the container:

```bash
cd /root/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-select pde3802_pose
source install/setup.bash
```

Rebuild the package after modifying its Python code or package configuration.

### 5.3 Launch the pose-estimation system

From the ROS 2 workspace inside the container:

```bash
ros2 launch pde3802_pose pose_demo.launch.py
```

The launch file is configured to start the pose-estimation system and its associated ROS 2 components.

If RViz is not started automatically, open another terminal in the same container, source the workspace and launch RViz using the project's saved configuration:

```bash
cd /root/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
rviz2 -d /root/ros2_ws/src/pde3802_pose/rviz/pose_demo.rviz
```

The actual path must match the location of the package in the workspace.

### 5.4 Run Pose Studio

If the Streamlit interface is available in the development environment, navigate to the directory containing `app.py` and run:

```bash
streamlit run app.py
```

Run this command from the repository root, or adjust the path if the interface is stored elsewhere. Ensure that Streamlit and its dependencies are installed in the environment used to run the interface.

![User Interface](assets/pose_studio.png)

## Expected output

### 6.1 Object detection

The system should detect the five configured objects:

| Object                        | Estimation method | Expected result                                                                            | Example in Pose Studio                                          |
| ----------------------------- | ----------------- | ------------------------------------------------------------------------------------------ | --------------------------------------------------------------- |
| Tagged notebook and clipboard | ArUco             | Marker detection and 3D pose estimation.                                                   | ![Tagged notebook and clipboard](assets/notebook_clipboard.png) |
| Calculator                    | Markerless        | Six keypoints detected and a 3D pose estimated when the pose passes the acceptance checks. | ![Calculator](assets/calculator.png)                            |
| Mug                           | Markerless        | Six keypoints detected and a 3D pose estimated when the pose passes the acceptance checks. | ![Mug](assets/mug.png)                                          |
| Stapler                       | Markerless        | Six keypoints detected and a 3D pose estimated when the pose passes the acceptance checks. | ![Stapler](assets/stapler.png)                                  |

The markerless objects require sufficiently confident keypoints and a successful PnP solution. A detection does not guarantee that a valid pose will be published for every frame.

### 6.2 Annotated camera image

The published camera image should show the detected objects and their visual annotations, including bounding boxes and keypoint connections for the markerless objects where applicable.

The annotated image is published on:

```text
/object_pose/image
```

### 6.3 TF coordinate frames

The estimated object poses should appear as uniquely named TF frames relative to the camera coordinate system.

The parent frame used for pose estimation is:

```text
camera_optical_frame
```

The system uses the camera frame to describe the position and orientation of each detected object. As an object moves, its estimated pose should update when a valid estimate is available.

To inspect the available TF frames, open another terminal inside the ROS container:

```bash
source /opt/ros/jazzy/setup.bash
source /root/ros2_ws/install/setup.bash
ros2 run tf2_tools view_frames
```

To inspect a specific transform, use the exact parent and child frame names published by the running system:

```bash
ros2 run tf2_ros tf2_echo camera_optical_frame tagged_notebook
```

Replace `tagged_notebook` with another published object frame when needed.

### 6.4 RViz visualisation

RViz should display the configured camera view and available TF frames. The coordinate axes indicate the estimated orientation of each object, while the transform translation represents its estimated position relative to the parent frame.

The camera's optical frame follows the optical coordinate convention: X points to the right of the image, Y points down the image, and Z points forward from the camera.

| Calculator                                        | Mug                                 | Stapler                                     |
| ------------------------------------------------- | ----------------------------------- | ------------------------------------------- |
| ![Calculator in RViz](assets/calculator_RViz.jpg) | ![Mug in RViz](assets/mug_RViz.jpg) | ![Stapler in RViz](assets/stapler_RViz.jpg) |

| Tagged Objects                                            | Stapler and Tagged Notebook                                              |
| --------------------------------------------------------- | ------------------------------------------------------------------------ |
| ![Tagged Objects in RViz](assets/tagged_objects_RViz.jpg) | ![Stapler and Tagged Notebook in RViz](assets/stapler_notebook_RViz.jpg) |

### 6.5 Pose Studio

When configured and connected correctly, the Streamlit interface should provide a view of the camera stream and detected desk objects.

Actual detections and pose visualisations depend on the ROS node running, the camera connection and the data available to the interface.

## 7. Troubleshooting

### 7.1 Camera does not open

**Possible causes:** Incorrect device access, an unavailable camera, or another process using the camera.

**Solutions:**

- Check the physical camera connection.
- Confirm that the camera device is available to the host and Docker container.
- Ensure that only the intended process is accessing the camera.
- Verify that the configured image resolution matches the calibration data.

### 7.2 ROS 2 package or launch file not found

**Possible causes:** The package has not been built, the workspace has not been sourced, or the package is in the wrong directory.

**Solutions:**

```bash
cd /root/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-select pde3802_pose
source install/setup.bash
ros2 pkg list | grep pde3802_pose
```

Check that `package.xml` is in the package root and that the package is inside the workspace's `src` directory.

### 7.3 Model or configuration file not found

**Possible causes:** Incorrect file paths, missing model assets or a repository mounted at a different location.

**Solutions:**

- Check the model path configured in `objects.yaml`.
- Confirm that `best_ncnn_model/` contains all required model files.
- Verify that `calib.npz` and `objects.yaml` exist at the expected paths.
- Confirm that the Docker container can access the mounted files.

### 7.4 RViz does not open

**Possible causes:** Display forwarding or X11 authorisation problems when RViz runs inside Docker.

**Solutions:**

- Confirm that the graphical desktop session is active.
- Check the `DISPLAY` environment variable.
- Ensure that Docker has the correct display socket and authorisation configuration.
- On the Raspberry Pi host, grant the local root user access to the display if required:

```bash
xhost +SI:localuser:root
```

Retry the launch command. Display access should be restricted to the required local user rather than enabling unrestricted access.

### 7.5 TF frames are missing

**Possible causes:** The node has not started correctly, the object is not detected, or pose estimation has failed its acceptance checks.

**Solutions:**

- Check the ROS node's terminal output for errors.
- Verify that the camera image topic is publishing.
- Confirm that the expected object is visible and sufficiently well lit.
- Check the TF frame names and parent-child relationships.
- For markerless objects, verify keypoint confidence and reprojection error.

### 7.6 Pose Studio cannot display the camera stream

**Possible causes:** Streamlit is not running, the interface cannot reach its data source, or the ROS image stream is unavailable.

**Solutions:**

- Confirm that the ROS 2 pose-estimation node is running.
- Check that `/object_pose/image` is publishing.
- Verify the interface's configured data connection.
- Check the terminal running Streamlit for errors.

## 8. Team and Responsibilities

**Syrielle Ramtohul - M01026956**

* Image preprocessing
* Model training and markerless object detection
* ROS 2 pose publishing and TF frame integration
* RViz visualisation
* Powerpoint

**Mélanie Hau - M01038115**

* ArUco marker detection
* User Interface (UI) design
* Setting up Docker

**Joint Contribution**

* Camera calibration
* Pi camera image capturesqwxz
* Dataset collection and preparation
* Image annotation using Roboflow
* System testing
