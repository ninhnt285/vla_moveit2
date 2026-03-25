FROM osrf/ros:jazzy-desktop

# 1. Global Environment Settings
ENV DEBIAN_FRONTEND=noninteractive \
    TZ=Etc/UTC \
    LANG=en_US.UTF-8 \
    LC_ALL=en_US.UTF-8 \
    DISPLAY=:20

# 2. System Utilities
# We keep these separate because they rarely change.
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    git \
    python3-colcon-common-extensions \
    python3-vcstool \
    && rm -rf /var/lib/apt/lists/*

# 3. ROS 2 & MoveIt Packages
# Keep these in their own layer. If you add a new ROS dependency, 
# Docker will skip the "System Utilities" step above.
RUN apt-get update && apt-get install -y --no-install-recommends \
    ros-jazzy-moveit \
    ros-jazzy-moveit-py \
    ros-jazzy-moveit-configs-utils \
    ros-jazzy-joint-state-publisher \
    ros-jazzy-joint-state-publisher-gui \
    ros-jazzy-robot-state-publisher \
    ros-jazzy-xacro \
    ros-jazzy-ros2-control \
    ros-jazzy-ros2-controllers \
    ros-jazzy-ros2controlcli \
    ros-jazzy-sdformat-urdf \
    ros-jazzy-sdformat-vendor \
    ros-jazzy-rviz-visual-tools \
    ros-jazzy-moveit-resources \
    ros-jazzy-moveit-resources-panda-description \
    ros-jazzy-moveit-resources-panda-moveit-config \
    && rm -rf /var/lib/apt/lists/*

# 4. GUI, VNC, and Desktop Environment
# This is usually the heaviest layer and the one you're least likely to change.
RUN apt-get update && apt-get install -y --no-install-recommends \
    x11vnc \
    xvfb \
    xfce4 \
    xfce4-goodies \
    x11-apps \
    dbus-x11 \
    && rm -rf /var/lib/apt/lists/*

RUN echo 'export LD_LIBRARY_PATH=/opt/ros/jazzy/opt/sdformat_vendor/lib:$LD_LIBRARY_PATH' >> /root/.bashrc

# 5. Configuration & Workspace Setup
RUN rosdep update --rosdistro jazzy && \
    mkdir -p /root/.vnc /root/vla_ws/src && \
    x11vnc -storepasswd 1234 /root/.vnc/passwd && \
    echo "source /opt/ros/jazzy/setup.bash" >> /root/.bashrc

WORKDIR /root
EXPOSE 5900

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]