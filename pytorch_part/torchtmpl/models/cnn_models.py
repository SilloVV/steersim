# coding: utf-8

# Standard imports
from functools import reduce
import operator

# External imports
import torch
import torch.nn as nn


def conv_relu_bn(cin, cout):
    return [
        nn.Conv2d(cin, cout, kernel_size=3, stride=1, padding=1),
        nn.ReLU(),
        nn.BatchNorm2d(cout),
    ]


def conv_down(cin, cout):
    return [
        nn.Conv2d(cin, cout, kernel_size=2, stride=2, padding=0),
        nn.ReLU(),
        nn.BatchNorm2d(cout),
    ]

def VanillaCNN(cfg, input_size):
    layers = []
    cin = 9  # L'entrée a 3 canaux (pour RGB)x 3 concatenées
    cout = 16
    dropout = 0.3
    for i in range(cfg["num_layers"]):
        layers.extend(conv_relu_bn(cin, cout))
        layers.extend(conv_relu_bn(cout, cout))
        layers.extend(conv_down(cout, 2 * cout))
        cin = 2 * cout
        cout = 2 * cout
    conv_model = nn.Sequential(*layers)

    # Compute the output size of the convolutional part
    # Probing tensor should be (batch_size, channels, height, width)
    batch_size = input_size[0]  # Taille du batch
    probing_tensor = torch.zeros(batch_size, *input_size[1:]) 
    out_cnn = conv_model(probing_tensor) # B, K, H, W
    num_features = reduce(operator.mul, out_cnn.shape[1:], 1)
    out_layers = [nn.Flatten(start_dim=1), nn.Linear(num_features, 1),nn.Tanh()] #Valeurs sur [-1,1] 
    return nn.Sequential(conv_model, *out_layers)