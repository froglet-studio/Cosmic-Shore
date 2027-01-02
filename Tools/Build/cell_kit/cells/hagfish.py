"""A hagfish with a knot in it, and the core in the knot.

It has no jaws, no scales, no backbone to speak of, and no difficulty.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hagfish"
SEED = 1132
NAME = "It Has Got Itself in a Knot About It"
DESCRIPTION = "Take hold of it and in half a second there is a bucketful of slime, and you have let go. Then it is all over slime itself, which it does not care for, so it ties a knot in its tail and pushes the knot along to its head, and is clean. Nobody else has thought of that. The core is in the way of the knot. Go round with the body, over and under, three times each, and you come out at the other end."
PARTS = {"nucleus": "Androundthechest", "membrane": "Drillrig", "cytoplasm": ("Bakersdozen", "knot"), "sky": "Rightoverleft"}
ORIGIN = {
    "maker": "a living hagfish at the bottom, by a dead whale",
    "today": "a creature that gets something on it has to be washed",
    "needs": "a creature that can tie a knot in itself, pull it tight against whatever has got hold of it, and slide out",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HAG, BONE, SLIME = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


T0, T1 = 0.34, math.tau - 0.10


def knot(t):
    """Three over and three under."""
    r = 760 + 185 * math.cos(3 * t)
    a = 2 * t + 0.6
    p = X * r * math.cos(a) + Y * r * math.sin(a) + Z * 190 * math.sin(3 * t)
    return p


def fish(w):
    P = [knot(t) for t in np.linspace(T0, T1, 170)]
    e = P[-1]; g = W.unit(P[-1] - P[-3])
    o = W.unit(e)
    P += [e + g * 70 + o * 40 + Z * 40, e + g * 150 + o * 110 + Z * 110, e + g * 210 + o * 150 + Z * 210]
    s = P[0]; g0 = W.unit(P[0] - P[2]); o0 = W.unit(s)
    P = [s + g0 * 330 + o0 * 180 - Z * 60, s + g0 * 220 + o0 * 110 - Z * 40, s + g0 * 100 + o0 * 40] + P
    b = B.Body(B.path([hold(p, 580, 1010) for p in P], 260), [(0, 16), (0.05, 62), (0.12, 92), (0.9, 100), (1, 84)], [(0, 60), (0.05, 96), (0.12, 94), (0.9, 100), (1, 80)], back=Z)
    skin(w, b, 122, 42, 15, lambda s, f, i, q: ("body", W.BLUE if i % 6 == 5 else HAG))
    for i in range(70):                                                    # where the slime comes out
        s = 0.06 + 0.88 * i / 69
        for f in (1.1, -1.1):
            q, o = b.at(s, f, 18), b.out(s, f)
            w.part = "pore"
            w.plate(hold(q, 480, 1134), o, W.unit(np.cross(o, Z + 0.1 * X)), (26, 26, 26), SLIME)
    h = b.path(1.0); F = W.unit(b.path(1.0) - b.path(0.985)); V = W.unit(o - F * (o @ F)); S_ = np.cross(V, F)
    w.part = "head"
    ball(w, h, (S_, V, F), (92, 88, 96), 76, (34, 20, 34), lambda q, d: W.BLUE if q % 9 == 0 else HAG)
    for q in range(8):                                                     # six feelers, and a nose
        a = q / 8 * math.tau
        r = S_ * math.cos(a) + V * math.sin(a)
        w.part = "whisker"
        w.rod([hold(h + F * (80 + 30 * j) + r * (52 + 24 * j), 480, 1138) for j in range(4)], 24, 22, 34, SLIME if q % 2 else HAG, normal=V, taper=lambda t: 1.3 - 0.7 * t)
    for j in range(2):
        for q in range(5):
            w.part = "tooth"
            w.plate(hold(h + F * 100 + S_ * (j * 2 - 1) * 26 + V * (q - 2) * 20, 480, 1138), S_, F, (14, 18, 34), W.BLUE)


def slime(w):
    """A bucketful. It is mostly thread."""
    for k in range(46):
        t = (k * 0.618) % 1 * math.tau
        a = knot(t); a2 = knot(t + 0.5 + 1.1 * ((k * 0.7549) % 1))
        m_ = W.unit((a + a2) / 2 + 60 * W.unit(at(math.sin(k * 2.1), math.cos(k * 1.7), math.sin(k * 0.9))) + Z * 120 * math.sin(k * 1.3))
        P = [hold(a, 640, 1000) * 1.0, m_ * (980 + 80 * math.sin(k * 2.9)), hold(a2, 640, 1000)]
        w.part = "slime"
        w.rod(W.resample(np.array([hold(p, 500, 1125) for p in B.bezier(P, 50)]), 42), 19, 17, 40, lambda i, *_: W.BLUE if i % 9 == 8 else SLIME, taper=lambda t: 1.0)
    for k in range(34):
        t = (k * 0.5698) % 1 * math.tau
        p = hold(knot(t) * 1.22 + Z * 130 * math.sin(k * 2.3), 560, 1060)
        w.part = "blob"
        ball(w, p, (X, Y, Z), (40 + 14 * math.sin(k),) * 3, 14, (28, 20, 28), SLIME)


def bones(w):
    """What everybody is here for."""
    for k in range(9):
        z = -760 + 110 * k
        for m in (-1, 1):
            r0 = math.sqrt(1080 ** 2 - z * z)
            P = [at(0, -r0, z), at(m * r0 * 0.75, -r0 * 0.80, z), at(m * r0 * 1.02, -r0 * 0.1, z - 30), at(m * r0 * 0.88, r0 * (0.44 if z < 0 else 0.0), z - 80)]
            R = W.resample(np.array([hold(p, 1020, 1100) for p in B.bezier(P, 50)]), 52)
            w.part = "rib"
            w.rod(R[2:], 54, 34, 50, lambda i, *_: W.BLUE if i % 8 == 7 else BONE, normal=Z, taper=lambda t: 1.2 - 0.6 * t)
        w.part = "spine"
        c = at(0, -math.sqrt(1060 ** 2 - z * z), z)
        w.plate(c, Y, Z, (120, 60, 84), BONE)
        w.plate(c + Y * 62, X, Y, (30, 56, 60), W.BLUE)


def build(w):
    fish(w)
    slime(w)
    bones(w)
    B.first(w, "tooth", "whisker", "pore", "head", "body", "blob", "slime", "spine", "rib")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "side": {"pos": at(980, 240, 620).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
    "over": {"pos": at(-420, 620, 900).tolist(), "target": at(-200, 200, 0).tolist(), "fov": 108},
    "below": {"pos": at(300, -900, -560).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "TubeWorm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GhostBells", "element": "Time", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("BoneSnake", "Mass"), ("Isopod", "Charge"), ("Brittlestar", "Time"), ("Gulper", "Space"))]
HIVES = []
