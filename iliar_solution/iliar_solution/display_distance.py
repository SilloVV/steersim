"""
DistancePlotter - Nœud ROS pour afficher la distance par rapport au temps.

Ce nœud abonne un topic `/dist_to_path` pour recevoir des messages de type `Float64`, représentant 
la distance à un chemin. À chaque réception d'un message, il met à jour un graphique en temps réel, 
affichant la distance calculée par rapport au temps écoulé.

### Fonctionnalités :
1. **Souscription :**
    - Topic `/dist_to_path` : Reçoit les valeurs de distance à un chemin (type `std_msgs/msg/Float64`).
    
2. **Affichage graphique :**
    - Affiche la distance à partir du temps écoulé dans un graphique dynamique à l'aide de `matplotlib`.

### Méthodes principales :
- `__init__`: Initialise les abonnements, les listes pour le suivi du temps et des distances, et configure le graphique interactif.
- `listener_callback(msg)`: Callback pour traiter les messages du topic `/dist_to_path`, ajoute la distance à la liste et met à jour le graphique.
- `update_plot()`: Met à jour les données du graphique et redessine la figure.

"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64
import matplotlib.pyplot as plt
import time

class DistancePlotter(Node):
    def __init__(self):
        super().__init__('distance_plotter')
        self.subscription = self.create_subscription(
            Float64, '/dist_to_path', self.listener_callback, 10)
        
        self.times = []
        self.distances = []
        self.start_time = time.time()
        self.stop_plotting = False

        # Configuration du graphique  
        self.fig, self.ax = plt.subplots()
        self.line, = self.ax.plot([], [], 'b-', label='Distance to Path')
        self.ax.set_xlabel('Temps (s)')
        self.ax.set_ylabel('Distance calculée')
        self.ax.set_title('Distance par rapport au temps')
        self.ax.set_ylim(0, 15)
        self.ax.legend()

        # evenement d'arrêt du noeud lors de la fermeture de la figure
        self.fig.canvas.mpl_connect('close_event', self.close_event)
       
    
    def listener_callback(self, msg):
        current_time = time.time() - self.start_time
        self.times.append(current_time)
        self.distances.append(msg.data)
        self.update_plot()
    
    def update_plot(self):
        self.line.set_xdata(self.times)
        self.line.set_ydata(self.distances)
        self.ax.relim()
        self.ax.autoscale_view()
        plt.draw()
        plt.pause(0.1)

    def close_event(self, event):
        """ Gère la fermeture de la fenêtre graphique. """
        self.get_logger().info('Fermeture de la fenêtre graphique.')
        plt.ioff()
        plt.close(self.fig)
        self.get_logger().info('Arrêt du noeud') 
        rclpy.shutdown()




def main(args=None):
    rclpy.init(args=args)
    node = DistancePlotter()
    rclpy.spin(node)
    

if __name__ == '__main__':
    main()
