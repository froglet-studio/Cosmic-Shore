"""Somebody will come along in a minute.
"""
import math

import numpy as np

import land
import world as W

KEY = "sincetuesday"
SEED = 2377
NAME = "He Has Been There Since Tuesday"
DESCRIPTION = "Most of this world is sea, and it is a long way deeper than the land. The land is down at the bottom of seven round holes in it, behind tall banks, with tulips in rows and a farmhouse and a path. Ships go by overhead. In one of the banks there is a leak, and a small boy has put a finger in it and is waiting for somebody to come. Drop over the edge of a bank from the sea to the tulips, and go and see how he is."
ORIGIN = {
    "maker": "people who would not take no for an answer from the sea",
    "today": "water here finds its own level and nobody has argued with it",
    "needs": "earth, clay, and one finger",
}
G0 = 446.0
SEA = 716.0
H = W.frame([0.28, 0.62, 0.73], [0.86, -0.50, 0.10])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS                                                # sea, tulips, tulips and roofs
LAND = [W.unit(H @ np.array(d)) for d in W.fibonacci(7)]
WIDE = 0.47                                                      # how far from the middle of a hole to the foot of its bank
BOY = 2


def turn(v, k, a):
    return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * (k @ v) * (1 - math.cos(a))


def axes(k):
    u = LAND[k]
    s, f = W.tangent_pair(u)
    return u, turn(s, u, k * 0.8), turn(f, u, k * 0.8)


def put(k, a, q, h=0.0):
    """(place, up) in hole k, a out from the middle, q round it, h over the fields"""
    u, s, f = axes(k)
    d = u * math.cos(a) + (s * math.cos(q) + f * math.sin(q)) * math.sin(a)
    return d * (G0 + h), d


def away(d):
    return min(math.acos(max(-1, min(1, float(d @ v)))) for v in LAND)


def lean(h):
    """The banks slope back: how far out from the middle they are at h."""
    return WIDE + 0.035 * (h / (SEA - G0)) if h >= 0 else WIDE


def banks(w):
    for k in range(7):
        rows = 8
        step = (SEA + 14 - G0) / rows
        for j in range(rows):
            h = step * (j + 0.5)
            a = lean(h)
            r = (G0 + h) * math.sin(a)
            n = 40
            for i in range(n):
                q = math.tau * (i + 0.5 * (j % 2)) / n
                p, d = put(k, a, q, h)
                inn = axes(k)[0]
                inn = W.unit(inn - d * (inn @ d))
                w.part = "bank"
                w.plate(p, W.unit(inn + d * 0.12), np.cross(d, inn), (step * 0.95, 13, math.tau * r / n * 0.95), W.BLUE if j < rows - 1 else C if i % 2 else B)
        w.part = "top"                                           # a path along the top
        a = lean(SEA - G0) + 0.045
        n = 44
        for i in range(n):
            p, d = put(k, a, math.tau * (i + 0.5) / n, SEA + 16 - G0)
            inn = axes(k)[0]
            w.plate(p, d, np.cross(d, W.unit(inn - d * (inn @ d))), (46, 9, math.tau * (SEA + 16) * math.sin(a) / n * 0.95), W.BLUE)
            if i % 7 == 3:
                w.sow(p + d * 5, d, (W.CLIMB, W.LEDGE)[i % 2])


def sea(w):
    w.part = "sea"
    m = 48
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = SEA * math.cos(lat)
        n = max(5, round(math.tau * r / 56))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            f = lambda b, s: (lambda d: d * (SEA - 10 + 9 * math.sin(11 * (d @ X) + 6 * (d @ Y)) + 6 * math.sin(17 * (d @ Z) - 9 * (d @ X))))(Y * math.sin(b) + (X * math.cos(s) + Z * math.sin(s)) * math.cos(b))
            c = f(lat, q)
            d = W.unit(c)
            if away(d) < WIDE + 0.104:
                continue
            a, b = f(lat + 0.02, q) - f(lat - 0.02, q), f(lat, q + 0.02) - f(lat, q - 0.02)
            u = W.unit(np.cross(a, b))
            w.plate(c, u if u @ c > 0 else -u, b, (math.pi * SEA / m * 0.96, 7, math.tau * r / n * 0.95), A if math.sin(11 * (d @ X) + 6 * (d @ Y)) + 0.6 * math.sin(17 * (d @ Z) - 9 * (d @ X)) > -0.15 else W.BLUE)


def fields(w):
    """Seven of them, with the rows all running different ways."""
    for k in range(7):
        u, s, f = axes(k)
        rows = 11
        lane = 2 * WIDE * 0.95 * G0 / rows
        for i in range(rows):
            x = (i - (rows - 1) / 2) * lane
            half = math.sqrt(max(0, (WIDE * 0.94 * G0) ** 2 - x * x))
            n = max(2, round(2 * half / 46))
            w.part = "field"
            for j in range(n):
                y = -half + 2 * half * (j + 0.5) / n
                d = W.unit(u * G0 + s * x * 1.06 + f * y * 1.06)
                w.plate(d * (G0 - 9), d, f, (lane * 0.94, 8, 2 * half / n * 1.02), W.BLUE)
                if (i + 2 * j) % 9 == 4:
                    w.sow(d * (G0 - 4), d, W.BED)
            path = i == rows // 2
            if path or k == 5 and i % 2:
                continue
            w.part = "tulip"
            hue = (B, C)[(i // 2 + k) % 2] if i % 4 else W.TEAMS[(k + i) % 3]
            n = max(2, round(2 * half / 31))
            for j in range(n):
                y = -half + 2 * half * (j + 0.5) / n
                if k == 1 and abs(x) < 105 and abs(y) < 90:
                    continue
                d = W.unit(u * G0 + s * x * 1.06 + f * y * 1.06)
                p = d * (G0 - 5)
                w.plate(p + d * 13, s, d, (4, 4, 25), W.BLUE)
                for z in (-1, 1):
                    w.plate(p + d * 34 + s * z * 5.5, W.unit(s * z - d * 0.12), d, (15, 7, 23), hue)


def farm(w):
    for k in (1, 3, 6, 4):
        u, s, f = axes(k)
        w.part = "farm"
        x0 = 0 if k == 1 else 96
        d = W.unit(u * G0 + s * x0 + f * 20)
        p = d * (G0 - 5)
        s = W.unit(s - d * (s @ d))
        f = np.cross(d, s)
        for x in (-1, 1):
            w.plate(p + s * x * 36 + d * 26, s, f, (52, 9, 108), W.BLUE)
            w.plate(p + f * x * 54 + d * 26, f, s, (52, 9, 60), W.BLUE)
            w.plate(p + s * x * 24 + d * 78, W.unit(d + s * x * 0.95), f, (72, 9, 122), C)
            w.plate(p + s * x * 41 + d * 28 + f * 22, s, d, (20, 5, 24), B)
        w.plate(p + d * 112 + f * 30, d, s, (17, 34, 17), W.BLUE)
        w.plate(p + f * 60 + d * 18, f, d, (19, 5, 36), A)


def boy(w):
    """And what he can hear on the other side."""
    k, q = BOY, 0.6
    u, s, f = axes(k)
    w.part = "boy"
    p, d = put(k, WIDE - 0.075, q, -4)
    wall = put(k, WIDE, q, 0)[1]
    to = W.unit(wall - d * (wall @ d))
    K = 1.5
    t = np.cross(d, to)
    P = lambda a, b, c: p + (t * a + to * b + d * c) * K
    w.plate(P(0, 0, 16), to, d, (24 * K, 14 * K, 30 * K), B)
    w.plate(P(0, 0, 44), to, d, (26 * K, 15 * K, 24 * K), C)
    w.plate(P(0, 1, 66), to, d, (17 * K, 17 * K, 17 * K), W.BLUE)
    w.plate(P(0, 0, 78), d, to, (25 * K, 7 * K, 25 * K), C)
    w.plate(P(-16, 0, 40), t, d, (8 * K, 8 * K, 27 * K), C)
    w.plate(P(14, 11, 51), t, W.unit(to + d * 0.1), (8 * K, 8 * K, 26 * K), C)
    for x in (-1, 1):
        w.plate(P(x * 8, 5, 2), d, to, (11 * K, 6 * K, 19 * K), C)
    w.part = "leak"                                              # the ones he has not got a finger for
    for i, (dq, h, long) in enumerate(((0.16, 96, 4), (-0.20, 142, 6), (0.34, 50, 3), (-0.44, 84, 4))):
        c, e = put(k, WIDE - 0.02, q + dq, h)
        inn = W.unit(u - e * (u @ e))
        for j in range(long + 4):
            t0 = 0.17 * (j + 0.5)
            pt = c + inn * 88 * t0 - e * 62 * t0 * t0
            if (pt @ e) < G0:
                break
            w.plate(pt, np.cross(inn, e), W.unit(inn * 88 - e * 124 * t0), (9, 9, 18 + 6 * t0), A)


def boat(w, d, way, K, hue):
    f = W.unit(way - d * (way @ d))
    s = np.cross(d, f)
    c = d * (SEA - 2)
    P = lambda a, b, h: c + (s * a + f * b + d * h) * K
    w.part = "boat"
    m = 7
    for j in range(2):
        for i in range(m):
            q = (i + 0.5) / m * 2 - 1
            wide = (17 + 8 * j) * (1 - abs(q) ** 3) + 3
            for x in (-1, 1):
                w.plate(P(x * wide, q * 72, 8 + 17 * j + 8 * abs(q) ** 3), W.unit(s * x - d * 0.4), W.unit(f - s * x * (17 + 8 * j) * 3 * q * abs(q) / 72), (16 * K, 6 * K, 144 / m * K * 0.96), hue if j else W.BLUE)
    w.plate(P(0, 6, 100), f, d, (6 * K, 6 * K, 150 * K), W.BLUE)
    for j in range(5):                                           # one brown sail, on a slant
        wide = 74 - 12 * j
        w.plate(P(5, 4 - wide / 2, 52 + 25 * j), W.unit(s + f * 0.12), f, (23 * K, 4 * K, wide * K), hue)
    for j in range(3):
        w.plate(P(5, 26 - 4 * j, 52 + 28 * j), W.unit(s - f * 0.25), W.unit(d - f * 0.35), ((30 - 9 * j) * K, 4 * K, 26 * K), W.BLUE)


def fleet(w):
    rng = np.random.default_rng(SEED)
    done = []
    for d in W.fibonacci(60):
        d = W.unit(H @ np.array(d))
        if away(d) < WIDE + 0.20 or any(d @ e > 0.86 for e in done):
            continue
        done.append(d)
        boat(w, d, W.unit(rng.normal(size=3)), 1.15 + 0.2 * (len(done) % 2), (C, B)[len(done) % 2])


def neighbours(w):
    """On the bank, having a look."""
    w.part = "people"
    for i, (k, q) in enumerate(((BOY, 0.75), (BOY, 0.45), (0, 2.0), (4, 4.0), (6, 1.0))):
        p, d = put(k, lean(SEA - G0) + 0.045, q, SEA + 21 - G0)
        inn = axes(k)[0]
        person(w, p, d, inn if i > 1 else -inn, (C, B)[i % 2], W.BLUE, (0.2, 2.5) if i % 2 else (0.3, 0.3), 1.25)


def build(w):
    boy(w)
    farm(w)
    neighbours(w)
    fleet(w)
    fields(w)
    banks(w)
    sea(w)
    land.first(w, "boy", "farm", "people", "boat", "leak", "tulip", "top", "bank", "field", "sea")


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
    "whole": look(LAND[BOY] * 1130 + axes(BOY)[1] * 150, LAND[BOY] * 300, 94, axes(BOY)[2]),
    "boy": look(put(BOY, 0.14, 0.95, 120)[0], put(BOY, WIDE - 0.08, 0.58, 60)[0], 82, LAND[BOY]),
    "rows": look(put(1, 0.40, 4.4, 95)[0], put(1, 0.10, 1.2, 20)[0], 92, LAND[1]),
    "edge": look(put(3, 0.62, 2.0, 400)[0], put(3, 0.12, 2.4, 0)[0], 92, LAND[3]),
    "sea": look(W.unit(LAND[4] + LAND[6] + LAND[5]) * 960, W.unit(LAND[4] + LAND[6]) * 720, 96, W.unit(LAND[4] + LAND[6] + LAND[5])),
    "up": look(put(6, 0.20, 5.0, 40)[0], put(6, 0.50, 2.4, 330)[0], 96, LAND[6]),
}
PARTS = {"nucleus": "Hourglass", "membrane": "Wicker", "cytoplasm": ("Tenpastten", "streams"), "sky": "Lattice"}
FLORA = [
    {"species": "Cattail", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Crane", "Time", 2), ("Firefly", "Charge", 5), ("Beetle", "Mass", 3))]
HIVES = []
