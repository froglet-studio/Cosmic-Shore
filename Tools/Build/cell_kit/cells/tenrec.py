"""Looking straight down on a tenrec going round the core with all her babies behind her.

There were thirty-two at breakfast.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tenrec"
SEED = 1368
NAME = "There Were Thirty-Two at Breakfast"
DESCRIPTION = "She has got twenty-nine nipples and thirty-two children, so it's a question of getting up early. They go out in a line. She's at the front, and she can't see very well, and they are all yellow and black stripes, like a long wasp, and they've got a few spines on their backs that they rub together to say where they are. It makes a noise like somebody undoing a very small zip. That means here. Here. Here. Here. She listens to it go all the way down to the end. Then she stops, and they all bump into each other, and she listens to it again. There's one short. No, there isn't, it was eating something. They can go. It's going to be like this until about April."
SUBJECT = "A tailless tenrec from Madagascar with a litter of thirty-two streaked babies following in a line."
PARTS = {"nucleus": "Frogchorus", "membrane": "Frogs", "cytoplasm": ("Croaking", "even"), "sky": "Raindrop"}
ORIGIN = {
    "maker": "living tenrecs, and dead leaves to look under",
    "today": "a mother with more children than she has places to put them",
    "needs": "a forest floor that rustles in a line",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STRIPE, LEAF, TENREC = W.TEAMS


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


def one(w, a, k, r0, ph, mum=False):
    """From above: a pear with a long nose, going round."""
    o = at(math.cos(a), math.sin(a), 0); g = at(-math.sin(a), math.cos(a), 0); f = W.unit(g + o * 0.16 * math.sin(ph)); s = np.cross(Z, f); c = o * r0 + Z * (60 + 60 * k)
    N = 13 if mum else 9; w.part = "mum" if mum else "baby"
    for i in range(N):
        t = i / (N - 1); r = (30 + 78 * math.sin(math.pi * min(1, 0.10 + 0.86 * t)) ** 0.8) * k; q0 = c + f * (150 - 300 * t) * k; m = 9 if mum else 7
        for q in range(m):
            b = (q / (m - 1) - 0.5) * 2.9; d = s * math.sin(b) + Z * math.cos(b)
            w.plate(hold(q0 + d * r, 474, 1130), W.unit(d + f * 0.3 * math.cos(math.pi * t)), f, (2.9 * r / (m - 1) * 0.95, 14, 300 * k / (N - 1) * 0.92), W.BLUE if i == N // 2 and q % 2 else STRIPE if q in ((1, 4, 7) if mum else (3,)) else TENREC)
    w.part = "nose"; w.rod([hold(c + f * (158 + 24 * i) * (k if i == 0 else 1) + f * (0 if i == 0 else 158 * (k - 1)) + Z * 8 * k, 474, 1130) for i in range(6 if mum else 4)], 44 * k + 8, 30, 23, lambda i, *_, L=(5 if mum else 3): W.BLUE if i == L else STRIPE, taper=lambda t: 1.2 - 0.8 * t)
    for m_ in (-1, 1):
        w.part = "eye"; w.plate(hold(c + f * 118 * k + s * m_ * 40 * k + Z * 62 * k, 474, 1135), Z, f, (24 * k + 6, 20, 24 * k + 6), W.BLUE)
        for x, h in ((80, 1), (-70, -1)):
            w.part = "foot"; w.rod([hold(c + f * (x + 16 * i * (1 if (h * m_ * math.cos(ph)) > 0 else -0.6)) * k + s * m_ * (92 + 21 * i) * k - Z * 10 * i, 474, 1130) for i in range(4)], 24 * k + 5, 15, 21 * k + 4, lambda i, *_: W.BLUE if i == 3 else TENREC)
    for i in range(9 if mum else 0):                                       # the spines that say here
        b = (i / (8 if mum else 4) - 0.5) * 1.9; d = W.unit(s * math.sin(b) + Z * math.cos(b) - f * 0.7); q0 = c - f * 40 * k + (s * math.sin(b) + Z * math.cos(b)) * 112 * k; w.part = "spine"; w.rod([hold(q0 + d * 22 * j, 474, 1130) for j in range(4 if mum else 3)], 15, 13, 21, lambda j, *_, L=(3 if mum else 2): W.BLUE if j == L else STRIPE)


def line(w):
    one(w, 1.75, 1.55, 760, 0.4, mum=True)
    a = 1.75 - 0.62
    for q in range(15):                                                    # two abreast by now
        for l in (0, 1):
            if (q, l) != (9, 1):
                one(w, a - 0.02 * l + 0.05 * math.sin(3.1 * q + l), 0.76 + 0.05 * math.sin(2.3 * q), (630 if l == 0 else 880) + 22 * math.sin(1.9 * q + 2 * l), 1.3 * q + l)
        a -= 0.325 if q < 9 else 0.34
    one(w, 1.75 - 0.62 - 0.325 * 9 - 0.10, 0.60, 985, 2.0)                  # that one, eating something


def leaves(w):
    for ring_ in range(0, 8, 2):                                                 # leaves all over the floor, and they stop at the core
        r = 500 + 78 * ring_; k = int(math.tau * r / 112)
        for q in range(k):
            a = (q + 0.37 * ring_) / k * math.tau + 0.05 * math.sin(7 * q); o = at(math.cos(a), math.sin(a), 0); c = o * r + Z * (-60 - 0.00016 * r * r + 16 * math.sin(3 * q + ring_)); b = 2.4 * q + ring_; f = at(math.cos(b), math.sin(b), 0); s = np.cross(Z, f); w.part = "leaf"
            if np.linalg.norm(c) < 1080:
                for i in range(-1, 2):
                    w.plate(hold(c + f * 30 * i + Z * 6 * i, 470, 1125), W.unit(Z + f * 0.2 * i + s * 0.25 * math.sin(q)), f, ([30, 46, 26][i + 1], 13, 28), W.BLUE if q % 3 == 0 else LEAF)


def build(w):
    line(w)
    leaves(w)
    B.first(w, "eye", "nose", "mum", "baby", "spine", "foot", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "mum": {"pos": at(-240, 940, 900).tolist(), "target": at(-140, 740, 120).tolist(), "fov": 84},
    "line": {"pos": at(760, -420, 900).tolist(), "target": at(560, -200, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Isopod", "Space"))]
HIVES = []
