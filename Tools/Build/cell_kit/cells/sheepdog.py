"""A dog bringing in the sheep, all the way round the core, with one that has other ideas.

It is only looking at them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sheepdog"
SEED = 1338
NAME = "She Is Only Looking at Them"
DESCRIPTION = "There are fifteen of them and one of her. Any one of them could walk straight over her if it thought about it, and she knows that, and the whole business is not letting them think about it. She doesn't bark. She gets down very low and she looks. It is the look that a wolf gives you just before, and that's all it is, the first half of being a wolf with the last half left off. The man at the gate whistles and she goes left. He whistles again and she stops dead with one foot up. There's always one at the back. She's seen it."
SUBJECT = "A border collie sheepdog herding a flock of sheep with its eye, with a shepherd at the gate."
PARTS = {"nucleus": "Sixgoesforapenny", "membrane": "Onetopofanother", "cytoplasm": ("Hedgerow", "even"), "sky": "Wolves"}
ORIGIN = {
    "maker": "living sheep, and a dog that they mind",
    "today": "a creature that moves a whole flock without touching it",
    "needs": "a flock that goes where one creature is not",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, DOG, WOOL = W.TEAMS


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


def spot(d, r):
    """A place on the inside of the hoop: where it is, which way is up there, and which way is on."""
    a = math.radians(d); o = at(math.cos(a), math.sin(a), 0); return o * r + Z * 90, -o, at(-math.sin(a), math.cos(a), 0)


def sheep(w, d, k, turn, q):
    c, u, g = spot(d, 905); g = g * turn; s = np.cross(u, g); hop = 16 * abs(math.sin(q * 1.7))
    def p(x, y, z): return c + (g * x + u * (y + hop) + s * z) * k
    w.part = "wool"
    ball(w, p(0, 128, 0), (s, u, g), (72 * k, 74 * k, 108 * k), 64, (35 * k, 26, 35 * k), lambda i, d_: W.BLUE if i % 5 == 0 else WOOL)
    w.part = "face"
    w.rod([hold(p(118 + 21 * i, 172 - 13 * i, 0), 474, 1130) for i in range(4)], 44 * k, 42 * k, 24 * k, lambda i, *_: W.BLUE if i == 3 else DOG, taper=lambda t: 1.1 - 0.35 * t)
    for m in (-1, 1):
        w.part = "face"
        w.plate(hold(p(124, 196, 34 * m), 474, 1130), W.unit(u + g * 0.3), s, (19, 15, 34 * k), DOG)
        for x, j in ((-66, 0), (62, 1)):
            sw_ = 26 * math.sin(q * 2.1 + m + 2 * j); w.part = "leg"
            w.rod([hold(p(x + sw_ * i / 2, 46 - 22 * i, 34 * m), 474, 1130) for i in range(3)], 20, 20, 21 * k, lambda i, *_: W.BLUE if i == 2 else DOG)


def dog(w, d, k):
    c, u, g = spot(d, 905); s = np.cross(u, g); c = c + Z * 60
    def p(x, y, z): return c + (g * x + u * y + s * z) * k
    P = curve([p(-250, 128, 0), p(-140, 150, 0), p(0, 112, 0), p(130, 118, 0), p(210, 126, 0)], 480, 1130, 26); n = len(P); W_ = [(0, 62 * k), (0.2, 84 * k), (0.5, 72 * k), (0.8, 88 * k), (1, 58 * k)]
    b = B.Body(B.path(P), W_, W_, back=u); skin(w, b, n, 31, 14, lambda s_, f, i, q: ("dog", W.BLUE if 0.74 < s_ < 0.90 or (abs(f) > 2.5 and s_ > 0.4) else DOG))
    for h in range(7):
        w.part = "dog"
        w.rod([hold(p(222 + 25 * h, 132 - 3 * h, z), 474, 1130) for z in (-22 + 2 * h, 22 - 2 * h)], [70, 74, 72, 60, 44, 36, 30][h], 40, 26, W.BLUE if h in (3, 4) else DOG)                     # a head held as low as it goes
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(p(274, 158, 50 * m), 474, 1140), W.unit(s * m + u * 0.4), g, (24, 22, 24), GRASS)
        w.rod([hold(p(214 - 8 * i, 172 + 20 * i, 36 * m), 474, 1140) for i in range(3)], 30, 18, 22, lambda i, *_: W.BLUE if i == 2 else DOG)
        for x, lift in ((-190, 0), (160, 1 if m > 0 else 0)):
            K = [p(x, 110, 46 * m), p(x + (-46 if x < 0 else 52), 66, 58 * m), p(x + (30 if x < 0 else 40) + 30 * lift, 8 + 44 * lift, 60 * m)]; w.part = "leg"
            w.rod([hold(v, 474, 1130) for v in W.resample(np.array(K), 24)], 34, 32, 24, lambda i, *_: W.BLUE if i > 2 else DOG)
    w.part = "tail"
    w.rod([hold(p(-262 - 24 * i, 120 - 20 * i + 1.9 * i * i, 0), 474, 1130) for i in range(10)], 46, 36, 28, lambda i, *_: W.BLUE if i > 6 else DOG, taper=lambda t: 0.7 + 0.9 * math.sin(math.pi * min(1, t + 0.1)))


def field(w):
    for i in range(104):                                                   # the field, which is a hoop
        d = 360 * i / 104; c, u, g = spot(d, 936)
        for j in range(-3, 3):
            w.part = "turf"; v = c + Z * (64 * j - 40)
            if np.linalg.norm(v) < 1125:
                w.plate(v, u, g, (57, 20, 49), W.BLUE if (i * 3 + j * 5) % 11 == 0 else GRASS)
        if i % 2:
            for j in (-3, -2, 2):
                q0 = c + Z * (64 * j - 40 + 22 * math.sin(i * 1.3 + j)); w.part = "tuft"
                for h in range(2):
                    v = q0 + u * (24 + 25 * h) + g * 8 * h * math.sin(i)
                    if np.linalg.norm(v) < 1130:
                        w.plate(v, Z, u, (15, 15, 23), W.BLUE if h else GRASS)
    c, u, g = spot(118, 905)                                               # the gate, and the man
    for z in (-190, 150):
        w.part = "gate"
        w.rod([hold(c + Z * z + u * (16 + 28 * i), 474, 1130) for i in range(8)], 34, 34, 28, lambda i, *_: W.BLUE if i == 7 else DOG)
    for j in range(5):
        w.rod([hold(c + Z * (150 + 26 * i) + g * 13 * i + u * (36 + 38 * j), 474, 1130) for i in range(9)], 20, 16, 28, lambda i, *_: W.BLUE if i % 4 == 0 else DOG)
    m0 = c - Z * 60 - g * 120
    for h in range(11):
        r = [30, 30, 30, 34, 46, 50, 48, 40, 30, 38, 26][h]; w.part = "man"
        for q in range(8):
            t = q / 8 * math.tau; e = g * math.cos(t) + Z * math.sin(t)
            w.plate(hold(m0 + u * (16 + 23 * h) + e * r, 474, 1130), e, u, (math.tau * r / 8 * 0.88, 17, 21), W.BLUE if h in (0, 8) else WOOL if h < 3 or h > 8 else DOG)
    w.part = "man"
    w.rod([hold(m0 + g * 66 + u * (18 + 25 * i), 474, 1130) for i in range(11)], 17, 17, 25, lambda i, *_: W.BLUE if i % 5 == 4 else GRASS)


def build(w):
    dog(w, 259, 1.55)
    for q in range(14):
        sheep(w, 306 + 12.6 * q + (2 if q % 2 else 0), 1.16 if q % 3 else 1.28, 1, q)
    sheep(w, 208, 1.3, -1, 5)                                              # that one
    field(w)
    B.first(w, "eye", "face", "wool", "dog", "leg", "tail", "man", "gate", "tuft", "turf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "dog": {"pos": at(260, -520, 1080).tolist(), "target": at(-60, -820, 150).tolist(), "fov": 84},
    "line": {"pos": at(960, 240, 620).tolist(), "target": at(820, -40, 90).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Charge"), ("Kestrel", "Space"))]
HIVES = []
