"""Under it, not over it.
"""
import math

import numpy as np

import land
import world as W

KEY = "howlow"
SEED = 2473
NAME = "How Low Can You Go"
DESCRIPTION = "The inside of a great hoop is a beach with palm trees down both edges, and the core is the ball that everybody has stopped playing with. Twelve bars stand along the sand, and each is a good deal lower than the one before it. Somebody is on the way under every one, leaning back a bit more each time, until the last of them is more or less lying down. Somebody has brought a dog, and it walks under the lowest bar of all without noticing that there is one. Fly the line from the high end and see how far you get."
ORIGIN = {
    "maker": "a party that had already run out of music once",
    "today": "nothing here has a back to put out",
    "needs": "two posts, a pole, and somebody to hold the hats",
}
G0 = 456.0
H = W.frame([0.60, -0.50, 0.62], [0.52, 0.84, 0.16])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]                              # Y is the way across the hoop
A, B, C = W.TEAMS
R, WIDE = 1060.0, 235.0
N = 12
STEP = math.tau / (N + 1)


def at(e, y=0.0, inn=0.0):
    """(place on the sand, up, on round)"""
    g = X * math.cos(e) + Z * math.sin(e)
    return g * (R - inn) + Y * y, -g, Z * math.cos(e) - X * math.sin(e)


def sand(w):
    w.part = "sand"
    n, rows = 84, 8
    for j in range(rows):
        y = -WIDE + 2 * WIDE * (j + 0.5) / rows
        for i in range(n):
            p, u, f = at(math.tau * (i + 0.5 * (j % 2)) / n, y)
            w.plate(p, u, f, (2 * WIDE / rows * 0.95, 11, math.tau * R / n * 0.96), C if j in (0, 7) else W.BLUE)
            if j in (0, 7) and i % 6 == 2:
                w.sow(p + u * 7, u, W.BED if j else W.LEDGE)


def high(k):
    return 236 - 186 * (k / (N - 1)) ** 0.9


def bars(w):
    for k in range(N):
        e = STEP * (k + 0.5)
        h = high(k)
        w.part = "bar"
        for i in range(8):
            p, u, f = at(e, -148 + 296 * (i + 0.5) / 8, h)
            w.plate(p, u, Y, (23, 20, 36), B if i % 2 else A)
        w.part = "post"
        for z in (-1, 1):
            for j in range(7):
                p, u, f = at(e, z * 166, 20 + 39 * j)
                w.plate(p, Y, u, (19, 19, 36), A if j % 2 else W.BLUE)
            p, u, f = at(e, z * 156, h - 12)
            w.plate(p, u, Y, (24, 9, 30), W.BLUE)
            for j in range(3):                                   # a flame on the top of it
                p, u, f = at(e, z * 166, 292 + 15 * j)
                w.plate(p, Y, u, (30 - 10 * j, 24 - 8 * j, 15), C)


def bent(w, c, u, f, low, hue, hat, K):
    """Going along f, knees first; low is how high the chest may be."""
    s = np.cross(u, f)
    low = low / K
    b = max(0.0, min(1.0, 1 - (low - 14) / 78))                  # 0 is standing up
    hip = 40 - 25 * b
    knee = f * (6 + 26 * b) + u * min(24, hip + 4)
    seat = u * hip - f * 2
    w_ = lambda a, q, wide, hue_: w.plate(c + (a + q) / 2 * K, s, q - a, (wide * K, wide * K, np.linalg.norm(q - a) * K * 0.88), hue_)
    for z in (-1, 1):
        o = s * z * (8 + 9 * b)
        w_(o + u * 2 - f * 4 * b, knee + o, 11, W.BLUE)
        w_(knee + o, seat + s * z * 8, 12, W.BLUE)
    v = W.unit(u * (1 - b) - f * (0.15 + 1.1 * b) + u * 0.10)
    n = np.cross(s, v)
    w.plate(c + (seat + v * 22) * K, n, v, (30 * K, 16 * K, 40 * K), hue)
    w.plate(c + (seat + v * 52) * K, n, v, (17 * K, 17 * K, 18 * K), W.BLUE)
    w.plate(c + (seat + v * 66) * K, v, s, (24 * K, 9 * K, 28 * K), hat)
    for z in (-1, 1):
        a = seat + v * 34 + s * z * 17
        w_(a, a + W.unit(s * z + u * 0.25 + f * 0.3) * 36, 8, hue)


def dancers(w):
    w.part = "people"
    K = 1.95
    for k in range(N):
        e = STEP * (k + 0.5)
        hue, hat = ((A, C), (B, A))[k % 2]
        p, u, f = at(e, (-34, 28, 0)[k % 3], 7)
        if k == N - 1:                                           # him
            for x, y, z, a, q, l in ((0, 0, 21, 15, 15, 46), (30, 0, 31, 14, 14, 18), (42, 0, 28, 9, 9, 12), (-29, 0, 32, 6, 6, 22)):
                w.plate(p + (f * x + Y * y + u * z) * 0.95, Y, f, (a * 0.95, q * 0.95, l * 0.95), C)
            for x in (-17, 17):
                for y in (-5, 5):
                    w.plate(p + (f * x + Y * y + u * 7) * 0.95, Y, u, (5 * 0.95, 5 * 0.95, 14 * 0.95), C)
            for z in (-1, 1):
                w.plate(p + (f * 27 + Y * 6 * z + u * 41) * 0.95, Y, u, (6 * 0.95, 5 * 0.95, 9 * 0.95), C)
            p, u, f = at(e - 0.16, 70, 7)
            person(w, p, u, f, hue, hat, (2.6, 2.6), K)
            continue
        c = p + f * 46 * (k / N)
        bent(w, c, u, f, high(k) - 34, hue, hat, K)
    for k in range(5):                                           # waiting for a go
        p, u, f = at(-0.02 - 0.075 * k, 40 * (-1) ** k, 7)
        person(w, p, u, f, (A, B)[k % 2], (C, A)[k % 2], ((2.4, 0.4), (0.6, 0.6), (2.6, 2.6), (0.4, 2.2), (1.2, 1.2))[k], K)


def palms(w):
    for k in range(N + 1):
        for z in (-1, 1):
            e = STEP * (k + (0.0 if z > 0 else 0.0))
            tall = 300 + 50 * ((k * 2 + (z > 0)) % 3)
            w.part = "trunk"
            fn = lambda t: at(e + 0.05 * z * t * t, z * (205 + 150 * t), 6 + tall * t)[0]
            m = 7
            for j in range(m):
                p0, p1 = fn(j / m), fn((j + 1) / m)
                w.plate((p0 + p1) / 2, Y, p1 - p0, (25 - 1.6 * j, 25 - 1.6 * j, np.linalg.norm(p1 - p0) * 0.93), B if j % 2 else W.BLUE)
            top = fn(1.0)
            u = at(e)[1]
            s, f = W.tangent_pair(u)
            w.part = "frond"
            for i in range(8):
                q = math.tau * (i + 0.5 * (k % 2)) / 8
                d = s * math.cos(q) + f * math.sin(q)
                a = top + u * 10
                for j in range(4):
                    b = top + d * 34 * (j + 1) + u * (10 + 26 * math.sin((j + 1) / 4 * 2.6) - 7 * (j + 1))
                    w.plate((a + b) / 2, np.cross(b - a, np.cross(u, d)), b - a, ((20, 34, 30, 16)[j], 6, np.linalg.norm(b - a) * 0.95), A)
                    a = b
            w.part = "nut"
            for i in range(3):
                q = math.tau * i / 3
                w.plate(top + (s * math.cos(q) + f * math.sin(q)) * 17 - u * 12, u, s, (17, 17, 17), C)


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
    ball(w, 30, 12, lambda lat, q: (C, 5) if abs(lat) > 1.36 else ((A, W.BLUE, B, W.BLUE, C, W.BLUE)[int(q / math.tau * 6) % 6], 0))


def build(w):
    dancers(w)
    bars(w)
    core(w)
    palms(w)
    sand(w)
    land.first(w, "people", "bar", "post", "nut", "frond", "trunk", "core", "sand")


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
    "whole": look(Y * 640 + at(2.0, 0, 640)[0], at(5.1, 0, 300)[0], 96, Y),
    "first": look(at(STEP * 0.5 - 0.30, 130, 260)[0], at(STEP * 1.0, 0, 110)[0], 90, at(STEP * 0.5)[1]),
    "halfway": look(at(STEP * 6.5 - 0.30, -90, 190)[0], at(STEP * 7.0, 0, 60)[0], 88, at(STEP * 6.5)[1]),
    "lowest": look(at(STEP * 11.5 + 0.17, -110, 120)[0], at(STEP * 11.4, 0, 24)[0], 84, at(STEP * 11.5)[1]),
    "line": look(at(STEP * 3.0, 0, 430)[0], at(STEP * 6.4, 0, 60)[0], 96, at(STEP * 4.0)[1]),
    "ball": look(at(4.6, 380, 330)[0], at(4.0, 0, 760)[0], 92, Y),
}
PARTS = {"nucleus": "Bud", "membrane": "Wicker", "cytoplasm": ("Petal", "streams"), "sky": "Loweryet"}
FLORA = [
    {"species": "Orchid", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Charge", 5), ("Dragonfly", "Space", 4), ("Swallow", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
