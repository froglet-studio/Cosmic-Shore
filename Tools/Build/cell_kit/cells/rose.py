"""A single rose with the core in its heart: petals in golden-angle order, tight in the middle and falling open outside.

The space between two petals is a curved hall that winds inward, so a pilot goes round and down through the bloom to
the bud. Five sepals hold it from below.
"""
import math

import numpy as np

import world as W
from lineup import Seat, surface

KEY = "rose"
SEED = 37
NAME = "Rose"
DESCRIPTION = "A single rose has opened round the core. Slide in over a petal's lip, follow the hall between the layers round and down, and come out beside the bud."
PARTS = {"nucleus": "Bud", "membrane": "Blossom", "cytoplasm": ("Valentine", "even"),
         "sky": "Spiral"}
ORIGIN = {
    "maker": "a rose that rooted in the core and laid each petal outside the last, a golden angle on",
    "today": "Rose grows the same bloom at garden size (FigureFlora, ECOSYSTEM 73) and stands on the petals here",
    "needs": "a plant that can take the core itself for its heart and grow a petal wide enough to fly along",
}
AXIS = W.unit(np.array([0.55, 0.62, 0.56]))
N = 15
BASE = 2.72


def petal(k):
    """Petal k as a surface: u across from edge to edge, v from the foot of the bloom out to the lip."""
    s = Seat(np.zeros(3), AXIS, 0.0)
    t = k / (N - 1)
    a0, r, reach, wide = k * W.GOLDEN, 452 + 530 * t ** 0.92, 0.46 + 1.50 * t ** 0.85, 0.98 - 0.20 * t

    def at(u, v):
        x = 2 * u - 1
        lip = max(0.0, v - 0.72) / 0.28
        th = BASE + (reach - BASE) * v * (1 - 0.10 * x * x * v)
        a = a0 + x * wide * (0.55 + 0.45 * math.sin(math.pi * min(1, 0.15 + 0.80 * v))) / max(0.62, math.sin(max(0.3, th)) + 0.10)
        q = r + 30 * x * x + (30 + 82 * t) * lip * lip + 7 * lip * math.sin(x * 9 + k)
        return s.polar(q * math.sin(th), a, q * math.cos(th))
    return at, r, reach, wide


def normal(at, u, v):
    n = np.cross(at(u + 0.02, v) - at(u - 0.02, v), at(u, v + 0.02) - at(u, v - 0.02))
    n = W.unit(n)
    return n if n @ at(u, v) > 0 else -n


def build(w):
    for k in range(N):
        at, r, reach, wide = petal(k)
        nv = int(r * abs(BASE - reach) / 42)
        nu = max(6, int(r * wide * 1.5 / 41))
        own = W.TEAMS[(k // 2) % 3]                                     # petals that overlap are 2, 3 or 5 apart, so they mostly differ
        w.part = "petal"
        vein = nu // 2

        def dom(i, j, own=own, nv=nv, vein=vein, k=k):
            if j == nv - 1:
                return W.BLUE
            return (W.TEAMS[2] if own != W.TEAMS[2] else W.BLUE) if j < 2 + (i + k) % 2 else own    # the feet share the colour with fewest petals
        surface(w, at, nu, nv, dom, 3.4, 0.87)
        for u, v, kind, sign in ((0.5, 0.95, W.LEDGE, 1), (0.22, 0.80, W.BED, -1), (0.78, 0.80, W.BED, -1), (0.35, 0.50, W.WATER, 1),
                                 (0.65, 0.50, W.WATER, 1), (0.5, 0.62, W.BASKET, -1), (0.24, 0.94, W.LEDGE, 1), (0.76, 0.94, W.LEDGE, 1)):
            n = normal(at, u, v) * sign
            w.sow(at(u, v) + n * 6, n, kind)
    s = Seat(np.zeros(3), AXIS, 0.0)
    w.part = "sepal"
    for k in range(5):                                                       # five sepals under the bloom, curling away at the tip
        a0 = (k + 0.5) * math.tau / 5

        def sepal(u, v, a0=a0):
            x = 2 * u - 1
            th = 2.86 - 1.02 * v
            half = 118 * math.sin(math.pi * min(1, 0.22 + 0.78 * v)) ** 0.8 + 6
            q = 1026 + 96 * max(0, v - 0.55) ** 1.4 + 20 * x * x
            c = s.polar(q * math.sin(th), a0, q * math.cos(th))
            return c + s.polar(-math.sin(a0), 0, 0) * half * x + s.y * math.cos(a0) * half * x
        surface(w, sepal, 4, 19, lambda i, j: W.TEAMS[2] if i in (0, 3) else W.BLUE, 3.4, 0.86)


def hall(k, u, v, u2, v2, off, fov):
    at, *_ = petal(k)
    a, b = at(u, v), at(u2, v2)
    return {"pos": (a - normal(at, u, v) * off).tolist(), "target": (b - normal(at, u2, v2) * off).tolist(), "fov": fov}


_s = Seat(np.zeros(3), AXIS, 0.0)
SHOTS = {
    "whole": {"pos": (AXIS * 1700 + _s.x * 1350 + _s.y * 500).tolist(), "target": (AXIS * 60).tolist(), "fov": 50},
    "over": {"pos": (AXIS * 1500 + _s.x * 60).tolist(), "target": [0.0, 0.0, 0.0], "fov": 62},
    "hall": hall(12, 0.10, 0.72, 0.90, 0.52, 58, 84),
    "side": {"pos": (_s.x * 1900 - AXIS * 300).tolist(), "target": (-AXIS * 40).tolist(), "fov": 60},
}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.0},
    {"species": "RockJasmine", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.0},
    {"species": "MossCampion", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Rosette", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Mass", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.7},
    {"species": "Tendril", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.6},
    {"species": "BeardLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Beetle", "Charge"), ("Wisp", "Space"), ("Swift", "Time"), ("Glasscud", "Mass"), ("Spore", "Time"))]
HIVES = []
