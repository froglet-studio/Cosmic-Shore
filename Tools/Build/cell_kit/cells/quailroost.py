"""Quail asleep in a ring with their tails together and their heads out, and the core is where all the tails meet.

That's how they do it. It works out at every way at once.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "quailroost"
SEED = 1510
NAME = "Everybody Take a Direction"
DESCRIPTION = "It's got cold and there's thirteen of them, and they've gone round and round in the long grass until it's a bed. Then one of them backs in. Then the next one backs in next to it, and there's a lot of excuse me, and they go on backing in till it's a ring, shoulder to shoulder, with all the tails in the middle and all the heads out. It's warm in there. And whoever comes, from wherever he comes, there's somebody already looking at him. The last one can't find a gap. It walks round on top of everybody. It gets in in the end, it always does, you see the whole ring go out a bit and come in again. If you tread on it, it's like treading on a firework. There's one who isn't asleep. It's that one's turn."
SUBJECT = "Bobwhite quail roosting in a ring with their tails together."
PARTS = {"nucleus": "Fourposter", "membrane": "Weddingday", "cytoplasm": ("Snowflake", "even"), "sky": "Frost"}
ORIGIN = {
    "maker": "living quail, and grass long enough to sleep in",
    "today": "thirteen of them, who've done this before",
    "needs": "a winter field with a warm place in the middle",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FACE, GRASS, QUAIL = W.TEAMS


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


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def quail(w, c, f, u, k, awake=False):
    s = np.cross(u, f); w.part = "quail"
    ball(w, c, (s, u, f), (k * 0.98, k * 0.88, k * 1.25), 170, (k * 0.24, 15, k * 0.27), lambda i, d: W.BLUE if i % 9 == 0 else FACE if d[2] > 0.72 else QUAIL)
    h = c + f * k * 1.42 + u * k * 0.52; w.part = "head"; ball(w, h, (s, u, f), (k * 0.50, k * 0.48, k * 0.54), 70, (k * 0.21, 15, k * 0.21), lambda i, d: QUAIL if d[1] > 0.45 else FACE)
    w.part = "bill"; w.rod([h + f * k * (0.58 + 0.14 * i) - u * k * 0.05 * i for i in range(3)], k * 0.24, k * 0.22, k * 0.14, QUAIL, taper=lambda t: 1.2 - 0.7 * t)
    for m in (-1, 1):
        e = h + s * m * k * 0.44 + u * k * 0.16 + f * k * 0.22; w.part = "eye"; o = W.unit(e - h); w.plate(e + o * 10, o, f, (k * (0.24 if awake else 0.09), 17, k * 0.26), W.BLUE)
        for i in range(5):                                                 # wings, tucked
            for j in range(3):
                v = c + s * m * k * (1.03 - 0.05 * abs(j - 1)) + f * k * (0.55 - 0.32 * i) + u * k * (0.36 - 0.28 * j - 0.03 * i); w.part = "wing"; w.plate(v, W.unit(s * m + u * 0.25), f, (k * 0.24, 13, k * 0.27), W.BLUE if i == 4 else QUAIL)


def covey(w):
    n = 12
    for q in range(n):
        a = (q + 0.35) / n * math.tau; f = ring(a, 1); top = q == 4; quail(w, ring(a, 700 + 14 * math.sin(2.3 * q), 18 * math.sin(3 * q)), f, Z, 128, awake=q == 7)
        for j in (-1, 0, 1):
            d = W.unit(ring(a + 0.09 * j, -1) + Z * 0.15); w.part = "tail"; w.rod([ring(a + 0.07 * j, 546, 60) + d * 16 * i for i in range(3)], 34, 14, 16, W.BLUE if j == 0 else QUAIL, normal=Z)
    c = at(120, 640, 330); quail(w, c, W.unit(at(-1, 0.25, -0.1)), Z, 100)   # excuse me
    for m in (-1, 1):
        w.part = "leg"; w.rod([c + at(18 * m, 44 * m, -84 - 15 * i) for i in range(4)], 20, 20, 15, FACE)


def grass(w):
    for i in range(520):
        a = i * W.GOLDEN; r = 470 + 580 * math.sqrt((i + 0.5) / 520); p = ring(a, r, -190 - 0.10 * (r - 470)); b = a + 1.2 + 0.4 * math.sin(3 * i); w.part = "bed"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(Z + ring(b, 0.2)), ring(b, 1), (28, 9, 88), W.BLUE if i % 8 == 0 else GRASS)
    for q in range(54):                                                    # long enough to sleep in
        a = q / 54 * math.tau + 0.05 * math.sin(5 * q); r = 985 + 22 * math.sin(3 * q); L = 9 + q % 4; V = [ring(a + 0.02 * math.sin(q) * i, r - 0.9 * i * i, -190 + 44 * i) for i in range(L)]; w.part = "stem"; w.rod([v for v in V if np.linalg.norm(v) < 1110], 24, 14, 44, lambda i, *_: W.BLUE if i == L - 1 else GRASS, taper=lambda t: 1.3 - 0.8 * t)


def build(w):
    covey(w)
    grass(w)
    B.first(w, "eye", "bill", "head", "leg", "wing", "tail", "quail", "stem", "bed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-1060, 260, 460).tolist(), "target": at(-760, 100, 0).tolist(), "fov": 74},
    "over": {"pos": at(420, 820, 900).tolist(), "target": at(120, 560, 120).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Mouse", "Time"), ("Moth", "Charge"), ("Hare", "Space"))]
HIVES = []
