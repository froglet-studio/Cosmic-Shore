"""Nobody wants to be the first to stop.
"""
import math

import numpy as np

import land
import world as W

KEY = "stillclapping"
SEED = 2423
NAME = "Nobody Wants to Stop First"
DESCRIPTION = "The show finished some time ago and everybody is still clapping. The audience goes all the way round the inside of a great hoop, and from the stage all you can see of them is hands, hundreds of pairs, some together and some apart. The cast is lined up along the front of the core with the curtain down behind them, taking another bow because they cannot think what else to do. One person in the third row has both arms folded. Fly along just in front of the hands."
ORIGIN = {
    "maker": "a very polite audience",
    "today": "the crowds here are all creatures, and none of them has ever sat down to watch",
    "needs": "a stage, a curtain, and somebody to start",
}
G0 = 456.0
H = W.frame([0.44, 0.82, 0.36], [0.84, -0.52, 0.14])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
R = 1010.0
ROWS, SEATS = 4, 36
SOUR = (2, 17)                                                   # which one is not having it


def at(e, h=0.0, r=R):
    """(place, in toward the stage, on round the hoop)"""
    g = X * math.cos(e) + Z * math.sin(e)
    return g * r + Y * h, -g, Z * math.cos(e) - X * math.sin(e)


def hand(w, c, up, palm, z, hue, K):
    """A flat one: the palm looks along `palm`, the fingers go up, the thumb is on the z side."""
    s = np.cross(up, palm) * z
    P = lambda a, b, d=0.0: c + (s * a + up * b + palm * d) * K
    w.plate(P(0, 0), palm, up, (36 * K, 11 * K, 36 * K), hue)
    for i, long in enumerate((30, 36, 33, 23)):
        x = (i - 1.5) * 9.6
        v = W.unit(up + s * x * 0.011)
        w.plate(P(x, 20 + long / 2), palm, v, (8 * K, 8 * K, long * K), hue)
    w.plate(P(-24, 3), palm, W.unit(up - s * 0.9), (9 * K, 9 * K, 30 * K), hue)
    w.plate(P(0, -31), palm, up, (24 * K, 14 * K, 22 * K), W.BLUE)   # the cuff


def audience(w):
    rng = np.random.default_rng(SEED)
    for j in range(ROWS):
        for i in range(SEATS):
            e = math.tau * (i + 0.5 * (j % 2)) / SEATS
            h = (j - (ROWS - 1) / 2) * 148
            p, inn, f = at(e, h, R - 34)
            if (j, i) == SOUR:
                w.part = "sour"
                w.plate(p + inn * 4 - Y * 20, inn, Y, (96, 30, 84), C)
                w.plate(p + inn * 8 + Y * 48, inn, Y, (46, 40, 46), W.BLUE)
                w.plate(p + inn * 8 + Y * 78, Y, inn, (60, 14, 60), A)
                for z in (-1, 1):
                    w.plate(p + inn * 32 - Y * (10 + 15 * z), inn, W.unit(f + Y * 0.12 * z), (22, 18, 92), C)
                    w.plate(p + inn * 31 + f * z * 10 + Y * 54, inn, W.unit(f + Y * z * -0.5), (6, 5, 14), A)
                continue
            w.part = "hands"
            hue = W.TEAMS[(i + 2 * j) % 3]
            gap = 11 + 30 * abs(math.sin(2.1 * i + 1.7 * j))
            tip = rng.uniform(-0.25, 0.25)
            up = W.unit(inn * 0.80 + Y * 0.6 + f * tip)
            for z in (-1, 1):
                pal = W.unit(-f * z + Y * 0.1)
                pal = W.unit(pal - up * (pal @ up))
                hand(w, p + inn * 26 + f * z * gap, up, pal, z, hue, 1.18)


def seats(w):
    """The wall they are all sitting against."""
    w.part = "wall"
    n = 84
    for j in range(12):
        h = (j - 5.5) * 56
        for i in range(n):
            p, inn, f = at(math.tau * (i + 0.5 * (j % 2)) / n, h, R + 34 - 12 * (j % 3))
            w.plate(p, inn, f, (54, 8, math.tau * R / n * 0.95), W.BLUE)
    w.part = "rail"
    for z in (-1, 1):
        for i in range(n):
            p, inn, f = at(math.tau * (i + 0.5) / n, z * 350, R)
            w.plate(p, inn, f, (30, 26, math.tau * R / n * 0.95), C if z > 0 else A)
            if i % 3 == 1:
                w.sow(p + Y * z * 16, Y * z, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])


def curtain(w):
    """Down behind them, in folds, with a fringe."""
    w.part = "curtain"
    m, folds = 28, 30
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        stage = abs(lat) < 0.30
        n = max(6, (folds * 2 if abs(lat) < 1.05 else folds if abs(lat) < 1.32 else folds // 3))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t = Z * math.cos(q) - X * math.sin(q)
            if stage:
                w.plate(d * (G0 - 14), d, t, (math.pi * G0 / m * 0.94, 9, math.tau * r / n * 0.94), W.BLUE)
            else:
                z = 1 if i % 2 else -1
                k = math.floor(abs(lat) * 100)
                fringe = 0.30 <= abs(lat) < 0.42
                w.plate(d * (G0 - 6 + 5 * z), W.unit(d + t * 0.45 * z), t, (math.pi * G0 / m * 0.96, 9, math.tau * r / n * 0.98), C if fringe else B if i % 2 else W.BLUE)
            if (3 * i + 5 * j) % 19 == 0:
                w.sow(d * (G0 + 2), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    w.part = "lights"                                            # along the edge of the stage, both sides
    for z in (-1, 1):
        for i in range(40):
            q = math.tau * (i + 0.5) / 40
            d = W.unit(X * math.cos(q) + Z * math.sin(q) + Y * z * 0.27)
            w.plate(d * (G0 + 6), W.unit(d - Y * z * 0.8), np.cross(Y, d), (26, 18, 30), C if i % 2 else A)


def cast(w):
    """All the way along, holding hands, most of the way down."""
    w.part = "cast"
    n = 16
    K = 1.55
    for i in range(n):
        q = math.tau * (i + 0.5) / n
        d = X * math.cos(q) + Z * math.sin(q)
        t = Z * math.cos(q) - X * math.sin(q)
        f = Y
        bow = 0.2 + 1.1 * (0.5 + 0.5 * math.sin(1.3 * i))
        c = d * (G0 - 8)
        hue = W.TEAMS[i % 3]
        v = d * math.cos(bow) + f * math.sin(bow)
        nrm = f * math.cos(bow) - d * math.sin(bow)
        for z in (-1, 1):
            w.plate(c + t * z * 8 * K + d * 22 * K, f, d, (13 * K, 13 * K, 42 * K), W.BLUE)
        hip = c + d * 44 * K
        w.plate(hip + v * 18 * K, nrm, v, (30 * K, 17 * K, 34 * K), hue)
        w.plate(hip + v * 46 * K, nrm, v, (18 * K, 18 * K, 18 * K), W.BLUE)
        w.plate(hip + v * 58 * K, v, nrm, (26 * K, 7 * K, 26 * K), W.TEAMS[(i + 1) % 3])
        e = hip + v * 30 * K                                      # hands to the next one along
        q2 = math.tau * (i + 1.0) / n
        mid = (X * math.cos(q2) + Z * math.sin(q2)) * (G0 + 62)
        w.plate((e + t * 16 * K + mid) / 2, f, mid - e - t * 16 * K, (9 * K, 9 * K, np.linalg.norm(mid - e - t * 16 * K) * 0.92), hue)
        q0 = math.tau * i / n
        mid = (X * math.cos(q0) + Z * math.sin(q0)) * (G0 + 62)
        w.plate((e - t * 16 * K + mid) / 2, f, mid - e + t * 16 * K, (9 * K, 9 * K, np.linalg.norm(mid - e + t * 16 * K) * 0.92), hue)


def flowers(w):
    """Thrown, and on their way."""
    w.part = "flowers"
    rng = np.random.default_rng(9)
    for k in range(13):
        e = math.tau * (k + 0.3) / 13
        p, inn, f = at(e, rng.uniform(-170, 170), 640 + 210 * rng.random())
        u = W.unit(rng.normal(size=3))
        s, t = W.tangent_pair(u)
        for i in range(6):                                       # paper
            a = math.tau * i / 6
            d = s * math.cos(a) + t * math.sin(a)
            w.plate(p - u * 20 + d * 19, W.unit(d - u * 0.5), W.unit(u + d * 0.5), (19, 6, 62), W.BLUE)
        for i in range(7):                                       # and what is in it
            a = math.tau * i / 6
            d = (s * math.cos(a) + t * math.sin(a)) * (42 if i else 0)
            q = p + u * (34 if i else 48) + d
            for m in range(4):
                b = math.tau * m / 4 + i
                g = s * math.cos(b) + t * math.sin(b)
                w.plate(q + g * 13, W.unit(u - g * 0.4), g, (15, 6, 15), W.TEAMS[(k + (i > 0)) % 3])


def build(w):
    cast(w)
    audience(w)
    flowers(w)
    curtain(w)
    seats(w)
    land.first(w, "sour", "hands", "cast", "flowers", "lights", "curtain", "rail", "wall")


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
    "whole": look(Y * 1000 + at(0.6)[1] * 330, at(0.6)[0] * 0.25, 98, at(0.6)[1] * -1),
    "stage": look(at(1.2, 60, 520)[0], at(1.45, 0, 1010)[0], 96, Y),
    "along": look(at(2.4, 40, 800)[0], at(3.1, 0, 940)[0], 94, Y),
    "cast": look(at(4.2, 330, 830)[0], at(4.35, 0, 520)[0], 88, at(4.3)[1] * -1),
    "folded": look(at(math.tau * 17 / 36 - 0.10, 120, 700)[0], at(math.tau * 17 / 36, 70, 1000)[0], 84, Y),
    "thrown": look(at(5.3, -190, 900)[0], at(5.75, 40, 640)[0], 94, Y),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Lampions", "cytoplasm": ("Confetti", "streams"), "sky": "Coal"}
FLORA = [
    {"species": "Rose", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Orchid", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 5), ("Firefly", "Charge", 6), ("Hummingbird", "Space", 4), ("Beetle", "Mass", 3))]
HIVES = []
