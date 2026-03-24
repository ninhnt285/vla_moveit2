# Phase 1 Task Plan: MoveIt 2 + Franka + Python + Docker + VNC

## Goal of Phase 1

Build a minimal environment for testing MoveIt in Docker before connecting MuJoCo later.

At the end of Phase 1, we want to be able to:

- run ROS 2 Jazzy + MoveIt 2 in Docker
- open RViz through VNC Viewer
- display the Franka robot
- update robot joint states from Python
- publish obstacles into MoveIt
- see obstacles in RViz
- call MoveIt to generate a collision-free trajectory
- execute the trajectory in the test environment

We do not connect MuJoCo yet in this phase.

---

## Step 1: Build Docker environment with Ubuntu 24.04, ROS 2 Jazzy, MoveIt 2, RViz, and VNC support

### What to do

Write the Docker setup for the development environment.

This step should include:

- Ubuntu 24.04 base
- ROS 2 Jazzy
- MoveIt 2
- RViz
- Python dependencies
- VNC / desktop support so GUI apps can run inside Docker
- workspace folder mounted from local machine

### Why this step is needed

Before writing any planning code, we need a stable environment where:

- all team members can run the same software
- RViz can open inside Docker
- ROS 2 commands work
- later Python code can be added without changing the base system

### What code/files to write

- `Dockerfile`
- `docker-compose.yml`
- optional startup script such as `entrypoint.sh`

### What to test

- build Docker image successfully
- start the container successfully
- connect using VNC Viewer or browser VNC
- open a terminal inside the container
- run:
  - `ros2 --help`
  - `rviz2`
- verify RViz opens correctly through VNC

### Success condition

This step is done when Docker starts, VNC works, and ROS 2 / RViz run correctly.

---

## Step 2: Launch Franka robot in RViz and test changing robot state by publishing joint values

### What to do

Set up the Franka/Panda MoveIt demo and write Python code to change robot joint states by publishing to the correct ROS topic.

### Why this step is needed

MoveIt needs to know the current robot state before it can plan.

Later, MuJoCo will provide robot state. For now, we simulate that by writing a Python node that publishes joint angles.

This step proves:

- the robot model is loaded correctly
- RViz shows the robot
- robot state updates are reflected in the visualization
- MoveIt can read those updates

### What code/files to write

- launch file to start Franka/Panda MoveIt demo
- Python node to publish robot joint states
- optional helper script to send test configurations

### What to test

- launch the Franka/Panda robot in RViz
- confirm robot appears correctly
- run the Python publisher
- send different joint-angle values
- verify the robot pose changes in RViz

### Success condition

This step is done when the robot is visible in RViz and its state can be changed from your Python code.

---

## Step 3: Publish obstacles into MoveIt and verify they appear in RViz

### What to do

Write Python code to create and publish obstacles into the MoveIt planning scene.

Start with simple objects such as:

- box
- cylinder

Later, we can extend to more complex meshes.

### Why this step is needed

MoveIt must know the obstacles before it can generate safe trajectories.

This step proves:

- we can insert collision objects into the planning scene
- the planning scene updates correctly
- RViz shows the obstacles in the right position and size

### What code/files to write

- Python node to create collision objects
- configuration or helper file for obstacle parameters such as:
  - frame
  - shape
  - size
  - position
  - orientation

### What to test

- run the robot demo in RViz
- start the obstacle publisher
- add one obstacle
- verify the obstacle appears in RViz
- move the obstacle to a new position
- verify the update is reflected in RViz
- optionally remove the obstacle and confirm it disappears

### Success condition

This step is done when obstacles can be added, updated, and removed from Python, and RViz shows them correctly.

---

## Step 4: Plan a collision-free trajectory with MoveIt, execute it, and test the result

### What to do

Write Python code that sends a planning request to MoveIt and gets back a safe trajectory.

The code should:

- read the current robot state
- define a target state or target pose
- ask MoveIt to plan
- receive the trajectory
- execute the plan in the test environment

### Why this step is needed

This is the main functionality we need before connecting MuJoCo.

This step proves:

- MoveIt can use the current robot state
- MoveIt can consider obstacles in the planning scene
- MoveIt can generate a safe path
- the path can be executed and visualized

### What code/files to write

- Python planner node using `moveit_py`
- optional helper script to define goal poses or joint targets
- optional logger to save the returned trajectory for later dataset generation

### What to test

- place an obstacle between start and goal
- send a target pose or target joint configuration
- ask MoveIt to plan
- verify planning succeeds
- visualize the planned trajectory
- execute the trajectory
- verify the robot avoids the obstacle
- test at least one failure case where the goal is blocked or unreachable

### Success condition

This step is done when the robot can plan and execute a collision-free motion in RViz using Python code.

---

## End of Phase 1

At the end of Phase 1, we should have a working test pipeline:

1. Docker environment runs ROS 2 Jazzy + MoveIt 2 + RViz through VNC
2. Franka robot is visible in RViz
3. Python code can update robot joint states
4. Python code can publish obstacles to MoveIt
5. Python code can request a safe trajectory
6. MoveIt can execute and visualize the trajectory

This Phase 1 pipeline will become the foundation for Phase 2, where MuJoCo will replace the temporary test publishers and become the source of robot state, obstacle state, and images for dataset generation.
