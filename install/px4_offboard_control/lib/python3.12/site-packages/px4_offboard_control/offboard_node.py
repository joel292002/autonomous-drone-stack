import rclpy
from rclpy.node import Node
import time

from px4_msgs.msg import (
    OffboardControlMode,
    TrajectorySetpoint,
    VehicleCommand
)

from std_msgs.msg import Float32MultiArray


class OffboardControl(Node):

    def __init__(self):
        super().__init__('offboard_control')

        self.offboard_mode_pub = self.create_publisher(
            OffboardControlMode,
            '/fmu/in/offboard_control_mode',
            10
        )

        self.setpoint_pub = self.create_publisher(
            TrajectorySetpoint,
            '/fmu/in/trajectory_setpoint',
            10
        )

        self.command_pub = self.create_publisher(
            VehicleCommand,
            '/fmu/in/vehicle_command',
            10
        )

        self.create_subscription(
            Float32MultiArray,
            '/red_object/offset',
            self.red_callback,
            10
        )

        self.timer = self.create_timer(0.05, self.timer_callback)

        # perception
        self.red_x = 0.0
        self.red_y = 0.0
        self.last_seen = 0.0

        # state
        self.start_time = time.time()
        self.phase = "TAKEOFF"
        self.target_altitude = -1.5

        self.get_logger().info("Offboard control started")

    # ---------- perception ----------

    def red_callback(self, msg):
        if len(msg.data) < 3:
            return

        confidence = msg.data[2]
        if confidence > 0.5:
            self.red_x = msg.data[0]
            self.red_y = msg.data[1]
            self.last_seen = time.time()

    # ---------- main loop ----------

    def timer_callback(self):
        self.publish_offboard_mode()

        if self.phase == "TAKEOFF":
            self.publish_takeoff_setpoint()
            if time.time() - self.start_time > 3.0:
                self.arm()
                self.set_offboard()
                self.phase = "TRACK"

        elif self.phase == "TRACK":
            self.publish_tracking_setpoint()

    # ---------- PX4 helpers ----------

    def publish_offboard_mode(self):
        msg = OffboardControlMode()
        msg.timestamp = self.get_clock().now().nanoseconds // 1000

        msg.position = True     # REQUIRED
        msg.velocity = True
        msg.acceleration = False
        msg.attitude = False
        msg.body_rate = False

        self.offboard_mode_pub.publish(msg)

    def publish_takeoff_setpoint(self):
        sp = TrajectorySetpoint()
        sp.timestamp = self.get_clock().now().nanoseconds // 1000

        sp.position = [0.0, 0.0, self.target_altitude]
        sp.velocity = [0.0, 0.0, 0.0]
        sp.yaw = 0.0

        self.setpoint_pub.publish(sp)

    def publish_tracking_setpoint(self):
        sp = TrajectorySetpoint()
        sp.timestamp = self.get_clock().now().nanoseconds // 1000

        vx = 0.0
        vy = 0.0

        if time.time() - self.last_seen < 0.5:
            k = 0.5
            vx = k * self.red_y
            vy = -k * self.red_x

            vx = max(min(vx, 0.4), -0.4)
            vy = max(min(vy, 0.4), -0.4)

        # HYBRID CONTROL (THIS FIXES EVERYTHING)
        sp.position = [None, None, self.target_altitude]
        sp.velocity = [vx, vy, 0.0]
        sp.yaw = 0.0

        self.setpoint_pub.publish(sp)

    def arm(self):
        self.send_vehicle_command(
            VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM,
            1.0
        )
        self.get_logger().info("Arming")

    def set_offboard(self):
        self.send_vehicle_command(
            VehicleCommand.VEHICLE_CMD_DO_SET_MODE,
            1.0,
            6.0
        )
        self.get_logger().info("Switching to OFFBOARD")

    def send_vehicle_command(self, command, param1=0.0, param2=0.0):
        msg = VehicleCommand()
        msg.timestamp = self.get_clock().now().nanoseconds // 1000
        msg.command = command
        msg.param1 = param1
        msg.param2 = param2
        msg.target_system = 1
        msg.target_component = 1
        msg.source_system = 1
        msg.source_component = 1
        msg.from_external = True
        self.command_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = OffboardControl()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
