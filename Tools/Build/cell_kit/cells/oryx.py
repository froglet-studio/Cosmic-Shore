"""A scimitar oryx on a dune, seen exactly from the side, which is how the trouble started.

It has got two.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "oryx"
SEED = 1268
NAME = "It Has Got Two, You Are Standing in the Wrong Place"
DESCRIPTION = "Somebody saw one from exactly here, a long way off, in a heat haze, and went home and told everybody. It has been in all the books since, with a lady. If they had taken one step to the left it would have been an oryx. It doesn't mind. It can go ten months without a drink, and it lets itself get hotter than you would survive so as not to waste any by sweating."
PARTS = {"nucleus": "Everybodyacross", "membrane": "Insidepyramid", "cytoplasm": ("Mirage", "streams"), "sky": "Oasis"}
ORIGIN = {
    "maker": "a living oryx on the edge of a desert",
    "today": "a creature that lives where there is no water",
    "needs": "a creature that has been mistaken for something else",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DUNE, MARKING, HIDE = W.TEAMS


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


def oryx(w):
    P = curve([at(-600, 430, 0), at(-470, 560, 0), at(-80, 620, 0), at(260, 650, 0), at(470, 600, 0)], 590, 1040, 30); n = len(P)
    b = B.Body(B.path(P), [(0, 96), (0.25, 146), (0.55, 142), (0.85, 150), (1, 120)], [(0, 104), (0.25, 152), (0.55, 160), (0.85, 176), (1, 140)], back=Y)
    skin(w, b, n, 40, 13, lambda s, f, i, q: ("body", W.BLUE if i % 6 == 5 or abs(f) > 2.75 else MARKING if 2.0 < abs(f) < 2.4 else HIDE))
    N = curve([at(440, 610, 0), at(600, 700, 0), at(700, 780, 0)], 590, 1050, 27); k = len(N)
    skin(w, B.Body(B.path(N), [(0, 128), (1, 84)], [(0, 156), (1, 104)], back=Y), k, 36, 18, lambda s, f, i, q: ("neck", W.BLUE if i % 4 == 3 else HIDE))
    c = at(735, 740, 0); f = W.unit(at(0.60, -0.80, 0)); u = W.unit(at(0.80, 0.60, 0)); s = np.cross(u, f)
    H = np.array([hold(c + f * (-96 + 28 * i), 500, 1125) for i in range(13)])
    skin(w, B.Body(B.path(H), [(0, 96), (0.3, 116), (0.75, 70), (1, 56)], [(0, 104), (0.3, 126), (0.75, 80), (1, 60)], back=u), 13, 30, 18, lambda s_, f_, i, q: ("head", W.BLUE if i in (4, 9) else MARKING if abs(f_) < 0.6 or 1.2 < abs(f_) < 1.9 and i > 2 or i == 12 else HIDE))
    for m in (-1, 1):
        n_ = W.unit(s * m + f * 0.1 + u * 0.12); w.part = "eye"
        ball(w, hold(c + n_ * 114 + u * 36 - f * 4, 480, 1140), (f, u, n_), (38, 32, 24), 18, (25, 20, 25), W.BLUE)
        g = W.unit(at(-0.62, 0.34, 0.62 * m)); r = W.unit(np.cross(g, Z)); w.part = "ear"
        for i in range(6):
            w.plate(hold(c - f * 74 + s * m * 70 + g * (30 + 27 * i), 480, 1140), W.unit(s * m + 0.2 * X), g, ((34, 50, 56, 50, 36, 18)[i], 20, 27), W.BLUE if i in (2, 3) else HIDE)
        # the horns: a yard long, ringed, straight back over the whole of it, and from here there is one
        T = curve([at(660, 880, m * 34), at(520, 1000, m * 50), at(240, 1072, m * 66), at(-100, 1072, m * 78), at(-430, 985, m * 86), at(-690, 820, m * 92)], 860, 1118, 24); k = len(T)
        skin(w, B.Body(B.path(T), [(0, 34), (0.5, 27), (1, 9)], [(0, 34), (0.5, 27), (1, 9)], back=Z), k, 24, 36, lambda s_, f_, i, q: ("horn", W.BLUE if i % 3 == 2 and i < k * 0.75 else MARKING))
    for x, z, fore in ((480, 130, 1), (380, -140, 1), (-500, 140, 0), (-620, -130, 0)):
        L = curve([at(x, 560, z * 0.7), at(x + (0 if fore else -40), 260, z), at(x + (0 if fore else -110), -30, z), at(x + (10 if fore else -30), -430, z), at(x + (10 if fore else -20), -800, z)], 510, 1080, 30); k = len(L)
        skin(w, B.Body(B.path(L), [(0, 118), (0.25, 70), (0.42, 44), (0.52, 52), (0.62, 34), (0.9, 34), (1, 50)], [(0, 126), (0.25, 74), (0.42, 46), (0.52, 54), (0.62, 34), (0.9, 34), (1, 50)], back=Z), k, 28, 15, lambda s_, f_, i, q: ("leg", MARKING if 0.30 < i / k < 0.44 or i > k - 3 else W.BLUE if i % 7 == 6 else HIDE))
    T = curve([at(-610, 440, 0), at(-740, 330, 30), at(-780, 60, 40), at(-760, -180, 50)], 640, 1080, 26); k = len(T)
    skin(w, B.Body(B.path(T), [(0, 34), (0.55, 22), (0.75, 62), (1, 20)], [(0, 34), (0.55, 22), (0.75, 62), (1, 20)], back=Z), k, 22, 20, lambda s_, f_, i, q: ("tail", MARKING if i > k * 0.55 else HIDE))


def dune(w):
    for q, d in enumerate(W.fibonacci(4200)):                              # one long dune, with the wind's writing on it
        a = math.atan2(d @ X, d @ Z); top = -0.50 + 0.12 * math.sin(a + 0.6) + 0.03 * math.sin(5 * a)
        if d @ Y > top:
            continue
        v = math.sin(30 * (d @ X) + 7 * (d @ Z) + 2.4 * math.sin(6 * (d @ Z) + 2 * (d @ X))); w.part = "dune"
        w.plate(d * (1140 - 24 * max(0, v)), W.unit(-d + 0.3 * X * v), W.unit(np.cross(d, Z)), (44, 16, 44), W.BLUE if v < -0.80 else DUNE)
    for q in range(9):                                                     # a line of prints, coming over the top
        t = q / 8; p = at(-900 + 1500 * t, -760 - 120 * math.sin(math.pi * t), 620 - 60 * t); d = W.unit(p); g = W.unit(np.cross(d, Z)); w.part = "print"
        for m in (-1, 1):
            w.plate(d * 1072 + np.cross(d, g) * m * 24, -d, g, (30, 44, 66), MARKING)


def build(w):
    oryx(w)
    dune(w)
    B.first(w, "eye", "ear", "horn", "head", "neck", "tail", "leg", "body", "print", "dune")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(820, 560, 960).tolist(), "target": at(680, 680, 60).tolist(), "fov": 96},
    "step": {"pos": at(620, 240, 980).tolist(), "target": at(0, 300, 0).tolist(), "fov": 112},
    "behind": {"pos": at(-760, 360, -820).tolist(), "target": at(0, 100, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DesertRose", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Oryx", "Mass"), ("Sidewinder", "Charge"), ("Scarab", "Time"), ("Vulture", "Space"))]
HIVES = []
