#! coding: utf-8

"""
Listen to the images and steering command and save them to disk.

Subscriptions:
        - `/audibot/left_camera/image_raw/compressed` (sensor_msgs/CompressedImage)
        - `/audibot/front_camera/image_raw/compressed` (sensor_msgs/CompressedImage)
        - `/audibot/right_camera/image_raw/compressed` (sensor_msgs/CompressedImage)
        - `/audibot/steering_cmd` (std_msgs/Float64)

Publications:

Parameters:

"""

# External imports
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy
from message_filters import ApproximateTimeSynchronizer, Subscriber
from cv_bridge import CvBridge
from sensor_msgs.msg import CompressedImage
from std_msgs.msg import Float64
import numpy as np
import os

class DatasetRecorder(Node):
    """Listen to the images and steering command and save them to disk.
    This node is used to record the dataset for training the neural network.
    """

    def __init__(self):
        super().__init__("dataset_recorder")

        self.get_logger().info("Recorder started !")

        # We will dump the dataset on drive every 500 samples
        self.chunk_size = 500
        self.chunk_idx = 0

        # These containers temporarily hold the data before the dump
        # on the drive
        self.frames = []
        self.steerings = []

        self.last_steering = None

        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
        )

        # TODO
        # Create your subscribers and ApproximateTimeSynchronizer here
        self.sub_left = Subscriber(self, CompressedImage, "/audibot/left_camera/image_raw/compressed", qos_profile=qos_profile)
        self.sub_front = Subscriber(self, CompressedImage, "/audibot/front_camera/image_raw/compressed", qos_profile=qos_profile)
        self.sub_right = Subscriber(self, CompressedImage, "/audibot/right_camera/image_raw/compressed", qos_profile=qos_profile)
        self.sub_steering = self.create_subscription(
            Float64, "/audibot/steering_cmd", self.on_steering, qos_profile
        )

        self.sync = ApproximateTimeSynchronizer(
            [self.sub_left, self.sub_front, self.sub_right],
            queue_size=10,
            slop=0.1,
        )
        self.sync.registerCallback(self.record_cb)

    def on_steering(self, msg: Float64):
        """Callback for the steering topic."""
        # TODO
        self.last_steering = msg.data
        

    def record_cb(
        self,
        left_msg: CompressedImage,
        front_msg: CompressedImage,
        right_msg: CompressedImage,
    ):
        """
        Listen to the synchronized images and collect
        both the images and steering command. When the
        chunk size is reached, dump the data on the disk.
        """
        if self.last_steering is None:
            return

        # TODO : Store the steering and the images
        bridge = CvBridge()
        left_img = bridge.compressed_imgmsg_to_cv2(left_msg, "rgb8")
        front_img = bridge.compressed_imgmsg_to_cv2(front_msg, "rgb8")
        right_img = bridge.compressed_imgmsg_to_cv2(right_msg, "rgb8")
        
        self.frames.append(
            {
                "left": left_img,
                "front": front_img,
                "right": right_img,
            }
        )
        self.steerings.append(self.last_steering)        
        

        if len(self.frames) == self.chunk_size:
            # Dump them on disk
            # TODO: Save to the specified directory
            save_dir = os.path.expanduser("~/ros2_ws/dataset")  # Path where the data will be saved
            os.makedirs(save_dir, exist_ok=True)  # Ensure the directory exists
            chunk_path = os.path.join(
                save_dir, f"chunk_{self.chunk_idx}.npz"
            )
            np.savez_compressed(chunk_path, frames=self.frames, steerings=self.steerings)
            self.get_logger().info(f"Saved chunk {self.chunk_idx} to disk.")
                
            self.chunk_idx += 1
            self.steerings = []
            self.frames = []


def main(args=None):
    """Instantiation node and class."""
    rclpy.init(args=args)

    # Create node
    dataset_recorder = DatasetRecorder()

    # Run
    try:
        rclpy.spin(dataset_recorder)
    except KeyboardInterrupt:
        pass

    # end
    rclpy.try_shutdown()


if __name__ == "__main__":
    main()

