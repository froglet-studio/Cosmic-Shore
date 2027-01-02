"""A fox asleep round the core, seen from straight above, with everybody's shoes round it.

There's a hundred and twenty. It hasn't got a pair.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "foxshoes"
SEED = 1624
NAME = "It Has Only Ever Wanted the Left One"
DESCRIPTION = "It started with a sandal. You leave your shoes on the step, you've been in the garden, and in the morning you've got one. And you think, well, I must have. And then there's the lady at number nine, she's got one. There's a man lost a running shoe that he'd just bought and he put a notice on the lamp post, and somebody wrote on it, and me. It was all down the road. They thought it was a person. Well, it was a fox. They found it at the back of the allotments, it's a hundred and twenty shoes, it's got them all laid out. There's some crocs. It'd been carrying them home one at a time at night in its mouth, for months, ever so carefully, there wasn't a mark on them. Nobody's got any idea what it's for. It was asleep in the middle. And people came down with a carrier bag and they had a look, and they talked to each other, and there was a good few that said, no, it's all right, it can keep it."
SUBJECT = "A living red fox in Berlin that stole more than a hundred shoes."
PARTS = {"nucleus": "Bootcaught", "membrane": "Onetallgentleman", "cytoplasm": ("Leaf", "even"), "sky": "Hebroughtflowers"}
ORIGIN = {
    "maker": "a living fox, and other people's shoes",
    "today": "a man who'd only just bought them",
    "needs": "the back of the allotments, in Zehlendorf",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHOE, OTHER, FOX = W.TEAMS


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


def man_(w, b, k, f, coat, skin, tag):
    """somebody standing: b the hem of the coat, k how tall the coat is, f where they look"""
    s = W.unit(np.cross(Y, f)); n = max(3, int(k / 34))
    for j in range(n):
        t = j / (n - 1); r = k * (0.33 - 0.13 * t)
        m = max(8, int(math.tau * r / 38))
        for i in range(m):
            a = i / m * math.tau; o = s * math.cos(a) + f * math.sin(a); p = b + Y * k * t + o * r; w.part = tag
            if 484 < np.linalg.norm(p) < 1130:
                w.plate(p, o, Y, (math.tau * r / m * 0.86, 20, k / (n - 1) * 0.84), W.BLUE if j == n - 2 and i % 3 == 0 else coat)
    h = b + Y * k * 1.26; w.part = tag + "face"; ball(w, h, (s, Y, f), (k * 0.15, k * 0.18, k * 0.16), 46, (k * 0.09, 17, k * 0.09), lambda i, d: coat if d[1] > 0.35 or d[2] < -0.3 else skin); return h, s


def fox(w):
    P = curve([ring(math.radians(205 - 200 * t), 650, 60) for t in np.linspace(0, 1, 14)], 600, 700, 22); tube_(w, P, [(0, 100), (0.2, 140), (0.75, 132), (1, 92)], "fox", 34, 11, lambda t, f, i, q: W.BLUE if i % 9 == 8 else FOX, Z)
    c = ring(math.radians(-14), 650, 150); f = W.unit(ring(math.radians(-14 - 82), 1) + ring(math.radians(-14), 1) * 0.10 + Z * 0.1); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (132, 96, 132), 210, (34, 14, 34), lambda i, d: W.BLUE if d[2] > 0.3 and abs(d[0]) > 0.55 else FOX); w.part = "snout"; w.rod([c + f * (124 + 21 * i) - u * 6 for i in range(6)], 92, 66, 21, lambda i, *_: W.BLUE if i in (1, 2) else FOX, normal=u, taper=lambda t: 1.15 - 0.6 * t); w.part = "nose"; w.plate(c + f * 250, W.unit(f + u * 0.6), s, (38, 24, 34), OTHER)
    for m in (-1, 1):
        w.part = "ear"; rd(w, [c - f * (34 + 25 * i) + s * m * (92 + 14 * i) + u * (62 + 10 * i) for i in range(6)], 92, 22, 27, lambda i, *_: OTHER if i > 3 else FOX, normal=u, taper=lambda t: 1.15 - 0.95 * t); w.part = "eye"; w.rod([c + f * (46 + 13 * i) + s * m * (62 - 7 * i) + u * (84 - 5 * i * i * 0.6) for i in range(4)], 20, 22, 16, OTHER)
    T = curve([ring(math.radians(212 + 104 * t), 700 - 40 * t, 140) for t in np.linspace(0, 1, 11)], 640, 760, 24)
    for i, p in enumerate(T):                                              # right round, over its feet
        t = i / (len(T) - 1); d = W.unit(T[min(i + 1, len(T) - 1)] - T[max(i - 1, 0)]); g = np.cross(Z, d); K = 40 + 120 * math.sin(math.pi * min(1, 0.10 + 0.86 * t)) ** 0.8
        for m in (-1, 1):
            for j in range(3):
                q = p + g * m * K * (0.17 + 0.32 * j) + d * 26 * j; w.part = "tail"
                if 486 < np.linalg.norm(q) < 1118:
                    w.plate(q, W.unit(Z + g * m * 0.3 * j), W.unit(g * m + d * 0.9), (22, 14, K * 0.36), W.BLUE if t > 0.80 else FOX)


def shoe(w, c, d, k, q):
    """one shoe, sole down: c its middle, d where the toe is"""
    g = np.cross(Z, d); C, E = ((SHOE, OTHER), (OTHER, SHOE), (OTHER, W.BLUE), (SHOE, W.BLUE))[q % 4]; w.part = "sole"
    rd(w, [c + d * k * (0.26 * (i - 2)) + g * k * 0.05 * math.sin(1.3 * i) - Z * 26 for i in range(6)], k * 0.62, 18, k * 0.25, E, normal=Z, taper=lambda t: 0.8 + 0.35 * math.sin(math.pi * t * 0.8) ** 2)
    w.part = "shoe"; rd(w, [c + d * k * (0.24 * i) + Z * (26 - 5 * i) for i in range(4)], k * 0.56, 56, k * 0.23, C, normal=Z, taper=lambda t: 1.05 - 0.3 * t)
    for m in (-1, 1):
        rd(w, [c - d * k * (0.10 + 0.22 * i) + g * m * k * 0.24 + Z * 22 for i in range(3)], 22, 70, k * 0.21, C, normal=g)
    w.plate(c - d * k * 0.66 + Z * 26, d, g, (k * 0.42, 22, 76), C); w.part = "lace"
    for i in range(3):
        w.plate(c + d * k * (0.02 + 0.17 * i) + Z * (66 - 5 * i), Z, g, (k * 0.09, 14, k * 0.42), W.BLUE if q % 2 else E)


def hoard(w):
    for r, n, z in ((910, 17, 10), (1000, 18, -190), (740, 13, -310)):
        for i in range(n):
            a = (i + 0.37 * (r % 7)) / n * math.tau; c = ring(a, r, z); b = a + 2.4 * i + r; shoe(w, c, W.unit(ring(a, 1) * math.cos(b) + ring(a + math.pi / 2, 1) * math.sin(b)), 158, i + r // 10)


def build(w):
    fox(w)
    hoard(w)
    B.first(w, "nose", "eye", "ear", "snout", "head", "tail", "fox", "lace", "shoe", "sole")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, -420, 980).tolist(), "target": at(540, -280, 120).tolist(), "fov": 80},
    "shoes": {"pos": at(-820, 560, 640).tolist(), "target": at(-720, 460, 0).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
