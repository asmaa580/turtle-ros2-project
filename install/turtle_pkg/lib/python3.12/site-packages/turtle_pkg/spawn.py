import rclpy
from rclpy.node import Node
from turtlesim.srv import Spawn
import random

class TurtleSpawner(Node):
    def __init__(self):
        super().__init__('turtle_spawner')
        self.cli = self.create_client(Spawn, 'spawn')
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for spawn service...')
        self.spawn_multiple_turtles(5)

    def spawn_multiple_turtles(self, count):
        self.spawned_turtles = []
        for i in range(count):
            request = Spawn.Request()
            request.x = random.uniform(1.0, 10.0)
            request.y = random.uniform(1.0, 10.0)
            request.theta = random.uniform(0.0, 6.28)
            request.name = f'target_{i}'
            future = self.cli.call_async(request)
            rclpy.spin_until_future_complete(self, future)
            if future.result() is not None:
                turtle_name = future.result().name
                self.spawned_turtles.append(turtle_name)
                self.get_logger().info(f'Spawned: {turtle_name}')
            else:
                self.get_logger().error('Spawn failed')

def main():
    rclpy.init()
    TurtleSpawner()
    rclpy.shutdown()

if __name__ == '__main__':
    main()