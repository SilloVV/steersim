"""
CommandMuxNode - multiplexeur de commandes entre les commandes de téléopération et de l'autopilot.

Ce nœud reçoit les commandes de téléopération et de l'autopilot et publie les commandes de 
direction et d'accélération sur les topics `/audibot/steering_cmd` et `/audibot/throttle_cmd`selon une priorité.

### Fonctionnalités :
1. **Souscription :**
    - Topic `/teleop/steering_cmd` : Reçoit les commandes de direction de la téléopération
    - Topic `/teleop/throttle_cmd` : Reçoit les commandes d'accélération de la téléopération
    - Topic `/teleop/brake_cmd` : Reçoit les commandes de freinage de la téléopération
    - Topic `/teleop/gear_cmd` : Reçoit les commandes de passage en marche avant/arrière de la téléopération 
    - Topic `/autopilot/steering_cmd` : Reçoit les commandes de direction de l'autopilot
    - Topic `/autopilot/throttle_cmd` : Reçoit les commandes d'accélération de l'autopilot

2. **Publication :**
    - Topic `/audibot/steering_cmd` : Publie l'angle de braquage (type `std_msgs/msg/Float64`)
    - Topic `/audibot/throttle_cmd` : Publie la commande d'accélération (type `std_msgs/msg/Float64`)
    - Topic `/audibot/brake_cmd` : Publie la commande de freinage (type `std_msgs/msg/Float64`)
    - Topic `/audibot/gear_cmd` : Publie la commande de passage en marche avant/arrière (type `UInt8`)

### Méthodes principales :
- `__init__`: Initialise les abonnements et les publications pour le nœud.
- `teleop_steering_cb(msg)`: Callback pour traiter les messages du topic `/teleop/steering_cmd`.
- `teleop_throttle_cb(msg)`: Callback pour traiter les messages du topic `/teleop/throttle_cmd`.
- `autopilot_steering_cb(msg)`: Callback pour traiter les messages du topic `/autopilot/steering_cmd`.
- `autopilot_throttle_cb(msg)`: Callback pour traiter les messages du topic `/autopilot/throttle_cmd`.
- `publish_priority_commands()`: Publie les commandes de direction et d'accélération selon une priorité.


"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64
from std_msgs.msg import UInt8


class CommandMuxNode(Node):
    def __init__(self):
        super().__init__('command_mux_node')

        # Temps pour passer de teleop à autopilot : 1s
        self.timeout = 1.0*10**9
        self.last_teleop_time = self.get_clock().now().nanoseconds

        # Commandes initiales
        self.teleop_steering = 0.0
        self.teleop_throttle = 0.0
        self.teleop_gear = 0
        self.teleop_brake = 0.0   
        self.autopilot_steering = 0.0
        self.autopilot_throttle = 0.0

        # Publishers pour les commandes 
        self.steering_pub = self.create_publisher(Float64, "/audibot/steering_cmd", 10)
        self.throttle_pub = self.create_publisher(Float64, "/audibot/throttle_cmd", 10)
        self.brake_pub = self.create_publisher(Float64, "/audibot/brake_cmd", 10)
        self.gear_pub = self.create_publisher(UInt8, "/audibot/gear_cmd", 10)

        # Subscribers pour les commandes de téléopération
        self.create_subscription(Float64, "/teleop/steering_cmd", self.teleop_steering_cb, 10)
        self.create_subscription(Float64, "/teleop/throttle_cmd", self.teleop_throttle_cb, 10)
        self.create_subscription(Float64, "/teleop/brake_cmd", self.teleop_brake_cb, 10)
        self.create_subscription(UInt8, "/teleop/gear_cmd", self.teleop_gear_cb, 10)

        # Subscribers pour les commandes de l'autopilot
        self.create_subscription(Float64, "/autopilot/steering_cmd", self.autopilot_steering_cb, 10)
        self.create_subscription(Float64, "/autopilot/throttle_cmd", self.autopilot_throttle_cb, 10)

        # Timer pour publier les commandes priorisées
        self.create_timer(0.1, self.publish_priority_commands)

    def teleop_steering_cb(self, msg):
        self.teleop_steering = msg.data
        self.last_teleop_time = self.get_clock().now().nanoseconds

    def teleop_throttle_cb(self, msg):
        self.teleop_throttle = msg.data
        self.last_teleop_time = self.get_clock().now().nanoseconds

    def teleop_brake_cb(self, msg):
        self.teleop_brake = msg.data
        self.last_teleop_time = self.get_clock().now().nanoseconds
	
    def teleop_gear_cb(self, msg):
        self.teleop_gear = msg.data
        self.last_teleop_time = self.get_clock().now().nanoseconds

    def autopilot_steering_cb(self, msg):
        self.autopilot_steering = msg.data

    def autopilot_throttle_cb(self, msg):
        self.autopilot_throttle = msg.data

    def publish_priority_commands(self):
        current_time = self.get_clock().now().nanoseconds
        if current_time - self.last_teleop_time <= self.timeout:
            #commandes de téléopération
            steering_cmd = self.teleop_steering
            throttle_cmd = self.teleop_throttle
            brake_cmd = self.teleop_brake
            gear_cmd = self.teleop_gear
	    
        else:
            #commandes de l'autopilote
            steering_cmd = self.autopilot_steering
            throttle_cmd = self.autopilot_throttle
            brake_cmd = 0.0
            gear_cmd = 0
            

        #commandes finalisées
        self.steering_pub.publish(Float64(data=steering_cmd))
        self.throttle_pub.publish(Float64(data=throttle_cmd))
        self.brake_pub.publish(Float64(data=brake_cmd))
        self.gear_pub.publish(UInt8(data=gear_cmd))

        # Logger
        self.get_logger().info(f'Published commands - Steering: {steering_cmd}, Throttle: {throttle_cmd}, Gear: {gear_cmd}, Brake: {brake_cmd}')

def main(args=None):
    rclpy.init(args=args)
    node = CommandMuxNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down CommandMuxNode.')
    finally:
        rclpy.shutdown()

if __name__ == '__main__':
    main()
