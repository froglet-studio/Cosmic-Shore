"""Nobody carved it. Somebody only has to brush the sand off.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "underthesand"
SEED = 2909
NAME = "Somebody Only Had to Brush It Off"
DESCRIPTION = "Under the sand, where a salt lake dried up, the last of the water leaves what it was carrying, in thin round blades, and every blade grows through the others, until there is a rose made of stone. Most are as big as a fist. These are not. Seven have been dug out so far and each stands in its own pit with the sand heaped round it. The petals are in pale rings, one for every time it rained. An old lady with a brush has been doing this one since before it was light, and has nearly finished a petal. Fly in between the blades to the middle of a rose, and out by another side."
ORIGIN = {
    "maker": "the last of a lake, going away through the sand",
    "today": "the flowers here are alive and do not last",
    "needs": "salt water, hot sand, and somebody with a brush",
}
G0 = 456.0
H = W.frame([-0.44, 0.52, 0.73], [0.30, 0.85, -0.42])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
SPOTS = [X * p[0] + Y * p[1] + Z * p[2] for p in W.fibonacci(7)]
SIZE = (232, 204, 250, 214, 260, 208, 236)
OLD = 4


def blade(w, c, n, out, r, hue, k):
    """One round petal: rings round its own middle, thin at the edge."""
    s = np.cross(n, out)
    m = c + out * r * 0.62
    rows = max(3, round(r / 27))
    for i in range(rows):
        x = r * (i + 0.5) / rows
        b = max(4, round(math.tau * x / 33))
        for j in range(b):
            a = math.tau * (j + 0.5 * (i % 2)) / b
            q = out * math.cos(a) + s * math.sin(a)
            p = m + q * x * (1 + 0.05 * math.sin(5 * a + k)) + n * 11 * (x / r) ** 2 * math.sin(2 * a + k)
            if (p - c) @ out < r * 0.10:
                continue                                           # it is inside the others there
            w.plate(p, n, s * math.cos(a) - out * math.sin(a), (r / rows * 0.90, 13 - 7 * x / r, math.tau * x / b * 0.90), W.BLUE if i == rows - 2 else hue)


def roses(w):
    for k, d in enumerate(SPOTS):
        s, f = W.tangent_pair(d)
        big = SIZE[k]
        c = d * (G0 + big * 0.36)
        hue = (C, B, A)[k % 3]
        w.part = "rose"
        for i in range(3):
            n = (6, 5, 3)[i]
            lat = (0.18, 0.72, 1.20)[i]
            for j in range(n):
                a = math.tau * (j + 0.5 * i) / n + 0.5 * k
                q = s * math.cos(a) + f * math.sin(a)
                out = W.unit(q * math.cos(lat) + d * math.sin(lat))
                t = np.cross(d, q)
                roll = 0.55 * (1 if (i + j) % 2 else -1) + 0.3 * math.sin(3 * j + k)
                nrm = W.unit(t * math.cos(roll) + np.cross(out, t) * math.sin(roll))
                blade(w, c, nrm, out, big * (0.60, 0.56, 0.47)[i] * (1 + 0.10 * math.sin(2.7 * j + i)), hue, k + j)


def pits(w):
    """The sand they have taken out, in a ring, with steps down it."""
    w.part = "heap"
    for k, d in enumerate(SPOTS):
        s, f = W.tangent_pair(d)
        r = SIZE[k] * 1.12
        for i in range(3):
            x = r + 26 * i
            n = round(math.tau * x / 40)
            for j in range(n):
                a = math.tau * (j + 0.5 * i) / n
                if math.cos(a - 1.1 * k) > 0.94:
                    continue
                q = s * math.cos(a) + f * math.sin(a)
                e = W.unit(d * G0 + q * x)
                w.plate(e * (G0 + (12, 30, 13)[i] + 6 * math.sin(3 * a)), W.unit(e + q * (-0.8, 0.0, 0.8)[i]), f * math.cos(a) - s * math.sin(a), (25, 10, 37), (B, C, W.BLUE)[(i + k) % 3] if i == 1 else W.BLUE)


def dig(w):
    d = SPOTS[OLD]
    s, f = W.tangent_pair(d)
    a = 1.1 * OLD
    q = s * math.cos(a) + f * math.sin(a)
    e = W.unit(d * G0 + q * (SIZE[OLD] * 1.02))
    g = W.unit(-q + e * (q @ e))
    w.part = "people"
    person(w, e * (G0 - 4), e, g, A, C, (1.75, 0.3), 1.25)
    w.part = "brush"
    t = np.cross(e, g)
    for z in (-1, 1):
        p = e * (G0 + 106) + g * 62 + t * z * 26
        if z == 1:
            w.plate(p, t, g, (9, 9, 46), B)
            for j in range(3):
                w.plate(p + g * 36 + t * (j - 1) * 8, t, W.unit(g + t * (j - 1) * 0.2), (6, 9, 25), W.BLUE)
    w.part = "tent"
    e = W.unit(d * G0 + q * (SIZE[OLD] * 2.0) + np.cross(d, q) * 60)
    g = W.unit(d - e * (d @ e))
    t = np.cross(e, g)
    for z in (-1, 1):
        for i in range(3):
            for j in range(3):
                w.plate(e * (G0 + 22 + 38 * i) + t * z * (70 - 25 * i) + g * (j - 1) * 46, W.unit(t * z + e * 0.66), g, (43, 7, 44), C if j % 2 else W.BLUE)
    w.part = "bucket"
    for z in range(4):
        b = W.unit(d * G0 + q * (SIZE[OLD] * 1.5) + np.cross(d, q) * (z * 44 - 100))
        u, v = W.tangent_pair(b)
        for j in range(6):
            y = math.tau * j / 6
            o = u * math.cos(y) + v * math.sin(y)
            w.plate(b * (G0 + 20) + o * 16, W.unit(o - b * 0.2), b, (16, 6, 30), A)


def sand(w):
    w.part = "sand"
    for i in range(30):
        lat = -1.34 + 2.68 * i / 29
        n = max(6, round(math.tau * 462 * math.cos(lat) / 60))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            e = lat + 0.045 * math.sin(5 * a + 0.7 * i)
            d = (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)
            if max(d @ p / 1.0 - math.cos((SIZE[k] * 1.12 + 82) / G0) for k, p in enumerate(SPOTS)) > 0:
                continue
            w.plate(d * (G0 + 8), W.unit(d + Y * 0.3), W.unit(np.cross(Y, d)), (13, 8, 51), C if i % 3 == 0 else W.BLUE)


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
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    dig(w)
    roses(w)
    pits(w)
    sand(w)
    core(w)
    land.first(w, "people", "brush", "bucket", "tent", "rose", "heap", "sand", "core")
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


def by(k, a, h, x, th, fov=94):
    d = SPOTS[k]
    s, f = W.tangent_pair(d)
    e = s * math.cos(a) + f * math.sin(a)
    return look(d * (G0 + h) + e * x, d * (G0 + th), fov, d)


SHOTS = {
    "whole": look(W.unit(SPOTS[2] + W.tangent_pair(SPOTS[2])[0] * 0.8) * 1110, X * 0, 92, SPOTS[2]),
    "rose": by(2, 0.7, 330, 430, 110),
    "brush": by(OLD, 1.1 * OLD + 0.55, 170, 480, 80, 90),
    "into": by(0, 2.0, 210, 250, 90, 100),
    "above": by(5, 0.3, 600, 90, 60, 88),
    "between": by(6, 3.6, 130, 300, 100, 100),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Headinthesand", "cytoplasm": ("Tomb", "streams"), "sky": "Parasols"}
FLORA = [
    {"species": "BarrelCactus", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "QuiverTree", "element": "Space", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Time", 5), ("Beetle", "Mass", 4), ("Swallow", "Space", 3), ("Firefly", "Charge", 3))]
HIVES = []
