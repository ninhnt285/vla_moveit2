#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Pose
from shape_msgs.msg import SolidPrimitive
from moveit_msgs.msg import PlanningScene, CollisionObject


def make_pose(x, y, z, qx=0.0, qy=0.0, qz=0.0, qw=1.0):
    pose = Pose()
    pose.position.x = x
    pose.position.y = y
    pose.position.z = z
    pose.orientation.x = qx
    pose.orientation.y = qy
    pose.orientation.z = qz
    pose.orientation.w = qw
    return pose


class ObstacleUpdater(Node):
    def __init__(self):
        super().__init__("obstacle_updater")
        self.pub = self.create_publisher(PlanningScene, "/planning_scene", 10)

    def publish_scene_diff(self, collision_objects):
        scene = PlanningScene()
        scene.is_diff = True
        scene.world.collision_objects = collision_objects
        self.pub.publish(scene)

    def add_box(self, object_id, frame_id, size_xyz, pose):
        obj = CollisionObject()
        obj.header.frame_id = frame_id
        obj.id = object_id

        box = SolidPrimitive()
        box.type = SolidPrimitive.BOX
        box.dimensions = [size_xyz[0], size_xyz[1], size_xyz[2]]

        obj.primitives.append(box)
        obj.primitive_poses.append(pose)
        obj.operation = CollisionObject.ADD

        self.publish_scene_diff([obj])

    def move_box(self, object_id, frame_id, pose):
        obj = CollisionObject()
        obj.header.frame_id = frame_id
        obj.id = object_id
        obj.primitive_poses.append(pose)
        obj.operation = CollisionObject.MOVE

        self.publish_scene_diff([obj])

    def remove_object(self, object_id, frame_id):
        obj = CollisionObject()
        obj.header.frame_id = frame_id
        obj.id = object_id
        obj.operation = CollisionObject.REMOVE

        self.publish_scene_diff([obj])


def main():
    rclpy.init()
    node = ObstacleUpdater()

    # Give move_group a moment to subscribe
    node.get_logger().info("Waiting 1 second before publishing obstacle...")
    rclpy.spin_once(node, timeout_sec=1.0)

    frame_id = "world"   # change to "panda_link0" if that is your planning frame

    # Add a box
    node.add_box(
        object_id="box_1",
        frame_id=frame_id,
        size_xyz=(0.2, 0.2, 0.4),
        pose=make_pose(0.4, 0.0, 0.2),
    )
    node.get_logger().info("Added box_1")
    rclpy.spin_once(node, timeout_sec=0.5)

    # Move the box
    node.move_box(
        object_id="box_1",
        frame_id=frame_id,
        pose=make_pose(0.5, 0.1, 0.2),
    )
    node.get_logger().info("Moved box_1")
    rclpy.spin_once(node, timeout_sec=0.5)

    # Remove the box
    node.remove_object(
        object_id="box_1",
        frame_id=frame_id,
    )
    node.get_logger().info("Removed box_1")
    rclpy.spin_once(node, timeout_sec=0.5)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()