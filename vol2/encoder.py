"""ImageNet ResNet-18, average-pool features with no trainable layers."""

import hashlib

import numpy as np
import torch
from torchvision.models import resnet18

from .files import get


def embed(tiles):
    torch.set_num_threads(4)
    path = get("resnet18.pth")
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "f37072fd47e89c5e827621c5baffa7500819f7896bbacec160b1a16c560e07ec"
    ):
        raise ValueError("Unexpected model weights")
    model = resnet18()
    model.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
    model.fc = torch.nn.Identity()
    model.eval()
    rows = []
    with torch.inference_mode():
        for i in range(0, len(tiles), 24):
            x = torch.from_numpy(np.stack(tiles[i : i + 24])).float() / 255
            x = (x - torch.tensor([0.485, 0.456, 0.406])) / torch.tensor([0.229, 0.224, 0.225])
            rows.append(model(x.permute(0, 3, 1, 2)).numpy())
    return np.vstack(rows)
