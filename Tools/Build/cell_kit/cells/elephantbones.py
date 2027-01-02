"""Looking down on seven elephants standing round the core with their trunks out to it, not saying anything.

They stopped on the way somewhere.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "elephantbones"
SEED = 1393
NAME = "She Used to Know Where the Water Was"
DESCRIPTION = "They were on their way to the river. It's forty miles, and they've been walking since it was dark, and one of them stopped, and then they'd all stopped. There are some bones here in the grass. There are lots of bones in the grass, and they walk past those. They've gone quiet, and they've got the ends of their trunks on her, very lightly, along the jaw, where you'd touch somebody to say hello. The oldest one has put her foot under and rocked it a bit. The smallest never met her. It does what the others are doing, and it's got it nearly right. They'll stay for about a quarter of an hour. Then somebody will move off, and it'll be in the right direction, because she'd shown them."
SUBJECT = "Elephants touching the bones of a dead elephant with their trunks."
PARTS = {"nucleus": "Itsabottletop", "membrane": "Roundandup", "cytoplasm": ("Dig", "even"), "sky": "Readyornotthen"}
ORIGIN = {
    "maker": "living elephants, and dry grass with a path through it",
    "today": "a family that stops for somebody who isn't there",
    "needs": "a plain where the way to the water has been learned",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BONE, GRASS, ELEPHANT = W.TEAMS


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


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


HERD = ((0.02, 1.20), (1.07, 1.12), (2.09, 1.24), (3.14, 1.16), (4.17, 1.20), (4.71, 0.52), (5.27, 1.14))


def elephant(w, a, k, q):
    """From above: two ears, a long back, and a trunk that has got there first."""
    o = at(math.cos(a), math.sin(a), 0); s = at(-math.sin(a), math.cos(a), 0); r0 = 985 if k > 0.7 else 790; C = lambda r, x=0.0, h=0.0: at(0, 0, 90) + o * r + s * x * k + Z * h * k
    P = curve([C(r0 - 215 * k, 0, 30), C(r0 - 120 * k, 0, 60), C(r0 - 10, 0, 40)], 560, 1060, 25); V = [(0, 108 * k), (0.4, 146 * k), (0.8, 140 * k), (1, 104 * k)]; tube_(w, P, V, "elephant", 34, 14, lambda t, f, i, q_: W.BLUE if i % 5 == 4 or abs(f) < 0.12 else ELEPHANT, Z)
    c = C(r0 - 300 * k, 0, 60); f = -o; w.part = "head"; ball(w, c, (s, Z, f), (90 * k, 78 * k, 96 * k), int(80 * k ** 1.4), (31, 18, 31), lambda i, d: W.BLUE if i % 9 == 0 else ELEPHANT)
    for m in (-1, 1):
        for h in range(6):                                                 # an ear, spread out flat
            r = (24 + 29 * h) * k; J = max(2, int(2.5 * r / 34))
            for j in range(J):
                t = -1.05 + 2.5 * (j + 0.5) / J; d = s * m * math.cos(t) + o * math.sin(t); w.part = "ear"; w.plate(hold(C(r0 - 300 * k, 122 * m, 34 + 5 * h) + d * r * (1.0 + 0.10 * math.sin(2 * t)), 474, 1118), Z, d, (2.5 * r / J * 0.88, 14, 25 * k), W.BLUE if h == 5 else ELEPHANT)
        w.part = "tusk"; w.rod([hold(C(r0 - 385 * k - 23 * i, (46 + 5 * i - 0.9 * i * i) * m, 26 + 3 * i), 474, 1118) for i in range(max(2, int(7 * k)))], 21, 21, 22, lambda i, *_: BONE, taper=lambda t: 1.2 - 0.6 * t)
        w.part = "eye"; w.plate(hold(c + W.unit(s * m * 0.8 + Z * 0.5 + f * 0.4) * 92 * k, 474, 1118), W.unit(s * m * 0.8 + Z * 0.5 + f * 0.4), f, (24, 20, 24), W.BLUE)
    b_ = 0.10 * math.sin(2.3 * q); K = [c + f * 88 * k, at(0, 0, 130) + o * 590 + s * 46 * math.sin(1.9 * q + 1), at(0, 0, 150) + o * 505 + s * 90 * math.sin(1.9 * q + 1), at(0, 0, 170) + at(math.cos(a + 0.24 + b_), math.sin(a + 0.24 + b_), 0) * 462]
    T = curve(K, 474, 1000, 23); tube_(w, T, [(0, 46 * k), (0.6, 30), (1, 21)], "trunk", 21, 13, lambda t, f_, i, q_: W.BLUE if i % 3 == 2 else ELEPHANT, Z)
    w.part = "tail"; w.rod([hold(C(r0 + 90 * k + 16 * i, 14 * math.sin(i + q), 30), 474, 1118) for i in range(3)], 18, 18, 16, GRASS)


def ground(w):
    for k in range(9):                                                     # grass, with a path worn in it
        r = 440 + 78 * k; n = int(math.tau * r / 72)
        for q in range(n):
            t = q / n * math.tau + 0.03 * k; p = at(r * math.cos(t), r * math.sin(t), -190 - 0.00022 * r * r); w.part = "ground"
            if np.linalg.norm(p) < 1112 and (q * 5 + k * 3) % 4:
                w.plate(p, Z, at(-math.sin(t), math.cos(t), 0), (66, 17, 62), W.BLUE if (q + 2 * k) % 9 == 0 else BONE if (q * 3 + k) % 5 == 0 else GRASS)
    for q in range(90):
        a = q * W.GOLDEN; r = 500 + 480 * ((q * 0.7549) % 1); z = -170 - 0.00022 * r * r; w.part = "grass"; w.rod([v for v in [at(r * math.cos(a) + 3 * i * math.sin(q), r * math.sin(a) + 3 * i * math.cos(q), z + 24 * i) for i in range(3 + q % 3)] if np.linalg.norm(v) < 1112], 24, 22, 22, BONE)
    for q in range(8):                                                     # her, or some of her
        a = 0.80 + q * math.tau / 7 if q < 7 else 2.9; c = at(610 * math.cos(a), 610 * math.sin(a), -120); g = at(math.cos(a + 0.9), math.sin(a + 0.9), 0); w.part = "bone"
        w.rod([hold(c + g * 25 * i + Z * (26 * math.sin(math.pi * (i + 3) / 6)), 474, 1100) for i in range(-3, 4)], 26, 26, 23, lambda i, *_: W.BLUE if i == 3 else BONE, taper=lambda t: 0.8 + 1.0 * abs(2 * t - 1) ** 2)


def build(w):
    for q, (a, k) in enumerate(HERD):
        elephant(w, a, k, q)
    ground(w)
    B.first(w, "eye", "tusk", "trunk", "head", "ear", "elephant", "tail", "bone", "ground", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "small": {"pos": at(40, -160, 900).tolist(), "target": at(0, -640, 60).tolist(), "fov": 84},
    "oldest": {"pos": at(-60, 360, 820).tolist(), "target": at(-420, 640, 60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Beetle", "Time"), ("Vinegaroon", "Charge"), ("Mouse", "Space"))]
HIVES = []
