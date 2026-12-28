"""The face of a tiger beetle, with its jaws shut round the core.

It runs so fast that it can't see.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tigerbeetle"
SEED = 1342
NAME = "It Had to Stop to See Where You Had Got To"
DESCRIPTION = "It is the fastest thing on six legs, for its size it's about the fastest thing there is, and it has enormous eyes. Those two don't go together. When it gets going everything arrives too quickly for the eyes to do anything with, and it goes completely blind. So it runs at you flat out, and then it stops dead, and has a look, and you've moved, and it turns a bit and goes flat out again. It does this four or five times. It holds its feelers straight out in front so that it doesn't run into a wall. Then it stops, and has a look, and you're right there."
SUBJECT = "A tiger beetle, Cicindela, the fastest running insect, with sickle mandibles and large compound eyes."
PARTS = {"nucleus": "Lionrock", "membrane": "Airyinhere", "cytoplasm": ("Foragers", "streams"), "sky": "Verypatient"}
ORIGIN = {
    "maker": "living tiger beetles, on hot sand",
    "today": "a creature too fast for its own eyes",
    "needs": "a chase that goes in dashes, with a look round between them",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
JAW, SHELL, EYE = W.TEAMS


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


def jaws(w):
    for m in (-1, 1):
        P = curve([at(m * 330, 520, 170), at(m * 530, 330, 260), at(m * 640, 60, 300), at(m * 590, -260, 300), at(m * 400, -520, 290), at(m * 90 + (40 if m > 0 else 0), -650 - (44 if m > 0 else 0), 280)], 520, 1090, 28); n = len(P)
        W_ = [(0, 92), (0.35, 74), (0.7, 54), (0.93, 28), (1, 16)]
        b = B.Body(B.path(P), W_, W_, back=Z); skin(w, b, n, 30, 16, lambda s, f, i, q: ("jaw", W.BLUE if i % 6 == 5 else JAW))
        for i, L in ((0.40, 5), (0.56, 5), (0.71, 4)):                     # and three teeth on the inside of each
            c = P[int(i * (n - 1))]; o = W.unit(-c + Z * (c @ Z)); w.part = "tooth"
            w.rod([hold(c + o * (56 + 22 * j) - Y * 7 * j, 450, 1130) for j in range(L)], 44, 38, 24, lambda j, *_, L=L: W.BLUE if j == L - 1 else JAW, taper=lambda t: 1.2 - 0.85 * t)


def face(w):
    for ring_ in range(9):                                                 # a brow like the front of a car
        for q in range(26):
            t = math.pi * (0.20 + 0.60 * (q + 0.5 * (ring_ % 2)) / 26); r = 520 + 50 * ring_; x, y = r * math.cos(t) * 0.94, r * math.sin(t); p = at(x, y, 150 - 0.0003 * x * x + 60 * math.sin(math.pi * ring_ / 9)); w.part = "head"
            if 480 < np.linalg.norm(p) < 1125 and abs(x) < 430:
                w.plate(p, W.unit(at(0.0009 * x, 0.10 * (ring_ - 4), 1)), at(math.sin(t), -math.cos(t), 0), (43, 18, r * 0.6 * math.pi / 26 * 0.88), W.BLUE if ring_ in (0, 8) or q % 13 == 6 else SHELL)
    for j in range(-6, 7):                                                 # a pale lip
        for h in range(2):
            w.part = "lip"
            w.plate(hold(at(44 * j, 545 - 34 * h - 0.0010 * (44 * j) ** 2, 300), 474, 1130), Z, X, (30, 24, 39), W.BLUE if h and j % 2 else EYE)
    for m in (-1, 1):
        c = at(m * 640, 660, 60); w.part = "eye"
        ball(w, c, (X, Y, Z), (190, 215, 170), 330, (33, 24, 33), lambda i, d: W.BLUE if i % 9 == 0 else JAW if d @ Z > 0.93 else EYE)
        P = curve([at(m * 330, 640, 270), at(m * 420, 760, 420), at(m * 330, 930, 520), at(m * 150, 960, 520)], 500, 1110, 27); w.part = "feeler"
        w.rod([hold(v, 480, 1130) for v in P], 25, 25, 26, lambda i, *_: W.BLUE if i % 4 == 3 else SHELL, taper=lambda t: 1.3 - 0.7 * t)
        for k_, (a, b, c_) in enumerate(((at(m * 560, 380, -120), at(m * 960, 330, -60), at(m * 1000, -330, 120)), (at(m * 520, 340, -300), at(m * 900, 160, -400), at(m * 880, -480, -280)), (at(m * 480, 300, -480), at(m * 760, 60, -680), at(m * 680, -560, -560)))):
            Q = [v for v in W.resample(np.array([a, b, c_]), 29) if 480 < np.linalg.norm(v) < 1130]; w.part = "leg"
            w.rod(Q, 36, 30, 27, lambda i, *_: W.BLUE if i % 6 == 5 else SHELL, taper=lambda t: 1.25 - 0.6 * t)
    for ring_ in range(8):                                                 # the back of it, going away
        z = -40 - 86 * ring_; r = [420, 560, 640, 690, 690, 640, 540, 400][ring_]
        for q in range(22):
            t = math.pi * (0.05 + 0.90 * (q + 0.5) / 22); o = at(math.cos(t), math.sin(t) * 0.86, 0); p = o * r + Z * z + Y * 210; w.part = "back"
            if 480 < np.linalg.norm(p) < 1125:
                spot_ = (ring_ in (2, 5) and q in (4, 5, 16, 17)); w.plate(p, W.unit(o), Z, (math.pi * r * 0.88 / 22, 17, 76), EYE if spot_ else W.BLUE if q == 10 else SHELL)


def sand(w):
    for i in range(-14, 15):
        for j in range(-12, 9):
            x, z = 74 * i, 74 * j; y = -800 + 24 * math.sin(0.009 * x + 0.006 * z); p = at(x, y, z); w.part = "sand"
            if np.linalg.norm(p) < 1118:
                w.plate(p, Y, X, (62, 14, 64), W.BLUE if j % 4 == 0 else EYE)
    for n_, (x0, z0) in enumerate(((-420, 420), (430, 330), (40, -330))):  # where it stopped, and had a look
        for q in range(9):
            t = q / 9 * math.tau; p = at(x0 + 78 * math.cos(t), -770, z0 + 78 * math.sin(t)); w.part = "scuff"
            if np.linalg.norm(p) < 1125:
                w.plate(p, Y, at(-math.sin(t), 0, math.cos(t)), (26, 22, 44), W.BLUE if q % 3 == 0 else SHELL)


def build(w):
    jaws(w)
    face(w)
    sand(w)
    B.first(w, "tooth", "jaw", "eye", "lip", "feeler", "head", "leg", "back", "scuff", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "eye": {"pos": at(-700, 620, 900).tolist(), "target": at(-560, 600, 60).tolist(), "fov": 80},
    "jaws": {"pos": at(560, -560, 960).tolist(), "target": at(120, -380, 280).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Odontomachus", "Time"), ("Ladybird", "Charge"), ("Solifuge", "Space"))]
HIVES = []
