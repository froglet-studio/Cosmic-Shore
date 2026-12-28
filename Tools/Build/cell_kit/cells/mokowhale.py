"""A dolphin going over the core, looking back, and two whales underneath following it along the sand.

They'd been round four times. They only needed telling.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mokowhale"
SEED = 1744
NAME = "It Is Left at the Buoy and Then You Will See It"
DESCRIPTION = "It's a beach in New Zealand, and there's two whales come in too close. There's a mother and there's a calf. And there's a sandbank, and they can't find the way round it. And there's a man there, he's up to his waist, he's pushed them off, and they've come back. He's pushed them off again. He's had four goes. They're all tired. And they've been calling to each other, you can hear it. And there's a dolphin comes there, she's called Moko, she likes a ball. And she's come right in. She's had a word. He doesn't know what she said. And they've turned round. They've gone off behind her, along the edge of the sand, and there's a little gap, and she's took them through it. And they've gone. And she's come back in about ten minutes, and she's wanted to know where the ball was."
SUBJECT = "Moko the bottlenose dolphin leading two stranded pygmy sperm whales out to sea at Mahia Beach, New Zealand"
PARTS = {"nucleus": "Nobodybreatheout", "membrane": "Neverputmuchin", "cytoplasm": ("Bubbles", "even"), "sky": "Upwelling"}
ORIGIN = {
    "maker": "a living dolphin called Moko, and two living whales",
    "today": "a man up to his waist",
    "needs": "Mahia Beach in New Zealand, in March 2008",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, SAND, WHALE = W.TEAMS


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


def slab(w, tag, c, a, b, na, nb, ph, look, th=22):
    """a flat piece, na by nb plates, a and b its two edges"""
    A, C = W.unit(a), W.unit(b); la, lb = np.linalg.norm(a) / na, np.linalg.norm(b) / nb; n = np.cross(A, C)
    for i in range(na):
        for j in range(nb):
            p = c + A * la * (i + 0.5 - na / 2) + C * lb * (j + 0.5 - nb / 2); w.part = tag
            if ph(p) and 500 < np.linalg.norm(p) < 1104:
                w.plate(p, n, C, (la * 0.92, th, lb * 0.92), look(i, j))


ANY = lambda p: True

def dolphin(w):
    P = curve([at(-640, 430, 170), at(-430, 620, 190), at(-60, 740, 220), at(290, 700, 260), at(500, 560, 310)], 560, 1000, 21); tube_(w, P, [(0, 34), (0.3, 92), (0.65, 126), (0.9, 104), (1, 84)], "dolphin", 34, 26, lambda t, f, i, q: W.BLUE if i % 9 == 8 or math.sin(f) < -0.7 else SEA, Z)
    c = at(560, 510, 350); f = W.unit(at(0.45, -0.42, 0.80)); s, u = hd(w, c, f, (104, 100, 100), 160, (30, 26, 30), lambda i, d: SEA); w.part = "beak"; rd(w, [c + f * (96 + 21 * k) - u * 24 for k in range(6)], 56, 46, 21, lambda k, *_: W.BLUE if k == 0 else SEA, taper=lambda t: 1.15 - 0.4 * t); w.part = "smile"; rd(w, [c + f * (82 - 9 * k) + s * 52 + s * 6 * k - u * (46 - 6 * k) for k in range(4)], 20, 24, 22, WHALE)
    for m in (-1, 1):
        eye_(w, c + s * m * 88 + u * 6 + f * 40, W.unit(s * m + f * 0.7), u, 40, WHALE)
        w.part = "fluke"; rd(w, [at(-660 - 13 * k - (26 * k if m > 0 else 4 * k), 400 - (6 * k if m > 0 else 30 * k), 170) for k in range(7)], 76, 24, 28, lambda k, *_: W.BLUE if k == 6 else SEA, normal=Z, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "fin"; rd(w, [at(-60 - 17 * k, 860 + 23 * k, 210) for k in range(6)], 96, 26, 24, lambda k, *_: W.BLUE if k == 5 else SEA, normal=Z, taper=lambda t: 1.2 - 0.8 * t); rd(w, [at(290 - 20 * k, 570 - 21 * k, 320 + 8 * k) for k in range(6)], 74, 24, 24, SEA, normal=Z, taper=lambda t: 1.2 - 0.7 * t)


def whale(w, o, k, tag):
    """one of them, going the same way"""
    P = curve([o + at(-640, 60, 0) * k, o + at(-420, 0, 0) * k, o + at(0, -20, 0) * k, o + at(390, 10, 10) * k, o + at(560, 20, 20) * k], 530, 1060, 22); tube_(w, P, [(0, 40 * k), (0.3, 120 * k), (0.65, 172 * k), (0.92, 158 * k), (1, 104 * k)], tag, 42, 24, lambda t, f, i, q: W.BLUE if i % 9 == 8 else WHALE, Z)
    h = o + at(500, -10, 140) * k; w.part = "eye"; eye_(w, h, Z, Y, 50 * k + 6, SEA); w.part = "jaw"; rd(w, [o + at(600 - 26 * j, -110, 130 - 3 * j) * k for j in range(8)], 24, 26, 25 * k, SAND)
    w.part = "whale fin"; rd(w, [o + at(-170 - 18 * j, 150 + 20 * j, 0) * k for j in range(5)], 80 * k, 26, 26 * k, lambda j, *_: W.BLUE if j == 4 else WHALE, normal=Z, taper=lambda t: 1.2 - 0.8 * t); rd(w, [o + at(330 - 18 * j, -130 - 18 * j, 120) * k for j in range(5)], 74 * k, 26, 26 * k, WHALE, normal=Z, taper=lambda t: 1.2 - 0.6 * t)
    for m in (-1, 1):
        rd(w, [o + at(-650 - 16 * j, 70 + m * 27 * j, 0) * k for j in range(7)], 80 * k, 26, 28 * k, lambda j, *_: W.BLUE if j == 6 else WHALE, normal=Z, taper=lambda t: 1.1 - 0.6 * t)


def beach(w):
    for i in range(760):                                                   # there's a little gap
        a = i * W.GOLDEN; r = 880 * math.sqrt((i + 0.5) / 760); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -800 + 26 * math.sin(x / 120) * math.cos(z / 100) + (90 if z < -220 else 0), z); w.part = "sand"
        if np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y + X * 0.2 * math.cos(x / 120)), X, (56, 30, 56), W.BLUE if math.sin(z / 34 + x / 160) > 0.90 else SAND)
    for q, y in enumerate((-340, -270)):
        for m in (-1, 1):
            w.part = "wave"; rd(w, [at((560 + 34 * k) * m, y + 26 * math.sin(k * 0.9 + q), -160 + 60 * q) for k in range(14)], 34, 30, 33, lambda k, *_: W.BLUE if (k + q) % 3 == 0 else SEA)
    man_(w, at(850, -330, 130), 330, W.unit(at(-0.6, 0.2, 0.8)), SAND, WHALE, "man")
    for m in (-1, 1):
        w.part = "arm of his"; rd(w, [at(850 + 90 * m + 8 * m * k, -70 + 20 * k, 150) for k in range(7)], 40, 38, 23, SAND)


def build(w):
    dolphin(w)
    whale(w, at(60, -570, 60), 1.0, "mother")
    whale(w, at(-560, -330, 480), 0.50, "calf")
    beach(w)
    B.first(w, "eye", "smile", "beak", "fin", "fluke", "head", "dolphin", "jaw", "calf", "whale fin", "mother", "manface", "arm of his", "man", "wave", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(460, 640, 1160).tolist(), "target": at(400, 560, 260).tolist(), "fov": 78},
    "whales": {"pos": at(300, -300, 1240).tolist(), "target": at(80, -520, 260).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Krill", "Time"), ("Tern", "Charge"), ("Gull", "Space"))]
HIVES = []
