#!/usr/bin/env python3

from typing import Dict
import rclpy
from sensor_msgs.msg import JointState


def update_state(node, publisher, new_state: Dict[str, float]) -> None:
    msg = JointState()
    msg.header.stamp = node.get_clock().now().to_msg()
    msg.name = list(new_state.keys())
    msg.position = list(new_state.values())
    msg.velocity = []
    msg.effort = []
    publisher.publish(msg)


def main():
    rclpy.init()
    node = rclpy.create_node("simple_joint_state_publisher")
    publisher = node.create_publisher(JointState, "/joint_states", 10)

    new_state = {
        "panda_joint1": 0.0,
        "panda_joint2": 0.0,
        "panda_joint3": 0.0,
        "panda_joint4": -1.5,
        "panda_joint5": 0.0,
        "panda_joint6": 1.775,
        "panda_joint7": 0.0,
        "panda_finger_joint1": 0.02,
        "panda_finger_joint2": 0.02,
    }

    def timer_callback():
        update_state(node, publisher, new_state)

    # 10 Hz = every 0.1 second
    node.create_timer(0.1, timer_callback)

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()