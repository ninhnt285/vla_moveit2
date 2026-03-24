# VLA MoveIt Jazzy Dev Environment

This project provides a Docker-based development environment for:

- Ubuntu 24.04
- ROS 2 Jazzy
- MoveIt 2
- RViz
- browser-based VNC desktop access
- a custom ROS 2 workspace: `vla_ws`

The same setup supports **two ways to start the container**:

1. using **VS Code Dev Containers**
2. using normal **`docker build` / `docker run`** commands

---

## Project structure

```text
project_root/
├── .devcontainer/
│   └── devcontainer.json
├── Dockerfile
├── ros_setup.sh
└── vla_ws/
```

---

## Requirements

Before starting, make sure you have:

- Docker installed
- VS Code installed if you want to use Dev Containers
- the **Dev Containers** extension installed in VS Code if you want to use that workflow

---

## Method 1: Start with VS Code Dev Containers

This is the easiest way if you use VS Code for development.

### Step 1: Open the project in VS Code

Open the root folder of this project in VS Code.

### Step 2: Reopen in container

Open the Command Palette and run:

```text
Dev Containers: Reopen in Container
```

VS Code will:

- build the Docker image from `Dockerfile`
- start the container
- mount the project folder into the container
- run `ros_setup.sh`
- forward port `6080` for browser VNC access

### Step 3: Wait for the build to finish

The first build may take some time.

### Step 4: Open a terminal inside the container

In the VS Code terminal, test:

```bash
ros2 --help
ros2 pkg list | grep moveit
```

### Step 5: Open the desktop GUI

Open this in your browser:

```text
http://localhost:6080
```

You should see the container desktop.

### Step 6: Test RViz

In the container terminal, run:

```bash
rviz2
```

RViz should open inside the browser desktop.

---

## Method 2: Start with normal Docker commands

Use this method if you do not want to use VS Code Dev Containers.

### Step 1: Build the image

From the project root, run:

```bash
docker build -t vla-moveit-jazzy .
```

### Step 2: Start the container

From the project root, run:

```bash
docker run --rm -it \
  --shm-size=1g \
  -p 6080:80 \
  -v "$(pwd)":/workspaces/$(basename "$PWD") \
  vla-moveit-jazzy
```

### Step 3: Run the ROS setup script

Inside the container, run:

```bash
cd /workspaces/$(basename "$PWD")
bash ros_setup.sh
source ~/.bashrc
```

This will:

- prepare `vla_ws`
- add ROS setup to `~/.bashrc`
- add workspace setup to `~/.bashrc` when available

### Step 4: Test ROS 2 and MoveIt

Run:

```bash
ros2 --help
ros2 pkg list | grep moveit
```

### Step 5: Open the desktop GUI

Open this in your browser:

```text
http://localhost:6080
```

### Step 6: Test RViz

Run:

```bash
rviz2
```

RViz should open in the browser desktop.

---

## Workspace

The custom ROS 2 workspace is:

```text
vla_ws
```

Inside the container, when using the project root as mounted workspace, it is located at:

```text
/workspaces/<your-project-folder>/vla_ws
```

After setup, the workspace source folder is:

```text
vla_ws/src
```

---

## Common commands

### Source ROS 2 Jazzy manually

```bash
source /opt/ros/jazzy/setup.bash
```

### Source your custom workspace manually

```bash
source vla_ws/install/setup.bash
```

### Build the custom workspace later

```bash
cd vla_ws
colcon build
```

After building:

```bash
source install/setup.bash
```

---

## Step 1 success checklist

Step 1 is successful if all of the following work:

- the Docker image builds
- the container starts
- `ros2 --help` works
- `ros2 pkg list | grep moveit` shows MoveIt packages
- `http://localhost:6080` opens the desktop
- `rviz2` launches correctly

---

## Notes

- This phase is only for setting up the development environment.
- MuJoCo is **not** connected yet.
- Gazebo is **not** needed in Phase 1.
- The goal of this phase is to prepare the environment for:
  - viewing the robot in RViz
  - updating robot state
  - adding obstacles
  - running MoveIt planning from Python

---

## Troubleshooting

### RViz is slow or crashes

Try increasing shared memory in Docker:

```bash
--shm-size=2g
```

### Browser page opens but desktop does not appear

Make sure the container started correctly and port `6080` is not already in use.

### `ros2` command not found

Run:

```bash
source /opt/ros/jazzy/setup.bash
```

and then try again.

### Workspace setup file does not exist

That is normal before the workspace is built for the first time.

---

## Next step

After Step 1 works, the next task is:

- launch the Franka/Panda robot in RViz
- write Python code to publish joint states
- verify that the robot state changes in RViz
