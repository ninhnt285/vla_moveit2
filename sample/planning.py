#!/usr/bin/env python3

import rclpy
from moveit.planning import MoveItPy
from moveit_configs_utils import MoveItConfigsBuilder


def main():
    rclpy.init()

    moveit_config = (
        MoveItConfigsBuilder("moveit_resources_panda")
        .robot_description(file_path="config/panda.urdf.xacro")
        .planning_pipelines("ompl", ["ompl"])
        .trajectory_execution(file_path="config/gripper_moveit_controllers.yaml")
        .planning_scene_monitor(
            publish_robot_description=True,
            publish_robot_description_semantic=True,
        )
        .to_moveit_configs()
    )

    panda = MoveItPy(
        node_name="moveit_planner",
        config_dict=moveit_config.to_dict(),
    )

    panda_arm = panda.get_planning_component("panda_arm")

    # Always refresh from the current /joint_states stream
    panda_arm.set_start_state_to_current_state()

    # Simple target using a named state first
    panda_arm.set_goal_state(configuration_name="extended")

    plan_result = panda_arm.plan()

    if plan_result:
        print("Planning succeeded")
        traj_msg = plan_result.trajectory.get_robot_trajectory_msg()
        print("Number of points:", len(traj_msg.joint_trajectory.points))

        for i, pt in enumerate(traj_msg.joint_trajectory.points[:5]):
            print(f"Point {i}")
            print("  positions:", list(pt.positions))
            print("  time_from_start:", pt.time_from_start)
    else:
        print("Planning failed")

    rclpy.shutdown()


if __name__ == "__main__":
    main()