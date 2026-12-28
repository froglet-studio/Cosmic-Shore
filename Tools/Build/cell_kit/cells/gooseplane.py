"""Somebody in a very small aeroplane over the core, and three geese down each side of him.

They think he's their mother. He's from Clermont.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gooseplane"
SEED = 1625
NAME = "They Think It Is Up to Him"
DESCRIPTION = "There's a kind of goose that had stopped knowing the way. There weren't enough old ones left to show them. So there's a man, he sat in a shed with some eggs for a month and he talked to them, and when they came out he was the first thing they saw. So that's that. They followed him to the shops. And then he got a thing, it's a kite with a lawnmower on it and a chair, and he ran along a field with it, and he took off, and they all took off. They're right there. You could put your hand out. One of them did have a lean on him, on the wing, it was tired. He's got a scarf on. They went over a lot of France like that, there were people coming out of their houses. He'd got sandwiches. He says it's very quiet behind the noise. And he took them the whole way, and he came down in a marsh, and they had a look at it, and they went off with some other geese. And next year they did it without him."
SUBJECT = "Living geese flying in formation with a microlight aircraft on migration."
PARTS = {"nucleus": "Foramortgage", "membrane": "Airport", "cytoplasm": ("Feather", "streams"), "sky": "Noneofyourbusiness"}
ORIGIN = {
    "maker": "living geese, and one man who sat in a shed",
    "today": "a man from Clermont",
    "needs": "three hundred feet up, on the way to somewhere warm",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SKY, PLANE, GOOSE = W.TEAMS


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


def plane(w):
    for m in (-1, 1):                                                      # it's a kite
        for i in range(12):
            t = (i + 0.5) / 12; x = 800 * t; y = 850 - 130 * t - 60 * t * t
            for j in range(5):
                p = at(m * x, y - 10 * j, 330 - 250 * t - 74 * j * (1 - 0.35 * t)); w.part = "sail"
                if 484 < np.linalg.norm(p) < 1108:
                    w.plate(p, W.unit(Y + X * m * 0.25 + Z * 0.30), X, (64, 30, 68 * (1 - 0.3 * t)), W.BLUE if j == 0 or i % 4 == 3 else PLANE)
        w.part = "strut"; rd(w, [at(m * (20 + 36 * i), 560 + 21 * i, 260 - 6 * i) for i in range(9)], 18, 18, 40, W.BLUE)
    b = at(0, 560, 330); w.part = "seat"; w.rod([b + at(0, -26, 60 - 40 * i) for i in range(5)], 110, 50, 40, PLANE); w.part = "pilot"; w.rod([b + at(0, 26 + 26 * i, 0) for i in range(3)], 96, 70, 26, SKY); w.part = "face"; ball(w, b + at(0, 132, 14), (X, Y, Z), (48, 52, 48), 40, (28, 16, 28), lambda i, d: SKY if d[1] > 0.2 else GOOSE)
    w.part = "scarf"; w.rod([b + at(50 + 32 * i, 84 + 12 * math.sin(1.4 * i), -10 - 8 * i) for i in range(5)], 34, 16, 32, GOOSE)
    for m in (-1, 1):
        w.part = "arm"; w.rod([b + at(m * (54 + 14 * i), 70 + 24 * i, 26) for i in range(5)], 26, 26, 26, SKY); disc_(w, b + at(m * 130, -76, 70), X * m, 54, W.BLUE, "wheel", 9, 22)
    for i in range(18):
        a = i / 18 * math.tau; w.part = "prop"; w.plate(b + at(130 * math.cos(a), 20 + 130 * math.sin(a), -190), Z, at(-math.sin(a), math.cos(a), 0), (18, 14, 42), W.BLUE)


def goose(w, c, f, n, k, q):
    s = np.cross(n, f); P = curve([c - f * k * 0.45, c, c + f * k * 0.36, c + f * k * 0.72, c + f * k * 1.0], 500, 1110, k * 0.10); tube_(w, P, [(0, k * 0.08), (0.3, k * 0.21), (0.55, k * 0.13), (0.7, k * 0.07), (1, k * 0.06)], "goose", k * 0.12, 17, lambda t, g, i, j: W.BLUE if i % 5 == 4 else GOOSE, n)
    h = c + f * k * 1.06 + n * k * 0.02; w.part = "head"; ball(w, h, (s, n, f), (k * 0.12, k * 0.12, k * 0.16), 22, (k * 0.10, 12, k * 0.10), lambda i, d: W.BLUE if d[2] < -0.2 else GOOSE); w.part = "bill"; rd(w, [h + f * k * (0.17 + 0.08 * i) for i in range(2)], k * 0.10, k * 0.07, k * 0.08, PLANE)
    lift = 0.30 * math.sin(1.9 * q)
    for m in (-1, 1):
        for i in range(1, 9):
            t = i / 8; b = c + s * m * k * (0.14 + 0.98 * t) + f * k * (0.24 + 0.14 * math.sin(math.pi * t) - 0.34 * t * t) + n * lift * k * t
            for j in range(3 if t < 0.8 else 2):
                p = b - f * k * 0.18 * j; w.part = "wing"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(n - s * m * lift), f, (k * 0.125, 24, k * 0.165), W.BLUE if j == 2 or t > 0.9 else GOOSE)


def skein(w):
    q = 0
    for m in (-1, 1):
        for i, (x, y, z, k) in enumerate(((590, 330, 290, 205), (760, -40, 310, 215), (780, -440, 280, 225))):
            goose(w, at(m * x, y + 30 * m, z), W.unit(at(-0.42 * m, 0.72, 0.36)), W.unit(at(m * 0.15, -0.45, 0.88)), k, q); q += 1
    for i in range(150):                                                   # a lot of France
        a = i * W.GOLDEN; r = 760 * math.sqrt((i + 0.5) / 150); p = at(r * math.cos(a), -800 + 0.00016 * r * r, r * math.sin(a) - 60); w.part = "field"
        if np.linalg.norm(p) < 1104:
            w.plate(p, Y, W.unit(X + Z * math.sin(i)), (100, 8, 84), W.BLUE if i % 4 == 0 else SKY)


def build(w):
    plane(w)
    skein(w)
    B.first(w, "face", "scarf", "arm", "pilot", "seat", "wheel", "strut", "bill", "head", "goose", "wing", "sail", "prop", "field")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "man": {"pos": at(260, 760, 1130).tolist(), "target": at(0, 640, 300).tolist(), "fov": 84},
    "geese": {"pos": at(-840, -60, 1000).tolist(), "target": at(-700, 0, 320).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Butterfly", "Time"), ("Bee", "Charge"), ("Gull", "Space"))]
HIVES = []
