"""One, two.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "cupsstillthere"
SEED = 2719
NAME = "And the Cups Are Still There"
DESCRIPTION = "The table goes all the way round the core and it was laid for twenty-four, with plates and cups and candlesticks and a cake on a stand. There was a cloth on it. Somebody in a cape has just taken hold of the end of the cloth and pulled, very hard, and now the cloth is on its way across the sky in one long wave with a check on it, and everything is still where it was. Nearly everything. There is one cup. Fly along under the cloth while it is still in the air, and then very carefully down the middle of the table."
ORIGIN = {
    "maker": "a conjuror who had been told not to",
    "today": "the things here stay where they are because nobody has ever pulled",
    "needs": "a very smooth cloth, a very short run-up, and somebody else's cups",
}
G0 = 456.0
H = W.frame([-0.16, 0.90, 0.40], [0.94, 0.02, 0.33])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
IN, OUT = 545.0, 850.0


def at(a, r, y=0.0):
    return (X * math.cos(a) + Z * math.sin(a)) * r + Y * y


def table(w):
    w.part = "table"
    n = 6
    for i in range(n):
        r = IN + (OUT - IN) * (i + 0.5) / n
        m = round(math.tau * r / 92)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            w.plate(at(a, r), Y, at(a + math.pi / 2, 1), ((OUT - IN) / n * 0.95, 12, math.tau * r / m * 0.95), B if i in (0, 5) else W.BLUE)
    w.part = "leg"
    for k in range(12):
        a = math.tau * k / 12
        for i in range(4):
            w.plate(at(a, OUT - 40, -28 - 42 * i), at(a, 1), Y, (30 - 5 * i, 30 - 5 * i, 40), B)


def cup(w, p, u, hue, two, K=1.0, saucer=True):
    s, f = W.tangent_pair(u)
    for i in range(2):
        r = (15, 21)[i] * K
        for j in range(8):
            b = math.tau * (j + 0.5 * i) / 8
            q = s * math.cos(b) + f * math.sin(b)
            w.plate(p + u * (14 + 21 * i) * K + q * r, W.unit(q - u * 0.25), u, (math.tau * r / 8 * 0.9, 6, 20 * K), two if i else hue)
    for (x, h, v) in ((29, 34, s), (36, 24, u), (28, 13, s)):
        w.plate(p + s * x * K + u * h * K, f, v, (6 * K, 6 * K, 13 * K), hue)
    if saucer:
        for j in range(9):
            b = math.tau * j / 9
            q = s * math.cos(b) + f * math.sin(b)
            w.plate(p + u * 4 + q * 25 * K, W.unit(u - q * 0.2), q, (14 * K, 5, 17 * K), two)


def places(w):
    for k in range(24):
        a = math.tau * k / 24
        hue, two = (A, C)[k % 2], (C, B)[k % 2]
        w.part = "plate"
        c = at(a, OUT - 78, 9)
        for r, n, lift, tint in ((18, 5, 2, W.BLUE), (42, 12, 5, hue)):
            for j in range(n):
                b = math.tau * j / n
                q = at(b, 1)
                w.plate(c + q * r + Y * lift, W.unit(Y - q * 0.18), at(b + math.pi / 2, 1), (23, 5, math.tau * r / n * 0.9), tint)
        w.part = "cutlery"
        for z in (-1, 1):
            w.plate(at(a + z * 0.082, OUT - 78, 12), Y, at(a, 1), (8, 5, 74), W.BLUE)
            w.plate(at(a + z * 0.082, OUT - 130, 12), Y, at(a, 1), (15, 5, 24), W.BLUE)
        w.part = "cup"
        if k != 7:
            cup(w, at(a + 0.12, OUT - 165, 7), Y, hue, two, 1.15)
        w.part = "chair"
        for i in range(3):
            w.plate(at(a, OUT + 78, -46 + 46 * i), at(a, 1), Y, (68, 10, 42), two if i != 1 else hue)
        w.plate(at(a, OUT + 44, -72), Y, at(a, 1), (68, 10, 60), hue)
    w.part = "cake"                                              # and down the middle
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        c = at(a, IN + 62, 7)
        if k % 2:                                                # three candles
            for (x, h) in ((0, 120), (-34, 86), (34, 86)):
                p = c + at(a + math.pi / 2, 1) * x
                w.plate(p + Y * h / 2, at(a, 1), Y, (12, 12, h), W.BLUE)
                w.plate(p + Y * (h + 20), at(a, 1), Y, (12, 9, 34), C)
            w.plate(c + Y * 48, at(a, 1), at(a + math.pi / 2, 1), (12, 12, 76), B)
        else:
            for i, (r, h, tint) in enumerate(((15, 16, B), (15, 40, B), (46, 74, A), (46, 98, C), (30, 124, A), (30, 146, C))):
                n = max(6, round(math.tau * r / 24))
                for j in range(n):
                    b = math.tau * j / n
                    w.plate(c + at(b, r) + Y * h, at(b, 1), Y, (math.tau * r / n * 0.92, 11, 22), tint)
            w.plate(c + Y * 172, at(a, 1), Y, (18, 18, 20), B)


T0 = 7 * math.tau / 24


def cloth(w):
    """Gone. Nearly the whole way round, over their heads, in one long wave."""
    w.part = "cloth"
    rows, wide = 54, 9
    def fn(t, x):
        a = T0 - 0.55 - 3.9 * t
        y = 150 + 300 * math.sin(math.pi * min(1, 1.25 * t + 0.03)) ** 0.8 + 62 * math.sin(math.tau * 3.2 * t) * (0.25 + t)
        r = 735 + 90 * math.sin(math.tau * 1.4 * t + 0.5)
        pinch = min(1.0, 0.22 + 2.6 * t)
        lift = 24 * math.sin(math.tau * 2.1 * t + 0.022 * x)
        return at(a, r + x * pinch, y + lift)
    for i in range(rows):
        t = (i + 0.5) / rows
        for j in range(wide):
            x = (j - (wide - 1) / 2) * 38
            c = fn(t, x)
            v = W.unit(fn(t + 0.004, x) - fn(t - 0.004, x))
            s = fn(t, x + 4) - fn(t, x - 4)
            wd = np.linalg.norm(s) / 8 * 38
            n = W.unit(np.cross(v, s))
            long = np.linalg.norm(fn((i + 1) / rows, x) - fn(i / rows, x))
            edge = j in (0, wide - 1) or i == rows - 1
            w.plate(c, n, v, (wd * 0.94, 7, long * 0.95), B if edge else C if (i // 2 + j // 2) % 2 else A)


def conjuror(w):
    w.part = "people"
    K = 2.3
    p = at(T0, OUT + 205, -118)
    f = at(T0 - 1.9, 1)
    person(w, p, Y, f, B, B, (1.7, 1.7), K)
    s = np.cross(Y, f)
    for i in range(5):                                           # the cape, and a proper hat
        for j in (-1, 0, 1):
            w.plate(p + (Y * (92 - 17 * i) - f * (14 + 5 * i) + s * j * (14 + 3 * i)) * K, W.unit(-f + Y * 0.25), Y, ((13 + 3 * i) * K, 5 * K, 16 * K), C)
    for i in range(2):
        w.plate(p + Y * (118 + 16 * i) * K, f, Y, (19 * K, 19 * K, 15 * K), B)
    w.part = "people"
    for k in (1, 4, 10, 13, 16, 19, 22):                         # some of the guests have stayed where they were too
        a = math.tau * k / 24
        c = at(a, OUT + 42, -62)
        u, g = Y, -at(a, 1)
        x = np.cross(u, g)
        q = 1.45
        hue, two = (A, B, C)[k % 3], (B, C, A)[k % 3]
        w.plate(c + Y * 34 * q, g, u, (30 * q, 17 * q, 40 * q), hue)
        w.plate(c + Y * 66 * q, g, u, (19 * q, 19 * q, 19 * q), W.BLUE)
        w.plate(c + Y * 80 * q, u, g, (24 * q, 7 * q, 25 * q), two)
        for z in (-1, 1):                                        # hands to their faces
            w.plate(c + (Y * 52 + x * z * 21 + g * 9) * q, x, W.unit(Y - x * z * 0.5 + g * 0.3), (8 * q, 8 * q, 32 * q), hue)
    w.part = "gone"                                              # there is one cup
    e = at(T0 + 0.10, OUT + 92, -150)
    cup(w, e, W.unit(at(T0, 1) + Y * -0.5), A, C, 1.5, False)
    for i in range(6):
        v = W.unit(-Y + at(T0 + i, 1) * 0.5)
        w.plate(e + v * (62 + 9 * (i % 3)), W.unit(np.cross(v, X)), v, (9, 8, 22), B)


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
    conjuror(w)
    places(w)
    cloth(w)
    table(w)
    core(w)
    land.first(w, "people", "gone", "cup", "cake", "plate", "cutlery", "cloth", "chair", "table", "leg", "core")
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
    "whole": look(Y * 960 + at(T0 + 2.2, 560), Y * 60, 98, -at(T0 + 2.2, 1)),
    "pull": look(at(T0 + 0.55, 1060, 230), at(T0 - 0.35, 860, 90), 96, Y),
    "along": look(at(T0 + 0.9, 660, 135), at(T0 + 1.6, 690, 60), 98, Y),
    "under": look(at(T0 - 1.3, 700, 190), at(T0 - 2.3, 740, 320), 100, Y),
    "place": look(at(1.40, 990, 200), at(1.47, 740, 30), 86, Y),
    "cup": look(at(T0 + 0.36, 1070, -60), at(T0 + 0.05, 930, -130), 86, Y),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Justtheonebiscuit", "cytoplasm": ("Supper", "streams"), "sky": "Tenpaces"}
FLORA = [
    {"species": "Rose", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Firefly", "Charge", 5), ("Silkmoth", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
