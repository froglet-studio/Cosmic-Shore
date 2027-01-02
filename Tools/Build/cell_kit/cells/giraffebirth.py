"""A giraffe standing over the core, and a calf that's on its way out and hasn't got very far to go now.

It's six feet.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "giraffebirth"
SEED = 1407
NAME = "It Is Six Feet Down and That Wakes It Up"
DESCRIPTION = "She's been carrying it for fifteen months. She hasn't lain down, that isn't how it's done. Two feet came out this morning, and then a nose, and she walked about for a bit with it looking round. Any minute now it's going to drop six feet on its head, and that breaks the cord and starts it breathing, and nobody has ever thought of a better way. It weighs as much as a man. It'll lie there steaming, and she will turn round and look at it, and her tongue will come down from a great height. In half an hour it's going to stand up, on legs that it's never seen before, in the wrong order. By teatime it can run. There are some others watching over the trees. You'd think they were pretending not to."
SUBJECT = "A giraffe giving birth to a calf standing up."
PARTS = {"nucleus": "Pram", "membrane": "Youmissedthecorner", "cytoplasm": ("Treetops", "even"), "sky": "Loweryet"}
ORIGIN = {
    "maker": "living giraffes, and grass that's soft to land on",
    "today": "somebody arriving from a height",
    "needs": "a plain with tall people standing about on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PALE, TREE, GIRAFFE = W.TEAMS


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


PATCHY = lambda t, f, i, q: PALE if i % 4 == 3 or (q + 2 * (i // 4)) % 4 == 3 else W.BLUE if (i * 3 + q) % 23 == 0 else GIRAFFE


def mum(w):
    P = curve([at(-500, 500, -40), at(-250, 640, -10), at(80, 700, 10), at(330, 700, 30), at(480, 700, 50)], 620, 900, 26); tube_(w, P, [(0, 124), (0.35, 168), (0.75, 172), (1, 138)], "giraffe", 36, 14, PATCHY)
    N = curve([P[-1] + at(10, 0, 10), at(640, 760, 110), at(820, 660, 190), at(920, 430, 240), at(900, 170, 280)], 760, 1050, 25); tube_(w, N, [(0, 126), (0.35, 86), (1, 62)], "neck", 29, 15, PATCHY, X)
    c = N[-1] + at(-26, -66, 34); f = W.unit(at(-0.74, -0.42, 0.52)); s, u = face_(w, c, f, 0.92, "giraffe", GIRAFFE, PALE, 7, 0.80)
    for m in (-1, 1):
        w.part = "horn"; w.rod([hold(c + s * m * 36 + u * (88 + 21 * i) - f * 14, 474, 1130) for i in range(4)], 24, 24, 20, lambda i, *_: TREE if i == 3 else GIRAFFE); w.part = "ear"; w.rod([hold(c + s * m * (82 + 21 * i) + u * (40 + 5 * i) - f * 26, 474, 1130) for i in range(4)], 38, 15, 20, PALE, normal=f)
    for K in ([P[-2] + Z * 80, at(520, 370, 170), at(540, 20, 180), at(500, -380, 190), at(520, -800, 200)], [P[-3] - Z * 90, at(560, 360, -130), at(520, 0, -150), at(560, -400, -150), at(530, -800, -150)],
              [P[2] + Z * 80, at(-470, 320, 190), at(-500, 0, 200), at(-460, -400, 210), at(-490, -800, 220)], [P[2] - Z * 90, at(-530, 290, -160), at(-480, -20, -180), at(-540, -400, -180), at(-500, -800, -190)]):
        leg_(w, K, [(0, 106), (0.2, 72), (0.5, 48), (0.9, 38), (1, 50)], "leg", GIRAFFE, PALE, 29, 16)
    T = curve([P[0] + at(-30, 90, 30), at(-640, 680, 40), at(-700, 780, 30)], 640, 1080, 23); w.part = "tail"; w.rod(T, 26, 26, 22, lambda i, *_: W.BLUE if i % 4 == 3 else GIRAFFE); w.rod([hold(T[-1] + at(-10 * i, 22 * (i + 1), 0), 500, 1110) for i in range(4)], 44, 30, 21, TREE)


def calf(w):
    P = curve([at(-620, 470, 20), at(-730, 330, 60), at(-780, 130, 90), at(-770, -60, 110)], 640, 900, 24); tube_(w, P, [(0, 92), (0.5, 98), (1, 70)], "calf", 28, 16, PATCHY, X); N = curve([P[-1], at(-750, -200, 140), at(-700, -330, 170)], 640, 900, 23); tube_(w, N, [(0, 62), (1, 42)], "calf neck", 23, 16, PATCHY, X)
    c = N[-1] + at(20, -46, 26); face_(w, c, W.unit(at(0.40, -0.72, 0.56)), 0.60, "calf", GIRAFFE, PALE, 5, 0.86)
    for m in (-1, 1):
        w.part = "calf ear"; w.rod([hold(c + at(-20, 26, 0) + W.unit(at(-0.3, 0.3, m)) * (56 + 19 * i), 474, 1130) for i in range(3)], 28, 14, 18, PALE); w.part = "calf leg"; w.rod(curve([P[-1] + at(-40, 10, 50 * m), at(-850, -200, 110 + 60 * m), at(-800, -400, 130 + 60 * m), at(-770, -560, 140 + 50 * m)], 620, 1040, 23), 32, 32, 22, lambda i, *_: PALE if i > 13 else W.BLUE if i % 5 == 4 else GIRAFFE)
        w.part = "calf horn"; w.plate(hold(c + at(-34, 44, 24 * m), 474, 1130), W.unit(at(-0.5, 0.8, 0)), Z, (18, 34, 18), TREE)


def plain(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 74 * i + 37 * (j % 2), 74 * j; p = at(x, -850 - 0.00007 * (x * x + z * z), z); w.part = "plain"
            if np.linalg.norm(p) < 1112:
                w.plate(p, Y, X, (66, 22, 66), W.BLUE if (i * 2 + j) % 8 == 0 else TREE if (i + j) % 3 else PALE)
    for q, (x, z, h) in enumerate(((-300, -800, 16), (60, -860, 19), (420, -760, 15))):                       # the others, behind some trees
        K = [at(x + 2.2 * i, -300 + 26 * i, z) for i in range(h)]; K = [v for v in K if 540 < np.linalg.norm(v) < 1108]; w.part = "far neck"; w.rod(K, 48, 40, 25, lambda i, *_: PALE if i % 3 == 2 else GIRAFFE, taper=lambda t: 1.3 - 0.5 * t); d = 1 if q != 1 else -1; w.rod([hold(K[-1] + at(d * 24 * i, 26 - 9 * i, 10), 500, 1112) for i in range(5)], 40, 36, 23, lambda i, *_: PALE if i == 4 else GIRAFFE)
        for m in (-1, 1):
            w.rod([hold(K[-1] + at(10 * m, 50 + 20 * i, 10), 500, 1112) for i in range(2)], 14, 14, 19, TREE)
    for q in range(9):
        a = math.pi * (1.12 + 0.76 * q / 8); c = at(840 * math.cos(a), -330 + 50 * math.sin(3 * q), 800 * math.sin(a)); c = hold(c, 700, 1000); w.part = "tree"
        for i, d in enumerate(W.fibonacci(30)):
            w.plate(hold(c + d * [112, 34, 80], 540, 1112), W.unit(d / [112, 34, 80]), W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (46, 20, 40), W.BLUE if i % 8 == 0 else TREE)
        w.rod([v for v in [c - Y * (50 + 25 * i) for i in range(20)] if 540 < np.linalg.norm(v) < 1108], 26, 26, 24, PALE)


def build(w):
    mum(w)
    calf(w)
    plain(w)
    B.first(w, "giraffe eye", "calf eye", "calf nose", "calf ear", "calf horn", "calf head", "giraffe nose", "horn", "ear", "giraffe head", "neck", "calf neck", "calf", "calf leg", "leg", "giraffe", "tail", "far neck", "tree", "plain")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "calf": {"pos": at(-360, -160, 1120).tolist(), "target": at(-740, -120, 120).tolist(), "fov": 84},
    "face": {"pos": at(420, 200, 1100).tolist(), "target": at(820, 120, 320).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Swallow", "Space"))]
HIVES = []
