# coding: utf-8

# Standard imports
import logging
import random
import pathlib
from enum import Enum

# External imports
import torch
import torch.nn as nn
import torch.utils.data
import torchvision
from torchvision import transforms
import numpy as np
import matplotlib.pyplot as plt
import os

from typing import Union  

class Fold(Enum):
    TRAIN = 0
    VALID = 1
    TEST = 2


class NPZDataset(torch.utils.data.Dataset):
    def __init__(
        self,
        root: Union[str, pathlib.Path],
        fold: Fold,
        transform=None,
        valid_ratio: float = 0.2,
    ):
        if isinstance(root, str):
            root = pathlib.Path(root)

        self.datafiles = {}
        self.num_frames = 0

        for f in root.glob("**/*.npz"):
            # Load data from each .npz file with allow_pickle=True
            data = np.load(f, allow_pickle=True)
            frames = data["frames"]  # Shape: (N, 3, H, W)
            steerings = data["steerings"]  # Shape: (N,)

            # Split dataset
            num_samples = len(frames)
            split_idx = int((1 - valid_ratio) * num_samples)
            if fold == Fold.TRAIN:
                frames = frames[:split_idx]
                steerings = steerings[:split_idx]
            elif fold == Fold.VALID:
                frames = frames[split_idx:]
                steerings = steerings[split_idx:]
            elif fold == Fold.TEST:
                # Use the entire dataset for testing
                pass

            self.datafiles[f] = {
                "frames": frames,
                "steerings": steerings,
                "num_frames": len(frames),
            }
            self.num_frames += len(frames)

        self.cached_datafile = {
            "filename": None,
            "frames": None,
            "steerings": None,
        }
        self.transform = transform


    def __len__(self):
        return self.num_frames

    def __getitem__(self, idx):
        
        def preprocess_frames(frame):
            frame = frame = torch.from_numpy(frame).float() / 255.0  # Normalize
            frame = frame.permute(2, 0, 1)  # Convert HWC to CHW
            return frame

        for f, chunk in self.datafiles.items():
            if idx < chunk["num_frames"]:
                if self.cached_datafile["filename"] != f:
                    self.cached_datafile = {
                        "filename": f,
                        "frames": chunk["frames"],
                        "steerings": chunk["steerings"],
                    }

                frames = self.cached_datafile["frames"]
                steerings = self.cached_datafile["steerings"]

                

                # Extract specific frame set
                frame_set = frames[idx]  # This is a dictionary
                Xleft_0 = preprocess_frames(frame_set["left"])
                Xforward_0 = preprocess_frames(frame_set["front"])
                Xright_0 = preprocess_frames(frame_set["right"])
                Y = steerings[idx]/3  # Steering command entre -3 et 3
                break

            idx -= chunk["num_frames"]

        if self.transform:
            Xleft = self.transform(Xleft_0)
            Xforward = self.transform(Xforward_0)
            Xright = self.transform(Xright_0)

        frames_dict = {"left": Xleft_0, "forward": Xforward_0, "right": Xright_0} #autre notation pour l'affichage de simages normalisée sur 0,1 et non sur -3,3
        #concatener le dictionnaire sur torch.Size([9, 128, 128])
        X = torch.cat([Xleft, Xforward, Xright], dim=0)  # Concaténation sur la dimension des canaux (C)

        return X, Y.astype(np.float32) #ajouter pour la fonction show_samples, frames_dict


def initialize_dataset(trainpath, valid_ratio):
    DATASET = None
    trainpath = os.path.expanduser(trainpath)
    input_transform = transforms.Compose([transforms.Resize((128, 128)), transforms.Normalize(mean=[0.5,0.5,0.5],std=[0.5,0.5,0.5])  ]) #moyenne et variance pour chaque canal RGB et  Met en [-3,3]

    DATASET = {
        Fold.TRAIN: NPZDataset(
            root=trainpath, fold=Fold.TRAIN, transform=input_transform, valid_ratio=valid_ratio
        ),
        Fold.VALID: NPZDataset(
            root=trainpath, fold=Fold.VALID, transform=input_transform, valid_ratio=valid_ratio
        ),
    }

    # Vérification de la taille des datasets
    if len(DATASET[Fold.TRAIN]) == 0:
        raise ValueError("Le dataset d'entraînement est vide.")
    if len(DATASET[Fold.VALID]) == 0:
        raise ValueError("Le dataset de validation est vide.")

    return DATASET
    

def show_samples(DATASET):
    dataset = DATASET[Fold.TRAIN]
    nsamples = 5
    fig = plt.figure(constrained_layout=True, figsize=(10, 30))
    fig.suptitle("Samples from the dataset")

    subfigs = fig.subfigures(nrows=nsamples, ncols=1)

    for row, subfig in enumerate(subfigs):
        idx = np.random.randint(0, len(dataset))
        X, y, frames_dict = dataset[idx]  # Récupérer frames_dict

        subfig.suptitle(f"Sample {idx}, Command to predict : {y}")
        
        axs = subfig.subplots(nrows=1, ncols=3)

        axs[0].imshow(frames_dict["left"].permute(1, 2, 0))
        axs[1].imshow(frames_dict["forward"].permute(1, 2, 0))
        axs[2].imshow(frames_dict["right"].permute(1, 2, 0))

    plt.show()

def get_dataloaders(data_config, use_cuda):
    batch_size = data_config["batch_size"]
    num_workers = data_config["num_workers"]

    
    logging.info("  - Dataset creation")
    trainpath = data_config["trainpath"]
    DATASET = initialize_dataset(trainpath, data_config["valid_ratio"])
  
    logging.info(f"  - I loaded {len(DATASET[Fold.TRAIN])} training samples and {len(DATASET[Fold.VALID])} validation samples")

    # Access directly the training and validation datasets from the initialized DATASET
    train_dataset = DATASET[Fold.TRAIN]
    valid_dataset = DATASET[Fold.VALID]

    # Build the dataloaders
    train_loader = torch.utils.data.DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=use_cuda,
    )

    valid_loader = torch.utils.data.DataLoader(
        valid_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=use_cuda,
    )

    #num_classes = len(DATASET.categories) pas de nombre de classe parce qu'il s'agit d'une regression
    input_size = (64,9,128,128)


    return train_loader, valid_loader, input_size

if __name__ == "__main__":
    trainpath = "~/ros2_ws/dataset"
    valid_ratio = 0.2

    DATASET=initialize_dataset(trainpath, valid_ratio)


    print("Dataset initialized.")
    print(f"Training size: {len(DATASET[Fold.TRAIN])}")
    print(f"Validation size: {len(DATASET[Fold.VALID])}")

    ##show_samples(DATASET) #s'assurer qu'elle fontionne bien (OK) , ne pas oublier d'ajouter frame_dict dans _getitem_
    
