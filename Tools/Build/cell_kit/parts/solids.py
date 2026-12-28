"""The four small solids the motes are built from."""
from __future__ import annotations

import numpy as np

from . import mesh as M


def outward(s):
    return s if M.volume(s) > 0 else s[:, ::-1]


def cut(points, thick=0.9):
    """A flat shape from its outline of (x, z), star-shaped about its middle."""
    return outward(M.slab(np.array(points, float), thick))


def ball(radius, at):
    v, t = M.icosphere(0)
    return outward(v[t] * radius + np.asarray(at, float))


def turned(rings, sides=6):
    """A solid of revolution along z from (z, radius) rings, back to front."""
    return outward(M.skin([M.loop(sides, r) + np.array([0, 0, z]) for z, r in rings]))
