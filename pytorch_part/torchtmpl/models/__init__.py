# coding: utf-8

# External imports
import torch

# Local imports
from .cnn_models import *


def build_model(cfg, input_size):
    return eval(f"{cfg['class']}(cfg, input_size)")
