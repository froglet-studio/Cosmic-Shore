"""A blanket octopus going past with everything out behind it, and the core in the folds.

She is six feet long. He is the size of a walnut, and he is in here somewhere.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "blanketoctopus"
SEED = 1065
NAME = "Do Not Step on the Train"
DESCRIPTION = "She has eight arms and four of them have been let into a cloak. When she is frightened she opens it, and all at once she is ten times the size, and it is all spots. Then if that is not enough she tears off the end and leaves it for you. Go down the length of the cloak between the folds and round the core, and come up to look her in the eye."
PARTS = {"nucleus": "Mindthestep", "membrane": "Mindthewetink", "cytoplasm": ("Inkcloud", "streams"), "sky": "Tentacles"}
ORIGIN = {
    "maker": "a living blanket octopus and the stinging threads that she carries for later",
    "today": "a creature is the size that it is",
    "needs": "a sudden size: a creature that opens a great cloth of itself when it is startled, and that can leave a piece of it behind and go",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SKIN, CLOAK, SPOT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def polar(keys, n=60):
    """A line round the core from (degrees, distance, depth) keys. 0 degrees is +X, 90 is up."""
    k = np.asarray(keys, float)
    t = np.linspace(0, 1, len(k))
    out = []
    for s in np.linspace(0, 1, n):
        a, r, z = (float(np.interp(s, t, k[:, j])) for j in range(3))
        a = math.radians(a)
        out.append(hold(at(r * math.cos(a), r * math.sin(a), z), 480, 1125))
    out = np.array(out)
    for _ in range(3):
        out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    return B.path(out, 40)


def body(w, line, wide, tall, n, pane, look, thick=16):
    b = B.Body(line, wide, tall)
    skin(w, b, n, pane, thick, look)
    return b


KEYS = np.array([(100, 760, 100), (138, 720, 170), (166, 690, 260), (194, 670, 380), (222, 700, 500), (250, 740, 600), (280, 790, 660), (308, 850, 660), (334, 900, 560), (356, 930, 380)], float)


def cloak(s, u):
    """s from her shoulders to the torn end, u from one edge to the other."""
    t = np.linspace(0, 1, len(KEYS))
    a, r, half = (float(np.interp(s, t, KEYS[:, j])) for j in range(3))
    fold = 58 * min(1, s * 3) * math.sin(5.2 * u + 7.5 * s) + 26 * math.sin(11 * s + 2 * u)
    a = math.radians(a + 7 * u * math.sin(4 * s))
    lean = -60 * s
    z = u * half * 0.86 + lean
    r = r + fold
    rr = math.sqrt(max(260.0 ** 2, r * r - 0.42 * z * z))
    return at(rr * math.cos(a), rr * math.sin(a), z)


SPOTS = [(0.22, -0.4, 60), (0.30, 0.45, 70), (0.42, -0.5, 84), (0.50, 0.15, 96), (0.62, 0.62, 80), (0.66, -0.36, 100), (0.80, 0.18, 96), (0.88, -0.6, 78), (0.92, 0.66, 70)]


def her(w):
    n = 58
    for i in range(n):
        s = (i + 0.5) / n
        wide = np.linalg.norm(cloak(s, 1) - cloak(s, 0)) + np.linalg.norm(cloak(s, 0) - cloak(s, -1))
        m = max(5, int(wide / 54))
        for q in range(m):
            u = -1 + 2 * (q + 0.5) / m
            if s > 0.90 and math.sin(9 * u + 1.5) > (1.0 - s) * 14 - 0.3:      # the torn end
                continue
            p = cloak(s, u)
            if not 485 < np.linalg.norm(p) < 1125:
                continue
            g = W.unit(cloak(min(1, s + 0.01), u) - cloak(max(0, s - 0.01), u))
            a = cloak(s, min(1, u + 0.02)) - cloak(s, max(-1, u - 0.02))
            nn = W.unit(np.cross(a, g))
            d = min(np.linalg.norm(p - cloak(x, y)) / r for x, y, r in SPOTS)
            rib = min(abs(u - k) for k in (-1 + 1 / m, -0.33, 0.33, 1 - 1 / m)) < 0.95 / m
            long = np.linalg.norm(cloak(min(1, s + 0.5 / n), u) - cloak(max(0, s - 0.5 / n), u)) * 0.90
            w.part = "arm" if rib else "spot" if 0.42 < d < 1.0 else "cloak"
            w.plate(p, nn, g, (wide / m * 0.88, 20 if rib else 38 if 0.42 < d < 1.0 else 13, long), SKIN if rib else SPOT if 0.42 < d < 1.0 else W.BLUE if d <= 0.42 or (i * 3 + q) % 13 == 0 else CLOAK)
    # herself
    c = at(-120, 800, 40)
    g = W.unit(at(0.95, 0.10, 0.30))                                       # the way she is going
    o = W.unit(Y - g * (Y @ g))
    s_ = np.cross(o, g)
    m0 = hold(c + g * 330 + o * 10, 500, 940)
    w.part = "mantle"
    ball(w, m0, (s_, o, g), (170, 160, 240), 230, (46, 8, 46), lambda q, d: SPOT if q % 11 == 0 else W.BLUE if q % 7 == 0 else SKIN)
    w.part = "neck"
    ball(w, hold(c + g * 60, 500, 960), (s_, o, g), (136, 124, 130), 110, (40, 9, 40), lambda q, d: W.BLUE if q % 8 == 0 else SKIN)
    for m in (-1, 1):
        n_ = W.unit(s_ * m + o * 0.15)
        e = hold(c + g * 60, 500, 960) + s_ * m * 138 + o * 20
        w.part = "eye"
        w.ring(e, n_, 58, 34, 34, 16, SPOT, face="axis")
        w.ring(e + n_ * 8, n_, 26, 24, 26, 18, CLOAK, face="axis")
        P = (c + s_ * m * 110 - o * 70 + g * 20, c + s_ * m * 330 - o * 20 + g * 260, c + s_ * m * 460 + o * 20 + g * 60, c + s_ * m * 430 - o * 190 - g * 160)
        for k in range(2):                                                 # four short arms, held up out of the way
            Q = [hold(p + (g * 150 - o * 100) * k * (j / 3), 500, 1115) for j, p in enumerate(P)]
            tube(w, Q, [(0, 52), (1, 14)], [(0, 52), (1, 14)], 20, 30, lambda s, f, i, q: ("short arm", SPOT if abs(f) > 2.4 and i % 2 else W.BLUE if i % 5 == 0 else SKIN), back=o, lo=500, hi=1115, thick=8)
        w.part = "siphon"
        w.ring(hold(c + g * 60 - o * 150 + s_ * m * 40, 490, 1100), g, 30, 40, 22, 14, SPOT, face="out")


def him(w):
    """Actual size."""
    c = at(520, 330, 620)
    w.part = "him"
    ball(w, c, (X, Y, Z), (24, 28, 24), 14, (20, 18, 20), SPOT)
    for i in range(5):
        a = i / 5 * math.tau
        w.plate(c - Y * 44 + (X * math.cos(a) + Z * math.sin(a)) * 16, X, W.unit(-Y + (X * math.cos(a) + Z * math.sin(a)) * 0.5), (11, 11, 36), SPOT)


def build(w):
    her(w)
    him(w)
    B.first(w, "him", "eye", "siphon", "neck", "mantle", "short arm", "arm", "spot", "cloak")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, 660, 960).tolist(), "target": at(0, 800, 60).tolist(), "fov": 104},
    "cloak": {"pos": at(-640, -260, 960).tolist(), "target": at(40, -420, 0).tolist(), "fov": 114},
    "under": {"pos": at(860, -560, 560).tolist(), "target": at(-100, -200, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("BlanketOctopus", "Time"), ("Nettle", "Charge"), ("Mola", "Mass"), ("Minnow", "Space"))]
HIVES = []
