"""The whole front of a very large catfish that lives under a dam, with the core in its mouth.

Everybody has a cousin who saw it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "damcatfish"
SEED = 1335
NAME = "As Big As a Car, He Said"
DESCRIPTION = "There's a dam, and it doesn't matter which one, and at the bottom of it there is a catfish. The divers went down to look at a gate, and they came straight back up, and they won't go down there again. As big as a car, he said. It opened its mouth. It's the same dam everywhere. It's always the divers, and it is always somebody's cousin who knows one of them, and it is always a car, although it used to be a calf. Nobody has got a photograph. The fish has heard about it too. It has been under there for sixty years, and it has never seen a diver."
SUBJECT = "The folk tale of the giant catfish at the bottom of the dam that frightened the divers."
PARTS = {"nucleus": "Shewonitatthefair", "membrane": "Nobodysawathing", "cytoplasm": ("Angling", "even"), "sky": "Culvert"}
ORIGIN = {
    "maker": "a living catfish of any size at all",
    "today": "a creature that gets bigger every time that somebody tells you about it",
    "needs": "a deep place under a wall that nobody wants to go and look at",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WHISKER, DAM, FISH = W.TEAMS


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


def face(w):
    for ring_ in range(12):                                                # a mouth as wide as that, and then all the rest of it
        t0 = ring_ / 11; a_, b_ = 470 + 520 * t0, 452 + 290 * t0; z = 330 - 30 * t0 - 190 * t0 ** 2.6; k = int(math.pi * (a_ + b_) / 46)
        for q in range(k):
            t = (q + 0.5 * (ring_ % 2)) / k * math.tau; x, y = a_ * math.cos(t), b_ * math.sin(t) + 40 * t0; p = at(x, y, z)
            if not 446 < np.linalg.norm(p) < 1120:
                continue
            n = W.unit(at(0.9 * math.cos(t) * t0, 0.9 * math.sin(t) * t0, 1.05 - 0.4 * t0)); g = at(-math.sin(t) * a_, math.cos(t) * b_, 0); g = W.unit(g - n * (g @ n)); lip = ring_ in (0, 1, 2)
            w.part = "lip" if lip else "face"
            w.plate(p, n, g, (36, 26 if lip else 11, math.pi * (a_ + b_) / k * 0.90), (WHISKER if ring_ == 1 else W.BLUE) if lip else W.BLUE if (q * 5 + ring_ * 3) % 13 == 0 else FISH)
    for i in range(3):                                                     # rows and rows of very small teeth, like sandpaper
        z = 250 - 44 * i; k = 62
        for q in range(k):
            t = (q + 0.5 * (i % 2)) / k * math.tau; o = at(math.cos(t), math.sin(t), 0); p = o * 452 + Z * z * 0.62; w.part = "tooth"
            w.plate(hold(p, 440, 1100), Z, o, (18, 20, 34), W.BLUE if q % 3 == 0 else WHISKER)
    for m in (-1, 1):
        c = at(m * 650, 480, 230); n = W.unit(at(m * 0.4, 0.45, 0.8)); a = W.unit(np.cross(Y, n)); b = np.cross(n, a)            # eyes much too small for it
        for r, C in ((0, W.BLUE), (30, W.BLUE), (60, WHISKER), (90, WHISKER)):
            k = max(1, int(math.tau * r / 30))
            for q in range(k):
                t = q / k * math.tau; w.part = "eye"
                w.plate(hold(c + n * (96 - 0.004 * r * r) + (a * math.cos(t) + b * math.sin(t)) * r, 474, 1130), W.unit(n + (a * math.cos(t) + b * math.sin(t)) * 0.006 * r), a, (28, 25, 28), C)
        for K, r in (((at(m * 500, 300, 330), at(m * 780, 330, 430), at(m * 960, 90, 380), at(m * 940, -260, 330), at(m * 800, -560, 330)), 40), ((at(m * 200, -500, 350), at(m * 330, -700, 440), at(m * 300, -880, 430), at(m * 170, -1000, 380)), 27), ((at(m * 380, -430, 350), at(m * 560, -600, 440), at(m * 640, -760, 400), at(m * 600, -900, 300)), 27)):
            P = curve(list(K), 520, 1125, 28); w.part = "whisker"
            w.rod(P, r, r, 28, lambda i, *_: W.BLUE if i % 5 == 4 else WHISKER, taper=lambda t: 1.35 - 0.8 * t)
        w.part = "nostril"
        for q in range(8):
            t = q / 8 * math.tau
            w.plate(hold(at(m * 200 + 32 * math.cos(t), 610 + 24 * math.sin(t), 290), 474, 1130), Z, at(-math.sin(t), math.cos(t), 0), (15, 26, 24), WHISKER)
        for j in range(9):                                                 # fins, out at the sides, holding still
            a0 = -0.75 + 0.085 * j; e = W.unit(at(m * math.cos(a0), math.sin(a0) * 0.9, 0.25 - 0.05 * j)); w.part = "fin"
            w.rod([hold(at(m * 720, -330 + 12 * j, -60) + e * (20 + 30 * i), 520, 1130) for i in range(11 - abs(j - 3) // 2)], 28, 16, 30, lambda i, *_: W.BLUE if i % 4 == 3 else FISH, normal=Z)


def dam(w):
    """The wall it lives under, going up out of sight, and a gate with somebody's torch left on it."""
    for i in range(-14, 15):
        for j in range(-4, 13):
            x, y = 74 * i + (37 if j % 2 else 0), 82 * j; z = -math.sqrt(max(0, 1000 ** 2 - x * x - y * y)); p = at(x, y, z)
            if x * x + y * y < 1000 ** 2 and np.linalg.norm(p) < 1115:
                w.part = "wall"
                w.plate(p, W.unit(at(-x * 0.4, -y * 0.4, -z)), X, (66, 12, 60), W.BLUE if (i * 3 + j * 7) % 10 == 0 else DAM)
    for q in range(46):                                                    # rocks, and a bicycle
        a = q * W.GOLDEN; r = 200 + 640 * math.sqrt((q * 0.7549) % 1); c = at(r * math.cos(a), -900 + 0.00012 * r * r, r * math.sin(a) - 140); k = 0.7 + 0.5 * ((q * 0.5698) % 1); w.part = "rock"
        if 740 < np.linalg.norm(c) < 1050:
            ball(w, c, (X, Y, Z), (58 * k, 38 * k, 52 * k), 14, (38, 13, 38), lambda i, d: W.BLUE if i % 5 == 0 else DAM)
    for m, r in ((-1, 74), (1, 74)):
        for q in range(16):
            t = q / 16 * math.tau; w.part = "bicycle"
            w.plate(hold(at(430 + m * 105 + r * math.cos(t), -800 + r * math.sin(t), 420), 474, 1130), at(math.cos(t), math.sin(t), 0), at(-math.sin(t), math.cos(t), 0), (15, 13, 27), WHISKER)


def build(w):
    face(w)
    dam(w)
    B.first(w, "eye", "nostril", "whisker", "lip", "tooth", "bicycle", "face", "fin", "wall", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "eye": {"pos": at(-420, 560, 1080).tolist(), "target": at(-620, 440, 200).tolist(), "fov": 80},
    "bicycle": {"pos": at(620, -520, 1060).tolist(), "target": at(420, -760, 380).tolist(), "fov": 80},
    "behind": {"pos": at(-300, 520, -960).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Salamander", "Mass"), ("Minnow", "Time"), ("Caddis", "Charge"), ("Crayfish", "Space"))]
HIVES = []
