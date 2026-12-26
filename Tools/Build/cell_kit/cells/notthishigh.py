"""There is no rule that says you have to.
"""
import math

import numpy as np

import land
import world as W

KEY = "notthishigh"
SEED = 2399
NAME = "It Did Not Look This High from Down There"
DESCRIPTION = "The core is a swimming pool with lanes marked on it and people in the water. A diving tower goes up from it with a board at every stage, and it keeps going until there is hardly any sky left. Somebody is standing at the very end of the top board and has been for some time. There is a queue behind them all the way down the ladder. On the lower boards it is going very well. Fly up the ladder past the whole queue, stand at the end with them, and have a look."
ORIGIN = {
    "maker": "somebody who said they would do it if everybody else did",
    "today": "falling here is what happens to things that have been cut, and nobody does it for fun",
    "needs": "water, a tower, and being watched",
}
G0 = 456.0
H = W.frame([0.86, 0.10, 0.50], [0.06, 0.96, -0.26])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]                              # Y is up the tower
A, B, C = W.TEAMS                                                # water, boards and people, tower
STAGE = ((560, 1), (680, -1), (800, 1), (920, -1))
TOP = 1010.0
LONG = 330.0


def at(x, y, z):
    return X * x + Y * y + Z * z


def pool(w):
    """Water, with a rope between each lane and a rim round the shallow end."""
    w.part = "pool"
    m = 32
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(6, round(math.tau * r / 52))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            h = 6 * math.sin(9 * (d @ X) + 5 * (d @ Z)) + 4 * math.sin(14 * (d @ Y) - 6 * (d @ X))
            t = Z * math.cos(q) - X * math.sin(q)
            deep = math.sin(9 * (d @ X) + 5 * (d @ Z)) > 0.1
            if d @ Y > 0.93:
                deep = False
            w.plate(d * (G0 - 16 + h), W.unit(d + 0.10 * t * math.cos(9 * (d @ X))), t, (math.pi * G0 / m * 0.95, 8, math.tau * r / n * 0.95), A if deep else W.BLUE)
            if (3 * i + 5 * j) % 13 == 0:
                w.sow(d * (G0 - 6 + h), d, (W.WATER, W.BED, W.LEDGE)[(i + j) % 3])
    w.part = "lane"                                              # floats, big and small, all the way round
    for k, z in enumerate((-0.72, -0.36, 0.0, 0.36, 0.72)):
        rr = math.sqrt(1 - z * z)
        n = round(math.tau * G0 * rr / 27)
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            d = Z * z + (X * math.cos(a) + Y * math.sin(a)) * rr
            if d @ Y > 0.90:
                continue
            v = Y * math.cos(a) - X * math.sin(a)
            w.plate(d * (G0 + 9), d, v, (15, 13, 21), B if i // 3 % 2 else W.BLUE)


def tower(w):
    """Four legs, with cross pieces, and a ladder up the back."""
    w.part = "tower"
    feet = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    wide = lambda y: 62 - 26 * (y - G0) / (TOP - G0)
    n = 13
    for x, z in feet:
        for i in range(n):
            y0, y1 = G0 - 24 + (TOP - G0 + 20) * i / n, G0 - 24 + (TOP - G0 + 20) * (i + 1) / n
            p, q = at(x * wide(y0), y0, z * wide(y0)), at(x * wide(y1), y1, z * wide(y1))
            w.plate((p + q) / 2, X * x, q - p, (17, 17, np.linalg.norm(q - p) * 0.96), C)
    for i in range(n):
        y0, y1 = G0 - 10 + (TOP - G0) * i / n, G0 - 10 + (TOP - G0) * (i + 1) / n
        for k in range(3):
            s = (Z, X, Z)[k]
            o = (X, Z, -X)[k] * (1 if k != 1 else 1)
            z = 1 if i % 2 else -1
            p, q = Y * y0 + s * z * (wide(y0) - 14) + o * wide(y0), Y * y1 - s * z * (wide(y1) - 14) + o * wide(y1)
            w.plate((p + q) / 2, o, q - p, (9, 8, np.linalg.norm(q - p) * 0.84), W.BLUE)


def ladder(w):
    """And everybody on it."""
    w.part = "ladder"
    out = 100.0
    n = 15
    for z in (-1, 1):
        for i in range(n):
            w.plate(at(-out, G0 - 10 + (TOP + 36 - G0) * (i + 0.5) / n, 0) + Z * z * 30, Z * z, Y, (11, 11, (TOP + 36 - G0) / n * 0.95), C)
    m = 23
    for i in range(m):
        w.plate(at(-out, G0 + (TOP - G0) * (i + 0.5) / m, 0), X, Z, (9, 11, 48), W.BLUE)
    w.part = "queue"
    for i in range(6):
        y = G0 + 22 + (TOP - 110 - G0) * i / 5
        person(w, at(-out - 27, y, 0), Y, X, (B, A, C)[i % 3], (C, B, A)[i % 3], (2.0, 2.4) if i % 2 else (2.5, 1.9), 1.0)
    rng = np.random.default_rng(SEED)
    for i in range(9):                                           # and the rest of it, on the side
        a = math.pi + 0.10 + 0.17 * i
        d = Y * math.cos(0.30 + 0.16 * i) - X * math.sin(0.30 + 0.16 * i)
        t = np.cross(Z, d)
        person(w, d * (G0 + 4), d, W.unit(Y - d * (Y @ d)) + Z * rng.uniform(-0.5, 0.5), (A, B, C)[i % 3], (B, C, A)[i % 3], (rng.uniform(0, 0.6), rng.uniform(0, 2.6)), 1.15)


def board(w, y, way, long, hue):
    w.part = "board"
    n = round(long / 34)
    for i in range(n):
        x = (i + 0.5) / n
        dip = -10 * x ** 3
        p = at(way * (30 + long * x), y + dip, 0)
        v = X * way + Y * (-30 * x * x / long)
        w.plate(p, Y - X * way * (v @ Y), v, (66, 11, long / n * 0.97), hue)
    w.part = "rail"
    for z in (-1, 1):
        for i in range(4):
            w.plate(at(way * (44 + long * 0.13 * i), y + 28, z * 34), Z * z, Y, (7, 7, 50), W.BLUE)
        w.plate(at(way * (44 + long * 0.20), y + 55, z * 34), Z * z, X, (8, 8, long * 0.46), W.BLUE)


def diver(w, c, u, f, kind, hue, K):
    """Tucked, or straight in, or the other thing."""
    s = np.cross(u, f)
    P = lambda a, b, d: c + (s * a + f * b + u * d) * K
    if kind == 0:                                                # a proper one, head first
        w.plate(P(0, 0, 0), f, u, (26 * K, 15 * K, 40 * K), hue)
        w.plate(P(0, 0, -34), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
        w.plate(P(0, 0, 42), f, u, (22 * K, 13 * K, 38 * K), W.BLUE)
        w.plate(P(0, -2, 74), f, u, (15 * K, 9 * K, 22 * K), W.BLUE)
        for z in (-1, 1):
            w.plate(P(z * 12, 2, -56), s, u, (8 * K, 8 * K, 52 * K), hue)
    elif kind == 1:                                              # holding both knees
        w.plate(P(0, 0, 0), W.unit(f + u * 0.4), W.unit(u - f * 0.4), (28 * K, 18 * K, 36 * K), hue)
        w.plate(P(0, 6, 28), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
        w.plate(P(0, 27, -8), W.unit(u - f * 0.3), W.unit(f + u * 0.3), (24 * K, 13 * K, 34 * K), W.BLUE)
        w.plate(P(0, 38, -26), f, u, (22 * K, 11 * K, 26 * K), W.BLUE)
        for z in (-1, 1):
            w.plate(P(z * 19, 20, 4), s, f, (8 * K, 8 * K, 36 * K), hue)
    else:                                                        # flat, and too late to change it
        w.plate(P(0, 0, 0), u, f, (28 * K, 15 * K, 40 * K), hue)
        w.plate(P(0, 32, 0), u, f, (18 * K, 17 * K, 18 * K), W.BLUE)
        for z in (-1, 1):
            w.plate(P(z * 34, 12, 0), u, W.unit(s * z + f * 0.5), (9 * K, 8 * K, 38 * K), hue)
            w.plate(P(z * 13, -40, 0), u, W.unit(-f + s * z * 0.4), (10 * K, 9 * K, 40 * K), W.BLUE)


def dives(w):
    for k, (y, way) in enumerate(STAGE):
        board(w, y, way, 210, B)
        w.part = "diver"
        for j in range(3):                                       # the same one, three times on the way down
            t = (j + 0.7) / 3
            c = at(way * (285 + 105 * t), y + 60 * t - (y - G0 + 40) * 0.92 * t * t + 34, (k % 2 - 0.5) * 40)
            a = (3.6 if k % 2 else 2.4) * t + 0.3 * k
            u, f = Y * math.cos(a) + X * way * math.sin(a), X * way * math.cos(a) - Y * math.sin(a)
            diver(w, c, u, f, (k + 1) % 3, (B, C, A)[k % 3], 1.25)
        w.part = "splash"
        d = W.unit(at(way * 400, 330 + 25 * k, (k - 1.5) * 60))
        s, f = W.tangent_pair(d)
        for i in range(15):
            a = math.tau * (i + 0.5) / 15
            g = s * math.cos(a) + f * math.sin(a)
            for j in range(3):
                w.plate(d * (G0 + 14 + 30 * j) + g * (36 + 15 * j), W.unit(g - d * 0.5), W.unit(d + g * 0.5), (13 - 2 * j, 6, 31), A)
    board(w, TOP, 1, LONG, B)
    w.part = "one"
    person(w, at(30 + LONG - 26, TOP - 4, 0), Y, X, C, A, (0.05, 0.05), 1.15)
    w.part = "queue"                                             # the next, being patient
    person(w, at(88, TOP + 4, 0), Y, X, A, B, (0.3, 2.3), 1.0)
    person(w, at(28, TOP + 4, 8), Y, X, B, C, (0.6, 0.6), 1.0)


def bunting(w):
    """Strings of flags from the top of the tower down to the edge of the pool."""
    w.part = "flag"
    for k in range(11):
        q = 0.62 + (math.tau - 1.24) * k / 10
        e = X * math.cos(q) + Z * math.sin(q)
        d = e * math.cos(0.14 + 0.22 * (k % 2)) + Y * math.sin(0.14 + 0.22 * (k % 2))
        a, b = Y * (TOP - 60) + e * 70, d * (G0 + 40)
        n = 24
        f = lambda x: a * (1 - x) + b * x + e * 250 * math.sin(math.pi * x) * (1 - 0.35 * x)
        for i in range(n):
            p, v = f((i + 0.5) / n), f((i + 1) / n) - f(i / n)
            hang = W.unit(-Y - W.unit(v) * (-Y @ W.unit(v)))
            face = np.cross(v, hang)
            w.plate(p, face, v, (6, 6, np.linalg.norm(v) * 0.96), W.BLUE)
            if i % 2 == 0 and i > 1:
                hue = W.TEAMS[(i // 2 + k) % 3]
                w.plate(p + hang * 17, face, v, (25, 5, 33), hue)
                w.plate(p + hang * 38, face, v, (15, 5, 17), hue)


def swimmers(w):
    w.part = "swimmer"
    rng = np.random.default_rng(3)
    done = []
    for i, d in enumerate(W.fibonacci(44)):
        d = W.unit(H @ np.array(d))
        if d @ Y > 0.62 or any(d @ e > 0.90 for e in done) or min(abs(d @ Z - z) for z in (-0.72, -0.36, 0, 0.36, 0.72)) < 0.09:
            continue
        done.append(d)
        v = W.unit(np.cross(Z, d) * (1 if len(done) % 2 else -1))
        s = np.cross(d, v)
        c = d * (G0 + 3)
        w.plate(c, d, v, (42, 20, 62), (B, C)[len(done) % 2])
        w.plate(c + v * 46 + d * 4, d, v, (27, 25, 27), W.BLUE)
        w.plate(c + v * 46 + d * 19, d, v, (30, 8, 30), (C, B)[len(done) % 2])
        w.plate(c + s * 30 + v * 48 + d * 20, s, W.unit(v + d * 0.8), (13, 12, 56), W.BLUE)
        w.plate(c - s * 32 - v * 14, d, v, (13, 12, 50), W.BLUE)
        for z in (-1, 1):
            w.plate(c + s * z * 11 - v * 56 - d * 3 * z, d, v, (16, 13, 48), W.BLUE)


def build(w):
    dives(w)
    bunting(w)
    swimmers(w)
    ladder(w)
    tower(w)
    pool(w)
    land.first(w, "one", "queue", "diver", "swimmer", "board", "flag", "splash", "ladder", "rail", "tower", "lane", "pool")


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
    "whole": look(Z * 900 + Y * 700 + X * 260, Y * 470 + X * 60, 94, Y),
    "end": look(at(200, TOP + 96, 150), at(360, TOP - 60, 0), 88, Y),
    "down": look(at(300, TOP + 90, -70), at(330, 300, 0), 96, X),
    "queue": look(at(-350, 640, 170), at(-90, 760, 0), 90, Y),
    "dives": look(at(420, 880, 330), at(330, 640, 0), 88, Y),
    "water": look(W.unit(at(0.75, 0.10, 0.62)) * 650, W.unit(at(0.45, 0.62, 0.45)) * 470, 94, W.unit(at(0.7, 0.4, 0.6))),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Foam", "cytoplasm": ("Tadpole", "streams"), "sky": "Barometer"}
FLORA = [
    {"species": "Lotus", "element": "Mass", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.35},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "SeaPen", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Space", 5), ("Firefly", "Charge", 5), ("Swallow", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
