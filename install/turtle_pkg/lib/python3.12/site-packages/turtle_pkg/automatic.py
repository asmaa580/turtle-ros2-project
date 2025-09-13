import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from turtlesim.srv import Kill
import random
import math

class TrulyRandomTurtle(Node):
    def __init__(self):
        super().__init__('truly_random_turtle')
        self.publisher_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)

        self.pose = Pose()
        self.create_subscription(Pose, '/turtle1/pose', self.update_pose, 10)

        self.target_pose = Pose()
        self.create_subscription(Pose, '/turtle2/pose', self.update_target, 10)

        self.timer = self.create_timer(0.2, self.move_turtle)  # update every 0.2s

    def update_pose(self, msg):
        self.pose = msg

    def update_target(self, msg):
        self.target_pose = msg

    def move_turtle(self):
        msg = Twist()

        # Distance to target
        dx = self.target_pose.x - self.pose.x
        dy = self.target_pose.y - self.pose.y
        distance = math.sqrt(dx**2 + dy**2)

        # Eat the turtle if very close
        if distance < 1.0:
            self.kill_target('turtle2')
            return

        # Random movement
        msg.linear.x = random.uniform(0.5, 3.0)  # random forward speed
        msg.angular.z = random.uniform(-3.0, 3.0)  # random rotation

        # Only slightly bias direction if extremely close
        if distance < 2.0:
            angle_to_target = math.atan2(dy, dx)
            angle_diff = angle_to_target - self.pose.theta
            angle_diff = math.atan2(math.sin(angle_diff), math.cos(angle_diff))
            msg.angular.z = angle_diff  # steer directly toward target

        self.publisher_.publish(msg)

    def kill_target(self, name):
        self.get_logger().info(f'Caught {name}!')
        client = self.create_client(Kill, '/kill')
        while not client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('/kill service not available, waiting...')
        req = Kill.Request()
        req.name = name
        client.call_async(req)

def main(args=None):
    rclpy.init(args=args)
    node = TrulyRandomTurtle()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()