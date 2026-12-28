"""A mother caecilian coiled round the core, with her young on her back eating her skin.

She grew it for them. It is fattier than her everyday one.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "caecilian"
SEED = 1234
NAME = "Help Yourselves"
DESCRIPTION = "She looks like a very large worm and is a relation of the frog. She has no legs and next to no eyes, and she lives in the ground where nobody has met her. When the eggs hatch she grows a new skin, a thick one, with butter in it, and the children climb on and eat it. It takes them about seven minutes. Three days later there is another. Come in over her nose, along her back past the nine of them, twice round, and down through the middle of the coil to where the core has been kept warm."
PARTS = {"nucleus": "Helterskelter", "membrane": "Sewers", "cytoplasm": ("Spore", "knot"), "sky": "Hearth"}
ORIGIN = {
    "maker": "a living caecilian in wet earth",
    "today": "a mother goes out and finds something to eat",
    "needs": "a mother who is what there is to eat",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MOTHER, YOUNG, EARTH = W.TEAMS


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


def coil(a):
    """Where she lies: a tilted nest, low in front of the core and high behind it."""
    t = a / (2 * math.tau); r = 800 - 120 * math.sin(math.pi * t); y = -505 + 300 * t - (250 + 90 * t) * math.cos(a)
    return at(r * math.sin(a), y, r * 0.86 * math.cos(a))


LIE = [coil(a) for a in np.linspace(0.75, 1.72 * math.tau, 60)] + [at(-800, 60, 190), at(-770, 330, 330), at(-590, 560, 400), at(-330, 650, 420), at(-120, 630, 430)]


def mother(w):
    P = curve([hold(p, 610, 985) for p in LIE], 600, 990, 30); n = len(P)
    r = [(0, 14), (0.08, 62), (0.3, 116), (0.75, 126), (0.93, 100), (1, 84)]; b = B.Body(B.path(P), r, r, back=Y)
    # her rings: one plain line in every five, and she is worn thin on top where they have been
    skin(w, b, n, 40, 9, lambda s, f, i, q: ("mother", W.BLUE if i % 5 == 4 else MOTHER))
    f = W.unit(P[-1] - P[-6]); c = P[-1] + f * 70; u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (100, 84, 150), 150, (32, 24, 32), MOTHER, keep=lambda d: d[2] > -0.45)
    for m in (-1, 1):
        w.part = "eye"                                                     # what there is of it
        w.plate(hold(c + s * m * 78 + u * 34 + f * 42, 470, 1130), W.unit(s * m + u * 0.4), f, (26, 26, 26), W.BLUE)
        w.part = "feeler"
        w.rod([hold(c + s * m * (66 + 16 * j) + u * 4 + f * (92 + 20 * j), 470, 1130) for j in range(4)], 22, 20, 24, W.BLUE)
        w.part = "mouth"
        w.rod([hold(c - u * (34 + 4 * abs(j - 3)) + s * m * (88 - 15 * j) + f * (30 + 21 * j), 470, 1130) for j in range(7)], 20, 22, 25, W.BLUE)
    return P, b


def young(w, P, b):
    """Nine of them, each lying across her and getting on with it."""
    n = len(P)
    for k in range(9):
        t = 0.30 + 0.072 * k; i = int(t * n); p = P[i]; g = W.unit(P[i + 2] - P[i - 2]); o = W.unit(at(0, 0.55, 0.55 if p @ Z > -300 else 1.0) - g * (at(0, 0.55, 0.55 if p @ Z > -300 else 1.0) @ g)); s = np.cross(o, g); m = 1 if k % 2 else -1
        pts = []
        for j in range(12):
            q = j / 11; e = -1.5 + 3.1 * q
            pts.append(p + (o * math.cos(e) + s * m * math.sin(e)) * (166 + 16 * math.sin(9 * q)) + g * (70 * math.sin(7 * q + k)))
        Q = curve([hold(x, 520, 1120) for x in pts], 500, 1125, 27)
        skin(w, B.Body(B.path(Q), [(0, 16), (0.3, 36), (0.8, 40), (1, 30)], [(0, 16), (0.3, 36), (0.8, 40), (1, 30)], back=o), len(Q), 27, 34, lambda s_, f_, i_, q_: ("young", W.BLUE if i_ % 4 == 3 else YOUNG))
        for j in range(8):                                                 # and what they have taken off
            a = 0.8 * j; w.part = "skin"
            w.plate(hold(p + (o * math.cos(a * 0.4 - 1) + s * math.sin(a * 0.4 - 1)) * (150 + 34 * (j % 3)) + g * (90 + 26 * j) * m, 480, 1126), W.unit(o + 0.6 * s * math.sin(j)), g, (32, 13, 38), YOUNG if j % 3 else W.BLUE)


def earth(w):
    """The chamber she dug, crumbs and all, and the end of a root."""
    for q, d in enumerate(W.fibonacci(2500)):
        x, y, z = d @ X, d @ Y, d @ Z
        if y > -0.52 + 0.10 * math.sin(3 * math.atan2(x, z)) and not (z < -0.35 and y < 0.62 + 0.12 * math.sin(7 * math.atan2(x, z))) or z < -0.90:
            continue
        w.part = "earth"
        w.plate(d * (1118 + 10 * math.sin(9 * x + 5 * y)), -d, W.unit(np.cross(d, X)), (60, 9, 56), W.BLUE if q % 9 == 0 else EARTH)
    for q in range(120):
        a = q * W.GOLDEN; h = -0.55 - 0.42 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.cos(a) * r, h, math.sin(a) * r); c = d * 1062; w.part = "crumb"
        for j in range(4):
            e = W.unit(at(math.sin(3 * j + q), math.cos(5 * j + q), math.sin(7 * j - q)))
            w.plate(c + e * 28, e, W.unit(np.cross(e, X + 0.1 * Y)), (38, 24, 38), EARTH if j else W.BLUE)


def build(w):
    P, b = mother(w)
    young(w, P, b)
    earth(w)
    B.first(w, "eye", "feeler", "mouth", "head", "young", "skin", "mother", "crumb", "earth")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "head": {"pos": at(-60, 620, 1120).tolist(), "target": at(-160, 380, 560).tolist(), "fov": 92},
    "young": {"pos": at(420, 60, 1120).tolist(), "target": at(120, -420, 500).tolist(), "fov": 104},
    "above": {"pos": at(0, 1100, 360).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Morel", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("VelvetWorm", "Mass"), ("Ant", "Charge"), ("Centipede", "Time"), ("Salamander", "Space"))]
HIVES = []
