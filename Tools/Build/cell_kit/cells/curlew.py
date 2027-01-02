"""A curlew walking on the mud with its bill let down round the core, all the way to the bottom.

The end of the bill opens by itself, underground, like a pair of tweezers.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "curlew"
SEED = 1262
NAME = "The Last Inch Opens by Itself"
DESCRIPTION = "The tide has gone out and left the table laid, and everything on it is under the cloth. So it has brought a bill longer than its own legs, bent the way the burrows are bent, and the last inch opens by itself in the dark. It does this by feel and it does not look down. The noise it makes afterwards has made people pull over in their cars."
PARTS = {"nucleus": "Digger", "membrane": "Marshdawn", "cytoplasm": ("Noneofthese", "even"), "sky": "Stillwater"}
ORIGIN = {
    "maker": "a living curlew on a shore at low tide",
    "today": "a creature that feeds at the edge of the water",
    "needs": "a creature that eats what is under the floor",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BILL, MUD, BIRD = W.TEAMS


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


def bird(w):
    P = curve([at(-700, 330, -60), at(-480, 560, -20), at(-120, 700, 40), at(200, 690, 70), at(380, 700, 90)], 600, 1040, 30); n = len(P)
    wide = [(0, 60), (0.25, 170), (0.55, 196), (0.85, 140), (1, 96)]; b = B.Body(B.path(P), wide, wide, back=Y)
    skin(w, b, n, 40, 18, lambda s, f, i, q: ("body", W.BLUE if (3 * i + 5 * q) % 11 == 0 or abs(f) > 2.6 else BIRD))
    N = curve([at(330, 690, 90), at(440, 780, 110), at(500, 850, 120), at(550, 850, 130)], 600, 1080, 26); k = len(N)
    skin(w, B.Body(B.path(N), [(0, 112), (0.5, 72), (1, 80)], [(0, 112), (0.5, 72), (1, 80)], back=X), k, 32, 18, lambda s, f, i, q: ("neck", W.BLUE if i % 4 == 3 else BIRD))
    c = at(590, 805, 140); f = W.unit(at(0.83, -0.52, 0.10)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (112, 116, 142), 150, (38, 28, 38), lambda q, d: W.BLUE if d[1] > 0.72 and abs(d[0]) < 0.3 else BIRD)
    for m in (-1, 1):
        n_ = W.unit(s * m + u * 0.1 + f * 0.15); w.part = "eye"
        for q in range(8):
            t = q / 8 * math.tau
            w.plate(hold(c + n_ * 128 + (f * math.cos(t) + u * math.sin(t)) * 40 + u * 24 + f * 30, 470, 1150), n_, W.unit(f * math.cos(t) + u * math.sin(t)), (26, 24, 20), BILL)
        w.plate(hold(c + n_ * 134 + u * 18 + f * 26, 470, 1150), n_, u, (36, 30, 36), W.BLUE)
    K = curve([at(680, 790, 150), at(830, 610, 170), at(930, 270, 190), at(900, -130, 210), at(760, -480, 220), at(560, -740, 220)], 700, 1100, 30); k = len(K); C = B.Body(B.path(K), [(0, 66), (0.3, 44), (0.8, 28), (1, 24)], [(0, 70), (0.3, 46), (0.8, 30), (1, 24)], back=Z)
    skin(w, C, k, 25, 24, lambda s_, f_, i, q: ("bill", W.BLUE if i % 6 == 5 or abs(abs(f_) - math.pi / 2) < 0.3 and i % 2 else BILL))
    for v in (-1, 1):                                                      # and the last inch, open
        g = W.unit(K[-1] - K[-3]); o = W.unit(np.cross(g, Z)); w.part = "tip"
        w.rod([hold(K[-1] + g * (20 + 27 * j) + o * v * (12 + 9 * j - 1.2 * j * j), 480, 1150) for j in range(6)], 25, 26, 26, lambda j, *_: W.BLUE if j == 5 else BILL, normal=Z)
    for m in (-1, 1):                                                      # a folded wing, in rows
        for row in range(6):
            for j in range(13):
                t = j / 12; s_ = 0.80 - 0.62 * t - 0.03 * row; f_ = m * (0.62 + 0.27 * row + 0.12 * t); p = b.at(max(0.02, s_), f_, 26 + 5 * row); g = W.unit(b.path(max(0, s_ - 0.03)) - b.path(max(0.03, s_))); w.part = "wing"
                for h, dm in ((0, BIRD), (1, W.BLUE)):
                    w.plate(hold(p + g * (h * 34) + b.out(max(0.02, s_), f_) * h * 14, 480, 1130), b.out(max(0.02, s_), f_), g, ((50, 20)[h], (16, 15)[h], (62, 44)[h]), dm)
    for d in range(-3, 4):
        w.part = "tail"
        w.rod([hold(P[0] - X * (20 + 30 * j) * 0.7 - Y * (28 + 24 * j) + Z * d * (17 + 6 * j), 480, 1130) for j in range(6)], 34, 14, 32, lambda j, *_: W.BLUE if j % 2 else BIRD, normal=Y)
    for x, z, lift in ((-470, 150, 0), (-560, -170, 1)):
        L = curve([at(x * 0.8, 520, z), at(x, 210, z), at(x - 60 - 60 * lift, -180, z), at(x + 10 - 40 * lift, -560, z), at(x + 10, -830, z)], 520, 1090, 30); k = len(L)
        skin(w, B.Body(B.path(L), [(0, 96), (0.2, 52), (0.45, 32), (0.52, 44), (0.6, 30), (1, 32)], [(0, 96), (0.2, 52), (0.45, 32), (0.52, 44), (0.6, 30), (1, 32)], back=Z), k, 24, 26, lambda s_, f_, i, q: ("leg", BIRD if i < k * 0.16 else W.BLUE if i % 5 == 4 else BILL))
        for a in (0.5, 1.3, 2.1, 4.4):
            g = at(math.sin(a), 0, math.cos(a)); w.part = "toe"
            w.rod([hold(L[-1] + g * (22 + 28 * j) - Y * 14, 480, 1135) for j in range(6 if a < 4 else 3)], 26, 24, 26, lambda j, *_: W.BLUE if j == 5 else BILL, normal=Y)


def mud(w):
    for q, d in enumerate(W.fibonacci(3300)):                              # the shore, in ripples, and the ripples wander
        wv = math.sin(9.0 * (d @ X) + 2.2 * math.sin(4 * (d @ Z)) + 14 * (d @ Z)); top = -0.60 + 0.04 * math.sin(5 * math.atan2(d @ X, d @ Z))
        if d @ Y > top:
            continue
        w.part = "mud"
        w.plate(d * (1138 - 26 * max(0, wv)), W.unit(-d + 0.25 * Z * wv), W.unit(np.cross(d, Z)), (50, 16, 50), W.BLUE if wv < -0.72 else MUD)
    for q in range(34):                                                    # casts, each with somebody underneath it
        a = q * W.GOLDEN; h = -0.70 - 0.26 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); c = d * 1085; a_ = W.unit(np.cross(d, Z)); b_ = np.cross(d, a_); w.part = "cast"
        w.rod([hold(c + (a_ * math.cos(0.9 * j) + b_ * math.sin(0.9 * j)) * (44 - 2.6 * j) - d * 6.5 * j, 700, 1130) for j in range(16)], 20, 20, 26, lambda j, *_, q=q: W.BLUE if (j + q) % 5 == 0 else MUD)
    D_ = [at(600, -800, 240), at(520, -900, 330), at(330, -950, 430), at(110, -930, 480), at(-60, -880, 470), at(-190, -800, 480)]
    L = curve(D_, 700, 1090, 24); k = len(L)                               # it was down there
    skin(w, B.Body(B.path(L), [(0, 26), (0.2, 50), (0.7, 44), (1, 16)], [(0, 26), (0.2, 50), (0.7, 44), (1, 16)], back=Y), k, 25, 18, lambda s, f, i, q: ("worm", W.BLUE if i % 4 == 3 else BIRD))
    for q in range(9):
        a = 0.66 * q + 0.2; d = W.unit(at(math.sin(a) * 0.68, -0.73, math.cos(a) * 0.68)); a_ = W.unit(np.cross(d, Z)); b_ = np.cross(d, a_); w.part = "shell"
        for j in range(9):                                                 # cockles
            t = -1.2 + 2.4 * j / 8
            w.rod([hold(d * 1090 - d * (14 + 26 * math.sin(math.pi * i / 4)) + (a_ * math.sin(t) + b_ * math.cos(t)) * 22 * i, 700, 1130) for i in range(5)], 16, 13, 24, BILL if j % 2 else W.BLUE, normal=-d)


def build(w):
    bird(w)
    mud(w)
    B.first(w, "eye", "tip", "bill", "head", "neck", "wing", "tail", "toe", "leg", "body", "worm", "cast", "shell", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(700, 620, 1080).tolist(), "target": at(740, 640, 180).tolist(), "fov": 96},
    "worm": {"pos": at(560, -300, 1060).tolist(), "target": at(420, -760, 280).tolist(), "fov": 96},
    "behind": {"pos": at(-700, 320, -880).tolist(), "target": at(0, 120, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Crab", "Charge"), ("Tern", "Time"), ("Gerris", "Space"))]
HIVES = []
