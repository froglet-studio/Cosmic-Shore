"""A fish's gill from the inside: four arches round the core like the ribs of a boat, each with two rows of blades, and the blades set with leaflets.

The water goes one way between the leaflets and the blood inside them goes the other, so that however tired the water is there is somebody more tired to give to.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import limb

KEY = "bothways"
SEED = 1559
NAME = "There Is Not Much in It"
DESCRIPTION = "There is not much air in water, and a fish has to get nearly all of it. So it has been clever. The water goes through one way and the blood goes through the other, a hair apart. Fresh water meets blood that is nearly full and tops it up. Used water meets blood that is quite empty, and still has something to give it. Nobody goes home with nothing. Come in at the mouth with the water, pick a gap between two blades, and go out past the red. It is one way, and you will feel which."
ORIGIN = {
    "maker": "a fish, with its mouth open",
    "today": "one mouthful is half way through",
    "needs": "a place where two streams pass and each leaves with what the other had",
}
FRESH, BLADE, ARCH = W.TEAMS
UP = W.unit([0.0, 1.0, 0.14])
Z = np.array([0.18, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))                                           # out of the mouth
X = np.cross(UP, Z)


def arch(k, s, t):
    """Arch k on side s: t runs from under the core round the outside to over it. Returns the place, the way along, and the way out."""
    z = 330 - 235 * k
    R = 520 - 14 * abs(k - 1.5)
    a = -1.28 + 2.56 * t
    o = X * s * math.cos(a) + UP * math.sin(a)
    g = -X * s * math.sin(a) + UP * math.cos(a)
    return o * R + Z * (z - 120 * math.cos(a)), g, o


def build(w):
    for k in range(4):
        for s in (-1, 1):
            P = [arch(k, s, t)[0] for t in np.linspace(0, 1, 40)]
            limb(w, P, (30, 44, 46, 44, 30), 7, 46, 14, "arch", ARCH, band=5)
            for t in np.linspace(0.06, 0.94, 15):                            # the rakers, a comb on the inside to keep the sand out
                p, g, o = arch(k, s, t)
                e = p + Z * 96 - o * 26
                if min(np.linalg.norm(p + Z * 50), np.linalg.norm(e)) > 460:
                    w.part = "raker"
                    w.plate((p + Z * 46 + e) / 2, g, W.unit(e - p - Z * 46), (14, 14, 62), W.BLUE)
            m = 15
            for i in range(m):
                t = (i + 0.5) / m
                p, g, o = arch(k, s, t)
                for row in (-1, 1):                                          # two rows of blades, parting like a hedge
                    d = W.unit(o + Z * row * 0.30 - Z * 0.24)
                    L = 470 - 70 * abs(2 * t - 1) ** 2
                    n = int(L / 48)
                    for q in range(1, n + 1):
                        c = p + d * (34 + 48 * q)
                        if not 450 < np.linalg.norm(c) < 1120:
                            continue
                        w.part = "blade"
                        flat = W.unit(np.cross(d, g))
                        w.plate(c, flat, d, (18, 20, 45), W.BLUE if q == n else BLADE)
                        if i % 2 == 0 and q < n:                             # the leaflets, across the flow
                            for h in (-1, 1):
                                w.part = "leaflet"
                                w.plate(c + g * h * 38, d, g, (58, 7, 46), FRESH if q * 1.0 / n > 0.45 else BLADE)
    for s in (-1, 1):                                                        # the lid over it all, standing open
        for i in range(17):
            for j in range(9):
                a = -1.05 + 2.1 * i / 16
                b = 0.36 + 0.115 * j
                d = W.unit((X * s * math.cos(a) + UP * math.sin(a)) * math.sin(math.pi / 2 + b * 0.62) - Z * math.sin(b))
                p = d * (1118 - 5 * j)
                edge = j == 8 or i in (0, 16)
                w.part = "lid"
                w.plate(p, d, W.unit(np.cross(d, UP) + 1e-6), (116, 12, 112), W.BLUE if edge or (i + 2 * j) % 5 == 0 else ARCH)
    for k in range(30):                                                      # one mouthful, going through
        a = math.tau * k * 0.382
        r = 330 + 500 * math.sqrt((k + 0.5) / 30)
        o = X * math.cos(a) + UP * math.sin(a)
        P = [o * r * (0.62 + 0.38 * min(1.0, (1000 - z) / 700)) + Z * z for z in np.linspace(900, 480, 11)]
        P = [p for p in P if 460 < np.linalg.norm(p) < 1110]
        if len(P) > 4:
            w.part = "water"
            w.rod(P, 13, 13, 60, FRESH if k % 2 else W.BLUE, normal=o)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "arch", "blade", "leaflet", "raker", "lid", "water")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(-Z * 1090 + UP * 200 - X * 60, UP * 0, 112),
    "gap": eye(X * 1010 + Z * 330 + UP * 60, X * 400 - Z * 160, 100),
    "along": eye(X * 640 + UP * 820 + Z * 120, X * 560 - UP * 300 - Z * 60, 104),
    "mouth": eye(Z * 1140 + UP * 60, UP * 0, 112),
}
PARTS = {"nucleus": "Swanboat", "membrane": "Mangrove", "cytoplasm": ("Reef", "arches"), "sky": "Nightfishers"}
FLORA = [
    {"species": "SeaFan", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "SeaPen", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Pike", "Time", 2), ("Copepod", "Charge", 5), ("Koi", "Mass", 2), ("Krill", "Space", 5))]
HIVES = []
