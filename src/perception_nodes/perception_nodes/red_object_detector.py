import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Float32MultiArray
from cv_bridge import CvBridge
import cv2
import numpy as np


class RedObjectDetector(Node):
    def __init__(self):
        super().__init__('red_object_detector')
        self.bridge = CvBridge()

        self.subscription = self.create_subscription(
            Image,
            '/world/default/model/x500_0/link/camera_link/sensor/rgb_camera/image',
            self.image_callback,
            10
        )

        self.pub = self.create_publisher(
            Float32MultiArray,
            '/red_object/offset',
            10
        )

        self.get_logger().info("Red Object Detector started")

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        lower_red1 = np.array([0, 120, 70])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 120, 70])
        upper_red2 = np.array([180, 255, 255])

        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        mask = mask1 | mask2

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        msg_out = Float32MultiArray()

        if contours:
            largest = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(largest)

            if area > 500:
                M = cv2.moments(largest)
                if M['m00'] != 0:
                    cx = M['m10'] / M['m00']
                    cy = M['m01'] / M['m00']

                    h, w, _ = frame.shape
                    nx = (cx - w / 2) / (w / 2)
                    ny = (cy - h / 2) / (h / 2)

                    msg_out.data = [float(nx), float(ny), 1.0]
                    self.pub.publish(msg_out)

                    self.get_logger().info(
                        f"RED DETECTED | nx={nx:.2f}, ny={ny:.2f}"
                    )
                    return

        # If no red detected
        msg_out.data = [0.0, 0.0, 0.0]
        self.pub.publish(msg_out)


def main(args=None):
    rclpy.init(args=args)
    node = RedObjectDetector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
