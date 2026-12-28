"""A potoroo hopping home over the core with a bundle of straw in its tail.

It has its hands full. They're quite small hands.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "potoroo"
SEED = 1446
NAME = "It Has Put the Bed in Its Tail"
DESCRIPTION = "It's making the bed. It found some good straw, and it scratched it up into a heap with its back feet, and kicked it on to its tail, and rolled the tail up round it, and now it's hopping home with a bale of hay behind it like somebody who's caught their coat on a hedge. It's about as big as a rabbit and it's a kangaroo. It eats truffles. It's very good at truffles. It eats two hundred sorts, and it leaves the seeds of them all over the wood, and the trees can't manage without, they've never said so. For ninety years everybody thought that there weren't any left. Then two students who were after something else had one turn up in the trap, on the first of December, in the rain."
SUBJECT = "A potoroo (bettong, rat-kangaroo) carrying nest straw in its tail."
PARTS = {"nucleus": "Allthewayround", "membrane": "Toadstools", "cytoplasm": ("Toadwood", "even"), "sky": "Fairyring"}
ORIGIN = {
    "maker": "living potoroos, and truffles for them to find",
    "today": "a tail that carries the shopping",
    "needs": "a dark wood with somebody busy in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STRAW, WOOD, POTOROO = W.TEAMS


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


def potoroo(w):
    P = curve([at(-560, 380, 0), at(-470, 610, 0), at(-180, 740, 0), at(170, 700, 20), at(430, 570, 40)], 620, 880, 23); tube_(w, P, [(0, 150), (0.2, 196), (0.5, 176), (0.8, 132), (1, 96)], "potoroo", 36, 13, lambda t, f, i, q: W.BLUE if i % 7 == 6 else POTOROO, Z)
    c = at(590, 520, 130); f = W.unit(at(0.84, -0.32, 0.44)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (98, 98, 132), 150, (30, 16, 30), lambda i, d: W.BLUE if i % 12 == 0 else POTOROO)
    w.part = "nose"; w.rod([hold(c + f * (126 + 20 * i) - u * (12 + 3 * i), 474, 1145) for i in range(9)], 74, 66, 20, lambda i, *_: WOOD if i == 8 else W.BLUE if i == 4 else POTOROO, normal=u, taper=lambda t: 1.2 - 0.65 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.80 + u * 0.36 + f * 0.46) * 116; d = W.unit(e - c); w.part = "eye"; w.plate(hold(e, 474, 1145), d, u, (36, 22, 36), WOOD); w.plate(hold(e + d * 18, 474, 1145), d, u, (18, 17, 18), W.BLUE)
        w.part = "ear"; g = W.unit(u * 0.82 + s * m * 0.5 - f * 0.25); w.rod([hold(c + g * (98 + 20 * i), 474, 1145) for i in range(6)], 86, 16, 20, lambda i, *_: W.BLUE if i == 5 else POTOROO, normal=W.unit(f + Z * 0.8 - g * 0.1), taper=lambda t: 1.1 * math.sqrt(max(0.1, 1 - t * t * 0.85)))
        leg_(w, [at(400, 490, 80 * m), at(520, 330, 100 * m + 40), at(590, 210, 90 * m + 60), at(500, 160, 60 * m + 80)], [(0, 54), (0.5, 34), (1, 28)], "hand", POTOROO, STRAW, 24, 13)
        leg_(w, [at(-480, 360, 110 * m), at(-420, 130, 170 * m), at(-640, -60, 175 * m), at(-650, -330, 170 * m)], [(0, 150), (0.35, 104), (0.7, 48), (1, 44)], "leg", POTOROO, POTOROO, 32, 13); w.part = "foot"; w.rod([hold(at(-690 + 24 * i, -360 - 1.5 * i, 170 * m), 474, 1130) for i in range(14)], 62, 34, 24, lambda i, *_: W.BLUE if i == 13 else STRAW if i > 10 else POTOROO, normal=Y, taper=lambda t: 1.1 - 0.4 * t)
    T = curve([at(-600, 330, 0), at(-780, 250, 0), at(-900, 90, 0), at(-900, -90, 0)], 640, 1000, 21); tube_(w, T, [(0, 78), (0.5, 44), (1, 32)], "tail", 25, 13, lambda t, f, i, q: W.BLUE if i % 5 == 4 else POTOROO, Z)
    C = at(-880, -190, 60)
    for i in range(44):                                                    # rolled round it twice, and a bit
        a = 1.45 - i / 44 * math.tau * 2.2; w.part = "tail"; w.plate(hold(C + at(108 * math.cos(a), 108 * math.sin(a), -60 + 2.7 * i), 474, 1130), at(math.cos(a), math.sin(a), 0), Z, (36, 26, 40), W.BLUE if i % 6 == 5 else POTOROO)
    for i, d in enumerate(W.fibonacci(90)):                                # the bed
        b = C + at(74 * d[0], 74 * d[1], 0); g = W.unit(at(0.35 * d[0], 0.35 * d[1], 1 if i % 2 else -1)); V = [v for v in [b + g * 25 * j for j in range(1, 10 + i % 4)] if 474 < np.linalg.norm(v) < 1135]; w.part = "straw"
        if len(V) > 2 and i % 2 == 0:
            w.rod(V, 15, 13, 25, lambda j, *_: W.BLUE if j == 8 else STRAW)
    for i in range(46):
        a = i * W.GOLDEN; g = W.unit(at(math.cos(a), math.sin(a), 0.5 * math.sin(2 * i))); w.part = "straw"; V = [v for v in [C + g * (128 + 23 * j) for j in range(4 + i % 5)] if 474 < np.linalg.norm(v) < 1138]
        if len(V) > 1:
            w.rod(V, 13, 13, 23, lambda j, *_: STRAW)


def wood(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 74 * i + 37 * (j % 2), 76 * j; p = at(x, -500 + 28 * math.sin(0.4 * i) * math.cos(0.5 * j) - 0.0002 * (x * x + z * z), z); w.part = "ground"
            if np.linalg.norm(p) < 1105:
                w.plate(p, Y, X, (66, 6, 66), W.BLUE if (2 * i + j) % 9 == 0 else STRAW if (5 * i + 3 * j) % 19 == 0 else WOOD)
    for q in range(17):                                                    # trunks, and nobody else about
        a = math.pi * (1.02 + 0.96 * q / 16); r = 850 + 60 * (q % 3); V = [at(r * math.cos(a) + 12 * math.sin(0.2 * i + q), -600 + 26 * i, r * math.sin(a) * 0.9) for i in range(46)]; V = [v for v in V if 500 < np.linalg.norm(v) < 1108]; w.part = "trunk"; w.rod(V, 66, 9, 26, lambda i, *_: W.BLUE if i % 8 == 7 else WOOD, normal=W.unit(at(V[0] @ X, 0, V[0] @ Z)), taper=lambda t: 1.3 - 0.5 * t)
    for q in range(9):                                                     # truffles, where they are, which is under
        a = 0.4 + q * 0.7; c = at(520 * math.cos(a), -690, 520 * math.sin(a)); w.part = "truffle"
        for d in W.fibonacci(18):
            w.plate(c + d * 44, d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (32, 16, 32), STRAW)


def build(w):
    potoroo(w)
    wood(w)
    B.first(w, "eye", "nose", "ear", "head", "hand", "foot", "straw", "tail", "leg", "potoroo", "truffle", "ground", "trunk")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 620, 1000).tolist(), "target": at(660, 480, 170).tolist(), "fov": 74},
    "bed": {"pos": at(-840, -60, 960).tolist(), "target": at(-860, -170, 60).tolist(), "fov": 72},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Gecko", "Charge"), ("Jerboa", "Space"))]
HIVES = []
