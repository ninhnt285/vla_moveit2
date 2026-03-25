#!/usr/bin/env python3
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from moveit_configs_utils import MoveItConfigsBuilder


def generate_launch_description():
    this_pkg_share = get_package_share_directory("safe_motion_planner")
    panda_moveit_config_share = get_package_share_directory(
        "moveit_resources_panda_moveit_config"
    )

    moveit_config = (
        MoveItConfigsBuilder(
            robot_name="panda",
            package_name="moveit_resources_panda_moveit_config",
        )
        .robot_description(file_path="config/panda.urdf.xacro")
        .robot_description_semantic(file_path="config/panda.srdf")
        .robot_description_kinematics(file_path="config/kinematics.yaml")
        .planning_pipelines(default_planning_pipeline="ompl", pipelines=["ompl"])
        .trajectory_execution(file_path="config/moveit_controllers.yaml")
        .joint_limits(file_path="config/joint_limits.yaml")
        .moveit_cpp(
            file_path=str(Path(this_pkg_share) / "config" / "planning_params.yaml")
        )
        .to_moveit_configs()
    )

    panda_demo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(Path(panda_moveit_config_share) / "launch" / "demo.launch.py")
        )
    )

    planner_node = Node(
        package="safe_motion_planner",
        executable="planning_node",
        name="safe_motion_planner",
        output="screen",
        parameters=[moveit_config.to_dict()],
    )

    return LaunchDescription([
        panda_demo,
        planner_node,
    ])