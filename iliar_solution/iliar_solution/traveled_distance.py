#! coding: utf-8

"""
This node computes the traveled distance of the robot along a path. 
The distance is computed from the projected position of the robot on the path

Subscriptions:
    - path (nav_msgs/Path): The path to follow

Publications:
    - traveled_dist (std_msgs/Float64): The traveled distance along the path
    - curv_abscissa (std_msgs/Float64): The curvilinear abscissa of the robot on the path
    - closest_point (Marker)

Parameters:
    - base_frame (string): The frame of the robot
"""

# External imports
import geom2d
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64
from nav_msgs.msg import Path
from visualization_msgs.msg import Marker
from tf2_ros.transform_listener import TransformListener
from tf2_ros.buffer import Buffer
from tf2_ros import LookupException

import geom2d
import numpy as np


class TraveledDistance(Node):
    """
    This node computes the traveled distance of the robot along a path.
    The distance is computed from the projected position of the robot on the path
    """

    def __init__(self):
        super().__init__("traveled_distance")

        # The base frame of the robot
        self.declare_parameter("base_frame", "base_link")

        # The TF objects required to request the transforms
        self._tf_buffer = Buffer()
        self._tf_listener = TransformListener(self._tf_buffer, self)

        self.last_valid_position = None
        self.total_traveled_distance = 0.0

        # TODO
        # You must instantiante your publisher and subscriber here
        #subscribers
        self.create_subscription(Path, "path", self.dist_callback, 10)
        #publishers
        self.dist_pub = self.create_publisher(Float64, "traveled_dist", 10)
        self.curv_pub = self.create_publisher(Float64, "curv_abscissa", 10)
        self.pub_point = self.create_publisher(Marker, "closest_point", 1)


    def dist_callback(self, path_msg: Path):
        """Callback to compute the traveled distance along the path."""

        # Extract the 2D (x, y) positions and go into the numpy world
        path = [
            np.array([pstamped.pose.position.x, pstamped.pose.position.y])
            for pstamped in path_msg.poses
        ]
        path_frame = path_msg.header.frame_id


        # Get the base frame of the robot
        base_frame = self.get_parameter("base_frame").get_parameter_value().string_value

        try:
            # Get the pose in the path frame of reference
            trans = self._tf_buffer.lookup_transform(
                path_frame, base_frame, rclpy.time.Time()
            )
            # self.get_logger().info(f"Got transform {trans}")
            car_position = np.array(
                [trans.transform.translation.x, trans.transform.translation.y]
            )
        except LookupException as e:
            self.get_logger().error("failed to get transform {} \n".format(repr(e)))
            return

        # Iterate over the segments in order to determine the
        # projection of the car onto the polygon
        car_projection = None
        min_dist = float('inf')  # Initialiser à une très grande valeur pour trouver la plus petite distance

        # Itérer sur tous les segments du chemin
        for p1_idx, (p1, p2) in enumerate(zip(path[:-1], path[1:])): #p1_idx est l'indice de enumerate et p1,p2 les deux points associés à chaque segment
            segment=geom2d.Segment(p1,p2)
            projected_point = geom2d.project_point_on_segment(car_position,segment)
            dist_to_projection = np.linalg.norm(car_position - projected_point)  # Calculer la distance au point projeté

            # Vérifier si cette distance est plus petite que la précédente
            if dist_to_projection < min_dist:
                min_dist = dist_to_projection
                car_projection = projected_point

        # Ne pas oublier le dernier segment qui est un retour au premier (premier et dernier point du chemin)
        p1 = path[-1]
        p2 = path[0]
        segment = geom2d.Segment(p1,p2)
        projected_point = geom2d.project_point_on_segment(car_position,segment)
        dist_to_projection = np.linalg.norm(car_position - projected_point)

        if dist_to_projection < min_dist:
            min_dist = dist_to_projection
            car_projection = projected_point
        
        #ici car_projection est la projection la plus proche du véhicule 

        # TODO
        # Update the traveled distance
        # si un projection car_projection est trouvée , stocker la derniere projet 
        # de plus, si une autre a déja été stockée, on calcule la distance entre les deux 
        if car_projection is not None:
            if self.last_valid_position is not None:
                # Calcul de la distanc entre les deux projections et on l'ajoute à la variabl epour avoir une distance totale
                traveled_distance = np.linalg.norm(car_projection - self.last_valid_position)
                self.total_traveled_distance += traveled_distance
                self.get_logger().info(f"Traveled distance: {self.total_traveled_distance} meters")

            # Update the last valid position
            self.last_valid_position = car_projection
        
        # and publish it
        msg = Float64()
        msg.data = self.total_traveled_distance
        self.dist_pub.publish(msg)
        self.get_logger().info(f"Published total_distance: {self.total_traveled_distance}")

        #définitions du marker
        marker = Marker()
        marker.header.frame_id = path_frame
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.id = 0
        marker.type = Marker.SPHERE
        marker.action = Marker.ADD
        marker.pose.position.x = car_projection[0]
        marker.pose.position.y = car_projection[1]
        marker.pose.position.z = 1.0
        marker.pose.orientation.x = 0.0
        marker.pose.orientation.y = 0.0
        marker.pose.orientation.z = 0.0
        marker.pose.orientation.w = 1.0
        marker.scale.x = 0.3
        marker.scale.y = 0.3
        marker.scale.z = 0.3
        marker.color.a = 1.0
        marker.color.r = 1.0
        marker.color.g = 0.0
        marker.color.b = 0.0
        self.pub_point.publish(marker)


def main(args=None):
    """Instantiation node and class."""
    rclpy.init(args=args)

    # Create the node
    traveled_distance = TraveledDistance()

    # Spin the node
    try:
        rclpy.spin(traveled_distance)
    except KeyboardInterrupt:
        pass

    rclpy.try_shutdown()


if __name__ == "__main__":
    main()
