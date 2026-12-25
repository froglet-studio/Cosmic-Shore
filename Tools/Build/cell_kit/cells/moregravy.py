"""Eat your greens.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "moregravy"
SEED = 2539
NAME = "Is There Any More Gravy"
DESCRIPTION = "A Sunday roast is going round the core on a plate like a brim. There are hills of mash with a gravy lake in the top of each, roast potatoes, slices of beef, puddings with the sides risen, carrots, and peas that have got away. A gravy boat is pouring into the last dry hill. The core is a sprout, and it is by itself in the middle because nobody has touched it. Underneath are all the other sprouts, the ones that were dropped for the dog, and the dog does not want them either."
ORIGIN = {
    "maker": "somebody's grandmother, for eleven people, and seven came",
    "today": "nothing here has ever been told to finish what is on its plate",
    "needs": "an oven, a hot dish, and gravy",
}
G0 = 456.0
H = W.frame([0.74, 0.62, 0.26], [-0.60, 0.78, -0.14])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
IN, OUT = 500.0, 1080.0


def at(e, r, h=0.0):
    g = X * math.cos(e) + Z * math.sin(e)
    return g * r + Y * h, g, Z * math.cos(e) - X * math.sin(e)


def blob(w, c, u, f, size, hue, tile=26.0, thick=8.0, top=None):
    """A round thing: half sizes across, along f and up, in courses."""
    s = np.cross(u, f)
    a, b, h = size
    rows = max(4, round(math.pi * max(h, (a + b) / 2) / tile))
    for j in range(rows):
        t = math.pi * ((j + 0.5) / rows - 0.5)
        n = max(4, round(math.tau * (a + b) / 2 * math.cos(t) / tile))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = s * math.cos(q) * math.cos(t) * a + f * math.sin(q) * math.cos(t) * b + u * math.sin(t) * h
            o = W.unit(s * math.cos(q) * math.cos(t) / a + f * math.sin(q) * math.cos(t) / b + u * math.sin(t) / h)
            along = f * math.cos(q) * b - s * math.sin(q) * a
            w.plate(c + d, o, along, (math.pi * max(h, (a + b) / 2) / rows * 0.80, thick, np.linalg.norm(along) * math.cos(t) * math.tau / n * 0.76), top if top and math.sin(t) > 0.35 else hue)


def plate(w):
    rows = 11
    for j in range(rows):
        r = IN + (OUT - IN) * (j + 0.5) / rows
        n = round(math.tau * r / 74)
        lift = 34 * max(0.0, (r - 940) / 140) ** 1.4
        for i in range(n):
            p, g, f = at(math.tau * (i + 0.5 * (j % 2)) / n, r, lift)
            w.part = "rim" if j >= rows - 2 else "plate"
            hue = ((A, W.BLUE)[i % 2] if j == rows - 2 else A) if j >= rows - 2 else W.BLUE
            w.plate(p, Y - g * (0.30 if j >= rows - 2 else 0), f, ((OUT - IN) / rows * 0.95, 12, math.tau * r / n * 0.96), hue)
            if j in (0, 8) and i % 8 == 3:
                w.sow(p - Y * 8, -Y, W.LEDGE)


def mash(w, e, r, wet=True):
    """A hill, forked round, with a lake in the top that has gone over the side."""
    c, g, f = at(e, r, 8)
    w.part = "mash"
    for j in range(7):
        t = (j + 0.5) / 7
        q = 132 * (1 - 0.62 * t)
        n = round(math.tau * q / 32)
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            d = g * math.cos(a) + f * math.sin(a)
            run = wet and abs(math.sin(1.5 * a + 0.18 * j)) > 0.95
            w.plate(c + d * (q + 5 * math.cos(6 * a)) + Y * 128 * t, W.unit(d + Y * 0.62), f * math.cos(a) - g * math.sin(a), (22, 11, math.tau * q / n * 0.92), C if run else W.BLUE)
    w.part = "gravy"
    if wet:
        for j in range(2):
            q = 13 + 21 * j
            n = 4 + 5 * j
            for i in range(n):
                a = math.tau * i / n
                d = g * math.cos(a) + f * math.sin(a)
                w.plate(c + d * q + Y * 122, Y, f * math.cos(a) - g * math.sin(a), (20, 9, math.tau * q / n * 0.9), C)
    return c + Y * 126


def boat(w, to):
    """The gravy boat, tipped, and what is coming out of it."""
    g = W.unit(to - Y * (to @ Y))
    f = np.cross(Y, g)
    c = to + Y * 310 + f * 175
    tip = W.unit(-f - Y * 0.62)                                  # the way the spout points
    u = W.unit(Y - tip * (Y @ tip))
    s = np.cross(u, tip)
    w.part = "boat"
    for j in range(6):
        h = -58 + 21 * j
        wide = 58 * math.sin(math.pi / 2 * (j + 1.2) / 6.5)
        n = 16
        for i in range(n):
            a = math.tau * i / n
            long = 1.9 if math.cos(a) > 0.9 and j > 2 else 1.5
            d = tip * math.cos(a) * wide * long + s * math.sin(a) * wide
            o = W.unit(tip * math.cos(a) / 1.5 + s * math.sin(a) - u * 0.45)
            v = s * math.cos(a) - tip * math.sin(a) * 1.5
            w.plate(c + d + u * h, o, v, (20, 8, math.tau * wide * 1.22 / n * 0.9), B if j != 4 else W.BLUE)
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        w.plate(c - tip * (84 + 62 * math.sin(a)) + u * 52 * math.cos(a), s, u * math.sin(a) + tip * math.cos(a), (15, 15, 20), B)
    w.part = "gravy"
    a0 = c + tip * 116 + u * 40
    for i in range(14):
        t0, t1 = i / 14, (i + 1) / 14
        fn = lambda t: np.array(a0 * (1 - t) + to * t + (Y * (a0 - to) @ Y * 0 + Y * 60 * t * (1 - t) - f * 40 * t * (1 - t)))
        w.plate((fn(t0) + fn(t1)) / 2, g, fn(t1) - fn(t0), (26 - 0.6 * i, 26 - 0.6 * i, np.linalg.norm(fn(t1) - fn(t0)) * 0.96), C)


def beef(w, e, r):
    w.part = "beef"
    for k in range(6):
        c, g, f = at(e + 0.075 * (k - 2.5), r, 26)
        n = W.unit(Y * 0.55 + f * 0.85)
        v = np.cross(n, g)
        v = v if v @ Y > 0 else -v
        for j in range(3):
            q = (18, 46, 72)[j]
            m = (6, 11, 16)[j]
            for i in range(m):
                a = math.tau * i / m
                d = g * math.cos(a) * 1.35 + v * math.sin(a)
                w.plate(c + v * 74 + d * q, n, v * math.cos(a) - g * math.sin(a) * 1.35, (24, 8, math.tau * q * 1.17 / m * 0.88), (B, B, C)[j])


def pudding(w, e, r):
    c, g, f = at(e, r, 8)
    w.part = "pudding"
    for j in range(5):
        for i in range(18):
            a = math.tau * i / 18
            q = 48 + 13 * j + 6 * math.sin(3 * a + e)
            d = g * math.cos(a) + f * math.sin(a)
            w.plate(c + d * q + Y * (10 + (20 + 4 * math.sin(4 * a)) * j), W.unit(d - Y * 0.5), f * math.cos(a) - g * math.sin(a), (22, 13, math.tau * q / 18 * 0.93), (B, W.BLUE)[j % 2])
    w.part = "gravy"
    for i in range(6):
        d = g * math.cos(i * math.tau / 6) + f * math.sin(i * math.tau / 6)
        w.plate(c + d * 24 + Y * 18, Y, d, (25, 9, 22), C)


def dinner(w):
    for i, e in enumerate((0.0, 1.55, 3.15, 4.70)):
        top = mash(w, e, 770, i != 0)
        if i == 0:
            boat(w, top)
    for e in (0.78, 3.92):
        beef(w, e, 800)
    for e, r in ((2.02, 690), (2.42, 890), (5.18, 700), (5.62, 880)):
        pudding(w, e, r)
    w.part = "potato"
    for i, (e, r) in enumerate(((0.34, 650), (0.40, 890), (1.18, 610), (1.20, 930), (2.72, 660), (2.80, 900), (3.50, 610), (3.56, 930), (4.32, 640), (4.36, 910), (5.95, 660), (5.98, 910))):
        c, g, f = at(e, r, 54)
        blob(w, c, W.unit(Y + g * 0.3 * math.sin(i)), W.unit(f + g * math.cos(2 * i)), (48, 68, 44), A if i % 3 else C, 31, 9)
    w.part = "pea"
    for i in range(46):
        e = i * 2.39996
        c, g, f = at(e, 550 + 400 * ((i * 17 % 46) / 46), 24)
        for t, n in ((-0.9, 5), (0.0, 8), (0.9, 5)):
            for k in range(n):
                a = math.tau * k / n
                d = (g * math.cos(a) + f * math.sin(a)) * math.cos(t) + Y * math.sin(t)
                w.plate(c + d * 21, d, f * math.cos(a) - g * math.sin(a), (15, 7, math.tau * 21 * math.cos(t) / n * 0.72), A)
    w.part = "carrot"
    for i in range(22):
        c, g, f = at(2.42 + 0.10 * (i % 11) if i < 11 else 5.3 + 0.10 * (i % 11), 760 + 26 * (i % 4) - 34 * (i > 10), 26 + 20 * (i % 2))
        v = W.unit(g + f * 0.7 * math.sin(3 * i))
        w.plate(c, Y, v, (21, 21, 92), C)


def sprout(w, c, u, f, K):
    """Leaves over leaves."""
    s = np.cross(u, f)
    for j in range(4):
        t = -0.9 + 0.62 * j
        n = (6, 8, 7, 4)[j]
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = (s * math.cos(q) + f * math.sin(q)) * math.cos(t) + u * math.sin(t)
            w.plate(c + d * 30 * K, d, u - d * (u @ d), (math.tau * 30 * math.cos(t) / n * 0.93 * K, 7 * K, 19 * K), A if j != 0 else W.BLUE)


def under(w):
    w.part = "sprout"
    u = -Y
    for i in range(19):
        c, g, f = at(math.tau * (i + 0.3 * math.sin(5 * i)) / 21 + 0.75, 600 + 370 * ((i * 7 % 19) / 19), -46)
        sprout(w, c, W.unit(u + g * 0.7 * math.sin(i) + f * 0.6 * math.cos(2 * i)), W.unit(g + f), 1.35)
    w.part = "dog"                                               # sitting, with its head turned away
    c, g, f = at(0.22, 800, -8)
    s, k = f, 3.0
    P = lambda a, b, h: c + (s * a - g * b + u * h) * k
    lean = W.unit(u - g * 0.45)
    w.plate(P(0, 0, 42), np.cross(s, lean), lean, (40 * k, 30 * k, 62 * k), C)
    w.plate(P(0, -14, 14), u, -g, (48 * k, 24 * k, 44 * k), C)
    for z in (-1, 1):
        w.plate(P(z * 13, 24, 26), s, u, (12 * k, 12 * k, 50 * k), C)
        w.plate(P(z * 27, 4, 8), u, -g, (13 * k, 13 * k, 34 * k), C)
    away = W.unit(s * 0.9 - g * 0.35 + u * 0.35)
    w.plate(P(0, 16, 92), u, away, (34 * k, 28 * k, 34 * k), C)
    w.plate(P(0, 16, 88) + away * 28 * k, u, away, (19 * k, 16 * k, 21 * k), W.BLUE)
    w.plate(P(0, 16, 95) + away * 41 * k, u, away, (9 * k, 8 * k, 6 * k), B)
    side = np.cross(u, away)
    for z in (-1, 1):
        w.plate(P(0, 16, 92) + side * z * 22 * k - away * 3 * k, side, u, (17 * k, 7 * k, 36 * k), B)
        w.plate(P(0, 16, 99) + side * z * 8 * k + away * 19 * k, away, u, (6 * k, 5 * k, 6 * k), A)
    for j in range(4):
        w.plate(P(0, -40 - 15 * j, 8 + 5 * j * j), s, W.unit(-(-g) + u * 0.4 * j), (9 * k, 9 * k, 17 * k), C)


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def core(w):
    """A sprout. The leaves go over one another and the veins branch."""
    def hue(lat, q):
        if abs((q / math.tau * 5 + 0.5 * (lat > 0)) % 1.0 * 2 - 1) > 0.80 and abs(lat) < 1.1:
            return W.BLUE, 0
        leaf = (q / math.tau * 5 + 0.5 * (lat > 0)) % 1.0 * 2 - 1
        t = (lat + math.pi / 2) / math.pi
        if abs(lat) > 1.36:
            return W.BLUE, 0
        if abs(leaf) < 0.15 or (int(t * 36) % 5 == 2 and abs(leaf) < 0.62):
            return W.BLUE, 5
        return A, 0
    ball(w, 36, 20, hue)


def build(w):
    dinner(w)
    under(w)
    core(w)
    plate(w)
    land.first(w, "dog", "boat", "gravy", "beef", "pudding", "potato", "carrot", "pea", "sprout", "mash", "core", "rim", "plate")
    room.open_starts(w)


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}


SHOTS = {
    "whole": look(Y * 780 + at(0.6, 760)[0], at(0.6, 130)[0], 96),
    "gravy": look(at(-0.62, 960, 330)[0], at(0.0, 760, 210)[0], 90),
    "beef": look(at(0.30, 1010, 250)[0], at(0.80, 790, 60)[0], 88),
    "peas": look(at(1.95, 560, 190)[0], at(2.6, 860, 30)[0], 94),
    "dog": look(at(0.62, 930, -420)[0], at(0.22, 790, -200)[0], 90, -Y),
    "sprouts": look(at(2.6, 1020, -260)[0], at(3.2, 740, -30)[0], 92, -Y),
}
PARTS = {"nucleus": "Peel", "membrane": "Wicker", "cytoplasm": ("Leaf", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Tendril", "element": "Space", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 4), ("Silkmoth", "Time", 4), ("Firefly", "Charge", 5), ("Beetle", "Mass", 4))]
HIVES = []
