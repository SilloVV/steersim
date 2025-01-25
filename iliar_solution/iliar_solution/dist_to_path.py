#! coding: utf-8

"""
Compute the distance between the robot and the path. The path is provided as a
sequence of control points. The distance is computed as the distance between
the robot and the segment connecting the two closest points of the path.

Subscriptions:
    - `/lanes/track` (nav_msgs/Path): The path to follow

Publications:
    - `/dist_to_path` (std_msgs/Float64): The distance to the path

Parameters:
    - `base_frame` (str): The base frame of the robot

"""

# Standard imports
import sys

# External imports
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64
from nav_msgs.msg import Path
from tf2_ros.transform_listener import TransformListener
from tf2_ros.buffer import Buffer
from tf2_ros import LookupException
import numpy as np
import geom2d

# from tf_transformations import euler_from_quaternion


class DistToPath(Node):

    def __init__(self):
        super().__init__("dist_to_path")

        # The base frame of the robot
        self.declare_parameter("base_frame", "base_link")

        # Boolean to decide whether or not to compute a signed distance to
        # the path (positive and negative distances)
        self.declare_parameter("signed_distance", False)

        # The TF objects required to request the transforms
        self._tf_buffer = Buffer()
        self._tf_listener = TransformListener(self._tf_buffer, self)

        # TODO
        # You must instantiante your subscriber and publisher here
        
        #subscribers
        self.create_subscription(Path, "/lanes/track", self.dist_callback, 10)
        #publishers
        self.dist_pub = self.create_publisher(Float64, "/dist_to_path", 10)
        

    def dist_callback(self, msg):
        #self.get_logger().info("dist_callback triggered")  # Log de test
        path = [pstamped.pose for pstamped in msg.poses]
        path_frame = msg.header.frame_id

        base_frame = self.get_parameter("base_frame").value
        signed_distance = self.get_parameter("signed_distance").value

        try:
            # Get the pose in the path frame of reference
            trans = self._tf_buffer.lookup_transform(
                path_frame, base_frame, rclpy.time.Time()
            )
            # self.get_logger().info(f"Got transform {trans}")
            object_position = trans.transform.translation
            q = trans.transform.rotation
            object_forward = np.array(
                [
                    q.w**2 + q.x**2 - q.y**2 - q.z**2,
                    2 * q.w * q.z + 2 * q.x * q.y,
                ]
            )
        except LookupException as e:
            self.get_logger().error("failed to get transform {} \n".format(repr(e)))
            return

        # Compute the two closest points of the path to the object
        fdist = (
            lambda posa, posb: (posa.x - posb.x) ** 2
            + (posa.y - posb.y) ** 2
            + (posa.z - posb.z) ** 2
        )

        # Determine the path point closest to the current pose of the car
        min_dist_2 = sys.float_info.max
        min_idx = 0
        for i, pose in enumerate(path):
            dist_2 = fdist(pose.position, object_position)
            if dist_2 < min_dist_2:
                min_dist_2 = dist_2
                min_idx = i

        # Get, from the path, the closest point and the previous one
        # Helpfull for computing the tangent to the curve
        closest_point = path[min_idx].position

        # The second closest point is either the point before or after the closest point
        prev_point = path[min_idx - 1 if min_idx != 0 else len(path) - 1].position
        next_point = path[min_idx + 1 if min_idx != len(path) - 1 else 0].position

        if fdist(prev_point, object_position) < fdist(next_point, object_position):
            second_closest_point = prev_point
        else:
            second_closest_point = next_point

        # Compute the distance between the object and the segment
        # connecting the two closest points
        # TODO
        
        #s'assurer des types des variables closest_point et second_closest_point
        #self.get_logger().info(f"closest_point: {closest_point}")
        #self.get_logger().info(f"second_closest_point: {second_closest_point}")
        
         #relier les deux points les plus proches pour obtenir la tangente (on passe en array pour eviter l'erreur sur les shapes)
        tangent_to_path = geom2d.Segment(np.array([closest_point.x, closest_point.y]), np.array([second_closest_point.x, second_closest_point.y]))

        #coordonnées du véhicule
        x,y,z = object_position.x, object_position.y, object_position.z 
        #Méthode 1 : calcul  l'aide de la fonction project_point_on_segment
        #projection du point sur la tangente
        #projection = geom2d.project_point_on_segment(np.array([x,y,z]), tangent_to_path)
        #distance entre la projection et la voiture
        #distance_1 = np.linalg.norm(np.array([x,y,z])-projection)
        
        #Méthode 2 : calcul  l'aide de la fonction distance_point_line (2D) avec distance signée ou pas
        distance = geom2d.distance_point_line(np.array([x,y]), tangent_to_path)
        
        #publication de la distance
        msg = Float64()
        msg.data = distance
        self.dist_pub.publish(msg)
        self.get_logger().info(f"Published distance: {distance}")
        
        #accumulation des distances dans une série temporelle et publication sur le topic /serie ?
        
        
        
def main(args=None):
    """Instantiation node and class."""
    rclpy.init(args=args)

    # Create the node
    dist_to_path = DistToPath()

    # Run
    try:
        rclpy.spin(dist_to_path)
    except KeyboardInterrupt:
        pass

    # End

    rclpy.try_shutdown()


if __name__ == "__main__":
    main()
