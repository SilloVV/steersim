# Projet Véhicule Autonome

#### Ce projet consiste à mettre à contrôler l'angle de braquage d'un véhicule simulé sur un simulateur Gazebo grâce à la création d'un dataset et d'un modèle entrainé à l'aide de Pytorch. 
![apercu de la simulation](images_readme/apercu.png)

## En gros :

### Pré-requis
- ros2
- package ros2 "iliar_gazebo"_ disponible [ici](https://ia2vr.gitlabpages.inria.fr/iliar/_downloads/a25d7d986ca3f2ad81aefb1b61c3d338/iliar_gazebo.tar.gz)
- Biliothèque geom2d disponible [ici](https://ia2vr.gitlabpages.inria.fr/iliar/geom2d.html#geom2d)


### Lancement 
#### On peut lancer la simulation de 6 façons différentes :

- 1. Avec la téléopération : contrôle du véhicule avec la manette 
[📌 cliquez-ici pour plus de détail sur la Téléopération](#ii-contrôle-avec-manette))
- 2. Avec téléopération en collecte de données pour la création du dataset
[📌 cliquez-ici pour plus de détail sur la collecte des données](#iii-collecte-des-donnees-pour-l-entrainement)  
-> [Documents pour plus d'infos sur la collecte des données ](/Compte_rendu_de_collecte.pdf)
- 3. En contrôle de la distance au chemin par PID grâce au noeud path_follower.py (`ros2 launch iliar_solution pid.launch.xml') 
- 4. En autopilotage : véhicule contrôlé par le modèle 
[📌 cliquez-ici pour plus de détail sur l'utilisation du contrôleur](#principe-du-contrôleur)
- 5. En multiplexeur : véhicule contrôlé par le modèle avec la possibilité de reprendre en main le véhicule avec la manette 
[📌 cliquez-ici pour plus de détail sur la mise en place du multiplexeur](#principe-du-multiplexeur)

- 6. En mode évalutaion du contrôleur
- Il suffit de lancer la commande `ros2 launch iliar_solution evaluation_controller` et d'ouvrir un terminal séparé et lancer la commande `ros2 run iliar_solution display_distance`.
#### Il est possible de lancer un noeud qui va calculer en temps réel la distance du véhicule au chemin et afficher un marker sur le chemin qui correspond à la projection du véhicule : le noeud DistToPath du fichier dist_to_path.py
- Il suffit de le lancer en parallèle par la commande `ros2 run iliar_solution display_distance` dans un terminal séparé
[📌 cliquez-ici pour plus de détail sur la mise en place de l'évaluation de la distance ](#evaluation-du-contrôleur)

# Organisation du Projet pour plus d'informations:
## Plan du projet

#### [I. Mise en place de la simulation et de sa configuration](#i-configuation-de-la-simulation)
#### [II. Contrôle du véhicule dans la simulation à l'aide d'un controller (Mise en place d'une téléopération)](#ii-contrôle-avec-manette)
#### [III. Collecte des données pour l'entrainement](#iii-collecte-des-donnees-pour-l-entrainement)
#### [IV. Mise en oeuvre de l'entrainement](#iv-entraînement)
#### [V. Multiplexeur de commande pour conduite autonome et téléopération](#v-mettre-en-place-un-contrôleur-afin-dappliquer-une-conduite-autonome-à-laide-du-modèle-entrainé-et-un-multi-plexeur-pour-avoir-la-possibilité-de-contrôler-le-véhicule-par-téléopération-en-cas-de-problème)
#### [VI. Evaluation du conrôleur avec de quantifier la précision et robustesse de notre application](#vi-evaluation-du-contrôleur)

## I. Configuation de la simulation 
### Principe
Pour cela nous utilison sl'interface rviz2 qui nous permet de visualiser le véhicule en vue ThirdPerson ainsi que les images des 3 caméras avant du véhicules.
Le fichier simu_gui.launch.xml permet de lancer la simulation du package iliar_gazebo ainsi que rviz2 dans la configuration rviz2 pré-enregistrée pour ce véhicule.

### Lancement
- Avec la commande: `ros2 launch iliar_solution simu_gui.launch.xml`

## II. Contrôle avec Manette

## Lancement:
- Utiliser la commande : `ros2 launch iliar_solution teleop.launch.xml`

##  Attention:
- Aucune commande n'est effective sans appui sur le deadman bouton : "R" (en même temps que la commande du véhicule)

## Principe : 
Le fichier teleop_command.py définit un noeud ROS2 qui publie sur les topics de commandes du véhicule et souscrit aux topics nécéssaires de la manette (/Joy).
Le fichier teleop_command.launch.xml permet le lancement de la simulation et de la téléopération.

![Schéma mise en place de la téléopération](images_readme/img_teleop.png)

### Différentes configurations du noeud `teleop_command` :

#### 1. Bonne accélération, peu de maniabilité :
```xml
<launch>
    <node
        pkg="iliar_solution"
        exec="teleop_command"
        name="teleop_command1"
        output="screen">
        <param name="max_steer" value="0.5"/> <!-- Faible maniabilité -->
        <param name="max_throttle" value="2.0"/> <!-- Forte accélération -->
        <param name="steering_axis" value="0"/>
        <param name="throttle_axis" value="3"/>
    </node>
</launch>
```
#### 2. peu accélération, bonne maniabilité :
```xml
<launch>
    <!-- Configuration 2 : Bonne maniabilité, peu d'accélération -->
    <node
        pkg="iliar_solution"
        exec="teleop_command"
        name="teleop_command2"
        output="screen">
        <!-- Augmenter la maniabilité (max_steer = 2.0) et réduire l'accélération (max_throttle = 0.5) -->
        <param name="max_steer" value="4.0"/> <!-- Bonne maniabilité -->
        <param name="max_throttle" value="0.4"/> <!-- Faible accélération -->
        <param name="steering_axis" value="0"/>
        <param name="throttle_axis" value="3"/>
    </node>
</launch>
```
#### 3. Bonne accélération, bonne maniabilité :
```xml
<launch>
    <!-- Configuration 3 : Bonne maniabilité et bonne accélération -->
    <node
        pkg="iliar_solution"
        exec="teleop_command"
        name="teleop_command3"
        output="screen">
        <!-- Bon compromis entre maniabilité et accélération -->
        <param name="max_steer" value="3"/> <!-- Bonne maniabilité -->
        <param name="max_throttle" value="1.5"/> <!-- Bonne accélération -->
        <param name="steering_axis" value="0"/>
        <param name="throttle_axis" value="3"/>
    </node>
</launch>
```
## III. Collecte des donnees pour l entrainement

### Lancement : 
-Avec la commande : `ros2 launch iliar_solution iliar_record.launch.xml`

### Principe 
Pour cela, nous mettons en place un noeuds ROS2 nommé "record_dataset.py" qui va enregistrer de façon synchronisé les images avant gauche/droite et centre du véhicule auxquels il va associer un angle de braquage. Ces données seront placés dans plusieurs fichiers .npz en souscrivants aux topics :
- **"/audibot/left_camera/image_raw/compressed"**
- **"/audibot/right_camera/image_raw/compressed"**
- **"/audibot/front_camera/image_raw/compressed"**
- **"/audibot/steering_cmd"**
On met ensuite en place un fichier data.py (pris sur un template de code pytorch: 'https://github.com/jeremyfix/pytorch_template_code') qui permet de créer les datasets d'entrainement et de validation.
Il ne reste plus qu'à créer un fichier de lancement /launch/iliar_record.launch.xml pour lancer la simulation, la téléopération et l'enregistrement des données. 

![images des sets de training et validation](images_readme/dataset.png)

## IV. Entraînement

## Principe 
Concernant l'entrainement, nous utilisons une template de code pytorch modulaire 'https://github.com/jeremyfix/pytorch_template_code'.
Cela ne permet de mettre en place :
- Des dataloaders : Validation et entrainement 
- Un modèle basé sur des CNN
- Choisir une fonction de perte et un optimiseur adapté avec les hyperparamètres associés dans un fichier config.yaml
- Une adaptation des entrées et sorties du modèles pour l'entrainement et la validation
- D'utiliser une palteforme wandb pour suivre les métriques d'entrainement 
- Un script de soumission slurm qui permet de lancer l'entrainement sur un cluster distant 


## V. Mettre en place un contrôleur afin d'appliquer une conduite autonome à l'aide du modèle entrainé et un multi-plexeur pour avoir la possibilité de contrôler le véhicule par téléopération en cas de problème.

### Principe du contrôleur
Pour le contrôleur, nous créons un nœud autopilot.py qui permet de contrôler un véhicule robotisé en utilisant un modèle pré-entrainé basé sur les images des caméras du véhicule. Ce nœud a les fonctionnalités suivantes :


![Schéma mise en place du multiplexeur](images_readme/img_mux.png)


### Souscriptions (contrôleur)
- **`/audibot/left_camera/image_raw/compressed`** : Reçoit les images de la caméra gauche du véhicule.
- **`/audibot/front_camera/image_raw/compressed`** : Reçoit les images de la caméra avant du véhicule.
- **`/audibot/right_camera/image_raw/compressed`** : Reçoit les images de la caméra droite du véhicule.

### Publications (contrôleur)
- **`/autopilot/steering_cmd`** : Publie l'angle de braquage (type `std_msgs/msg/Float64`).
- **`/autopilot/throttle_cmd`** : Publie la commande d'accélération (type `std_msgs/msg/Float64`).

### Fonctionnement (contrôleur)
1. **Souscriptions** : Le nœud s'abonne aux topics des caméras pour recevoir les images.
2. **Prétraitement des images** : Les images sont décompressées, redimensionnées et normalisées avant d'être envoyées au modèle.
3. **Inférence** : Le modèle pré-entrainé génère une commande d'angle de braquage à partir des images reçues.
4. **Publications** : Le nœud publie l'angle de braquage calculé ainsi qu'une commande constante d'accélération.

### Paramètres (contrôleur)
- **`model_name`** : Le nom du modèle ONNX à charger pour effectuer l'inférence. Par défaut, il est défini sur `dummy_model.onnx`.

Ainsi, ce nœud permet de contrôler automatiquement le véhicule en ajustant l'angle de braquage en fonction des images des caméras.

### Lancement 
Nous avons crée un fichier autopilot.launch.xml qui lance la simulation et le noeud de pilotage automatique.
- Avec la commande `ros2 launch autopilot.launch.xml`

### Principe du multiplexeur 

Le **CommandMuxNode** est un nœud qui gère le multiplexage des commandes entre la téléopération et le pilotage automatique d'un robot, en fonction de la priorité. L'objectif est de donner la priorité aux commandes de téléopération tant qu'elles sont valides, et de basculer sur les commandes du pilotage automatique si il n'ya pas de commande de téléopération.

Le nœud gère la réception de ces commandes, puis choisit la commande à publier en fonction du temps écoulé depuis la dernière commande de téléopération. Si la commande de téléopération est récente (moins d'une seconde), elle est utilisée. Sinon, les commandes du pilotage automatique prennent le relais.

### Redirection des publishers :

Pour cela, les commandes de chaque noeuds sont redirigées vers des topics spécifiques :
- **Commandes de téléopération** : Les publishers des nœuds de téléopération sont redirigés vers des topics sous le préfixe `/teleop/` :
    - `/teleop/steering_cmd` : Commande de direction,
    - `/teleop/throttle_cmd` : Commande d'accélération,
    - `/teleop/brake_cmd` : Commande de freinage,
    - `/teleop/gear_cmd` : Commande de passage en marche avant/arrière.

- **Commandes de pilotage automatique** : Les publishers des nœuds de pilotage automatique sont redirigés vers des topics sous le préfixe `/autopilot/` :
    - `/autopilot/steering_cmd` : Commande de direction,
    - `/autopilot/throttle_cmd` : Commande d'accélération.

### Publication des commandes finales :

En fonction du temps écoulé depuis la dernière commande de téléopération, le **CommandMuxNode** publie les commandes appropriées sur les topics sous `/audibot/` :
- `/audibot/steering_cmd` : Commande de direction,
- `/audibot/throttle_cmd` : Commande d'accélération,
- `/audibot/brake_cmd` : Commande de freinage,
- `/audibot/gear_cmd` : Commande de marche avant/arrière.

### Lancement
Nous créeons un fichier de lancement `autopilot_teleop.launch.xml' qui lance la simulation, le noeud de téléopération, le noeud du contrôleur et le noeud ddu multiplexeur
- Avec la commande `ros2 launch iliar_solution autopilot_teleop.launch.xml`

## VI. Evaluation du contrôleur

### Calcul de la distance entre le véhicule et le chemin 
Ce module calcule la distance entre le robot et un chemin défini par une séquence de points de contrôle. La distance est calculée entre la position actuelle du robot et le segment reliant les deux points les plus proches du chemin, puis publiée sur un topic ROS `/dist_to_path`.


## Subscription et publications

- **Le nœud `path_publisher` publie** sur le topic `road_path`, envoyant un message de type `nav_msgs/Path` représentant un chemin prédéfini. Ce chemin sera utilisé par les autres nœuds dans l'architecture.
  
- **Le nœud `path_dilater` récupère** le chemin publié sur le topic `in_path` (= `road_path`) par le nœud `path_publisher`. Il effectue ensuite la dilatation de ce chemin selon un offset défini par un paramètre, et publie le chemin dilaté sur le topic `out_path` ( qui devient `/lanes/track`, voir le fichier `/launch/experimentation.launch.xml`).

- **Le nœud `dist_to_path` permet de** calculer la distance entre un point donné et le chemin dilaté, en récupérant ce dernier via le topic `/lanes/track`. Après avoir calculé la distance la plus courte entre le point et le chemin, le noeud publie cette distance sur le topic `/dist_to_path`.


## étapes du calcul de la distance du véhicule au chemin

![Schéma de calcul de la distance au chemin](images_readme/dist_to_path.png)

1. **Trouver les deux points les plus proches du robot** :
   - Le point le plus proche (`closest_point`, ici O).
   - Le second point le plus proche (`second_closest_point`, ici A), déterminé en fonction de la proximité.

2. **Calcul de la distance** :
   - **Méthode ** : Calcul de la distance au segment (ici MC) en utilisant la fonction `distance_point_line`, méthode qui projette aussi le point sur la ligne identifiée (point M) et calcule la distance (ici MC). 
   
3. **Publication** : La distance calculée est publiée sur le topic `/dist_to_path` en utilisant un message `Float64`.

## Ajout du scorer

Le noeud du Scorer fichier `scorer.py` permet de calculer un score sur les distance calculée : 
- le minimum des distances obtenues
- le maximum des distances obtenues
- la moyenne des distances obtenues 


## Subscription et publication 

- **Le noeud scorer publie sur les topic `/min` `/avg` et `/max`** avec un message de type Float64 représentant la valeur de minimum, moyenne et maximum des distances

- **Il souscrit au topic `/serie`** (ramappé en `/dist_to_path`: distance entre le véhicule et le chemin)


## Mesure de la distance parcourue 

Pour mesurer la distance parcourue on itère la projection du véhicule sur le segment le plus proche et on calcule la distance de la projection avec sa précédente (si elle existe).

### Méthode 
- définir chacun des segments entre les points du chemin
- projeter le véhicule sur chaque segment
- voir quelle distance entre la projection et les segments est le plus petite 
- choisir la projection pour laquelle la distance est la plus petite
- on stocke chaque projection 
- on calcul la distance entre la projection et la précédente
- on ajoute cette distance à la distance totale 

## Subscription et publications
 - **Le noeud traveled_distance publie sur le topic `traveled_dist`**
 
 - **Il souscrit au topic `/path` (remappé en `/lanes/track`)**


### Ajout d'un marker
On ajoute une publication Marker pour afficher la position de la projection de la voiture sur le topic `closest_point`.

## perspective rqt_plot 

Malheureusement, le paquet rqt_plot n'est pas installé sur les machine de la salle .

On a donc crée un noeud display_distance.py dans le package iliar_solution qui permet d'afficher la distance par rapport au temps grâce à la bibliothèque matplotlib. 

- Il suffit de le lancer en parallèle par la commande `ros2 run iliar_solution display_distance` dans un terminal séparé.


![Capture de l'affichage](images_readme/affichage_final.png)


