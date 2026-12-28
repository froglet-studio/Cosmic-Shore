"""A click beetle getting up, in five places at once, over the core.

It has very short legs and it fell on its back. This has been thought of.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "clickbeetle"
SEED = 1233
NAME = "It Can Manage, Thank You"
DESCRIPTION = "If a beetle with short legs lands on its back it can wave them about for as long as it likes. This one has a peg on its chest and a notch for the peg to go in. It arches its back, and leans on the peg until something has to give, and there is a click, and it is thirty times its own height up in the air, going round. If it comes down on its back again it does it again. Come in at the left where it is lying, follow it up and over the top of the core, once round with it each time, and land beside it on its feet."
PARTS = {"nucleus": "Holdstillsir", "membrane": "Thirdonedown", "cytoplasm": ("Antsforsupper", "even"), "sky": "Andthenthemouse"}
ORIGIN = {
    "maker": "a living click beetle on a woodland path",
    "today": "a creature that has fallen over waits to be helped",
    "needs": "a creature that puts itself back on its feet with a bang",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, CHEST, WING = W.TEAMS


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


def beetle(w, c, f, u, k, bend, kick):
    """`f` is the way it points and `u` the way its back faces. `bend` is how far it is folded at the hinge."""
    F = W.unit(f); V = W.unit(u - F * (u @ F)); S = np.cross(V, F)
    on = lambda s, v, q: c + (S * s + V * v + F * q) * k
    ca, sa = math.cos(bend), math.sin(bend); F2 = F * ca + V * sa; V2 = V * ca - F * sa
    ln = lambda a, b, fr, up, z0: [c + (up * h + fr * z) * k for h, z in ((0, a), (0, (2 * a + b) / 3), (0, (a + 2 * b) / 3), (0, b))]
    P = curve(ln(-330, 0, F, V, 0), 466, 1115, 30)
    r = [(0, 20 * k), (0.25, 74 * k), (0.7, 108 * k), (1, 104 * k)]; h = [(0, 16 * k), (0.25, 50 * k), (0.7, 70 * k), (1, 66 * k)]
    skin(w, B.Body(B.path(P), r, h, back=V), len(P), 32, 26, lambda s, q, i, j: ("wing case", LEAF if abs(q) > 1.75 else W.BLUE if abs(q) < 0.22 or i % 5 == 4 else WING))
    P = curve(ln(26, 190, F2, V2, 0), 466, 1115, 28)
    r = [(0, 104 * k), (0.6, 108 * k), (1, 64 * k)]; h = [(0, 66 * k), (0.6, 68 * k), (1, 42 * k)]
    skin(w, B.Body(B.path(P), r, h, back=V2), len(P), 32, 28, lambda s, q, i, j: ("shield", LEAF if abs(q) > 1.75 else W.BLUE if i % 4 == 3 else WING))
    hd = c + F2 * 226 * k; w.part = "head"
    ball(w, hd, (S, V2, F2), (52 * k, 36 * k, 42 * k), int(26 * k) + 8, (27, 22, 27), CHEST, keep=lambda d: 460 < np.linalg.norm(hd) < 1125)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(hd + (S * m * 60 + F2 * 12) * k, 466, 1130), S * m, F2, (26 * k + 6, 24, 26 * k + 6), W.BLUE)
        w.part = "feeler"
        w.rod([hold(hd + (F2 * (46 + 30 * j) + S * m * (34 + 26 * j) + V2 * 5 * j) * k, 466, 1130) for j in range(6)], 20, 18, 25 * k + 5, lambda j, *_: W.BLUE if j == 5 else CHEST)
        for q, z in enumerate((110, -50, -150)):
            Q = [on(m * 80, -56, z), on(m * (130 + 20 * kick), -84, z + 20), on(m * (172 + 34 * kick), -110 + 20 * kick, z + 30 - 30 * q), on(m * (200 + 50 * kick), -150 + 50 * kick, z + 30 - 60 * q)]
            w.part = "leg"
            w.rod(curve(Q, 466, 1125, 30), 25, 22, 27, CHEST)
    if bend > 0.05:                                                        # the peg, out of its notch
        w.part = "peg"
        w.rod([hold(c + (F * (20 - 24 * j) - V * (64 - 3 * j)) * k, 466, 1130) for j in range(3)], 30, 28, 24, LEAF)


ARC = ((-76, 800, 0, 0.55, 0), (-40, 850, 1, 0.10, 1), (0, 860, 2, 0.0, 1), (40, 850, 3, 0.0, 1), (76, 800, 4, 0.0, 0))


def jump(w):
    """Five moments of one jump. It starts on its back and ends on its feet, having gone once round and a half."""
    for i, (a, r, turn, bend, kick) in enumerate(ARC):
        t = math.radians(a); c = at(-r * math.sin(t) * -1, r * math.cos(t), 240)
        roll = math.pi - turn * 0.75 * math.pi
        f = at(math.cos(roll), math.sin(roll) * 0.96, 0.28); u = at(-math.sin(roll), math.cos(roll), 0.10)
        beetle(w, hold(c, 640, 900), f, u, 0.86, bend, kick)
    N = [at(r * math.sin(math.radians(a)), r * math.cos(math.radians(a)), 240) for a, r, *_ in ARC]
    Q = curve(N, 560, 1000, 40)
    for j, p in enumerate(Q[:-1]):                                         # and the line it took
        w.part = "line"
        w.plate(p - Z * 190, Z, W.unit(Q[j + 1] - p), (22, 20, 27), W.BLUE if j % 2 else LEAF)


def click(w):
    """The bang, where it left from."""
    c = at(-640, 130, 240); c = N0(c)
    for q in range(16):
        a = q / 16 * math.tau; g = X * math.cos(a) + Y * math.sin(a)
        for j in range(3 + q % 2):
            w.part = "bang"
            w.plate(hold(c - Z * 60 + g * (190 + 40 * j), 480, 1125), Z, g, (30 - 6 * j, 24, 36), W.BLUE if j == 0 else CHEST)


def N0(c):
    a, r = ARC[0][:2]
    return at(r * math.sin(math.radians(a)), r * math.cos(math.radians(a)), 240)


def path(w):
    """Dead leaves."""
    for q in range(150):
        a = q * W.GOLDEN; r = 0.86 * math.sqrt((q * 0.7549) % 1); d = at(math.cos(a) * r, -math.sqrt(1 - r * r), math.sin(a) * r); c = d * (1060 - 60 * ((q * 0.5698) % 1))
        n = W.unit(-d + 0.35 * at(math.sin(3 * q), 0, math.cos(2 * q))); g = W.unit(np.cross(n, at(math.cos(q), 0.1, math.sin(q)))); s = np.cross(n, g)
        for j in range(5):
            h = (24, 54, 66, 48, 20)[j]
            for m in (-1, 1):
                p = c + g * (j - 2) * 38 + s * m * h * 0.55
                if np.linalg.norm(p) < 1126:
                    w.part = "litter"
                    w.plate(p, W.unit(n + s * m * 0.35), g, (h, 18, 35), W.BLUE if q % 6 == 0 else CHEST if q % 3 == 1 else LEAF)


def build(w):
    jump(w)
    click(w)
    path(w)
    B.first(w, "eye", "head", "peg", "shield", "wing case", "feeler", "leg", "bang", "line", "litter")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "top": {"pos": at(60, 760, 1080).tolist(), "target": at(20, 700, 240).tolist(), "fov": 96},
    "start": {"pos": at(-700, -60, 1000).tolist(), "target": at(-520, 240, 200).tolist(), "fov": 92},
    "below": {"pos": at(260, -760, 820).tolist(), "target": at(0, 260, 60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "OakSprig", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Ant", "Charge"), ("Centipede", "Time"), ("Mouse", "Space"))]
HIVES = []
