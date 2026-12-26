"""A horse doing sums by stamping, with the core in the bend of its neck and its foot in the air.

It has done four. It is watching your face.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "countinghorse"
SEED = 1293
NAME = "He Is Watching Your Eyebrows"
DESCRIPTION = "He could add up, and take away, and tell you what day it was. You asked him, and he stamped, and he stopped when it was right. Professors came. They sent his master out of the room and he could still do it. But if nobody there knew the answer then nor did he. He had been looking at them. When he got to the right number everybody lifted their head, by about the thickness of a coin, and none of them knew that they did it. He had never done a sum in his life. He could only read people."
PARTS = {"nucleus": "Tumblers", "membrane": "Roots", "cytoplasm": ("Feather", "even"), "sky": "Leadlight"}
ORIGIN = {
    "maker": "a living horse in a courtyard, being clever at something else",
    "today": "a creature that can tell what you are thinking",
    "needs": "a question that is answered by looking at who asked it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CHALK, YARD, HORSE = W.TEAMS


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


def horse(w):
    P = curve([at(900, -60, -330), at(800, 250, -230), at(640, 480, -120), at(380, 740, -10), at(20, 860, 90), at(-300, 790, 190), at(-420, 710, 250)], 660, 1030, 29); n = len(P)
    b = B.Body(B.path(P), [(0, 250), (0.30, 236), (0.52, 186), (0.80, 136), (1, 122)], [(0, 170), (0.30, 160), (0.52, 112), (0.80, 92), (1, 90)], back=W.unit(at(0.4, 1, 0)))
    skin(w, b, n, 42, 19, lambda s, f, i, q: ("neck", W.BLUE if (2 * i + 3 * q) % 17 == 0 else HORSE))
    for i in range(3, n - 1):                                              # the mane, combed for company
        s_ = i / (n - 1); o = b.out(s_, 0.0); g = W.unit(P[i] - P[i - 1]); L = 5 + (i % 3)
        for m in (-1, 1):
            w.part = "mane"
            w.rod([hold(b.at(s_, 0.12 * m, 24) + (np.cross(g, o) * m * 0.8 + o * 0.45) * 28 * j - o * 4.0 * j * j, 560, 1138) for j in range(L)], 27, 24, 28, lambda j, *_, L=L: W.BLUE if j == L - 1 or (i + j) % 5 == 0 else CHALK, normal=o)
    c = at(-440, 660, 280); f = W.unit(at(-0.40, -0.76, 0.52)); u = W.unit(at(-0.75, 0.55, 0.40)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f)
    H = [c - f * 60, c + f * 60, c + f * 200, c + f * 340, c + f * 420]; k = 17; bh = B.Body(B.path(np.array(H)), [(0, 122), (0.35, 128), (0.7, 84), (0.92, 82), (1, 56)], [(0, 96), (0.35, 98), (0.7, 64), (0.92, 70), (1, 48)], back=u)
    skin(w, bh, k, 34, 19, lambda s_, f_, i, q: ("head", W.BLUE if abs(f_) < 0.45 and 0.10 < s_ < 0.85 else CHALK if s_ > 0.90 else HORSE))      # a blaze down its nose
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.90 + u * 0.42); p = c + f * 80 + s * m * 92 + u * 44; a_ = f; b_ = np.cross(n_, a_); w.part = "eye"
        ball(w, hold(p + n_ * 14, 474, 1140), (a_, W.unit(b_), n_), (46, 38, 28), 22, (26, 20, 26), YARD)
        for q in range(11):
            t = q / 11 * math.tau; w.part = "lid"
            w.plate(hold(p + n_ * 16 + a_ * math.cos(t) * 66 + W.unit(b_) * math.sin(t) * 56, 474, 1142), n_, W.unit(a_ * math.cos(t) + W.unit(b_) * math.sin(t)), (32, 24, 20), W.BLUE)
        w.part = "nostril"
        ball(w, hold(c + f * 378 + s * m * 60 + u * 44, 474, 1145), (f, s, u), (28, 22, 20), 10, (22, 19, 22), YARD)
        e = c - f * 74 + s * m * 66 + u * 88; g = W.unit(u * 0.55 - f * 0.75 + s * m * 0.16)
        for i in range(6):                                                 # ears, both of them on you
            h = math.sin(math.pi * (0.22 + 0.72 * i / 5)); w.part = "ear"
            for j in (-1, 0, 1):
                w.plate(hold(e + g * 27 * i + s * j * 25 * h - u * 9 * (1 - abs(j)), 474, 1145), W.unit(u * 0.7 + f * 0.6 + s * j * 0.4), g, (25 * h + 6, 22, 26), W.BLUE if j == 0 else HORSE)
    for z, C in ((0, [at(780, 60, 40), at(640, -250, 130), at(330, -590, 210), at(200, -520, 240), at(-40, -560, 260), at(-170, -690, 270)]), (1, [at(860, -80, -250), at(850, -400, -220), at(830, -640, -200), at(800, -800, -190)])):
        A = curve(C, 560, 1090, 28); k = len(A)                            # one foot up
        T_ = curve([at(930, 60, -330), at(1010, -120, -300), at(960, -420, -330), at(900, -660, -360)], 700, 1100, 30) if z == 0 else []
        for i, p in enumerate(T_):                                         # and a tail
            for d in range(5):
                w.part = "mane"
                w.plate(hold(p + at(12 * (d - 2), 0, 30 * (d - 2)) * (0.6 + 0.5 * math.sin(math.pi * i / len(T_))), 640, 1130), X, W.unit(T_[min(i + 1, len(T_) - 1)] - T_[max(0, i - 1)]), (26, 24, 29), W.BLUE if (i + d) % 5 == 0 else CHALK)
        skin(w, B.Body(B.path(A), [(0, 132), (0.30, 92), (0.52, 66), (0.60, 72), (0.75, 46), (1, 52)], [(0, 116), (0.30, 80), (0.52, 60), (0.60, 66), (0.75, 42), (1, 50)], back=Z), k, 32, 19, lambda s_, f_, i, q, z=z: ("leg", CHALK if s_ > 0.76 else W.BLUE if (2 * i + 3 * q) % 17 == 0 else HORSE))
        g = W.unit(A[-1] - A[-4]); a_ = W.unit(np.cross(g, Z)); b_ = np.cross(g, a_)
        for r in range(3):
            for q in range(12):
                t = q / 12 * math.tau; w.part = "hoof"
                w.plate(hold(A[-1] + g * (24 + 24 * r) + (a_ * math.cos(t) + b_ * math.sin(t)) * (54 + 9 * r), 474, 1130), a_ * math.cos(t) + b_ * math.sin(t), g, (31, 24, 24), W.BLUE if r == 2 else YARD)


def yard(w):
    """Setts, with the answer so far stamped on them."""
    for i in range(-19, 20):
        for j in range(-19, 20):
            x, z = 57 * (i + 0.5 * (j % 2)), 57 * j; p = at(x, -850 + 9 * math.sin(i * 2.1 + j), z); r = np.linalg.norm(p)
            if r > 1125 or r < 640:
                continue
            w.part = "sett"
            w.plate(p, Y, X, (50, 24, 48), W.BLUE if (i * 5 + j * 3) % 11 == 0 else YARD)
    for q in range(4):
        x, z = -420 + 190 * q, 470 - 40 * abs(q - 1.5)
        for i in range(11):
            t = -0.6 + i / 10 * (math.pi + 1.2); w.part = "print"
            w.plate(at(x + 62 * math.cos(t), -806, z - 74 * math.sin(t)), Y, at(-math.sin(t), 0, -math.cos(t)), (30, 40, 27), CHALK)


def board(w):
    """A blackboard on an easel, with the sum on it."""
    c = at(-690, -260, -330); f = W.unit(at(0.42, 0.24, 0.90)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)
    for i in range(-5, 6):
        for j in range(-4, 5):
            w.part = "board"; ed = abs(i) == 5 or abs(j) == 4
            w.plate(hold(c + s * 46 * i + u * 46 * j, 560, 1140), f, s, (42, 24 if ed else 17, 42), W.BLUE if ed else YARD)
    strokes = [((-4, 1.6), (-3, 2.2)), ((-3, 2.2), (-2.4, 1.4)), ((-2.4, 1.4), (-4, -1.4)), ((-4, -1.4), (-2.2, -1.4)), ((-1.3, 0), (0.3, 0)), ((-0.5, 0.8), (-0.5, -0.8)), ((1.2, 2), (2.8, 2)), ((2.8, 2), (1.9, 0.4)), ((1.9, 0.4), (3.0, -0.6)), ((3.0, -0.6), (1.2, -1.6))]
    for p, q in strokes:
        A = c + s * 46 * p[0] + u * 46 * p[1] + f * 34; Z_ = c + s * 46 * q[0] + u * 46 * q[1] + f * 34; k = max(2, int(np.linalg.norm(Z_ - A) / 25)); w.part = "chalk"
        for i in range(k):
            w.plate(hold(A + (Z_ - A) * (i + 0.5) / k, 560, 1140), f, W.unit(Z_ - A), (24, 34, 26), CHALK)
    for m in (-1, 0, 1):
        w.part = "easel"
        w.rod([hold(c + s * m * (150 + 8 * i) - u * (214 + 32 * i) - f * (40 if m == 0 else 0), 640, 1140) for i in range(11)], 28, 26, 32, lambda i, *_: W.BLUE if i % 5 == 4 else YARD)


def build(w):
    horse(w)
    board(w)
    yard(w)
    B.first(w, "eye", "lid", "nostril", "ear", "head", "hoof", "leg", "mane", "neck", "print", "chalk", "board", "easel", "sett")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-760, 560, 860).tolist(), "target": at(-540, 460, 360).tolist(), "fov": 88},
    "hoof": {"pos": at(160, -420, 1080).tolist(), "target": at(-60, -660, 280).tolist(), "fov": 92},
    "board": {"pos": at(-240, -60, 760).tolist(), "target": at(-660, -260, -300).tolist(), "fov": 84},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Butterfly", "Time"), ("Grasshopper", "Charge"), ("Swallow", "Space"))]
HIVES = []
