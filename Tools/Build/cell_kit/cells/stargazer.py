"""Looking straight down on a stargazer, and all that's out of the sand is its face.

It has been looking up for so long.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "stargazer"
SEED = 1343
NAME = "It Isn't Really Looking at the Stars"
DESCRIPTION = "It is the only fish with its face on top. It wriggles itself backwards into the sand till there's nothing left out but the eyes and the mouth, both pointing straight up, and somebody saw one lying there gazing at the sky and gave it a beautiful name. It's waiting for somebody to swim over. It has a bit of its lip that looks like a worm, and it wags that. If you tread on it there are two poisonous spines, and if that isn't enough it can give you an electric shock out of its eyes, and it doesn't smile, it has just got that sort of mouth. The stars are very nice. It has never mentioned them."
SUBJECT = "A stargazer fish, Uranoscopus, buried in the sand with only its upturned eyes and mouth showing."
PARTS = {"nucleus": "Submarine", "membrane": "Mudflat", "cytoplasm": ("Seabed", "even"), "sky": "Nothingbutagull"}
ORIGIN = {
    "maker": "living stargazers, with only their faces showing",
    "today": "a creature that lives under the ground with its face out",
    "needs": "a ground with somebody in it, that you see only when you are over it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LIP, SAND, SKIN = W.TEAMS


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


def mouth(w):
    for ring_ in range(3):                                                 # lips, with a fringe to keep the sand out
        r = 500 + 40 * ring_; k = int(math.tau * r / 46)
        for q in range(k):
            t = (q + 0.5 * (ring_ % 2)) / k * math.tau; o = at(math.cos(t), math.sin(t) * 0.94, 0); w.part = "lip"
            w.plate(hold(o * r + Z * (150 + 34 * math.sin(math.pi * (ring_ + 0.5) / 3) + 46 * math.sin(t)), 474, 1130), W.unit(Z + o * 0.6 * (ring_ - 1)), at(-math.sin(t), math.cos(t), 0), (36, 28, 41), W.BLUE if q % 9 == 0 else LIP)
    for q in range(46):
        t = q / 46 * math.tau; o = at(math.cos(t), math.sin(t) * 0.94, 0); w.part = "fringe"
        for h in range(3):
            w.plate(hold(o * (478 - 9 * h) + Z * (206 + 27 * h + 46 * math.sin(t)), 446, 1130), o, Z, (19 - 4 * h, 17, 25), W.BLUE if h == 2 else SAND)
    for i in range(12):                                                    # and the worm
        a = 0.30 * i; w.part = "worm"
        w.rod([hold(at(24 * j - 12 + 26 * math.sin(a), -478 + 10 * math.cos(a), 240 + 21 * i), 446, 1130) for j in range(2)], 32 - i, 32 - i, 22, W.BLUE if i % 4 == 3 else LIP)


def head(w):
    """A square flat face like a garden slab, that gets lower and lower until it is the sand."""
    for i in range(-17, 18):
        for j in range(-17, 18):
            x, y = 62 * i + (31 if j % 2 else 0), 60 * j; r = math.hypot(x, y); e = max(abs(x) * 0.96, abs(y + 60) * 0.92); w.part = "head"
            if r < 640 or e > 800 or abs(x) + abs(y + 60) > 1330 or min(math.hypot(x - m * 330, y - 690) for m in (-1, 1)) < 112:
                continue
            p = at(x, y, 120 - 0.00022 * max(0, e - 500) ** 2)
            if np.linalg.norm(p) < 1125:
                w.plate(p, W.unit(at(0.0005 * x, 0.0005 * y, 1)), X, (52, 22, 54), W.BLUE if (i * 5 + j * 3) % 11 == 0 else SAND if (i * i + 3 * j) % 7 == 0 else SKIN)
    for m in (-1, 1):
        c = at(m * 330, 690, 150)
        for r, z, C in ((0, 96, W.BLUE), (30, 90, W.BLUE), (60, 66, LIP), (90, 34, LIP), (108, 0, SAND)):
            k = max(1, int(math.tau * r / 31))
            for q in range(k):
                t = q / k * math.tau; o = at(math.cos(t), math.sin(t), 0); w.part = "eye"
                w.plate(hold(c + o * r + Z * z, 474, 1140), W.unit(Z + o * r / 90), Y if r == 0 else at(-math.sin(t), math.cos(t), 0), (28, 24, 28), C)
        for i in range(8):                                                 # the spines, one behind each cheek
            w.part = "spine"
            w.rod([hold(at(m * (790 + 21 * i), 380 + 19 * i, 150 + 21 * i + 13 * j), 474, 1140) for j in range(2)], 40 - 4 * i, 30, 24, W.BLUE if i > 5 else LIP)


def sand(w):
    for ring_ in range(9):
        r = 760 + 47 * ring_; k = int(math.tau * r / 62)
        for q in range(k):
            t = (q + 0.5 * (ring_ % 2)) / k * math.tau; x, y = r * math.cos(t), r * math.sin(t); e = max(abs(x) * 0.96, abs(y + 60) * 0.92); p = at(x, y, -30 + 26 * math.cos(ring_ * 1.55 + 0.6 * math.sin(3 * t))); w.part = "sand"
            if (e > 770 or abs(x) + abs(y + 60) > 1300) and np.linalg.norm(p) < 1125:
                w.plate(p, W.unit(Z + at(math.cos(t), math.sin(t), 0) * 0.4 * math.sin(ring_ * 1.55)), at(-math.sin(t), math.cos(t), 0), (40, 15, math.tau * r / k * 0.9), W.BLUE if ring_ % 3 == 2 else SAND)
    for q in range(7):                                                     # little fish, coming over to see
        t = 1.0 + 0.66 * q; c = at(math.cos(t) * (560 + 60 * (q % 3)), math.sin(t) * (560 + 60 * (q % 3)), 560 + 45 * (q % 2)); g = at(-math.cos(t + 0.5), -math.sin(t + 0.5), 0); s = np.cross(Z, g)
        for i in range(8):
            hw = [0, 1, 1, 1, 1, 0, 0, 1][i]
            for j in range(-hw, hw + 1):
                w.part = "fish"; w.plate(hold(c - g * 24 * i + s * 23 * j * (1.3 if i == 7 else 1), 474, 1130), Z, g, (21, 26, 22), W.BLUE if i in (1, 4) else SKIN if q % 2 else LIP)


def build(w):
    mouth(w)
    head(w)
    sand(w)
    B.first(w, "eye", "worm", "fringe", "lip", "spine", "fish", "head", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "eyes": {"pos": at(-300, 900, 640).tolist(), "target": at(-260, 640, 150).tolist(), "fov": 84},
    "worm": {"pos": at(420, -760, 700).tolist(), "target": at(0, -420, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Coral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Isopod", "Space"))]
HIVES = []
