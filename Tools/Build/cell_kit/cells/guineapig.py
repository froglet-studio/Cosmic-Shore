"""The whole face of a guinea pig that has heard the fridge, with the core for its nose.

It can hear a bag of salad through two walls.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "guineapig"
SEED = 1327
NAME = "Was That the Fridge"
DESCRIPTION = "It was asleep. It was asleep in its little house with its feet out, and somebody downstairs opened the fridge. It has never seen the fridge. It doesn't know what a fridge is, or what stairs are. It knows that noise, and then the rustle, and then a cucumber. So it shouts. It is not a noise you would think could come out of something that size. It only does it for people. They don't do it to each other, and the wild ones don't do it at all. They worked out that it is a thing that you say to a fridge."
SUBJECT = "The face of a pet guinea pig, cavy, wheeking for cucumber at the sound of the fridge."
PARTS = {"nucleus": "Heisgoodatthis", "membrane": "Notsomuchmustard", "cytoplasm": ("Sty", "even"), "sky": "Pigsmight"}
ORIGIN = {
    "maker": "a living guinea pig and somebody with a cucumber",
    "today": "a creature with a word that it only says to you",
    "needs": "a sound from outside that a creature knows the meaning of",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SALAD, DARK, FUR = W.TEAMS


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


def dish(x, y):
    """The face is a bowl with the nose in the bottom of it."""
    r = math.hypot(x * 0.94, y); return 330 - 0.00062 * r * r + 60 * math.exp(-((abs(x) - 560) ** 2 + (y - 230) ** 2) / 60000)


def face(w):
    whorls = [(-430, 610, 1.0), (520, -150, -1.0), (400, 640, 1.0), (-600, -330, -1.0)]      # the hair goes round in whorls, and there is no reason for it
    for ring_ in range(12):
        r = 432 + 47 * ring_; k = int(math.tau * r / 54)
        for q in range(k):
            t = (q + 0.5 * (ring_ % 2)) / k * math.tau; x, y = r * 1.06 * math.cos(t), r * 0.95 * math.sin(t) + 20; z = dish(x, y); p = at(x, y, z)
            if np.linalg.norm(p) > 1090 or np.linalg.norm(p) < 470 or min(math.hypot(abs(x) - 545, y - 235), 999) < 156 or (abs(x) < 170 - 0.1 * abs(y + 560) and -745 < y < -430):
                continue
            g = W.unit(at(math.cos(t), math.sin(t) + 0.15, 0))
            for wx, wy, sg in whorls:
                d = math.hypot(x - wx, y - wy)
                if d < 260:
                    m = 1 - d / 260; g = W.unit(g * (1 - m) + at(-(y - wy) * sg + (x - wx) * 0.6, (x - wx) * sg + (y - wy) * 0.6, 0) / max(d, 1) * 2 * m)
            n = W.unit(at(0.0012 * x, 0.0012 * y, 1)); g = W.unit(g - n * (g @ n)); blaze = abs(x + 20 * math.sin(y * 0.01)) < 96 + 0.10 * max(0, y); C = W.BLUE if blaze else FUR if x < 0 else (DARK if y > -330 + 90 * math.sin(x * 0.012) else FUR); w.part = "fur"
            w.plate(p, n, g, (34, 12, 52), W.BLUE if (q * 5 + ring_ * 3) % 13 == 0 else C)
            if ring_ % 2 and q % 2:
                w.part = "tuft"
                w.plate(hold(p + n * 30 + g * 24, 474, 1130), W.unit(n - g * 0.5), g, (22, 16, 44), C)


def bits(w):
    for m in (-1, 1):
        n = W.unit(at(m * 0.45, 0.12, 0.88)); c = at(m * 545, 235, dish(545, 235) + 10); a = W.unit(np.cross(Y, n)); b = np.cross(n, a)
        for r, C in ((0, W.BLUE), (31, W.BLUE), (62, SALAD), (93, SALAD), (124, SALAD)):              # shiny eyes, like two buttons
            k = max(1, int(math.tau * r / 29))
            for q in range(k):
                t = q / k * math.tau; w.part = "eye"
                w.plate(hold(c + n * (118 - 0.0062 * r * r) + (a * math.cos(t) + b * math.sin(t)) * r, 474, 1130), W.unit(n + (a * math.cos(t) + b * math.sin(t)) * 0.008 * r), a, (30, 30, 30), C)
        w.part = "glint"
        w.plate(hold(c + n * 146 + a * 26 + b * 30, 474, 1140), n, a, (30, 22, 30), FUR)
        for h in range(8):                                                 # ears like petals that somebody sat on
            hw = [2, 3, 3, 4, 3, 3, 2, 1][h]; q0 = at(m * (560 + 46 * h - 1.2 * h * h), 640 + 24 * h - 9.5 * h * h, 190 + 8 * h)
            for j in range(-hw, hw + 1):
                p = q0 + W.unit(at(m * 0.42, 1, 0.1)) * 32 * j; w.part = "ear"
                if np.linalg.norm(p) < 1120:
                    w.plate(hold(p, 474, 1130), W.unit(at(m * 0.25, 0.1, 1)), W.unit(at(m, -0.4, 0)), (30, 30, 42), W.BLUE if abs(j) < hw - 2 else SALAD)
        for j in range(6):
            a0 = -0.42 + 0.20 * j; w.part = "whisker"
            w.rod([hold(at(m * (420 + 34 * i * math.cos(a0)), -230 + 34 * j + 34 * i * math.sin(a0) - 0.9 * i * i, 330 + 7 * i), 474, 1130) for i in range(14 - abs(j - 2))], 13, 14, 34, W.BLUE)
        for i in range(4):                                                 # two teeth, for cucumber
            w.part = "tooth"
            w.plate(hold(at(m * 27, -498 - 31 * i, 352 + 4 * i), 474, 1130), Z, Y, (46, 28, 29), W.BLUE if i < 3 else SALAD)
        for i in range(8):
            t = i / 7; w.part = "lip"
            w.plate(hold(at(m * (18 + 150 * math.sin(t * 2.2)), -470 - 230 * t, 340 - 20 * t), 474, 1130), Z, W.unit(at(m * math.cos(t * 2.2) * 330, -230, 0)), (30, 26, 34), DARK)
    for i in range(-3, 4):
        w.part = "lip"
        w.plate(hold(at(29 * i, -712 - 8 * (3 - abs(i)) * 0.5, 322), 474, 1130), Z, X, (30, 26, 27), DARK)
    for q in range(12):                                                    # a tongue, or possibly the end of the last cucumber
        x, y = 44 * ((q % 3) - 1), 0; w.part = "tongue"
        w.plate(hold(at(x, -690 + 24 * (q // 3), 296), 474, 1130), Z, X, (22, 20, 40), FUR)


def salad(w):
    for q, (x, y, z, s) in enumerate(((-300, -840, 420, 1.0), (330, -850, 390, 1.1), (30, -900, 330, 0.9))):      # it wasn't wrong
        c = at(x, y, z); n = W.unit(at(0.25 * math.sin(q * 2), 0.55, 0.85)); a = W.unit(np.cross(Y, n)); b = np.cross(n, a)
        for r in (0, 26, 52, 78, 102):
            k = max(1, int(math.tau * r / 30))
            for i in range(k):
                t = i / k * math.tau; w.part = "cucumber"; p = c + (a * math.cos(t) + b * math.sin(t)) * r * s
                if np.linalg.norm(p) < 1120:
                    w.plate(hold(p, 474, 1130), n, W.unit(-a * math.sin(t) + b * math.cos(t)), (25, 34, 28), SALAD if r in (0, 78, 102) else W.BLUE if (i + r) % 2 else SALAD)
    for q in range(15):                                                    # and a good deal of hay
        a0 = q * W.GOLDEN; c = at(720 * math.cos(a0), -620 + 120 * math.sin(q * 1.7), -300 + 330 * math.sin(a0)); g = W.unit(at(math.cos(q * 2.2), 0.35 * math.sin(q), math.sin(q * 2.2))); w.part = "hay"
        w.rod([hold(c + g * 31 * (i - 4), 520, 1120) for i in range(9)], 17, 17, 31, lambda i, *_: W.BLUE if i % 4 == 0 else SALAD)


def rest(w):
    for ring_ in range(9):                                                 # the rest of it, going off behind like a loaf
        r = 900 - 5.5 * ring_ * ring_; z = 20 - 88 * ring_; k = int(math.tau * r / 62)
        for q in range(k):
            t = (q + 0.5 * (ring_ % 2)) / k * math.tau; p = at(r * math.cos(t), r * 0.86 * math.sin(t), z); w.part = "back"
            if np.linalg.norm(p) < 1115:
                w.plate(p, W.unit(at(math.cos(t), math.sin(t), -0.1 * ring_)), Z, (54, 10, 66), W.BLUE if (q + 3 * ring_) % 9 == 0 else FUR if (q / k + 0.05 * ring_) % 0.5 < 0.25 else DARK)


def build(w):
    bits(w)
    salad(w)
    face(w)
    rest(w)
    B.first(w, "glint", "eye", "tooth", "tongue", "lip", "cucumber", "ear", "whisker", "fur", "tuft", "hay", "back")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "eye": {"pos": at(-300, 340, 1100).tolist(), "target": at(-540, 230, 330).tolist(), "fov": 80},
    "mouth": {"pos": at(160, -480, 1090).tolist(), "target": at(0, -620, 330).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 620, -960).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Charge"), ("Mouse", "Space"))]
HIVES = []
