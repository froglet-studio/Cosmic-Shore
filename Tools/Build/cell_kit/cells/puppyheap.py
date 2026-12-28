"""Looking down on seven puppies asleep in a ring round the core, with their feet in each other's ears.

The core's the warm bit.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "puppyheap"
SEED = 1412
NAME = "Whose Leg Is This"
DESCRIPTION = "There were seven when they went to sleep, and it's thought there still are. They can't make their own heat yet, so they've got it all in the middle and they're lying round it. Somebody's dreaming, he's running very fast with one foot. Somebody's got somebody's ear in his mouth and has forgotten to do anything about it. Every few minutes the one on the outside gets cold and climbs over the top of everybody and burrows in, and then there's a new one on the outside. It goes round like that all night. Nobody minds. They smell of biscuits. Their mother's in the kitchen having ten minutes. She has left them for ten minutes before. She's got her ears up."
SUBJECT = "A litter of puppies asleep in a heap in a dog basket."
PARTS = {"nucleus": "Dotheycomeinones", "membrane": "Bakehouse", "cytoplasm": ("Playroom", "even"), "sky": "Bedroom"}
ORIGIN = {
    "maker": "living dogs, small ones, and something soft to be in",
    "today": "a warm place that everyone takes turns to be in the middle of",
    "needs": "a basket somebody has made very untidy",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PALE, BLANKET, PUPPY = W.TEAMS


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


def pup(w, a, spin, k, q):
    """On its side in the ring, nose towards somebody's back."""
    r0 = 740 + 22 * math.sin(2.7 * q); L = 0.30 * k; K = [at((r0 + dr) * math.cos(a + spin * t), (r0 + dr) * math.sin(a + spin * t), 40 + 24 * math.sin(3 * q)) for t, dr in ((-1.0 * L, 24), (-0.45 * L, 44), (0.15 * L, 34), (0.65 * L, 0))]
    P = curve(K, 580, 930, 24); g = lambda i: W.unit(P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]); spot = q % 3
    tube_(w, P, [(0, 92 * k), (0.35, 132 * k), (0.75, 122 * k), (1, 88 * k)], "pup", 32, 15, lambda t, f, i, j: W.BLUE if i % 5 == 4 else PALE if abs(f) > 1.9 or (spot == 1 and 0.4 < t < 0.7) or spot == 2 and (i + j) % 9 == 0 else PUPPY, Z)
    f = W.unit(g(len(P) - 1) + W.unit(-P[-1]) * (0.35 + 0.25 * math.sin(q))); c = P[-1] + f * 84 * k + Z * 34; s = W.unit(np.cross(Z, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (98 * k, 86 * k, 96 * k), int(92 * k), (30, 17, 30), lambda i, d: PALE if abs(d[0]) < 0.20 and d[1] > 0 else W.BLUE if i % 11 == 0 else PUPPY)
    w.part = "muzzle"; w.rod([hold(c + f * (92 * k + 20 * i) + u * 4, 480, 1100) for i in range(3)], 66 * k, 52 * k, 20, PALE, taper=lambda t: 1.05 - 0.2 * t); w.part = "nose"; w.plate(hold(c + f * (92 * k + 60) + u * 18, 480, 1100), f, s, (22, 18, 32), BLANKET)
    for m in (-1, 1):
        w.part = "eye"; w.rod([hold(c + W.unit(s * m * 0.45 + u * 0.72 + f * 0.50) * 100 * k + s * m * 13 * j, 480, 1110) for j in range(-1, 2)], 11, 15, 12, W.BLUE); w.part = "ear"; w.rod([hold(c + s * m * (78 + 17 * j) * k + u * (52 - 18 * j) * k - f * (6 + 4 * j), 480, 1105) for j in range(4)], 54 * k, 17, 21, lambda j, *_: W.BLUE if j == 3 else PALE if spot == 0 else PUPPY, normal=W.unit(u + s * m * 0.6), taper=lambda t: 0.9 + 0.25 * math.sin(math.pi * t))
    side = 1 if math.sin(5.1 * q) > 0 else -1                              # legs, belonging to anybody
    for i0, d0 in ((int(0.22 * len(P)), 0.4), (int(0.78 * len(P)), -0.3)):
        for m in (-1, 1):
            o = W.unit(P[i0]) * (1 if m > 0 else -1); d = W.unit(o + g(i0) * (d0 * spin * 0 + (0.9 if i0 < len(P) / 2 else -0.5) * -1) + Z * 0.55); w.part = "leg"; w.rod([hold(P[i0] + o * 96 * k + Z * 56 + d * 22 * j, 480, 1108) for j in range(5)], 42 * k, 40 * k, 21, lambda j, *_: PALE if j > 3 else W.BLUE if j == 1 else PUPPY)
    T = [P[0] - g(0) * (92 * k + 20 * j) + Z * (20 + 9 * j) + W.unit(P[0]) * side * 3.2 * j * j for j in range(7)]; w.part = "tail"; w.rod([hold(v, 480, 1108) for v in T], 26, 26, 20, lambda j, *_: PALE if j > 4 else PUPPY, taper=lambda t: 1.3 - 0.7 * t)


def basket(w):
    for k in range(5):                                                     # a blanket, in folds
        r = 480 + 100 * k; n = int(math.tau * r / 74)
        for q in range(n):
            a = q / n * math.tau + 0.03 * k; z = -150 - 0.00010 * r * r + 30 * math.sin(7 * a + 1.1 * k); p = at(r * math.cos(a), r * math.sin(a), z); w.part = "blanket"
            if np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(Z + at(-math.sin(a), math.cos(a), 0) * -0.5 * math.cos(7 * a + 1.1 * k)), at(math.cos(a), math.sin(a), 0), (62, 20, 90), W.BLUE if (q + k) % 8 == 0 else PALE if (q // 2 + k) % 4 == 0 else BLANKET)
    for h in range(7):                                                     # a basket, chewed
        r = 990 + 8 * h; z = -120 + 40 * h; n = 74
        for q in range(n):
            a = (q + 0.5 * (h % 2)) / n * math.tau; p = at(r * math.cos(a), r * math.sin(a), z); w.part = "basket"
            if np.linalg.norm(p) < 1112 and not (h > 3 and 1.15 < a < 1.75) and (q + h) % 2:
                w.plate(p, at(math.cos(a), math.sin(a), 0.2), at(-math.sin(a), math.cos(a), 0), (30, 20, 74), W.BLUE if (q + 3 * h) % 11 == 0 else BLANKET)
    c = at(60, 900, 290); w.part = "slipper"                                # evidence
    for i in range(-3, 5):
        for j in range(-1, 2):
            w.plate(hold(c + at(30 * i, 30 * j * (1 - 0.05 * i * i * 0.5), 4 * j * j), 480, 1112), Z, X, (26, 20, 27), W.BLUE if i == 4 else PALE)


def build(w):
    for q in range(7):
        pup(w, 0.35 + q * math.tau / 7, 1 if q % 3 != 1 else -1, 1.0 if q != 4 else 0.86, q)
    basket(w)
    B.first(w, "eye", "nose", "muzzle", "ear", "head", "leg", "pup", "tail", "slipper", "basket", "blanket")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "one": {"pos": at(520, 520, 900).tolist(), "target": at(520, 480, 60).tolist(), "fov": 76},
    "low": {"pos": at(-520, -560, 860).tolist(), "target": at(-560, -420, 40).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Ladybird", "Charge"), ("Beetle", "Space"))]
HIVES = []
