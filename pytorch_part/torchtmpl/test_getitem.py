import os
from data import initialize_dataset, Fold
import torch
import numpy as np

# Fonction pour tester __getitem__
def test_getitem():
    # Définir le chemin vers le dataset
    trainpath = os.path.expanduser("~/ros2_ws/dataset")
    valid_ratio = 0.2
    DATASET = initialize_dataset(trainpath, valid_ratio)
    
    # Choisir un fold pour tester (par exemple, TRAIN)
    dataset = DATASET[Fold.TRAIN]

    # Tester quelques indices pour vérifier la méthode __getitem__
    for idx in [0, 5, 10]:  # Choisir des indices spécifiques
        print(f"Fetching sample with idx={idx}")
        data, target = dataset[idx]  # Appel à __getitem__

        # Vérification du format et affichage
        print(f"Data shape: {data.shape}")  # Doit être torch.Size([9, 128, 128])
        print(f"Expected shape: torch.Size([9, 128, 128])")
        print(f"Steering command (target): {target}")
        
        # Vérification des types
        assert isinstance(data, torch.Tensor), "Data is not a torch.Tensor"
        assert data.shape == (9, 128, 128), f"Unexpected shape: {data.shape}"
        assert isinstance(target, np.float32), f"Target is not a float, got {type(target)}"


        print("[OK] Sample successfully fetched and validated.\n")

# Appeler la fonction de test
test_getitem()
