# coding: utf-8

# External imports
import torch

# Local imports
from . import build_model



def test_vanilla_cnn():
    cfg = {"class": "VanillaCNN", "num_layers": 4}
    input_size = (9, 128, 128)  # Mise à jour de l'input size
    batch_size = 64
    
    # Créer un tensor d'entrée avec la taille du batch
    input_tensor = torch.randn(batch_size, *input_size)
    
    # Construire le modèle
    model = build_model(cfg, input_tensor.shape)
    
    # Passer le tensor à travers le modèle
    output = model(input_tensor)
    
    # Afficher les tailles de la sortie et de l'entrée
    print(f"Expected Output tensor of size : torch.Size([64, 1])")
    print(f"Output tensor of size : {output.shape}")
    print(f"Input tensor of size: {input_tensor.shape}")
    
    
if __name__ == "__main__":
    test_vanilla_cnn()