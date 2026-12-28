"""The whole business of being a frog, set out round the core in order.

It loses its tail and its gills, and grows a tongue, and nobody tells it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tadpoles"
SEED = 1130
NAME = "It Has Got Legs Now"
DESCRIPTION = "First it is a full stop in some jelly. Then it is a comma. It has a tail and no legs, then a tail and two legs, then a tail and four, which is embarrassing, and then one day the tail is not there and it is sitting on a leaf wondering why it is wet. The core is the pond. Start at the jelly and go round with it, and see where you would have put the legs."
PARTS = {"nucleus": "Frogking", "membrane": "Kingofthepond", "cytoplasm": ("Reedbed", "even"), "sky": "Rushes"}
ORIGIN = {
    "maker": "living frogspawn in a ditch, and its future",
    "today": "a creature is born the shape it stays",
    "needs": "a creature that is one animal in the water and another out of it, with every step of the way in between",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SKIN, WEED, LEG = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b




def place(deg, r=835.0, z=0.0):
    """Where, which way it is going, which way is out."""
    a = math.radians(deg)
    o = X * math.cos(a) + Y * math.sin(a)
    return o * r + Z * z, X * -math.sin(a) + Y * math.cos(a), o


def dorsal(w, part, c, g, s_, P, dom, thick=46, cell=44, spots=9):
    """An animal seen from above: P is (along, half width) pairs, filled with plates, domed."""
    P = np.array(P, float)
    L0, L1 = P[0, 0], P[-1, 0]
    n = max(2, int(abs(L1 - L0) / cell))
    for i in range(n):
        x = L0 + (L1 - L0) * (i + 0.5) / n
        h = float(np.interp(x, P[:, 0] if L1 > L0 else P[::-1, 0], P[:, 1] if L1 > L0 else P[::-1, 1]))
        m = max(1, int(round(2 * h / cell)))
        for q in range(m):
            v = ((q + 0.5) / m * 2 - 1)
            up = math.sqrt(max(0.0, 1 - v * v))
            for face in (1, -1):
                w.part = part
                w.plate(hold(c + g * x + s_ * v * h + Z * face * (14 + h * 0.55 * up), 478, 1134), W.unit(Z * face * (0.5 + up) + s_ * v), g, (2 * h / m * 0.88, 16, abs(L1 - L0) / n * 0.88), W.BLUE if (i * 3 + q * 5) % spots == 0 else dom)


def swimmer(w, deg, k, hind=0.0, fore=0.0, tail=1.0, gills=False):
    c, g, o = place(deg)
    dorsal(w, "tadpole", c, g, o, [(-0.62 * k, 0.16 * k), (-0.35 * k, 0.42 * k), (0.1 * k, 0.55 * k), (0.45 * k, 0.46 * k), (0.72 * k, 0.12 * k)], SKIN)
    n = int(8 + 10 * tail)
    for i in range(n):                                                     # the tail, going from side to side
        t = (i + 0.5) / n
        a = deg - math.degrees((0.60 * k + 1.75 * k * tail * t) / 835)
        p, g2, o2 = place(a, 835 + 0.22 * k * tail * math.sin(t * 6.0) * t)
        h = 0.34 * k * math.sin(math.pi * (0.22 + 0.72 * t)) * (0.5 + 0.5 * tail)
        for face in (-1, 1):
            w.part = "tail"
            w.plate(hold(p + o2 * face * (h * 0.55 + 9), 480, 1134), Z, g2, (h * 0.95, 20, 1.75 * k * tail / n * 0.88), W.BLUE if i % 4 == 3 else SKIN)
        w.part = "tail bone"
        w.plate(hold(p, 480, 1134), Z, g2, (20, 48, 1.75 * k * tail / n * 0.88), LEG if i % 2 else W.BLUE)
    for m_ in (-1, 1):
        w.part = "eye"
        ball(w, c + g * 0.40 * k + o * m_ * 0.32 * k + Z * 0.26 * k, (o, g, Z), (0.12 * k + 14,) * 3, 26, (24, 20, 24), LEG)
        if gills:
            for j in range(4):
                d = W.unit(o * m_ + g * (0.5 - 0.45 * j))
                w.part = "gill"
                w.rod([hold(c + o * m_ * 0.45 * k + g * 0.1 * k + d * 38 * s, 480, 1134) for s in range(5)], 26, 22, 36, LEG, normal=Z, taper=lambda t: 1.3 - 0.8 * t)
        if hind:
            limb(w, c - g * 0.42 * k + o * m_ * 0.30 * k, g, o * m_, k * hind, -1)
        if fore:
            limb(w, c + g * 0.22 * k + o * m_ * 0.46 * k, g, o * m_, k * fore * 0.62, 1)


def limb(w, r, g, o, k, way):
    """Hind legs fold like a letter Z. Front ones turn in at the wrist."""
    if way < 0:
        P = [r, r + o * 0.52 * k + g * 0.40 * k, r + o * 0.35 * k - g * 0.30 * k, r + o * 0.64 * k - g * 0.35 * k]
    else:
        P = [r, r + o * 0.55 * k - g * 0.10 * k, r + o * 0.60 * k + g * 0.50 * k]
    P = [p + Z * 0.30 * k * i / (len(P) - 1) for i, p in enumerate(P)]
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        n = max(2, int(np.linalg.norm(b - a) / 34))
        w.part = "limb"
        w.rod([hold(a + (b - a) * (j + 0.5) / n + Z * 20, 480, 1134) for j in range(n)], (0.24 - 0.05 * i) * k + 8, 0.17 * k + 10, np.linalg.norm(b - a) / n * 0.94, LEG, normal=Z)
    e = P[-1]; d0 = W.unit(e - P[-2])
    s = np.cross(Z, d0)
    for j in range(4):
        d = W.unit(d0 + s * (j - 1.5) * 0.42)
        L = 0.34 * k
        w.part = "toe"
        w.rod([hold(e + d * (12 + L * (q + 0.5) / 3) + Z * 20, 480, 1134) for q in range(3)], 0.07 * k + 7, 15, L / 3 * 0.92, LEG, normal=Z)


def spawn(w):
    for k in range(14):
        c, g, o = place(82 + 9 * (k % 5) + 4.5 * (k // 5), 720 + 118 * (k // 5), 70 * math.sin(k * 2.0))
        w.part = "dot"
        ball(w, c, (X, Y, Z), (30, 30, 30), 18, (22, 20, 22), SKIN)
        w.part = "jelly"
        ball(w, c, (X, Y, Z), (62, 62, 62), 34, (17, 9, 17), W.BLUE)


def frog(w):
    c, g, o = place(35, 815)
    k = 430
    dorsal(w, "frog", c, g, o, [(-0.62 * k, 0.16 * k), (-0.3 * k, 0.40 * k), (0.15 * k, 0.46 * k), (0.5 * k, 0.42 * k), (0.80 * k, 0.20 * k), (0.92 * k, 0.06 * k)], SKIN)
    for m_ in (-1, 1):
        w.part = "eye"
        ball(w, c + g * 0.52 * k + o * m_ * 0.32 * k + Z * 0.26 * k, (o, g, Z), (54, 54, 54), 30, (26, 20, 26), lambda q, d: W.BLUE if d[2] > 0.85 else LEG)
        limb(w, c - g * 0.40 * k + o * m_ * 0.24 * k, g, o * m_, k * 0.86, -1)
        limb(w, c + g * 0.24 * k + o * m_ * 0.40 * k, g, o * m_, k * 0.52, 1)


def weed(w):
    """The ditch."""
    for k in range(15):
        a = math.radians(-164 + 148 * k / 14)
        base = hold(X * math.cos(a) * 1010 + Y * math.sin(a) * 1010 - Z * (440 + 90 * math.sin(k * 1.9)), 1000, 1100)
        P = [base, base + Y * 160 - Z * 160, base + Y * 330 + X * 60 * math.sin(k) - Z * 330, base * 0.8 + Y * 560 + X * 60 * math.sin(k * 2) - Z * 480]
        R = W.resample(np.array([hold(p, 960, 1110) for p in B.bezier(P, 50)]), 46)
        w.part = "weed"
        w.rod(R, 32, 28, 45, WEED, normal=Z, taper=lambda t: 1.2 - 0.7 * t)
        for i in range(2, len(R), 2):
            g = W.unit(R[i] - R[i - 1])
            for m_ in (-1, 1):
                d = W.unit(np.cross(g, Z) * m_ + g * 0.5)
                w.part = "blade"
                w.plate(hold(R[i] + d * 68, 560, 1085), Z, d, (36, 16, 92), W.BLUE if i % 6 == 0 else WEED)
    c = hold(at(760, 520, -420), 940, 1040)                                # and a leaf to sit on, later
    for j in range(4):
        n = 6 + 7 * j
        for q in range(n):
            a = q / n * math.tau
            if abs(math.remainder(a - 0.4, math.tau)) < 0.22:
                continue
            r = 40 + 68 * j
            w.part = "pad"
            w.plate(hold(c + (X * math.cos(a) + Y * math.sin(a)) * r - Z * 60, 480, 1136), Z, X * math.cos(a) + Y * math.sin(a), (math.tau * r / n * 0.88, 16, 60), W.BLUE if q % 5 == 0 else WEED)


def build(w):
    frog(w)
    spawn(w)
    swimmer(w, 164, 215, gills=True, tail=1.0)
    swimmer(w, 232, 265, hind=0.8, tail=1.0)
    swimmer(w, 305, 285, hind=0.95, fore=0.9, tail=0.5)
    weed(w)
    B.first(w, "eye", "dot", "frog", "tadpole", "limb", "toe", "gill", "tail bone", "tail", "jelly", "pad", "weed", "blade")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "frog": {"pos": at(420, 560, 1040).tolist(), "target": at(360, 640, 0).tolist(), "fov": 98},
    "legs": {"pos": at(620, -560, 900).tolist(), "target": at(260, -640, 0).tolist(), "fov": 100},
    "start": {"pos": at(-760, 520, 860).tolist(), "target": at(-300, 460, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Polliwog", "Mass"), ("TreeFrog", "Charge"), ("Backswimmer", "Time"), ("Dragonfly", "Space"))]
HIVES = []
