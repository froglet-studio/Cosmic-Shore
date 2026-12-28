"""A red squirrel on a piece of bark in the middle of a lake, with its tail up over the core for a sail.

It's not going to let on that it can't swim.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "squirrelsail"
SEED = 1574
NAME = "There Is a Bit of a Breeze Getting Up"
DESCRIPTION = "There's nuts on the other side. It can see them. It's gone all the way round before and it took a week. So it's got a bit of bark, and it's got it down to the edge, and it's looked at it. It's got on. It's a very small boat and it's gone down at one side. And it's sat up straight in the middle, and it's put its tail up. That's all you've got to do. Linnaeus said so, he put it in his book. He'd never seen it, a man had told him, and somebody had told the man. They say that if there's too much wind they all go over, and it's a good day for the people on the bank, they go home with a coat. It's a story. A squirrel can swim, if it has to, it just looks awful. But this one's half way. It's got its paws on its tummy. It's going along very nicely, and it's thought of something. It doesn't know how you stop."
SUBJECT = "Red squirrel crossing a lake on a piece of bark using its tail as a sail, folklore told by Linnaeus and Olaus Magnus."
PARTS = {"nucleus": "Paddlefaster", "membrane": "Hydrodam", "cytoplasm": ("Treasurefleet", "streams"), "sky": "Nutgatherers"}
ORIGIN = {
    "maker": "a living squirrel, and a story about one",
    "today": "somebody who's read about it",
    "needs": "a lake in Lapland, on the way to the nuts",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LAKE, BARK, SQUIRREL = W.TEAMS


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


def squirrel(w):
    P = curve([at(-300, -470, 330), at(-60, -420, 430), at(200, -380, 440), at(470, -260, 420), at(600, -60, 380)], 560, 780, 20) ; P = curve([at(330, -500, 200), at(500, -400, 240), at(590, -190, 250), at(560, 20, 260)], 560, 780, 20)
    tube_(w, P, [(0, 118), (0.3, 170), (0.7, 142), (1, 92)], "squirrel", 32, 13, lambda t, f, i, q: W.BLUE if i % 6 == 5 or (math.cos(f) < -0.6 and i % 2) else SQUIRREL, X)
    c = at(560, 190, 320); f = W.unit(at(0.50, -0.02, 0.86)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (118, 110, 132), 220, (29, 15, 29), lambda i, d: W.BLUE if i % 14 == 0 or (d[1] < -0.5) else SQUIRREL)
    w.part = "nose"; w.rod([c + f * (122 + 17 * i) - u * (16 + 3 * i) for i in range(4)], 74, 62, 17, lambda i, *_: BARK if i == 3 else SQUIRREL, taper=lambda t: 1.15 - 0.5 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.78 + u * 0.26 + f * 0.55); w.part = "eye"; w.plate(c + o * 126, o, u, (48, 22, 48), BARK); w.plate(c + o * 148, o, u, (26, 17, 26), W.BLUE); w.part = "ear"; rd(w, [c + s * m * (62 + 5 * i) + u * (104 + 23 * i) - f * 22 for i in range(7)], 58, 18, 23, lambda i, *_: W.BLUE if i > 4 else SQUIRREL, normal=f, taper=lambda t: 1.25 - 0.95 * t)
        for j in (-1, 0, 1):
            w.part = "whisker"; rd(w, [c + f * 150 + s * m * (36 + 23 * i) + u * (12 * j - 10 + 4 * i * j) for i in range(6)], 10, 10, 23, W.BLUE)
        w.part = "arm"; A = curve([at(600, -20, 250 + 110 * m), at(720, -120, 330 + 90 * m), at(700, -200, 400 + 30 * m)], 560, 1000, 20); w.rod(list(A), 56, 50, 20, lambda i, *_: BARK if i > len(A) - 3 else SQUIRREL)    # its paws on its tummy
        w.part = "foot"; rd(w, [at(520 + 34 * i, -560, 260 + 120 * m) for i in range(7)], 62, 36, 33, lambda i, *_: W.BLUE if i == 6 else SQUIRREL)
    T = curve([at(330, -480, 160), at(60, -560, 60), at(-330, -480, 20), at(-620, -180, 0), at(-640, 200, 0), at(-440, 540, 0), at(-60, 720, 0), at(250, 680, 30), at(400, 560, 60)], 540, 780, 24); L = len(T); w.part = "tailbone"; w.rod(list(T), 60, 56, 24, lambda i, *_: W.BLUE if i % 6 == 5 else SQUIRREL, taper=lambda t: 0.8 + 0.5 * math.sin(math.pi * t))
    for i in range(3, L - 1):                                              # it's put its tail up
        t = i / (L - 1); d = W.unit(T[i + 1] - T[i - 1]); g = W.unit(T[i]); n = 1 + int(5.2 * math.sin(math.pi * min(1, 0.10 + 0.92 * t)) ** 0.8)
        for m in (-1, 1):
            for k in range(1, (n if m > 0 else max(1, n // 2)) + 1):
                p = T[i] + g * m * (22 + 33 * k) + d * 12 * k - Z * 5 * k; w.part = "brush"
                if 492 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(Z + g * m * 0.2), W.unit(g * m + d * 0.4), (21, 13, 34), W.BLUE if k == n else SQUIRREL)


def boat(w):
    for i in range(17):                                                    # it's a very small boat
        t = i / 16; x = -640 + 1330 * t; hw = 330 * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.6; n = max(3, int(2 * hw / 72))
        for j in range(n):
            v = (j + 0.5) / n * 2 - 1; p = at(x, -650 + 95 * v * v + 60 * (2 * t - 1) ** 4 - 30 * t, 180 + hw * v); w.part = "bark"
            if 520 < np.linalg.norm(p) < 1108:
                w.plate(p, W.unit(Y - Z * 0.55 * v), X, (2 * hw / n * 0.88, 20, 74), W.BLUE if (i + 2 * j) % 7 == 0 else BARK)
    for k in range(13):
        for i in range(25):
            x = -1010 + 84 * i; z = -720 + 122 * k; p = at(x, -760 + 22 * math.sin(0.011 * x + 1.1 * k), z); w.part = "lake"
            if np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(Y - X * 0.22 * math.cos(0.011 * x + 1.1 * k)), X, (100, 14, 74), W.BLUE if (3 * i + k) % 11 == 0 else LAKE)


def build(w):
    squirrel(w)
    boat(w)
    B.first(w, "eye", "whisker", "ear", "nose", "head", "arm", "foot", "squirrel", "tailbone", "brush", "bark", "lake")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 240, 1080).tolist(), "target": at(560, 120, 300).tolist(), "fov": 82},
    "tail": {"pos": at(-760, 420, 900).tolist(), "target": at(-420, 300, 0).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Dragonfly", "Time"), ("Heron", "Charge"), ("Tern", "Space"))]
HIVES = []
