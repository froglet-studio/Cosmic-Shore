"""Somebody has the matches.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "hundredtoday"
SEED = 2687
NAME = "A Hundred Today"
DESCRIPTION = "The core has been iced. There is icing hanging down from the top of it in long drips and a frill of it all the way round the middle, and there are a hundred candles, because that is how many it is. Everybody has been asked to help blow them out. They have done one side of it, and there are curls of smoke going up from every one of those, and the wind of it is still going round. On the other side they are all still burning. One has lit itself again. Fly low over the icing, in between the candles, from the side that is out to the side that is not."
ORIGIN = {
    "maker": "everybody, secretly, in a kitchen with the door shut",
    "today": "things here are as old as they are and nobody has ever counted",
    "needs": "icing, a hundred candles, and more puff than anybody has",
}
G0 = 456.0
H = W.frame([0.34, 0.58, 0.74], [0.60, 0.44, -0.66])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
PUFF = X                                                         # where the blowing comes from
CANDLES = [X * p[0] + Y * p[1] + Z * p[2] for p in W.fibonacci(100)]
AGAIN = max(range(100), key=lambda k: CANDLES[k] @ W.unit(PUFF + Y * 0.55))


def tall(k):
    return 118 + 58 * math.sin(2.4 * k) ** 2


def candles(w):
    for k, d in enumerate(CANDLES):
        hue, two = (A, B, C)[k % 3], (B, C, A)[k % 3]
        lit = d @ PUFF < -0.02 or k == AGAIN
        s, f = W.tangent_pair(d)
        long = tall(k) * (0.55 if not lit else 1.0)
        w.part = "candle"
        for j in range(4):                                       # a rose of icing to stand in
            b = math.tau * j / 4 + k
            q = s * math.cos(b) + f * math.sin(b)
            w.plate(d * (G0 + 16) + q * 20, W.unit(q + d * 0.8), d, (22, 8, 20), W.BLUE)
        n = 5
        for i in range(n):                                       # twisted, two colours
            b = 0.55 * i
            q = s * math.cos(b) + f * math.sin(b)
            w.plate(d * (G0 + 22 + long * (i + 0.5) / n), q, d, (21, 21, long / n * 0.94), hue if i % 2 else two)
        top = d * (G0 + 24 + long)
        w.plate(top + d * 8, s, d, (4, 4, 14), W.BLUE)
        if lit:
            w.part = "flame"
            v = W.unit(d - PUFF * 0.30 * max(0, 0.6 + d @ PUFF) + s * 0.12 * math.sin(k))
            for j in range(3):
                b = math.tau * j / 3 + k
                q = s * math.cos(b) + f * math.sin(b)
                w.plate(top + v * 34 + q * 8, W.unit(q - v * 0.22), v, (17, 7, 36), C)
                w.plate(top + v * 63 + q * 3.5, W.unit(q + v * 0.3), v, (8, 5, 22), C)
        else:
            w.part = "smoke"
            away = W.unit(-PUFF - d * (-PUFF @ d))
            m = 6
            c = top + d * 16
            v = d
            for i in range(m):                                   # curling off the way it was blown
                v = W.unit(d * (1.0 - 0.13 * i) + away * (0.35 + 0.22 * i) + np.cross(d, away) * 0.75 * math.sin(1.15 * i + k))
                w.plate(c + v * 15, W.unit(np.cross(v, away + s * 0.1)), v, (13 - i * 1.1, 6, 28), A if k % 4 else W.BLUE)
                c = c + v * 30


def icing(w):
    w.part = "drip"
    n = 26
    for k in range(n):                                           # over the top and down
        a = math.tau * k / n
        o = X * math.cos(a) + Z * math.sin(a)
        end = 0.62 + 0.30 * abs(math.sin(2.7 * k)) + 0.16 * math.sin(1.1 * k)
        m = int(end / 0.10)
        for i in range(2, m + 1):
            q = 0.10 * (i + 0.3)
            d = Y * math.cos(q) + o * math.sin(q)
            wide = min(math.tau * G0 * math.sin(q) / n * 0.90, 52 if i < m else 62)
            w.plate(d * (G0 + (9 if i < m else 14)), d, -Y * math.sin(q) + o * math.cos(q), (wide, 9 if i < m else 15, 43), B)
    w.part = "frill"
    m = 72
    for k in range(m):                                           # and a piped edge
        a = math.tau * (k + 0.5) / m
        o = X * math.cos(a) + Z * math.sin(a)
        t = Z * math.cos(a) - X * math.sin(a)
        q = -0.30 + 0.055 * math.sin(6 * a)
        d = o * math.cos(q) + Y * math.sin(q)
        w.plate(d * (G0 + 20), W.unit(d + t * 0.4), W.unit(Y + t * 0.6 * (-1) ** k), (26, 20, 44), C if k % 2 else W.BLUE)


def wind(w):
    """What is left of the blowing."""
    w.part = "wind"
    for k in range(9):
        a0 = math.tau * k / 9
        o = Y * math.cos(a0) + Z * math.sin(a0)
        r = 760 + 60 * (k % 3)
        for i in range(17):
            fn = lambda e: PUFF * r * math.cos(e) + W.unit(o * math.cos(0.4 * e) + np.cross(PUFF, o) * math.sin(0.4 * e)) * r * math.sin(e)
            e0 = 0.42 + 0.098 * i
            p, q = fn(e0), fn(e0 + 0.088)
            wide = 20 * math.sin(math.pi * (i + 0.7) / 17.6)
            w.plate((p + q) / 2, W.unit(p), q - p, (max(5, wide), 6, np.linalg.norm(q - p)), W.BLUE if k % 3 else A)


def guests(w):
    w.part = "people"
    for k in range(9):                                           # standing out there in a ring, with all their puff
        a = math.tau * k / 9 + 0.2
        o = Y * math.cos(a) + Z * math.sin(a)
        c = PUFF * 905 + o * 300
        f = W.unit(-c + o * 60)
        u = W.unit(o - f * (o @ f))
        s = np.cross(u, f)
        K = 1.9
        P = lambda x, y, h: c + (s * x + f * y + u * h) * K
        hue, two = (A, B, C)[k % 3], (B, C, A)[k % 3]
        w.plate(P(0, 0, 0), W.unit(f - u * 0.2), W.unit(u + f * 0.2), (32 * K, 20 * K, 38 * K), hue)
        w.plate(P(0, 12, 32), f, u, (22 * K, 20 * K, 21 * K), W.BLUE)
        w.plate(P(0, 25, 28), f, u, (8 * K, 7 * K, 8 * K), C)    # an O
        w.plate(P(0, 7, 56), f, W.unit(u - f * 0.2), (17 * K, 17 * K, 27 * K), two)
        for z in (-1, 1):
            w.plate(P(z * 11, -14, -36), f, W.unit(-u - f * 0.4 + s * z * 0.1), (12 * K, 12 * K, 38 * K), W.BLUE)
            w.plate(P(z * 24, 14, 4), s, W.unit(f - u * 0.5 - s * z * 0.4), (9 * K, 9 * K, 34 * K), hue)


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
    guests(w)
    candles(w)
    icing(w)
    wind(w)
    core(w)
    land.first(w, "people", "candle", "flame", "smoke", "frill", "drip", "wind", "core")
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
    "whole": look(W.unit(Z + Y * 0.45 + X * 0.1) * 1080, X * 0, 90, Y),
    "lit": look(-X * 800 + Y * 260, -X * 420 + Y * 200, 94, Y),
    "out": look(X * 720 + Y * 420 + Z * 120, X * 420 + Y * 260, 94, Y),
    "low": look(W.unit(Z + X * 0.25 + Y * 0.55) * 640, W.unit(Z * 0.55 - X + Y * 0.5) * 600, 98, W.unit(Z + Y * 0.5)),
    "again": look(CANDLES[AGAIN] * 770 + W.tangent_pair(CANDLES[AGAIN])[0] * 230, CANDLES[AGAIN] * 640, 86, Y),
    "guests": look(X * 560 + Y * 90 + Z * 20, X * 900 + Y * 180, 104, Y),
}
PARTS = {"nucleus": "Balloons", "membrane": "Makeawish", "cytoplasm": ("Fairground", "layers"), "sky": "Chapel"}
FLORA = [
    {"species": "Rose", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Silkmoth", "Space", 4), ("Hummingbird", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
