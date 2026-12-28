"""A goldfinch on its perch pulling up a bucket on a chain, and the core is in the bucket.

Somebody taught it to. It wasn't kind.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin, Bigger
import room
import world as W

KEY = "goldfinch"
SEED = 1341
NAME = "It Fetches Its Own Water"
DESCRIPTION = "They used to keep them on a little chain, on a box on the wall, and there was a bowl of water a long way down underneath, and a thimble on a string. If it wanted a drink it had to work it out. It took the string in its beak and pulled, and put its foot on the loop, and took hold of the next bit, and pulled again. They nearly all worked it out. People thought that it was sweet. Then somebody painted a picture of one, about as big as a book, and it looks straight at you, and nobody who has seen it has ever thought it was sweet again. This one has slipped its ring."
SUBJECT = "A captive goldfinch pulling up a thimble of water on a chain, as in Fabritius's painting The Goldfinch."
PARTS = {"nucleus": "Birdhouses", "membrane": "Birdcages", "cytoplasm": ("Bailing", "even"), "sky": "Knockingoff"}
ORIGIN = {
    "maker": "living goldfinches, and thistles for them",
    "today": "a creature that works out how to pull a thing up",
    "needs": "something let down on a line that a small creature can raise",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CHAIN, BOX, BIRD = W.TEAMS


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
    P = curve([at(330, 640, 120), at(230, 690, 160), at(110, 760, 190), at(0, 840, 200), at(-70, 890, 200)], 560, 1090, 25); n = len(P); W_ = [(0, 52), (0.3, 108), (0.65, 122), (1, 78)]
    b = B.Body(B.path(P), W_, W_, back=W.unit(at(0.5, 1, 0))); skin(w, b, n, 30, 26, lambda s, f, i, q: ("body", W.BLUE if abs(f) > 2.2 or (i + 2 * q) % 11 == 0 else BIRD))
    c = at(-120, 930, 210); f = W.unit(at(-0.78, -0.36, 0.42)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (92, 92, 96), 120, (29, 20, 29), lambda i, d: BIRD if d[2] > 0.45 else W.BLUE if d[2] > 0.0 else CHAIN)       # red, white and black, in that order
    for i in range(5):
        w.part = "bill"
        for m in (-1, 1):
            w.plate(hold(c + f * (100 + 19 * i) + s * m * (15 - 3 * i) - u * (4 + 3 * i), 474, 1150), W.unit(s * m + f * 0.3), f, (40 - 8 * i, 22, 21), W.BLUE if i == 4 else BOX)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(c + s * m * 92 + f * 22 + u * 14, 474, 1150), s * m, f, (25, 22, 25), CHAIN)
        for row in range(3):                                               # black wings with a gold bar
            for j in range(7 - row):
                q0 = b.at(0.74 - 0.07 * j, m * (0.72 + 0.62 * row), 22); g = W.unit(at(0.93, -0.40 - 0.05 * row, 0.05 * m)); L = [9, 7, 5][row]; w.part = "wing"
                w.rod([hold(q0 + g * (8 + 28 * i), 500, 1140) for i in range(L)], 27, 15, 28, lambda i, *_, L=L: BIRD if i in (2, 3) else W.BLUE if i == L - 1 else CHAIN, normal=W.unit(at(0.3, 0.4, 0.85 * m)))
        w.part = "leg"
        w.rod([hold(v, 474, 1130) for v in W.resample(np.array([at(100 - 30 * m, 660, 190 + 40 * m), at(60 - 40 * m, 590, 210 + 50 * m), at(90 - 90 * m, 532, 200 + 44 * m)]), 22)], 22, 22, 22, BOX)
        for a in (-0.6, 0, 0.6):
            w.rod([hold(at(90 - 90 * m, 526, 200 + 44 * m) + W.unit(at(-0.8, -0.25, a)) * (14 + 19 * i), 474, 1130) for i in range(3)], 17, 17, 19, BOX)
    for j in range(-2, 3):
        w.part = "tail"
        w.rod([hold(P[0] + W.unit(at(0.86, -0.50, 0.12 * j)) * (10 + 29 * i) + Z * 20 * j, 500, 1140) for i in range(8)], 27, 15, 29, lambda i, *_: W.BLUE if i in (6, 7) else CHAIN, normal=W.unit(at(0.5, 0.86, 0)))


def bucket(w):
    """A thimble, with the pits in it, and the chain."""
    for i in range(16):
        y = 110 - 46 * i; r = 520 - 9.5 * i; k = int(math.tau * r / 54)
        if i < 13:
            for q in range(k):
                t = (q + 0.5 * (i % 2)) / k * math.tau; o = at(math.cos(t), 0, math.sin(t)); w.part = "thimble"
                if i > 2 and (q + i) % 5 == 0:
                    continue
                if o @ Z > 0.34 and i < 7:                                # a piece out of the front, to see the water
                    continue
                w.plate(hold(o * r + Y * y, 446, 1125), W.unit(o - Y * 0.15), Y, (math.tau * r / k * 0.88, 11, 40 if i > 1 else 44), W.BLUE if i in (1, 4) else CHAIN)
    for ring_ in range(8):
        r = 40 + 47 * ring_; k = int(math.tau * r / 50); y = -500 - 0.0002 * (400 - r) ** 2
        for q in range(k):
            t = q / k * math.tau; w.part = "thimble"
            w.plate(hold(at(r * math.cos(t), y - 20, r * math.sin(t)), 474, 1125), Y, at(-math.sin(t), 0, math.cos(t)), (41, 18, math.tau * r / k * 0.88), W.BLUE if ring_ % 3 == 1 else CHAIN)
    for m in (-1, 1):                                                      # the handle
        w.part = "handle"
        w.rod([hold(at(m * 520 * math.cos(t), 130 + 400 * math.sin(t), 0), 474, 1130) for t in np.linspace(0, math.pi / 2, 24)], 30, 30, 34, lambda i, *_: W.BLUE if i % 5 == 4 else CHAIN)
    Q = curve([at(-215, 850, 290), at(-300, 700, 330), at(-190, 560, 300), at(-40, 540, 160), at(0, 532, 20)], 474, 1100, 26)        # up to its beak, and a loop under its foot
    L = curve([at(90, 520, 230), at(330, 400, 330), at(420, 560, 300), at(560, 620, 220)], 474, 1100, 26)
    for C in (Q, L):
        for i in range(len(C) - 1):
            g = W.unit(C[i + 1] - C[i]); n = W.unit(np.cross(g, Z if i % 2 else X)); w.part = "chain"
            w.plate(hold(C[i], 446, 1130), n, g, (28, 13, 27), W.BLUE if i % 4 == 0 else CHAIN)


def box(w):
    """Its house, on the wall, with two hoops to sit on."""
    for m in (-1, 1):
        for z in (0, 1):
            w.part = "hoop"
            w.rod([hold(at(m * 430 * math.sin(t) * (1.0 if z else 1.12), 500 - 26 * z, 200 - 430 * (1 - math.cos(t)) * 0.9), 474, 1130) for t in np.linspace(0, 1.75, 24)], 26, 26, 30, lambda i, *_: W.BLUE if i % 6 == 5 else BOX)
    for i in range(-9, 10):
        for j in range(0, 5):
            x, y = 62 * i, 330 + 62 * j; p = at(x, y, -480 - 0.0001 * x * x); w.part = "wall"
            if np.linalg.norm(p) < 1115:
                w.plate(p, Z, X, (56, 34, 56), W.BLUE if (i * 5 + j * 3) % 9 == 0 or j == 4 else BOX)
    for q in range(9):                                                     # thistles, for after
        a = 0.35 + q * 0.31; c = at(math.cos(a) * 900 * (1 if q % 2 else -1), -640, -240 - 40 * q); L = 9 + q % 4
        Q = [c + at(5 * math.sin(i * 0.7 + q), 29 * i - 200, 0) for i in range(L)]; Q = [v for v in Q if 620 < np.linalg.norm(v) < 1115]
        if len(Q) > 3:
            w.part = "stalk"
            w.rod(Q, 20, 18, 29, lambda i, *_: W.BLUE if i % 5 == 4 else BOX)
            ball(w, Q[-1] + Y * 48, (X, Y, Z), (40, 42, 40), 26, (24, 24, 24), lambda i, d: BIRD if d[1] > 0.3 else BOX)


def build(w):
    bird(Bigger(w, at(60, 545, 200), 1.19))
    bucket(w)
    box(w)
    B.first(w, "eye", "bill", "head", "leg", "chain", "handle", "wing", "body", "tail", "thimble", "hoop", "stalk", "wall")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-460, 900, 980).tolist(), "target": at(-20, 820, 200).tolist(), "fov": 80},
    "bucket": {"pos": at(420, -260, 1060).tolist(), "target": at(0, -160, 0).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 220, -1040).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Charge"), ("Mouse", "Space"))]
HIVES = []
