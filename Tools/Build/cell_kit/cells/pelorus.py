"""A dolphin that came to meet every ship, going round the core with one behind it.

He did it for twenty-four years.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pelorus"
SEED = 1355
NAME = "They Always Waited for Him"
DESCRIPTION = "It is a nasty bit of water, with rocks in, and a tide that goes the wrong way. He used to come out as soon as he heard an engine. He'd rub himself along the side first, and then he'd go in front, for about five miles, and then he'd go home. If two ships came he went with the faster one. If it was dark they waited for him. People came from England to look at him. Once somebody on a ship shot at him with a rifle, and the passengers very nearly put that person over the side, and there was a law made that week. He went on meeting all the other ships. But he never met that one again, and it hit a rock, and it sank."
SUBJECT = "Pelorus Jack, a Risso dolphin that escorted ships through French Pass in New Zealand from 1888 to 1912."
PARTS = {"nucleus": "Lightship", "membrane": "Shipanddolphins", "cytoplasm": ("Moorings", "streams"), "sky": "Tallships"}
ORIGIN = {
    "maker": "a living dolphin with a job, and ships",
    "today": "a creature that shows you the way through and then goes home",
    "needs": "a dangerous piece of water with a guide in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, SHIP, DOLPHIN = W.TEAMS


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


def ring_at(d, r, z):
    a = math.radians(d); return at(r * math.cos(a), r * math.sin(a), z)


def dolphin(w):
    P = [ring_at(92 - 6.2 * i, 690 + 60 * math.sin(math.pi * i / 19), 190 - 4 * i) for i in range(20)]; P = W.resample(np.array(P), 28); n = len(P); g0 = W.unit(P[0] - P[2])
    W_ = [(0, 74), (0.10, 122), (0.30, 158), (0.50, 146), (0.75, 84), (1, 30)]; o_ = lambda v: W.unit(at(v @ X, v @ Y, 0))
    b = B.Body(B.path(P), W_, W_, back=o_(P[n // 2])); skin(w, b, n, 34, 15, lambda t, f, i, q: ("dolphin", W.BLUE if (i % 8 == 7) or (abs(f) > 2.0 and (i + q) % 4 == 0) else DOLPHIN))
    for i in range(7):                                                     # a short blunt nose: he was a Risso's
        for q in range(7):
            r = 66 - 6 * i; t = q / 7 * math.tau; e = o_(P[0]) * math.cos(t) + Z * math.sin(t); w.part = "nose"
            w.plate(hold(P[0] + g0 * (18 + 21 * i) - o_(P[0]) * 14 + e * r, 474, 1130), W.unit(e + g0 * 0.4), g0, (math.tau * r / 7 * 0.88, 22, 20), W.BLUE if i == 3 else DOLPHIN)
    for m in (-1, 1):
        w.part = "eye"; w.plate(hold(b.at(0.13, m * 1.55, 16), 474, 1130), Z * m, g0, (26, 24, 26), SEA)
        for j in range(4):
            q0 = b.at(0.30 + 0.035 * j, m * 2.2, 12); d = W.unit(-o_(q0) * 0.9 + Z * m * 0.5 + (P[8] - P[6]) / 60 * 0.5); w.part = "fin"
            w.rod([hold(q0 + d * (10 + 26 * i), 474, 1130) for i in range(6 - j)], 27, 15, 25, lambda i, *_: W.BLUE if i > 3 else DOLPHIN)
        G = W.unit(P[-1] - P[-3])
        for j in range(4):
            d = W.unit(G * (0.75 - 0.10 * j) + Z * m); w.part = "fluke"
            w.rod([hold(P[-1] + G * (18 + 20 * j) + d * 24 * i, 474, 1130) for i in range(7 - j)], 23, 15, 23, lambda i, *_: W.BLUE if i > 4 else DOLPHIN)
    for j in range(5):
        q0 = b.at(0.42 + 0.03 * j, 0, 10); d = W.unit(o_(q0) + (P[n // 2 + 2] - P[n // 2]) / 56 * 0.7); w.part = "fin"
        w.rod([hold(q0 + d * (8 + 24 * i), 474, 1130) for i in range(6 - j)], 25, 15, 23, lambda i, *_: W.BLUE if i > 3 else DOLPHIN)


def ship(w):
    """A small steamer, with everybody up at the front looking over."""
    def f(d, h, s): return ring_at(d, 905 - h, 30 + s)
    for i in range(27):
        d = 266 - 4.0 * i; hw = 150 * math.sin(math.pi * min(1, max(0.03, (i + 0.8) / 27)) ** 0.8) ** 0.6; g = W.unit(f(d + 1, 0, 0) - f(d - 1, 0, 0)); u = W.unit(-f(d, 0, 0) + Z * 30)
        for m in (-1, 1):
            for h in range(5):
                w.part = "hull"; w.plate(hold(f(d, -70 + 34 * h, m * hw * (0.55 + 0.11 * h)), 474, 1125), W.unit(Z * m - u * 0.25), g, (31, 17, 58), W.BLUE if h == 3 else SHIP if h < 3 else SEA)
        for j in range(-2, 3):
            w.part = "deck"; w.plate(hold(f(d, 76, j * hw * 0.38), 474, 1125), u, g, (hw * 0.36, 14, 58), W.BLUE if j == 0 and i % 2 else SHIP)
        if 8 < i < 19:                                                     # cabins
            for m in (-1, 1):
                for h in range(3):
                    w.part = "cabin"; w.plate(hold(f(d, 98 + 32 * h, m * 58), 474, 1125), Z * m, g, (29, 15, 54), W.BLUE if h == 1 and i % 2 else SEA)
            w.part = "cabin"; w.plate(hold(f(d, 200, 0), 474, 1125), u, g, (128, 15, 56), W.BLUE if i in (9, 18) else SHIP)
    for h in range(7):                                                     # a funnel
        for q in range(9):
            t = q / 9 * math.tau; d = 213; g = W.unit(f(d + 1, 0, 0) - f(d - 1, 0, 0)); e = g * math.cos(t) + Z * math.sin(t); w.part = "funnel"
            w.plate(hold(f(d, 224 + 27 * h, 0) + e * 46, 474, 1125), e, W.unit(-f(d, 0, 0)), (29, 15, 25), W.BLUE if h == 4 else SEA if h == 5 else SHIP)
    for d, L in ((246, 9), (186, 9)):
        w.part = "mast"; w.rod([hold(f(d, 92 + 29 * i, 0), 474, 1125) for i in range(L)], 20, 20, 28, lambda i, *_: W.BLUE if i % 4 == 3 else SHIP)
    for q in range(8):
        d = 164 + 3.0 * q; v = f(d, 96, (-1 if q % 2 else 1) * 34); u = W.unit(-f(d, 0, 0)); w.part = "people"
        for h in range(3):
            w.plate(hold(v + u * 21 * h, 474, 1125), Z, u, (22 if h < 2 else 17, 21, 19), SEA if h == 1 else W.BLUE if h == 0 else DOLPHIN)


def sea(w):
    for i in range(94):                                                    # the sea is the hoop they are going round
        t = i / 94 * math.tau; o = at(math.cos(t), math.sin(t), 0); g = at(-math.sin(t), math.cos(t), 0)
        for j in range(-4, 5):
            p = o * (1000 + 20 * math.sin(9 * t + 0.8 * j) - 0.00012 * (74 * j) ** 2) + Z * (74 * j + 20); w.part = "sea"
            if np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(o - g * 0.18 * math.cos(9 * t + 0.8 * j)), g, (64, 14, 59), W.BLUE if (i + 2 * j) % 6 == 0 else SEA)
    for q in range(6):                                                     # and these are what he was for
        d = 322 + 21 * (q % 3) + 6 * q; c = ring_at(d, 985, -190 if q % 2 else 230); u = W.unit(-c + Z * (c @ Z))
        for h in range(5):
            r = 66 - 12 * h
            for k in range(6):
                t = k / 6 * math.tau + h; e = Z * math.cos(t) + np.cross(u, Z) * math.sin(t); w.part = "rock"
                v = c + u * 33 * h + e * r
                if 480 < np.linalg.norm(v) < 1125:
                    w.plate(v, W.unit(e + u * 0.5), u, (r * 0.95, 22, 37), W.BLUE if h == 4 else SHIP)


def build(w):
    dolphin(w)
    ship(w)
    sea(w)
    B.first(w, "eye", "nose", "fin", "fluke", "dolphin", "people", "mast", "funnel", "cabin", "deck", "hull", "rock", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "dolphin": {"pos": at(420, 820, 860).tolist(), "target": at(420, 480, 120).tolist(), "fov": 80},
    "ship": {"pos": at(-820, 60, 860).tolist(), "target": at(-740, -320, 20).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.45},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squid", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Tern", "Space"))]
HIVES = []
