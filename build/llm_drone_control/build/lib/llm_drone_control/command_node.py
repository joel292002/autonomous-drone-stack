import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class CommandNode(Node):
    def __init__(self):
        super().__init__('command_node')
        self.publisher_ = self.create_publisher(String, 'drone_command', 10)
        self.timer = self.create_timer(2.0, self.send_command)

    def send_command(self):
        msg = String()
        msg.data = 'TAKEOFF'
        self.publisher_.publish(msg)
        self.get_logger().info(f'Publishing command: {msg.data}')

def main(args=None):
    rclpy.init(args=args)
    node = CommandNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
