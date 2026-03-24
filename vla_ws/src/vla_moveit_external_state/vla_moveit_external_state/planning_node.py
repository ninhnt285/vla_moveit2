#!/usr/bin/env python3

import rclpy
import rclpy.logging
from geometry_msgs.msg import PoseStamped
from moveit.planning import MoveItPy


def main():
    rclpy.init()
    logger = rclpy.logging.get_logger("vla_moveit_external_state.planning_node")

    # IMPORTANT:
    # This node is meant to be launched from your launch file with
    # parameters=[moveit_config.to_dict()]
    panda = MoveItPy(node_name="planning_node")
    panda_arm = panda.get_planning_component("panda_arm")

    logger.info("MoveItPy instance created")

    # Always refresh from the live /joint_states stream
    panda_arm.set_start_state_to_current_state()
    logger.info("Start state set to current state")

    # Example pose goal
    pose_goal = PoseStamped()
    pose_goal.header.frame_id = "panda_link0"
    pose_goal.pose.orientation.w = 1.0
    pose_goal.pose.position.x = 0.28
    pose_goal.pose.position.y = -0.20
    pose_goal.pose.position.z = 0.50

    panda_arm.set_goal_state(
        pose_stamped_msg=pose_goal,
        pose_link="panda_link8",
    )
    logger.info("Goal state set")

    logger.info("Planning trajectory")
    plan_result = panda_arm.plan()

    if not plan_result:
        logger.error("Planning failed")
        rclpy.shutdown()
        return

    logger.info("Planning succeeded")

    # Full safe trajectory from MoveIt
    robot_trajectory = plan_result.trajectory
    traj_msg = robot_trajectory.get_robot_trajectory_msg()

    points = traj_msg.joint_trajectory.points
    joint_names = traj_msg.joint_trajectory.joint_names

    logger.info(f"Trajectory joint names: {joint_names}")
    logger.info(f"Number of trajectory points: {len(points)}")

    for i, pt in enumerate(points[:5]):
        logger.info(
            f"Point {i}: positions={list(pt.positions)}, "
            f"time_from_start={pt.time_from_start.sec}.{pt.time_from_start.nanosec:09d}"
        )

    # For your project:
    # do NOT execute the whole trajectory.
    # Just extract a short first action.
    if len(points) >= 2:
        first_action_point = points[1]
        logger.info(
            "First short action candidate: "
            f"positions={list(first_action_point.positions)}, "
            f"time_from_start={first_action_point.time_from_start.sec}."
            f"{first_action_point.time_from_start.nanosec:09d}"
        )
    elif len(points) == 1:
        first_action_point = points[0]
        logger.info(
            "Only one point in trajectory, using it as first action candidate: "
            f"positions={list(first_action_point.positions)}"
        )
    else:
        logger.warn("Trajectory has no points")

    rclpy.shutdown()


if __name__ == "__main__":
    main()