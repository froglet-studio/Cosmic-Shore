"""An abalone upside down with its shell open like a bowl, and the core is the animal.

It's ordinary on the outside.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "abalone"
SEED = 1345
NAME = "You Would Never Have Known"
DESCRIPTION = "On the outside it looks like something that somebody has trodden on. It is brown and it's got weed on it and it holds on to its rock, and that's all it does, and the harder you pull the harder it holds. There is a row of holes along one side for the breath to go out of, and when it needs a new one at the front it fills in an old one at the back. And the whole of the inside, that it never shows to anybody, that it can't see itself, because it's in the way, is green and pink and silver and blue, all moving. It has been doing it a bit at a time for thirty years. It never said."
SUBJECT = "An abalone, an ear shell or ormer, upside down, with mother of pearl inside and a row of breathing holes."
PARTS = {"nucleus": "Nowtherace", "membrane": "Starfish", "cytoplasm": ("Tideline", "even"), "sky": "Stillgoing"}
ORIGIN = {
    "maker": "living abalone, on rocks with weed to eat",
    "today": "a creature that fills in an old door whenever it makes a new one",
    "needs": "a wall that is dull on one side and shining on the other",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GREEN, PINK, CRUST = W.TEAMS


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


def bowl(t, r, back=0.0):
    """The inside of an ear: t is round it, r is how far out, 0 to 1, about a middle that is off to one side."""
    a, b = 1010 * r + back, 850 * r + back; x, y = a * math.cos(t), b * math.sin(t); x -= 150 * (1 - r) * r
    z = -500 + 600 * r ** 3; c, s = math.cos(0.5), math.sin(0.5); return at(c * x - s * y, s * x + c * y, z - back * 0.6)


def shell(w):
    for ring_ in range(13):
        r = 0.30 + 0.70 * (ring_ + 0.5) / 13; k = int(math.tau * 860 * r / 53)
        for q in range(k):
            t = (q + 0.5 * (ring_ % 2)) / k * math.tau; p = bowl(t, r); e = 1e-2; u = W.unit(bowl(t + e, r) - bowl(t - e, r)); v = W.unit(bowl(t, r + e) - bowl(t, r - e)); n = np.cross(u, v); n = n if n @ Z > 0 else -n; hole = ring_ in (10, 11) and 0.2 < t < 2.6 and int(t / 0.24) % 2 == 0
            if hole or not 480 < np.linalg.norm(p) < 1120:
                continue
            sheen = math.sin(11 * r + 1.5 * math.sin(t * 2 + 0.6) + t); w.part = "pearl"
            w.plate(p, n, u, (52, 17, math.tau * 860 * r / k * 0.9), PINK if sheen > 0.1 else W.BLUE if sheen > -0.12 else GREEN)
    for q in range(5):                                                     # the breathing holes, each with a rim
        t = 0.36 + 0.48 * q; c = bowl(t, 0.875); e = 1e-2; u = W.unit(bowl(t + e, 0.875) - bowl(t - e, 0.875)); v = W.unit(bowl(t, 0.885) - bowl(t, 0.865))
        for h in range(9):
            a = h / 9 * math.tau; w.part = "rim"; p = c + (u * math.cos(a) + v * math.sin(a)) * 66 + Z * 16
            if np.linalg.norm(p) < 1125:
                w.plate(p, W.unit(u * math.cos(a) + v * math.sin(a) + Z), -u * math.sin(a) + v * math.cos(a), (23, 21, 41), W.BLUE if h % 3 == 0 else CRUST)
        for i in range(6):
            p = c - Z * 40 + W.unit(at(c @ X, c @ Y, 0)) * 26 * i + Y * 14 * i; w.part = "breath"
            if np.linalg.norm(p) < 1120:
                ball(w, p + Z * (120 + 60 * i), (X, Y, Z), (14 + 3 * i,) * 3, 5, (17, 17, 17), lambda i_, d: GREEN)
    for ring_ in range(9):                                                 # what everybody sees
        r = 0.36 + 0.64 * (ring_ + 0.5) / 9; k = int(math.tau * 900 * r / 78)
        for q in range(k):
            t = (q + 0.5 * (ring_ % 2)) / k * math.tau; p = bowl(t, r, 62 + 16 * math.sin(q * 2.4 + ring_)); u = W.unit(bowl(t + 0.01, r) - bowl(t - 0.01, r)); v = W.unit(bowl(t, r + 0.01) - bowl(t, r - 0.01)); w.part = "crust"
            if 480 < np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(np.cross(u, v)), u, (64, 21, 66), W.BLUE if (q + 2 * ring_) % 7 == 0 else CRUST)


def animal(w):
    """The foot round the core, with its frill of feelers."""
    for ring_ in range(2):
        r = 456 + 44 * ring_; k = int(math.tau * r / 50)
        for q in range(k):
            t = q / k * math.tau; o = at(math.cos(t), math.sin(t), 0); w.part = "foot"
            w.plate(hold(o * (r + 10 * math.sin(9 * t)) + Z * (110 - 44 * ring_ + 14 * math.sin(9 * t)), 446, 1130), W.unit(Z + o * (0.3 + 0.4 * ring_)), at(-math.sin(t), math.cos(t), 0), (39, 24, 45), W.BLUE if q % 6 == 0 else CRUST)
    for q in range(38):
        t = q / 38 * math.tau; o = at(math.cos(t), math.sin(t), 0); L = 5 + q % 3; w.part = "frill"
        w.rod([hold(o * (530 + 20 * i) + Z * (74 + 24 * i + 1.2 * i * i) + at(-math.sin(t), math.cos(t), 0) * 9 * math.sin(q + 0.8 * i), 474, 1130) for i in range(L)], 18, 16, 24, lambda i, *_, L=L: W.BLUE if i == L - 1 else CRUST, taper=lambda t: 1.2 - 0.5 * t)
    for m in (-1, 1):                                                      # two eyes on two stalks
        w.part = "eye"; g = W.unit(at(-0.75 + 0.34 * m, -0.75 - 0.34 * m, 0.8))
        w.rod([hold(g * (540 + 24 * i) + Z * 40, 474, 1130) for i in range(6)], 34, 32, 24, lambda i, *_: W.BLUE if i == 5 else CRUST)
    for q in range(9):                                                     # weed on the rim
        t = 3.2 + 0.30 * q; c = bowl(t, 1.0); L = 9 + 3 * (q % 3); w.part = "weed"
        Q = [c + Z * (24 + 29 * i) + at(12 * math.sin(0.8 * i + q), 9 * math.cos(0.7 * i + q), 0) for i in range(L)]; Q = [v for v in Q if 480 < np.linalg.norm(v) < 1125]
        if len(Q) > 2:
            w.rod(Q, 30, 13, 28, lambda i, *_: W.BLUE if i % 4 == 3 else GREEN)


def build(w):
    animal(w)
    shell(w)
    B.first(w, "eye", "frill", "foot", "rim", "breath", "weed", "pearl", "crust")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "holes": {"pos": at(-260, 760, 820).tolist(), "target": at(-120, 640, 0).tolist(), "fov": 88},
    "inside": {"pos": at(620, -360, 760).tolist(), "target": at(-360, 120, -160).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.45},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Squid", "Space"))]
HIVES = []
