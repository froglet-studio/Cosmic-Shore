"""A leaf insect hanging from a twig over the core, being a leaf.

Some of the others are leaves.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "leafinsect"
SEED = 1239
NAME = "Everybody Sway"
DESCRIPTION = "She has veins, and a brown edge, and a bite out of one side that nobody took. Her legs are leaves as well, smaller ones. When the wind blows she rocks from side to side with the rest of the bush, and when it stops she goes on for a little while so as not to be the first. She does it so well that the others sometimes try to eat her. Come in along the twig, down over her back between the veins, under the core, and up through the real leaves, and see if you can say when you got to them."
PARTS = {"nucleus": "Anthill", "membrane": "Riceterraces", "cytoplasm": ("Nibbling", "even"), "sky": "Glasshouse"}
ORIGIN = {
    "maker": "a living leaf insect in a bush",
    "today": "a creature hides behind a leaf",
    "needs": "a creature that has done away with the leaf",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, TWIG, INSECT = W.TEAMS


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


def blade(w, tag, o, g, n_, L, wide, dom, rows=None, cup=0.18, vein=True):
    """A leaf from `o` along `g`, facing `n_`: a bright rib down the middle and veins that run out to the edge."""
    g = W.unit(g); n_ = W.unit(n_ - g * (n_ @ g)); s = np.cross(n_, g); m = max(4, int(L / 38))
    for j in range(m):
        t = (j + 0.5) / m; wd = wide * math.sin(math.pi * min(1, 0.10 + 0.90 * t)) ** 0.75 if t > 0.0 else 0; k = max(1, int(wd / 48))
        for h in (-1, 1):
            for q in range(k):
                x = (q + 0.5) / k * wd; p = o + g * L * t + s * h * (x + 9) + n_ * (-cup * x * x / max(wide, 1)) - g * 0.0
                if not 440 < np.linalg.norm(p) < 1126:
                    continue
                w.part = tag
                w.plate(p, W.unit(n_ + s * h * 2 * cup * x / wide), W.unit(g + s * h * 0.28), (wd / k * 0.86, 24, 33), W.BLUE if vein and (j + q) % 8 == 0 or q == k - 1 and j % 2 else dom)
        w.part = tag
        p = o + g * L * t + n_ * 16
        if 440 < np.linalg.norm(p) < 1126:
            w.plate(p, n_, g, (17, 17, 34), W.BLUE)


def insect(w):
    """Back to you, head up, holding on to the twig, and as flat as she can go."""
    N = W.unit(at(0.10, 0.10, 1)); c = at(-60, 0, 560)
    o = at(0, 640, 470)
    # her body is a leaf, open in the middle where the core comes through
    n = 25
    for j in range(n):
        t = (j + 0.5) / n; y = 560 - 1230 * t; wd = 470 * math.sin(math.pi * (0.06 + 0.90 * t)) ** 0.8 * (0.80 + 0.30 * t); k = max(3, int(wd / 47))
        for h in (-1, 1):
            for q in range(k):
                x = h * (q + 0.5) / k * wd
                if x * x + (y * 0.98) ** 2 < 340 ** 2 or h > 0 and (x - 500) ** 2 + (y + 300) ** 2 < 150 ** 2:   # and the bite
                    continue
                z = 420 - 0.00075 * x * x + 60 * math.sin(math.pi * t); p = at(x, y, z); r = np.linalg.norm(p); p = p if r > 520 else p * 520 / r
                w.part = "body"
                w.plate(p, W.unit(N + X * x / 900), W.unit(-Y + X * h * 0.42), (wd / k * 0.86, 30, 42), W.BLUE if (j - q) % 7 == 0 or q == k - 1 else INSECT)
    hd = at(0, 690, 470); w.part = "head"
    ball(w, hd, (X, Y, Z), (92, 104, 74), 120, (29, 24, 29), INSECT)
    for m in (-1, 1):
        n_ = W.unit(at(m, 0.35, 0.45)); w.part = "eye"
        w.plate(hd + n_ * 104, n_, Y, (46, 34, 46), W.BLUE)
        w.part = "feeler"
        w.rod(curve([hd + at(m * 40, 100, 40), hd + at(m * 110, 200, 90), hd + at(m * 230, 250, 110)], 480, 1130, 26), 20, 20, 25, W.BLUE)
        for (a, b, e, L1, L2, wd) in ((at(m * 110, 590, 480), at(m * 410, 760, 480), at(m * 300, 960, 400), 330, 220, 104), (at(m * 190, 420, 500), at(m * 640, 450, 470), at(m * 790, 720, 260), 440, 330, 118), (at(m * 250, 250, 510), at(m * 720, 70, 470), at(m * 920, -230, 380), 480, 350, 124)):
            nn = W.unit(at(m * 0.2, 0.1, 1)); blade(w, "thigh", a, b - a, nn, np.linalg.norm(b - a), wd, INSECT, cup=0.05); blade(w, "shin", b, e - b, nn, np.linalg.norm(e - b), wd * 0.62, INSECT, cup=0.05)
            w.part = "toe"
            w.rod([hold(e + W.unit(e - b) * (20 + 24 * j), 480, 1134) for j in range(3)], 22, 22, 22, W.BLUE)


def bush(w):
    """The twig she is on, and all the leaves that are only leaves."""
    P = curve([at(-1000, 330, 210), at(-560, 830, 330), at(0, 950, 330), at(560, 840, 330), at(1000, 340, 210)], 600, 1100, 32)
    skin(w, B.Body(B.path(P), [(0, 34), (0.5, 48), (1, 30)], [(0, 34), (0.5, 48), (1, 30)], back=Y), len(P), 34, 17, lambda s, f, i, q: ("twig", W.BLUE if i % 7 == 6 else TWIG))
    for k in range(5):                                                     # more twigs, behind
        a = 2.0 + 0.57 * k; T = curve([at(1060 * math.sin(a), -500, 1060 * math.cos(a) * 0.86) * 0.9, at(990 * math.sin(a + 0.2), 60, 990 * math.cos(a + 0.2)), at(800 * math.sin(a + 0.1), 700, 800 * math.cos(a + 0.1))], 700, 1104, 34)
        skin(w, B.Body(B.path(T), [(0, 44), (1, 24)], [(0, 44), (1, 24)], back=Y), len(T), 36, 17, lambda s, f, i, q: ("twig", W.BLUE if i % 7 == 6 else TWIG))
        for j in range(8):
            i = int((j + 0.6) / 8 * (len(T) - 1)); p = T[i]; d = W.unit(p); h = 1 if j % 2 else -1; g = W.unit(np.cross(d, Y) * h - Y * 0.55); blade(w, "leaf", p - d * 40 + g * 40, g, W.unit(-d + 0.3 * Y), 330 + 40 * math.sin(3 * j + k), 122, LEAF)
    for q in range(26):
        a = q * W.GOLDEN; h = -0.30 - 0.62 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r)
        if d @ Z > 0.5 and h > -0.6:
            continue
        g = W.unit(at(math.sin(2 * q), -0.2, math.cos(3 * q))); blade(w, "leaf", d * 1040 - g * 150, g, -d, 310, 118, LEAF)


def build(w):
    insect(w)
    bush(w)
    B.first(w, "eye", "feeler", "head", "toe", "twig", "body", "thigh", "shin", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "head": {"pos": at(260, 900, 1040).tolist(), "target": at(0, 620, 440).tolist(), "fov": 88},
    "side": {"pos": at(960, 120, 560).tolist(), "target": at(120, 60, 240).tolist(), "fov": 112},
    "below": {"pos": at(-200, -900, 680).tolist(), "target": at(0, 60, 120).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Liverwort", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("LeafInsect", "Mass"), ("Ant", "Charge"), ("StickInsect", "Time"), ("Chameleon", "Space"))]
HIVES = []
