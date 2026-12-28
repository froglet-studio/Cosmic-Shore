"""A black bear on its back in a garden hammock with the core on its tummy, held on with all four feet.

It took four goes. It's not getting off now.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bearhammock"
SEED = 1584
NAME = "It Took Four Goes"
DESCRIPTION = "There's a bit of string between two trees with a cloth on it. It's been watching that all summer. There's a man gets in it on Sundays. He just gets in it, he sort of sits and leans back, and he goes to sleep with his hat on. So he's gone to work, and it's come out of the wood and had a good look. It put one paw on, and the thing went away. It came back. It put its tummy on it and went straight over the top and landed on its head. It sat there and thought about that. It had another go from the other side. It got its front half in, and its back half was walking along on the ground. And then it did it. It leaned back. And it's lovely. It's swinging, there's sky, there's a leaf coming down. It doesn't dare move. It's got all four feet in the air holding on to a bit of nothing. The man's back. He's in the kitchen window, and he's going to have to have his Sunday on a chair."
SUBJECT = "Black bear climbing into a garden hammock in New Jersey and lying on its back."
PARTS = {"nucleus": "Donotdisturb", "membrane": "Heisnothim", "cytoplasm": ("Leaf", "even"), "sky": "Halfwayisfar"}
ORIGIN = {
    "maker": "a living black bear, and somebody else's hammock",
    "today": "somebody who watched how it's done",
    "needs": "a back garden in New Jersey, on a Thursday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GARDEN, HAMMOCK, BEAR = W.TEAMS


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


def rd(w, V, *a, **k):
    """a rod through the points that are inside the world"""
    V = [v for v in V if 484 < np.linalg.norm(v) < 1125]
    if len(V) > 1:
        w.rod(V, *a, **k)


def flier(w, c, f, n, k, col, tip, tag, flap=0.0):
    """a bird on the wing, seen flat: c its middle, f where it goes, n the side that faces you"""
    s = np.cross(n, f); P = curve([c - f * k * 0.50, c - f * k * 0.1, c + f * k * 0.35, c + f * k * 0.62], 500, 1100, max(13, k * 0.13)); tube_(w, P, [(0, k * 0.07), (0.4, k * 0.19), (0.75, k * 0.13), (1, k * 0.07)], tag, k * 0.13, 13, lambda t, g, i, q: W.BLUE if i % 4 == 3 else col, n)
    h = c + f * k * 0.74; w.part = tag + "head"; ball(w, h, (s, n, f), (k * 0.10, k * 0.10, k * 0.13), 22, (k * 0.09, 13, k * 0.09), lambda i, d: tip); w.part = tag + "bill"; rd(w, [h + f * k * (0.15 + 0.08 * i) for i in range(2)], k * 0.07, k * 0.06, k * 0.08, W.BLUE)
    for m in (-1, 1):
        for i in range(1, 8):
            t = i / 7; b = c + s * m * k * (0.12 + 0.95 * t) + f * k * (0.22 + 0.10 * math.sin(math.pi * t) - 0.26 * t * t) + n * flap * k * t; L = 3 if t < 0.8 else 2
            for j in range(L):
                p = b - f * k * 0.17 * j; w.part = tag + "wing"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(n - s * m * flap), f, (k * 0.125, 13, k * 0.15), W.BLUE if j == L - 1 and i % 2 else tip if t > 0.8 else col)
    for j in (-1, 0, 1):
        w.part = tag + "tail"; rd(w, [c - f * k * (0.55 + 0.11 * i) + s * j * k * (0.05 + 0.04 * i) for i in range(3)], k * 0.09, 13, k * 0.10, lambda i, *_: W.BLUE if i == 2 else col, normal=n)


def eye_(w, c, o, u, k, dark, tag="eye"):
    w.part = tag; w.plate(c, o, u, (k, 22, k), dark); w.plate(c + o * 22, o, u, (k * 0.5, 17, k * 0.5), W.BLUE)


def disc_(w, c, n, r, col, tag, m=10, th=14):
    """a flat round of two rows"""
    g = W.unit(np.cross(n, Y + X * 0.013)); h = np.cross(g, n); w.part = tag
    for rr, k in ((0.72, m), (0.28, max(4, m // 3))):
        for i in range(k):
            e = i / k * math.tau; o = g * math.cos(e) + h * math.sin(e); p = c + o * r * rr
            if 484 < np.linalg.norm(p) < 1135:
                w.plate(p, n, o, (math.tau * r * rr / k * 0.88, th, r * 0.42), col)


def sling(x):
    return -660 + 0.00092 * x * x


def bear(w):
    P = curve([at(-560, -330, 60), at(-330, -500, 60), at(20, -580, 60), at(390, -450, 70), at(630, -160, 90), at(660, 90, 110)], 570, 720, 20); tube_(w, P, [(0, 110), (0.2, 176), (0.55, 214), (0.85, 170), (1, 108)], "bear", 36, 8, lambda t, f, i, q: W.BLUE if i % 7 == 6 else BEAR, Y)
    c = at(620, 370, 230); f = W.unit(at(-0.22, 0.10, 0.97)); u = W.unit(at(0.22, 0.97, 0)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"; ball(w, c, (s, u, f), (218, 200, 186), 440, (35, 15, 35), lambda i, d: W.BLUE if i % 14 == 0 else BEAR)
    w.part = "muzzle"; w.rod([c + f * (176 + 21 * i) - u * (50 + 2 * i) for i in range(5)], 108, 86, 21, lambda i, *_: W.BLUE if i < 2 else HAMMOCK, taper=lambda t: 1.1 - 0.25 * t); w.part = "nose"; w.plate(c + f * 286 - u * 38, f, s, (40, 24, 58), GARDEN)
    for m in (-1, 1):
        o = W.unit(s * m * 0.46 + u * 0.28 + f * 0.86); eye_(w, c + o * 206, o, u, 54, HAMMOCK); k = c + s * m * 172 + u * 164 - f * 24; disc_(w, hold(k, 500, 1090), f, 66, W.BLUE, "earin", 9, 26); w.part = "ear"
        for i in range(9):
            e = math.pi * (-0.1 + 1.2 * i / 8); w.plate(hold(k + (s * math.cos(e) + u * math.sin(e)) * 78, 484, 1120), W.unit(f + u * 0.1), s * -math.sin(e) + u * math.cos(e), (30, 34, 26), BEAR)
        for x0, K in ((440, (at(420, -330, 170 + 130 * m), at(390, -90, 410 + 110 * m), at(300, 110, 490 + 90 * m), at(230, 220, 510 + 80 * m))), (-420, (at(-420, -350, 170 + 130 * m), at(-520, -90, 360 + 120 * m), at(-430, 110, 470 + 100 * m), at(-340, 210, 500 + 90 * m)))):   # all four feet in the air
            A = curve(list(K), 520, 900, 21); tube_(w, A, [(0, 92), (0.5, 60), (0.9, 54), (1, 48)], "limb", 28, 11, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else BEAR, X); e = A[-1]; d = W.unit(A[-1] - A[-4]); g = W.unit(np.cross(d, Z))
            for j in range(5):
                disc_(w, hold(e + d * 24, 500, 1000), W.unit(d + Z * 0.8), 62, HAMMOCK, "pad", 9, 20) if j == 0 else None; w.part = "claw"; rd(w, [hold(e + d * (34 + 17 * i) + g * (j - 2) * 26, 484, 1000) for i in range(3)], 17, 17, 18, W.BLUE)


def hammock(w):
    for i in range(-15, 16):                                               # a bit of string with a cloth on it
        x = 50 * i; t = abs(i) / 15; hw = 290 * (1 - t ** 3) + 40; n = max(2, int(2 * hw / 66)); y = -800 + 0.00115 * x * x
        for j in range(n):
            v = (j + 0.5) / n * 2 - 1; p = at(x * 1.12, y + 110 * v * v, 60 + hw * v); w.part = "hammock"
            if 500 < np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(Y - X * 0.0021 * x - Z * 0.5 * v), X, (2 * hw / n * 0.86, 17, 52), W.BLUE if j % 2 == 0 else HAMMOCK)
    for m in (-1, 1):
        for q in range(5):
            a = at(860 * m, -500, 60 + 60 * (q - 2)); b = at(985 * m, -60, 10); w.part = "string"; rd(w, [a + (b - a) * i / 9 for i in range(10)], 14, 14, 44, W.BLUE)
        T = [at(1000 * m, -400 + 58 * i, -20) for i in range(16)]; T = [v for v in T if np.linalg.norm(v) < 1090]
        for i, v in enumerate(T):
            for j in range(10):
                b = j / 10 * math.tau; o = at(math.cos(b), 0, math.sin(b)); w.part = "trunk"
                if np.linalg.norm(v + o * 74) < 1150:
                    w.plate(v + o * 74, o, Y, (42, 20, 53), W.BLUE if (i + 3 * j) % 11 == 0 else GARDEN)
        for i in range(90):
            d = W.fibonacci(90)[i]; p = at(690 * m, 700, -60) + d * np.array(1.0) * 210; w.part = "leaf"
            if 560 < np.linalg.norm(p) < 1120:
                w.plate(p, d, W.unit(np.cross(d, Z) + d * 0.3), (62, 14, 78), W.BLUE if i % 7 == 0 else GARDEN)


def build(w):
    bear(w)
    hammock(w)
    B.first(w, "nose", "eye", "earin", "ear", "muzzle", "head", "pad", "claw", "limb", "bear", "hammock", "string", "trunk", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 120, 1130).tolist(), "target": at(600, -20, 200).tolist(), "fov": 84},
    "under": {"pos": at(-300, -960, 560).tolist(), "target": at(0, -560, 60).tolist(), "fov": 94},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Butterfly", "Time"), ("Swallow", "Charge"), ("Bee", "Space"))]
HIVES = []
