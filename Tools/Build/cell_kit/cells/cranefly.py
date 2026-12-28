"""A table lamp with the core for its bulb, and a crane fly that has come in for it.

The window was open about as wide as a hand.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cranefly"
SEED = 1228
NAME = "It Only Came In for the Light"
DESCRIPTION = "It does not bite and it does not sting and it does not eat, because it has not got a mouth to speak of. It has got six legs, and it is not very good at keeping them. It spent a year under the lawn being a leather sleeping bag, and this is the bit with the wings, and it lasts till about Thursday. Come in under the shade, round the bulb, between the legs, which go on for a long time, and out over the rim where the other one has sat down for a minute."
PARTS = {"nucleus": "Dotheycomeinones", "membrane": "Nearlyhadit", "cytoplasm": ("Waterside", "even"), "sky": "Theywillallwantone"}
ORIGIN = {
    "maker": "living crane flies in a warm evening",
    "today": "a creature flies where it means to",
    "needs": "a creature that cannot leave a light alone",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHADE, WOOD, FLY = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


def crane(w, o, f, u, k, sit):
    """All legs. `sit` folds them down on to something."""
    F = W.unit(f); V = W.unit(u - F * (u @ F)); S = np.cross(V, F)
    on = lambda s, v, q: o + (S * s + V * v + F * q) * k
    P = curve([on(0, -20, -560), on(0, 0, -380), on(0, 20, -190), on(0, 30, 0), on(0, 10, 130)], 474, 1110, 28)
    r = [(0, 34 * k), (0.2, 44 * k), (0.62, 42 * k), (0.72, 84 * k), (0.9, 92 * k), (1, 40 * k)]
    skin(w, B.Body(B.path(P), r, r, back=V), len(P), max(24, 32 * k), 28, lambda s, q, i, j: ("fly", W.BLUE if i % 4 == 3 else FLY))
    c = on(0, 4, 190); w.part = "head"
    ball(w, c, (S, V, F), (54 * k, 50 * k, 60 * k), int(38 * k), (28, 24, 28), lambda q, d: WOOD if abs(d[0]) > 0.55 else FLY, keep=lambda d: 470 < np.linalg.norm(c + S * d[0] * 54 * k + V * d[1] * 50 * k) < 1124)
    w.part = "snout"
    w.rod([hold(on(0, -14, 262 + 34 * j / k), 470, 1130) for j in range(3)], 24, 22, 29, WOOD)
    for m in (-1, 1):
        w.part = "feeler"
        w.rod([hold(on(m * (30 + 26 * j), 40 + 22 * j, 236 + 20 * j), 470, 1130) for j in range(4)], 18, 18, 24 * k + 4, WOOD)
        for q, (a0, a1) in enumerate(((52, 78), (4, 6), (-58, -74))):       # six legs, each longer than all the rest of it
            g0 = W.unit(S * m * math.cos(math.radians(a0)) + F * math.sin(math.radians(a0))); g1 = W.unit(S * m * math.cos(math.radians(a1)) + F * math.sin(math.radians(a1)))
            b = on(0, -20, 40 - 46 * q); lift = 0.42 if sit else 0.72
            Q = curve([b + g0 * 90 * k, b + (g0 * 330 + V * 520 * lift) * k, b + (g1 * 620 + V * 190 * lift) * k, b + (g1 * 720 - V * 230) * k, b + (g1 * 860 - V * 430) * k], 470, 1112, 34)
            w.part = "leg"
            w.rod(Q, 26 * k + 4, 24 * k + 3, 30, lambda j, *_: WOOD if j % 9 in (7, 8) else W.BLUE if j % 9 == 3 else FLY)
        g = W.unit(S * m * 0.86 - F * 0.42 + V * 0.24); n = W.unit(np.cross(g, F)); fr = np.cross(n, g); b = on(m * 60, 70, 40)   # two long narrow wings, with the veins showing
        for j in range(17):
            L = (30 + 36 * j) * k; wd = 118 * k * math.sin(math.pi * (j + 1.4) / 19) ** 0.7
            for e in (-1, -0.34, 0.34, 1):
                p = b + g * L + fr * e * wd / 2
                if 474 < np.linalg.norm(p) < 1128:
                    w.part = "wing"
                    w.plate(p, n, g, (15 if abs(e) == 1 else 12, 18, 31 * k), W.BLUE if abs(e) < 1 else FLY)
            if j % 4 == 2:
                p = b + g * (L + 17 * k)
                if 474 < np.linalg.norm(p) < 1128:
                    w.plate(p, n, fr, (12, 18, wd * 0.8), W.BLUE)


def lamp(w):
    for i in range(15):                                                    # the shade, pleated
        t = (i + 0.5) / 15; y = 905 - 640 * t; r = 270 + 520 * t; n = 54
        for q in range(n):
            a = q / n * math.tau; o = at(math.sin(a), 0, math.cos(a)); rr = r + 16 * (-1) ** q
            p = o * rr + Y * y
            if not 480 < np.linalg.norm(p) < 1112:
                continue
            g = W.unit(o * 520 - Y * 640); w.part = "shade"
            w.plate(p, W.unit(np.cross(np.cross(Y, o), g) * -1 + np.cross(Y, o) * 0.35 * (-1) ** q), g, (math.tau * r / n * 0.86, 9, 44), W.BLUE if i in (1, 13) else SHADE)
    for q in range(66):                                                    # and its fringe
        a = q / 66 * math.tau; o = at(math.sin(a), 0, math.cos(a))
        for j in range(2):
            w.part = "fringe"
            w.plate(hold(o * 806 + Y * (232 - 38 * j), 480, 1130), o, Y, (40 - 14 * j, 22, 32), W.BLUE if j else WOOD)
    P = [Y * y for y in range(-960, -470, 34)]                             # the stand, turned on a lathe
    wd = [(0, 210), (0.10, 150), (0.22, 62), (0.40, 118), (0.55, 60), (0.75, 92), (0.9, 70), (1, 150)]
    skin(w, B.Body(B.path(P), wd, wd, back=Z), len(P), 38, 26, lambda s, f, i, q: ("stand", W.BLUE if i % 5 == 2 else WOOD))
    for i in range(-19, 20):                                               # the table
        for j in range(-19, 20):
            x, z = i * 57 + 28 * (j % 2), j * 57
            if x * x + z * z > 470 ** 2 or x * x + z * z < 240 ** 2:
                continue
            w.part = "table"
            w.plate(at(x, -985, z), Y, X, (50, 24, 51), W.BLUE if (j + 40) % 5 == 0 else WOOD)
    for q in range(56):                                                    # a lace mat with a very long edge
        a = q / 56 * math.tau; o = at(math.sin(a), 0, math.cos(a))
        for j in range(4):
            w.part = "mat"
            w.plate(hold(o * (520 + 30 * j) - Y * (968 + 8 * j * j), 600, 1126), W.unit(Y + o * 0.3), o, (26 + 16 * (j % 2), 20, 28), SHADE)


def build(w):
    crane(w, at(600, -10, 360), at(-0.62, 0.76, -0.05), at(0.12, 0.22, 0.95), 0.74, True)
    crane(w, at(-560, 760, 330), at(0.35, 0.85, -0.2), at(-0.70, 0.30, 0.52), 0.55, True)
    lamp(w)
    B.first(w, "head", "snout", "feeler", "fly", "leg", "wing", "shade", "fringe", "stand", "table", "mat")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "fly": {"pos": at(420, -60, 1080).tolist(), "target": at(520, 40, 300).tolist(), "fov": 88},
    "under": {"pos": at(-300, -560, 960).tolist(), "target": at(60, 200, 60).tolist(), "fov": 112},
    "above": {"pos": at(760, 900, 380).tolist(), "target": at(0, 300, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tipula", "Mass"), ("Moth", "Charge"), ("Lacewing", "Time"), ("Midge", "Space"))]
HIVES = []
