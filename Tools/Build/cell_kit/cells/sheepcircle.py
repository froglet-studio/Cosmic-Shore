"""Looking straight down on a lot of sheep walking round the core, all the same way, and one going the other way.

It's been twelve days. Nobody's told them why.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sheepcircle"
SEED = 1746
NAME = "The One at the Front Is Following the One at the Back"
DESCRIPTION = "There's a farm, and there's a lady, and she's got a camera on the sheep. And she's looked at it, and there's a few of them walking round in a ring. And she's thought, oh, they're having a game. And it's got dark. And she's looked in the morning and they're still at it, and there's more of them. It's all of them now. They've got a proper track worn. And it's gone on. It's day four, and it's day nine. They don't stop for each other. They've had professors. They've said it's an illness, and they've said it's an old gate. And there's one stood in the middle looking at them. And she's gone down and she's stood there as well, with a cup of tea. And she's come over a bit funny. And her husband's had to come and get her at dinner time."
SUBJECT = "A flock of sheep walking in a circle for twelve days on a farm in Inner Mongolia"
PARTS = {"nucleus": "Onemorerow", "membrane": "Fronds", "cytoplasm": ("Pappus", "even"), "sky": "Hundredandfour"}
ORIGIN = {
    "maker": "thirty living sheep, and one who's thought about it",
    "today": "a lady with a cup of tea",
    "needs": "a farm, for twelve days in November",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FENCE, FIELD, SHEEP = W.TEAMS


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


def hd(w, c, f, R, n, k, look, part="head"):
    """a round head that looks along f; gives back its side and its up"""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part; ball(w, c, (s, u, f), R, n, k, look); return s, u


def sheep(w, a, r, z, k, way, tag):
    """one, from above"""
    c = ring(a, r, z); d = ring(a + way * math.pi / 2, 1); s = np.cross(Z, d); w.part = tag
    for j, (e, h, n) in enumerate(((1.0, 0, 15), (0.84, 40, 13), (0.52, 66, 9), (0.16, 80, 4))):
        for i in range(n):
            t = i / n * math.tau; o = d * math.cos(t) * 118 * e * k + s * math.sin(t) * 76 * e * k; p = c + o + Z * h * k
            if 488 < np.linalg.norm(p) < 1104:
                w.plate(p, W.unit(W.unit(o) * e + Z * (1.1 - e)), W.unit(np.cross(Z, o)), (math.tau * 98 * e * k / n * 0.86, 24, 40 * k), W.BLUE if (i + 3 * j) % 11 == 0 else SHEEP)
    h = c + d * 150 * k + Z * 40 * k; w.part = tag + "head"; w.rod([h + d * 21 * i for i in range(4)], 66 * k, 56, 21, lambda i, *_: W.BLUE if i == 3 else FENCE, taper=lambda t: 1.15 - 0.4 * t)
    for m in (-1, 1):
        w.part = tag + "ear"; rd(w, [h + s * m * (50 + 20 * i) * k - d * 6 * i for i in range(3)], 32, 24, 19, W.BLUE); w.part = tag + "foot"
        for x in (-1, 1):
            q = 1 if x * m > 0 else -1; rd(w, [c + d * (72 * x + 22 * q * i) * k + s * m * 92 * k - Z * 34 for i in range(2)], 28, 28, 22, FENCE)


def field(w):
    for i in range(-12, 13):
        for j in range(-12, 13):
            p = at(86 * i, 86 * j, -330); q = math.hypot(86 * i, 86 * j)
            if np.linalg.norm(p) < 1104 and q > 440:
                w.part = "grass"; w.plate(p, Z, W.unit(X + Y * 0.2 * math.sin(i * j)), (78, 7, 78), W.BLUE if (3 * i + 7 * j) % 17 == 0 else FIELD)
    for r in (600, 790, 985):                                              # they've got a proper track worn
        n = int(math.tau * r / 60)
        for i in range(n):
            a = i / n * math.tau; w.part = "track"; w.plate(ring(a, r, -262 if r < 900 else -300), Z, ring(a, 1), (50, 16, 30), W.BLUE if i % 6 == 0 else FIELD)
    for q in range(4):
        a = q * math.pi / 2 + 0.3
        for i in range(9):
            for z in (-120, -50):
                g = a + (i - 4) * 0.045; w.part = "gate"; w.plate(ring(g, 1062, z), ring(g, 1), ring(g + math.pi / 2, 1), (38, 48, 48), W.BLUE if i in (0, 8) else FENCE)


def build(w):
    for q in range(8):
        sheep(w, q / 8 * math.tau, 605, 70 + 14 * (q % 2), 1.12, 1, "inside")
    for q in range(11):
        a = (q + 0.5) / 11 * math.tau
        if q == 3:
            sheep(w, a, 905, 40, 1.3, -1, "contrary")
        else:
            sheep(w, a, 880, -20 + 16 * (q % 2), 1.28, 1, "outside")
    field(w)
    B.first(w, "contraryhead", "contrary", "insidehead", "insideear", "insidefoot", "inside", "outsidehead", "outsideear", "outsidefoot", "outside", "gate", "track", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "near": {"pos": at(560, -420, 1000).tolist(), "target": at(420, -300, 0).tolist(), "fov": 86},
    "contrary": {"pos": at(-420, 700, 1060).tolist(), "target": at(-360, 640, 20).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Butterfly", "Time"), ("Swallow", "Charge"), ("Beetle", "Space"))]
HIVES = []
