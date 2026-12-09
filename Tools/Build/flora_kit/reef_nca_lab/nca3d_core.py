"""nca3d_core.py -- the 3D Growing-NCA model the reef lab trains.

Vendored from the NCA ecology lab's reference trainer (`nca3d_trainer.py` in Garrett's nca_ecology_lab Drive folder,
2026-10-18) so this lab runs from the repository alone. Architecture (Mordvintsev et al., adapted to 3D):
state (B, C, D, H, W) with 0:3 RGB, 3 alpha, 4: hidden; fixed depthwise perception [identity, d/dx, d/dy, d/dz,
laplacian]; 1x1x1 conv -> ReLU -> 1x1x1 conv (last layer zero-init), residual; stochastic fire-rate and alive mask.

NOTE: this is NOT the in-game runtime's architecture (NcaVoxelCore: Sobel perception, 64 -> 128 -> 16). A reef
species reaches the game only after it is retrained in that architecture (README.md, "Path to the game").
"""
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


def _perception_kernels() -> torch.Tensor:
    ident = np.zeros((3, 3, 3), np.float32); ident[1, 1, 1] = 1.0
    sx = np.zeros((3, 3, 3), np.float32); sx[1, 1, 0] = -1; sx[1, 1, 2] = 1
    sy = np.zeros((3, 3, 3), np.float32); sy[1, 0, 1] = -1; sy[1, 2, 1] = 1
    sz = np.zeros((3, 3, 3), np.float32); sz[0, 1, 1] = -1; sz[2, 1, 1] = 1
    lap = -6.0 * ident.copy()
    lap[1, 1, 0] = lap[1, 1, 2] = lap[1, 0, 1] = lap[1, 2, 1] = lap[0, 1, 1] = lap[2, 1, 1] = 1.0
    return torch.tensor(np.stack([ident, sx, sy, sz, lap], 0))  # (5,3,3,3)


class NCA3D(nn.Module):
    def __init__(self, channels: int = 16, hidden: int = 128, fire_rate: float = 0.5):
        super().__init__()
        self.C = channels
        self.fire_rate = fire_rate
        k = _perception_kernels()                       # (5,3,3,3)
        w = k[:, None].repeat(channels, 1, 1, 1, 1)     # (5C,1,3,3,3) depthwise
        self.register_buffer("perc_w", w)
        self.n_perc = 5
        self.w1 = nn.Conv3d(channels * self.n_perc, hidden, 1)
        self.w2 = nn.Conv3d(hidden, channels, 1)
        nn.init.zeros_(self.w2.weight)
        nn.init.zeros_(self.w2.bias)

    def perceive(self, x: torch.Tensor) -> torch.Tensor:
        groups = self.C
        w = self.perc_w  # (5C,1,3,3,3) but conv wants (out,in/groups,..)
        # depthwise: treat each channel independently across the 5 kernels
        xr = x
        out = F.conv3d(xr, w, padding=1, groups=groups)
        return out

    def alive_mask(self, x: torch.Tensor) -> torch.Tensor:
        a = x[:, 3:4]
        return F.max_pool3d(a, 3, stride=1, padding=1) > 0.1

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        pre = self.alive_mask(x)
        y = self.perceive(x)
        y = self.w2(F.relu(self.w1(y)))
        if self.fire_rate < 1.0:
            mask = (torch.rand_like(x[:, :1]) <= self.fire_rate).float()
            y = y * mask
        x = x + y
        post = self.alive_mask(x)
        return x * (pre & post).float()
