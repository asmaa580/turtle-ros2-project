import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose
from turtlesim.srv import Kill, Spawn
import math
import random

class TurtleCatcher(Node):
    def __init__(self):
        super().__init__('turtle_catcher')
        self.base_pose = None
        self.target_turtles = []
        self.kill_client = self.create_client(Kill, 'kill')
        self.spawn_client = self.create_client(Spawn, 'spawn')
        self.create_subscription(Pose, '/turtle1/pose', self.base_pose_callback, 10)
        self.spawn_initial_turtles(5)

    def base_pose_callback(self, msg):
        self.base_pose = msg

    def spawn_initial_turtles(self, count):
        for _ in range(count):
            self.spawn_new_turtle()

    def spawn_new_turtle(self):
        if not self.spawn_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().warn("Spawn service not available")
            return
        name = f'target_{random.randint(1000, 9999)}'
        req = Spawn.Request()
        req.x = random.uniform(1.0, 10.0)
        req.y = random.uniform(1.0, 10.0)
        req.theta = random.uniform(0.0, 6.28)
        req.name = name
        future = self.spawn_client.call_async(req)

        # Non-blocking: wait in the background
        future.add_done_callback(lambda f, n=name: self.handle_spawn_result(f, n))

    def handle_spawn_result(self, future, name):
        result = future.result()
        if result is not None:
            self.target_turtles.append(name)
            self.create_subscription(Pose, f'/{name}/pose', self.make_pose_callback(name), 10)
            self.get_logger().info(f'Spawned: {name}')
        else:
            self.get_logger().error(f'Failed to spawn: {name}')

    def make_pose_callback(self, name):
        def callback(msg):
            if self.base_pose and name in self.target_turtles:
                distance = math.sqrt((self.base_pose.x - msg.x)**2 + (self.base_pose.y - msg.y)**2)
                if distance < 0.5:  
                    self.kill_and_respawn(name)
        return callback

    def kill_and_respawn(self, name):
        if not self.kill_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().warn("Kill service not available")
            return
        req = Kill.Request()
        req.name = name
        future = self.kill_client.call_async(req)

       
        future.add_done_callback(lambda f, n=name: self.handle_kill_result(f, n))

    def handle_kill_result(self, future, name):
        result = future.result()
        if result is not None:
            if name in self.target_turtles:
                self.target_turtles.remove(name)
            self.get_logger().info(f'Caught: {name}')
            self.spawn_new_turtle()
        else:
            self.get_logger().error(f'Failed to kill: {name}')

def main():
    rclpy.init()
    node = TurtleCatcher()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()