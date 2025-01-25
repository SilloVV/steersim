"""
AutopilotNode - Contrôle automatique du véhicule avec son angle de braquage 

Ce noeud ROS2 permet de publier des commandes pour l’angle de braquage d’un véhicule robotisé en se basant
sur un modèle pré-entrainé.

### Fonctionnalités :
1. **Souscription :**
    -Topic `/audibot/right_camera/image_raw/compressed` : Reçoit les images de la caméra de droite du véhicule
    - Topic `/audibot/left_camera/image_raw/compressed` : Reçoit les images de la caméra de gauche du véhicule
    - Topic `/audibot/front_camera/image_raw/compressed` : Reçoit les images de la caméra avant du véhicule

2. **Publication :**
   - Topic `/autopilot/steering_cmd` : Publie l’angle de braquage (type `std_msgs/msg/Float64`)
   - Topic `/autopilot/throttle_cmd` : Publie la commande d’accélération (type `std_msgs/msg/Float64`)

### Méthodes principales :
- `__init__`: Initialise les abonnements et les publications pour le nœud.
- `model_cb(msg)`: Callback pour traiter les messages du modèle et publier les commandes correspondantes sur `steering_cmd`.

###fonctionnement :
- **Angle de braquage (`/autopilot/steering_cmd`)** : Contrôlé par le modèle.  
- **Accélération (`/autopilot/throttle_cmd`)** : Commande constante.
"""

import onnxruntime
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64
from sensor_msgs.msg import CompressedImage
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy
from message_filters import ApproximateTimeSynchronizer, Subscriber
import cv2
import numpy as np
import torch
from torchvision import transforms

class AutopilotNode(Node):
    """
    AutopilotNode - Noeud pour contrôler un véhicule robotisé avec le modèle.

    """

    def __init__(self):
        """
        Initialise le noeud TeleopNode, les Publishers pour les topics de commande
        et la Subscription aux topics d'images.

        """
        super().__init__("autopilot_node")

        # Déclarer les paramètres
        self.declare_parameter(
            "model_name", "/models/dummy_model.onnx"
        )


        # Récupérer les valeurs des paramètres

        self.model_name = (
            self.get_parameter("model_name").get_parameter_value().string_value
        )

        # Publishers
        self.steering_pub = self.create_publisher(Float64, "/audibot/steering_cmd", 10)
        self.throttle_pub = self.create_publisher(Float64, "/audibot/throttle_cmd", 10)

        # Subscription
        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
        )

        self.sub_left = Subscriber(self, CompressedImage, "/audibot/left_camera/image_raw/compressed", qos_profile=qos_profile)
        self.sub_front = Subscriber(self, CompressedImage, "/audibot/front_camera/image_raw/compressed", qos_profile=qos_profile)
        self.sub_right = Subscriber(self, CompressedImage, "/audibot/right_camera/image_raw/compressed", qos_profile=qos_profile)

        self.sync = ApproximateTimeSynchronizer(
            [self.sub_left, self.sub_front, self.sub_right],
            queue_size=10,
            slop=0.1,
        )

        self.sync.registerCallback(self.model_cb)
        
        #Charger le modèle
        self.session = onnxruntime.InferenceSession(self.model_name)
        
        # logs
        self.get_logger().info("AutopilotNode has been started.")


    def model_cb(self, left_msg, front_msg, right_msg):
        """
        Callback exécuté lorsque des données sont reçues sur les topics de caméras.
        Calcule et publie les commandes pour le braquage (steering_cmd).

        Args:
            left_msg (CompressedImage): Image de la caméra gauche.
            front_msg (CompressedImage): Image de la caméra avant.
            right_msg (CompressedImage): Image de la caméra droite.
        """

        def preprocess_image(msg):
            """
            Prétraiter une image à partir d'un message CompressedImage.
            """
            # Décompression de l'image
            np_arr = np.frombuffer(msg.data, np.uint8)
            image = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)  # Image en BGR

            # Normalisation et redimensionnement
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)  # Conversion en RGB
            image = cv2.resize(image, (128, 128))  # Redimensionnement
            image = image.astype(np.float32) / 255.0  # Normalisation [0, 1]
            image = np.transpose(image, (2, 0, 1))  # Passage à l'ordre CHW (Canaux, Hauteur, Largeur)
            
            # Ajouter une dimension pour correspondre aux attentes du modèle
            image = image[np.newaxis, ...]
            return image

        # Prétraiter les trois images et les convertir en tableau NumPy
        left_image = preprocess_image(left_msg)
        front_image = preprocess_image(front_msg)
        right_image = preprocess_image(right_msg)

        # Exécuter l'inférence avec le modèle ONNX
        input_feed = {
            "left": left_image,
            "forward": front_image,
            "right": right_image
        }

        # Effectuer l'inférence
        steering = self.session.run(None, input_feed)

        # Extraire la valeur de direction à partir du résultat
        steering_value = float(steering[0].ravel()[0])

        # Commande de braquage
        steering_cmd = steering_value  

        # Publier la commande de braquage
        steering_msg = Float64()
        steering_msg.data = steering_cmd
        self.steering_pub.publish(steering_msg)

        # Publier la commmande constante d'accélération
        throttle_msg = Float64()
        throttle_msg.data = 0.3
        self.throttle_pub.publish(throttle_msg)

        # Avant le multiplexeur : Log des commandes publiées
        #self.get_logger().info(f"Published steer: {steering_cmd:.2f},throttle: {throttle_msg.data:.2f}")


      

def main(args=None):
    """Instantiate node and class."""
    rclpy.init(args=args)
    # create node
    autopilot_node = AutopilotNode()
    # run with default executor

    try:
        rclpy.spin(autopilot_node)
    except KeyboardInterrupt:
        autopilot_node.get_logger().info("Shutting down AutoPilotNode.")
    finally:
        rclpy.shutdown()


if __name__ == "__main__":
    main()
