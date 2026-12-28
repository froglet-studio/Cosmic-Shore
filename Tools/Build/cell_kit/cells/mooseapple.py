"""A moose with its front half up an apple tree and the core among the apples, and it isn't coming down.

The apples had been on the ground a fortnight. That was the trouble.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mooseapple"
SEED = 1565
NAME = "It Had the Ones Off the Ground First"
DESCRIPTION = "They'd been lying there a fortnight, the apples. They'd gone brown, they'd gone soft, they'd got a smell like the back of a pub. And it ate all of them. It had about a bucket. And then it looked up, and there were some more. So it's got its antlers in and it's got its shoulders in and one leg over a branch, and it's stopped. It isn't frightened. It's thinking about it. There's somebody at the kitchen window with a cup of coffee going cold. They've rung the fire brigade, and the fire brigade said, what, another one. It takes four of them and a winch. They bend the tree down, and it walks out of it, backwards, very carefully, like somebody who's been told they're fine. It has a lie down on the lawn. It's there in the morning, with its legs out, and it doesn't want anybody to talk loudly."
SUBJECT = "moose drunk on fermented apples stuck in an apple tree, Sweden, Alces alces, elk"
PARTS = {"nucleus": "Whoturnsthemoff", "membrane": "Fourseasons", "cytoplasm": ("Moosecall", "even"), "sky": "Stagline"}
ORIGIN = {
    "maker": "living moose, and somebody's apple tree",
    "today": "somebody who'll be sorry in the morning",
    "needs": "a garden near Gothenburg, in September",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LAWN, TREE, MOOSE = W.TEAMS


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


def elk(w):
    P = curve([at(-600, 300, 40), at(-440, 600, 40), at(-140, 760, 40), at(160, 760, 60), at(400, 660, 90)], 620, 800, 21); tube_(w, P, [(0, 112), (0.25, 178), (0.6, 214), (0.85, 196), (1, 134)], "moose", 40, 13, lambda t, f, i, q: W.BLUE if i % 6 == 5 else MOOSE, Y)
    c = at(560, 590, 300); f = W.unit(at(0.44, -0.44, 0.78)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; L = 13
    for i in range(L):                                                     # it's thinking about it
        t = i / (L - 1); rr = 96 - 34 * math.sin(math.pi * min(1, t * 1.25)) * 0.6 + (26 * max(0, t - 0.6) / 0.4); p0 = c + f * (24 * i - 60) - u * 26 * t * t
        for j in range(12):
            b = j / 12 * math.tau; o = u * math.cos(b) + s * math.sin(b) * 0.8; p = p0 + o * rr
            if 480 < np.linalg.norm(p) < 1150:
                w.plate(p, o, f, (math.tau * rr / 12 * 0.86, 15, 21), W.BLUE if i % 5 == 4 else MOOSE)
    w.part = "bell"; w.rod([hold(c + f * 20 - u * (104 + 24 * i), 480, 1100) for i in range(5)], 50, 40, 24, lambda i, *_: W.BLUE if i == 4 else MOOSE, taper=lambda t: 1.2 - 0.7 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.86 + u * 0.46 + f * 0.2); w.part = "eye"; w.plate(c + f * 40 + o * 104, o, f, (34, 24, 40), TREE); w.plate(c + f * 40 + o * 126, o, f, (17, 18, 20), W.BLUE); w.part = "nostril"; w.plate(c + f * 246 - u * 20 + s * m * 34, f, u, (22, 22, 26), W.BLUE)
        w.part = "ear"; w.rod([c - f * 50 + s * m * (92 + 22 * i) + u * (56 + 9 * i) for i in range(5)], 60, 18, 23, lambda i, *_: W.BLUE if i == 4 else MOOSE, normal=f, taper=lambda t: 0.7 + 0.8 * math.sin(math.pi * t))
        b0 = c - f * 24 + u * 88 + s * m * 40; w.part = "antler"               # it's got its antlers in
        for i in range(8):
            for j in range(-2, 3):
                p = b0 + s * m * (28 + 31 * i) + u * (26 * math.sin(0.35 * i) + 9 * i) - f * (j * 33 * min(1, 0.25 + i / 5) + 20)
                if abs(j) <= i and 500 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(u - s * m * 0.35), s, (30, 17, 29), W.BLUE if i == 7 else TREE)
        for j in range(5):
            p = b0 + s * m * (120 + 36 * j) + u * (54 + 10 * j) + f * (60 + 6 * j); V = [p + (f * 0.85 + u * 0.5) * 22 * i for i in range(4)]; V = [v for v in V if 500 < np.linalg.norm(v) < 1110]; w.part = "tine"
            if len(V) > 1:
                w.rod(V, 26, 22, 21, lambda i, *_: W.BLUE if i == len(V) - 1 else TREE, taper=lambda t: 1.2 - 0.6 * t)
    for K in ([at(300, 610, 210), at(420, 380, 360), at(600, 170, 330), at(650, 60, 180)], [at(270, 620, -120), at(480, 420, -240), at(640, 160, -250), at(610, -90, -220)], [at(-540, 330, 170), at(-740, 40, 210), at(-640, -330, 210), at(-690, -680, 230)], [at(-540, 300, -120), at(-700, 0, -190), at(-600, -340, -190), at(-640, -700, -200)]):   # one leg over a branch
        A = curve(K, 520, 1030, 21); tube_(w, A, [(0, 124), (0.3, 80), (0.55, 50), (0.9, 42), (1, 54)], "leg", 27, 13, lambda t, f1, i, q: W.BLUE if i % 6 == 5 or t > 0.94 else MOOSE, X)


def apple(w):
    T = curve([at(520, -880, -120), at(560, -660, -90), at(500, -420, -230), at(470, -180, -400)], 540, 1080, 25); w.part = "trunk"; w.rod(list(T), 118, 112, 25, lambda i, *_: W.BLUE if i % 6 == 5 else TREE, taper=lambda t: 1.2 - 0.3 * t); n = 0
    for q in range(9):
        a = math.radians(-78 + 27 * q); K = [T[-1], at(520 + 120 * math.cos(a), 60 + 120 * math.sin(a) * 0.6, -360 + 24 * q), at(620 + 220 * math.cos(a), 250 + 300 * math.sin(a), -220 + 70 * q), at(560 + 330 * math.cos(a), 330 + 460 * math.sin(a), -60 + 74 * q)]
        C = curve(K, 560, 1080, 27); w.part = "bough"; w.rod(list(C), 44, 42, 27, lambda i, *_: W.BLUE if i % 7 == 6 else TREE, taper=lambda t: 1.4 - 0.8 * t)
        for j in range(2, len(C) - 1, 2):
            n += 1; b = n * W.GOLDEN; o = W.unit(at(math.cos(b), 0.5 * math.sin(2 * b), math.sin(b))); p = C[j] + o * 62; w.part = "leaf"
            if 520 < np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(o + Y * 0.4), W.unit(np.cross(o, Y + X * 0.2)), (32, 12, 56), W.BLUE if n % 6 == 0 else LAWN)
            if n % 4 == 0:
                p = C[j] - Y * 78; w.part = "apple"
                if 540 < np.linalg.norm(p) < 1080:
                    ball(w, p, (X, Y, Z), (36, 34, 36), 34, (24, 14, 24), lambda i, d: W.BLUE if d[1] > 0.9 else LAWN)
    for q in range(15):                                                    # they'd gone soft
        a = q * W.GOLDEN; r = 300 + 330 * ((q * 0.7549) % 1); p = at(r * math.cos(a) + 60, -800, r * math.sin(a) + 150); w.part = "windfall"
        if np.linalg.norm(p) < 1060:
            ball(w, p, (X, Y, Z), (36, 27, 36), 26, (26, 14, 26), lambda i, d: W.BLUE if i % 7 == 0 else TREE)
    for i in range(330):
        a = i * W.GOLDEN; r = 740 * math.sqrt((i + 0.5) / 330); p = at(r * math.cos(a), -850, r * math.sin(a)); b = 2.1 * a; w.part = "lawn"
        if np.linalg.norm(p) < 1105:
            w.plate(p, W.unit(at(0.35 * math.cos(b), 1, 0.35 * math.sin(b))), at(math.cos(b), 0, math.sin(b)), (28, 13, 62), W.BLUE if i % 10 == 0 else LAWN)


def build(w):
    elk(w)
    apple(w)
    B.first(w, "eye", "nostril", "antler", "tine", "bell", "ear", "head", "leg", "moose", "trunk", "apple", "windfall", "bough", "leaf", "lawn")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(720, 460, 1120).tolist(), "target": at(560, 480, 340).tolist(), "fov": 80},
    "tree": {"pos": at(1000, -60, 560).tolist(), "target": at(560, 120, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
