"""One walnut, with the whole world in it.

The shell has been opened a hand's breadth. Inside is a thing in two halves, folded and folded again so as to get more of
itself into the space, with a thin wall between the halves that is the bitterest part. People have always said what it looks like.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "walnut"
SEED = 1111
NAME = "The Walnut"
DESCRIPTION = "A walnut that somebody has just begun to open. Slip in at the crack and you are between the shell and the kernel, in a round street with a wrinkled wall. Then find the split between the two halves and go right through the middle. Everybody says it looks like a brain. It has not been asked."
ORIGIN = {
    "maker": "a living tree, putting one of itself by",
    "today": "a seed is a small thing that flora drops",
    "needs": "a flora that begins as a whole world shut in a case, and opens it",
}
AX = W.unit(np.array([0.20, 0.93, 0.31]))                       # stalk to tip
X, Y = W.tangent_pair(AX)
GAPE = 0.27                                                     # how far it is open, in radians


def turn(p, a):
    """About an axis across the stalk end, where the hinge is."""
    h = -AX * 930
    q = np.asarray(p, float) - h
    c, s = math.cos(a), math.sin(a)
    x, z = q @ X, q @ AX
    return h + Y * (q @ Y) + X * (x * c + z * s) + AX * (z * c - x * s)


def shell(lon, lat, lift=0.0):
    """The case: an egg with a beak at the tip, netted with grooves."""
    d = (X * math.cos(lon) + Y * math.sin(lon)) * math.cos(lat) + AX * math.sin(lat)
    groove = 17 * math.sin(9 * lon + 2.2 * math.sin(4 * lat)) + 12 * math.sin(5 * lat + 2 * math.sin(3 * lon))
    return d * (905 + 60 * max(0.0, math.sin(lat)) ** 9 + groove * math.cos(lat) + lift)


def meat(lon, lat, z):
    """Half the kernel; z is which. Folds run crosswise and wander."""
    d = (X * math.cos(lon) + Y * math.sin(lon)) * math.cos(lat) + AX * math.sin(lat)
    a = 6.2 * lat + 1.5 * math.sin(2.6 * lon + 1.2 * z) + 0.9 * math.sin(4.7 * lat + 3.0 * lon)
    fold = 1 - abs(math.sin(a + 1.7 * math.cos(lon * 2.0))) ** 0.55 * 1.0
    waist = 88 * math.exp(-(lat / 0.16) ** 2)                   # each half is nearly two
    return d * (728 - 150 * fold - waist + 24 * math.sin(3 * lon + z)) + X * z * 44


def build(w):
    case, nut, thin = W.TEAMS
    # two halves of the kernel, each a folded skin with its flat face open to the split
    w.part = "kernel"
    for z in (-1, 1):
        mid = 0 if z > 0 else math.pi
        T.sheet(w, lambda u, v: meat(mid + u, v, z), np.linspace(-1.42, 1.42, 44), np.linspace(-1.22, 1.22, 50), nut, thick=6,
                skip=lambda i, j: (i - 21.5) ** 2 / 10 + (j - (35 if z > 0 else 14)) ** 2 / 9 < 1)
    # the bitter wall between them: a sheet with two windows
    w.part = "wall"
    for r0, r1 in zip(np.linspace(455, 675, 5)[:-1], np.linspace(455, 675, 5)[1:]):
        r = (r0 + r1) / 2
        n = round(math.tau * r / 62)
        for j in range(n):
            b = (j + 0.5) * math.tau / n
            if abs(math.cos(b)) > 0.80 and abs(math.sin(2 * b + 0.7)) > 0.35 and r > 500:
                continue
            p = (Y * math.cos(b) + AX * math.sin(b)) * r
            w.plate(p + X * 15 * math.sin(5 * b), X, W.unit(p), (math.tau * r / n * 0.93, 12, (r1 - r0) * 0.94), thin)
    # the shell, half to each side, one lifted
    for z in (-1, 1):
        mid = 0 if z > 0 else math.pi
        ang = GAPE if z > 0 else -0.04
        w.part = "shell"
        f = lambda u, v: turn(shell(mid + u, v), ang)
        T.sheet(w, f, np.linspace(-1.545, 1.545, 47), np.linspace(-1.36, 1.44, 42), case, thick=6,
                skip=lambda i, j: z < 0 and (i - 14) ** 2 / 12 + (j - 27) ** 2 / 9 < 1)
        w.part = "seam"                                         # the lip where they meet, in two rows
        for e in (-1, 1):
            q = [turn(shell(mid + e * 1.60, v, 20), ang) for v in np.linspace(-1.34, 1.44, 60)]
            w.rod(W.resample(q, 36), 44, 36, 36, thin, normal=W.unit)
    # the stalk it hung by, and three leaves that came down with it
    w.part = "stalk"
    d0 = W.unit(-AX + Y * 0.10)
    w.rod([d0 * r + X * 18 * math.sin(r / 40) for r in np.linspace(965, 1120, 6)], 44, 40, 28, thin)
    for i in range(30):
        a = i * W.GOLDEN
        lat = math.asin(-0.9 + 1.8 * (i + 0.5) / 30)
        d = (X * math.cos(a) + Y * math.sin(a)) * math.cos(lat) + AX * math.sin(lat)
        w.sow(d * (T.FLOOR + 2), d, W.BED)
        if i % 3 == 0:
            p = d * 860
            w.sow(p, d, W.WATER)


SHOTS = {
    "whole": {"pos": (X * 330 + AX * 1080 + Y * 160).tolist(), "target": (X * 120 + AX * 100).tolist(), "fov": 112},
    "street": {"pos": (W.unit(X * 0.35 + Y * 0.9 + AX * 0.1) * 815).tolist(), "target": (W.unit(X * 0.95 + Y * 0.3 + AX * 0.35) * 800).tolist(), "fov": 100},
    "split": {"pos": (Y * 880 + AX * 120).tolist(), "target": (Y * 300 + AX * 260).tolist(), "fov": 96},
    "crack": {"pos": (Y * 1020 + X * 330 + AX * 420).tolist(), "target": (Y * 500 + AX * 330).tolist(), "fov": 100},
}
PARTS = {"nucleus": "Boiledegg", "membrane": "Autumn", "cytoplasm": ("Highfive", "layers"), "sky": "Nutgatherers"}
FLORA = [
    {"species": "Haircap", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "StarMoss", "element": "Time", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.7},
    {"species": "GlowThreads", "element": "Charge", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Beetle", "Mass"), ("Ant", "Charge"), ("Ant", "Space"), ("Wisp", "Time"), ("Gecko", "Space"))]
HIVES = []
