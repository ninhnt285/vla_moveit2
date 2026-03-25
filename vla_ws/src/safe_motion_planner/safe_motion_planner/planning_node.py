#!/usr/bin/env python3
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Union
import os

import rclpy
from rclpy.node import Node
from rclpy.logging import get_logger

from geometry_msgs.msg import Pose
from shape_msgs.msg import SolidPrimitive
from moveit.core.robot_state import RobotState
from moveit.planning import MoveItPy
from moveit_msgs.msg import CollisionObject, PlanningScene
from moveit_msgs.srv import ApplyPlanningScene


PANDA_ARM_JOINT_NAMES = [
    "panda_joint1",
    "panda_joint2",
    "panda_joint3",
    "panda_joint4",
    "panda_joint5",
    "panda_joint6",
    "panda_joint7",
]


JointInput = Union[Sequence[float], Dict[str, float]]


@dataclass
class BoxObstacle:
    object_id: str
    size_xyz: Sequence[float]
    position_xyz: Sequence[float]
    orientation_xyzw: Sequence[float] = (0.0, 0.0, 0.0, 1.0)
    frame_id: str = "world"


class SafeMotionPlanner:
    def __init__(
        self,
        group_name: str = "panda_arm",
        joint_names: Sequence[str] = PANDA_ARM_JOINT_NAMES,
    ) -> None:
        self.logger = get_logger("safe_motion_planner")

        # Use a unique internal node name to avoid duplicate rosout warnings
        self.moveit = MoveItPy(node_name="safe_motion_planner_moveit")
        self.planning_component = self.moveit.get_planning_component(group_name)
        self.robot_model = self.moveit.get_robot_model()

        self.io_node = Node("safe_motion_planner_io")
        self.apply_scene_client = self.io_node.create_client(
            ApplyPlanningScene,
            "apply_planning_scene",
        )

        self.group_name = group_name
        self.joint_names = list(joint_names)
        self._known_obstacle_ids: set[str] = set()

        self._wait_for_apply_planning_scene_service()
        self.logger.info("SafeMotionPlanner initialized.")

    def shutdown(self) -> None:
        if hasattr(self, "io_node"):
            self.io_node.destroy_node()

    def _wait_for_apply_planning_scene_service(self) -> None:
        while not self.apply_scene_client.wait_for_service(timeout_sec=1.0):
            self.logger.info("Waiting for 'apply_planning_scene' service...")

    def _normalize_joint_values(self, joint_values: JointInput) -> Dict[str, float]:
        if isinstance(joint_values, dict):
            missing = [name for name in self.joint_names if name not in joint_values]
            extra = [name for name in joint_values if name not in self.joint_names]
            if missing:
                raise ValueError(f"Missing joint values for: {missing}")
            if extra:
                self.logger.warning(f"Ignoring unknown joint names: {extra}")
            return {name: float(joint_values[name]) for name in self.joint_names}

        if len(joint_values) != len(self.joint_names):
            raise ValueError(
                f"Expected {len(self.joint_names)} joint values, got {len(joint_values)}"
            )

        return {
            name: float(value)
            for name, value in zip(self.joint_names, joint_values)
        }

    def _make_robot_state(self, joint_values: JointInput) -> RobotState:
        state = RobotState(self.robot_model)
        state.set_to_default_values()
        state.joint_positions = self._normalize_joint_values(joint_values)
        state.update()
        return state

    def _make_box_collision_object(self, obstacle: BoxObstacle) -> CollisionObject:
        pose = Pose()
        pose.position.x = float(obstacle.position_xyz[0])
        pose.position.y = float(obstacle.position_xyz[1])
        pose.position.z = float(obstacle.position_xyz[2])
        pose.orientation.x = float(obstacle.orientation_xyzw[0])
        pose.orientation.y = float(obstacle.orientation_xyzw[1])
        pose.orientation.z = float(obstacle.orientation_xyzw[2])
        pose.orientation.w = float(obstacle.orientation_xyzw[3])

        primitive = SolidPrimitive()
        primitive.type = SolidPrimitive.BOX
        primitive.dimensions = [
            float(obstacle.size_xyz[0]),
            float(obstacle.size_xyz[1]),
            float(obstacle.size_xyz[2]),
        ]

        obj = CollisionObject()
        obj.header.frame_id = obstacle.frame_id
        obj.id = obstacle.object_id
        obj.primitives.append(primitive)
        obj.primitive_poses.append(pose)
        obj.operation = CollisionObject.ADD
        return obj

    def _apply_planning_scene_diff(self, scene: PlanningScene) -> None:
        request = ApplyPlanningScene.Request()
        request.scene = scene

        future = self.apply_scene_client.call_async(request)
        rclpy.spin_until_future_complete(self.io_node, future, timeout_sec=3.0)

        if not future.done():
            raise TimeoutError("Timed out waiting for apply_planning_scene response.")

        response = future.result()
        if response is None or not response.success:
            raise RuntimeError("apply_planning_scene failed.")

    def apply_box_obstacles(self, obstacles: List[BoxObstacle]) -> None:
        new_ids = {obs.object_id for obs in obstacles}

        if self._known_obstacle_ids:
            remove_scene = PlanningScene()
            remove_scene.is_diff = True
            remove_scene.robot_state.is_diff = True

            for object_id in sorted(self._known_obstacle_ids):
                remove_obj = CollisionObject()
                remove_obj.id = object_id
                remove_obj.header.frame_id = "world"
                remove_obj.operation = CollisionObject.REMOVE
                remove_scene.world.collision_objects.append(remove_obj)

            self._apply_planning_scene_diff(remove_scene)

        if obstacles:
            add_scene = PlanningScene()
            add_scene.is_diff = True
            add_scene.robot_state.is_diff = True

            for obstacle in obstacles:
                add_scene.world.collision_objects.append(
                    self._make_box_collision_object(obstacle)
                )

            self._apply_planning_scene_diff(add_scene)

        self._known_obstacle_ids = new_ids
        self.logger.info(f"Applied {len(obstacles)} box obstacle(s) to the planning scene.")

    def plan_joint_motion(
        self,
        current_joint_values: JointInput,
        target_joint_values: JointInput,
        obstacles: Optional[List[BoxObstacle]] = None,
    ):
        if obstacles is not None:
            self.apply_box_obstacles(obstacles)

        start_state = self._make_robot_state(current_joint_values)
        goal_state = self._make_robot_state(target_joint_values)

        self.planning_component.set_start_state(robot_state=start_state)
        self.planning_component.set_goal_state(robot_state=goal_state)

        self.logger.info("Planning joint-space motion...")
        plan_result = self.planning_component.plan()

        if not plan_result:
            self.logger.error("Planning failed.")
            return None

        self.logger.info("Planning succeeded.")
        return plan_result


def main() -> None:
    rclpy.init()
    planner = None

    try:
        planner = SafeMotionPlanner()

        current_joints = [
            0.0,
            -0.785398,
            0.0,
            -2.356194,
            0.0,
            1.570796,
            0.785398,
        ]

        target_joints = [
            0.25,
            -0.40,
            0.10,
            -1.90,
            0.15,
            1.75,
            1.00,
        ]

        obstacles = [
            BoxObstacle(
                object_id="box_1",
                size_xyz=(0.20, 0.30, 0.40),
                position_xyz=(0.45, 0.00, 0.20),
                orientation_xyzw=(0.0, 0.0, 0.0, 1.0),
                frame_id="world",
            ),
            BoxObstacle(
                object_id="box_2",
                size_xyz=(0.15, 0.15, 0.50),
                position_xyz=(0.30, -0.35, 0.25),
                orientation_xyzw=(0.0, 0.0, 0.0, 1.0),
                frame_id="world",
            ),
        ]

        plan_result = planner.plan_joint_motion(
            current_joint_values=current_joints,
            target_joint_values=target_joints,
            obstacles=obstacles,
        )

        if plan_result:
            traj_msg = plan_result.trajectory.get_robot_trajectory_msg()
            jt = traj_msg.joint_trajectory

            print("joint_names =", list(jt.joint_names))
            print("num_points =", len(jt.points))
            for i, pt in enumerate(jt.points):
                print(f"point {i}")
                print("  positions    =", list(pt.positions))
                print("  velocities   =", list(pt.velocities))
                print("  accelerations=", list(pt.accelerations))
                print(
                    "  time_from_start =",
                    f"{pt.time_from_start.sec}.{pt.time_from_start.nanosec:09d}",
                )

            os._exit(0)
        else:
            print("Planning failed")
            os._exit(1)

    except KeyboardInterrupt:
        os._exit(0)
    except Exception as e:
        get_logger("safe_motion_planner").error(f"Unhandled exception: {e}")
        os._exit(2)