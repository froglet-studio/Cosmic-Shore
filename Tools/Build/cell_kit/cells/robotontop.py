"""Camels racing across a desert with little robots on their backs, and all of their owners driving next to them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "robotontop"
SEED = 4105
NAME = "He Is Shouting at a Radio"
DESCRIPTION = "A camel race where the riders are small robots with whips, and the owners drive along beside the track shouting into a radio."
ORIGIN = {
    "maker": "camels, who had not been asked",
    "today": "a great deal of sand and a good radio",
    "needs": "a robot the size of a small boy",
}
G0 = 456.0
H = W.frame([0.19, 0.95, 0.24], [0.93, 0.0, 0.37])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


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


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


UP = Y
S1, S2 = X, Z
R = 468.0


def at(b, y=0.0, r=1.0):
    return ((S1 * math.cos(b) + S2 * math.sin(b)) * math.cos(y) + UP * math.sin(y)) * r


def seat(b, y=0.0, way=1):
    d = at(b, y)
    f = turned(d, at(b + 0.02 * way, y) - d)
    return d * (R + 5), d, f, np.cross(d, f)


def lat(d):
    return math.asin(max(-1.0, min(1.0, d @ UP)))


WIDE = 0.26
ROAD = 0.45


def hill(d):
    """Dunes, wherever nobody has driven over them."""
    y = lat(d)
    b = math.atan2(d @ S2, d @ S1)
    g = min(1.0, max(0.0, abs(y) - 0.52) * 4)
    v = 4 * b + 3.2 * y + 0.8 * math.sin(2 * b)
    t = (v / math.tau) % 1.0
    ridge = t / 0.72 if t < 0.72 else (1 - t) / 0.28
    return R + g * math.cos(y) * 135 * ridge


def camel(w, b, y, k, robot=True, K=1.22):
    p, u, f, s = seat(b, y)
    g0 = 2.4 * k
    p = p + u * (6 + 5 * math.sin(2 * g0))
    col = (C, C, W.BLUE, C, B)[k % 5]
    c = p + u * 98 * K
    w.part = "camel"
    for i in range(3):
        w.plate(c + f * (i - 1) * 30 * K + u * 3 * (i == 1), u, f, ((34, 40, 36)[i] * K, (34, 40, 40)[i] * K, 28 * K), col)
    w.plate(c + u * 30 * K - f * 2 * K, u, f, (28 * K, 22 * K, 38 * K), col)
    w.plate(c + u * 47 * K - f * 3 * K, u, f, (18 * K, 14 * K, 20 * K), col)
    n0 = c + f * 46 * K - u * 4 * K                              # down, and along, and up: it is a long way to the front
    for j, (x, z) in enumerate(((0.9, -0.15), (0.95, 0.35), (0.6, 0.85))):
        v = W.unit(f * x + u * z)
        w.plate(n0 + v * 14 * K, W.unit(np.cross(s, v)), v, ((20 - 2 * j) * K, (23 - 2 * j) * K, 28 * K), col)
        n0 = n0 + v * 27 * K
    w.plate(n0 + f * 17 * K + u * 4 * K, W.unit(u + f * 0.2), W.unit(f - u * 0.2), (17 * K, 17 * K, 44 * K), col)
    w.plate(n0 + f * 30 * K + u * 2 * K, f, s, (8 * K, 14 * K, 20 * K), A)
    w.plate(c - f * 56 * K - u * 4 * K, f, W.unit(u + f * 0.4), (6 * K, 6 * K, 36 * K), col)
    for m in (-1, 1):
        for e in (-1, 1):
            q = c + f * e * 32 * K + s * m * 12 * K - u * 14 * K
            a = 0.62 * math.sin(g0 + 1.6 * e + (0 if m > 0 else 2.2))
            v = -u * math.cos(a) + f * math.sin(a)
            a2 = a - 0.55 * (1 + math.sin(g0 + m))
            v2 = -u * math.cos(a2) + f * math.sin(a2)
            w.part = "leg"
            w.plate(q + v * 21 * K, s, v, (14 * K, 12 * K, 42 * K), col)
            w.plate(q + v * 42 * K + v2 * 19 * K, s, v2, (9 * K, 9 * K, 40 * K), W.BLUE if col is not W.BLUE else B)
    w.part = "rug"
    for m in (-1, 1):
        w.plate(c + s * m * 22 * K + u * 8 * K - f * 3 * K, s, f, (32 * K, 5 * K, 44 * K), (A, B)[k % 2])
    if not robot:
        return
    q = c + u * 58 * K - f * 4 * K                                # it weighs as much as a cat, and never says please
    x = (A, W.BLUE, B)[k % 3]
    w.part = "robot"
    w.plate(q + u * 13 * K, f, u, (27 * K, 21 * K, 26 * K), x)
    w.plate(q + u * 36 * K, f, u, (22 * K, 19 * K, 16 * K), W.BLUE if x is not W.BLUE else A)
    for m in (-1, 1):
        w.plate(q + u * 37 * K + f * 11 * K + s * m * 6 * K, f, u, (7 * K, 4 * K, 7 * K), C)
        w.plate(q + s * m * 17 * K + u * 2 * K, s, W.unit(u - f * 0.4), (8 * K, 9 * K, 26 * K), W.BLUE)
    w.plate(q + u * 56 * K, f, u, (4 * K, 4 * K, 22 * K), C)
    w.plate(q + u * 70 * K, f, u, (9 * K, 9 * K, 9 * K), C)
    v = W.unit(-f + u * (0.9 * math.sin(k) + 0.6) + s * 0.5)
    w.plate(q + u * 20 * K + s * 17 * K + v * 30 * K, s, v, (5 * K, 5 * K, 56 * K), B)


def pickup(w, b, y, k):
    p, u, f, s = seat(b, y)
    p = p + u * 5
    col = (W.BLUE, A, W.BLUE, B)[k % 4]
    w.part = "pickup"
    for m in (-1, 1):
        for i in range(3):
            w.plate(p + f * (i - 1) * 50 + s * m * 37 + u * 35, s, f, (28, 8, 48), col)
        for e in (-1, 1):
            for t in (0, 1):
                g = math.pi / 4 * t
                w.plate(p + f * e * 47 + s * m * 42 + u * 14, s, f * math.cos(g) + u * math.sin(g), (28, 11, 28), W.BLUE if col is not W.BLUE else B)
        w.plate(p + f * 8 + s * m * 33 + u * 64, s, u, (6, 6, 32), col)
    w.plate(p + f * 54 + u * 51, u, f, (72, 7, 44), col)
    w.plate(p + f * 34 + u * 66, W.unit(f + u * 0.7), s, (34, 5, 64), C)
    w.plate(p + f * 6 + u * 84, u, f, (72, 7, 46), col)
    w.plate(p - f * 48 + u * 26, u, f, (68, 7, 48), W.BLUE)
    for e in (-1, 1):
        w.plate(p + f * e * 78 + u * 34, f, s, (28, 7, 72), col)
    side = -1 if y > 0 else 1                                    # and the owner, who can see it all going wrong
    w.part = "owner"
    x = s if (s @ UP) * side > 0 else -s
    h = p - f * 4 + x * 48 + u * 74
    w.plate(h, W.unit(f + x * 0.4), W.unit(x + u), (26, 18, 36), W.BLUE if k % 2 else C)
    w.plate(h + x * 18 + u * 27, f, u, (19, 19, 21), W.BLUE)
    w.plate(h + x * 18 + u * 40, u, f, (26, 8, 28), C if k % 2 else A)
    w.plate(h + x * 32 + u * 22 + f * 10, f, u, (11, 9, 19), B)
    for j in range(3):
        v = W.unit(x + f * 0.9)
        w.plate(h + u * 26 + v * (46 + 17 * j), v, u, (4, 4, 17 + 15 * j), C)
    if k % 3 == 0:
        w.part = "owner"
        person(w, p - f * 46 + u * 30, u, W.unit(f + x * 0.8), (A, B)[k % 2], C, (2.6, 2.6), 0.62)


def race(w):
    P = ((0.10, 0.10), (0.36, -0.12), (0.62, 0.05), (0.92, 0.17), (0.98, -0.07), (1.38, 0.0), (1.52, 0.18), (1.78, -0.17), (2.05, 0.03), (2.45, 0.13), (2.62, -0.10), (3.4, 0.02), (3.95, -0.14), (4.12, 0.12), (4.9, 0.0), (5.6, 0.15))
    for k, (b, y) in enumerate(P):
        camel(w, b, y, k)
    p, u, f, s = seat(5.25, -0.08)                                # one robot who will need collecting
    w.part = "robot"
    w.plate(p + u * 12, W.unit(u + s * 0.4), f, (32, 24, 32), A)
    w.plate(p + u * 14 + f * 36, W.unit(u + s * 0.4), f, (26, 22, 20), W.BLUE)
    w.plate(p + u * 32 - f * 26, f, u, (10, 10, 32), W.BLUE)
    w.plate(p + u * 20 + f * 60, u, W.unit(f + u * 0.4), (5, 5, 24), C)
    camel(w, 5.06, 0.14, 1, False)
    for k in range(20):
        pickup(w, math.tau * (k + 0.25 * math.sin(3 * k)) / 20, (1 if k % 2 else -1) * 0.375, k)
    n = 84
    for i in range(n):
        for m in (-1, 1):
            p, u, f, s = seat(math.tau * (i + 0.5) / n, m * WIDE)
            w.part = "rail"
            w.plate(p + u * 34, s, f, (7, 7, math.tau * R / n * 0.92), W.BLUE)
            if i % 3 == 0:
                w.plate(p + u * 15, s, u, (7, 7, 30), W.BLUE)


def desert(w):
    for k in range(16):                                           # tents, tea, and somebody's falcon
        b = 2.399963 * k
        y = (1 if k % 2 else -1) * (0.62 + 0.26 * (k % 3))
        d = at(b, y)
        c = d * (hill(d) - 6)
        f = turned(d, -UP * y)
        s = np.cross(d, f)
        col = (B, W.BLUE, A)[k % 3]
        for m in (-1, 1):
            for i in range(3):
                w.part = "tent"
                w.plate(c + f * m * 30 + s * (i - 1) * 42 + d * (58 - 7 * abs(i - 1)), W.unit(d + f * m * 0.55), s, (62, 6, 40), col if i % 2 == 0 else C)
        for i in range(4):
            w.plate(c + s * (i - 1.5) * 42 + d * 34 + f * 6, f, d, (6, 6, 66), W.BLUE)
        for e in (-1, 1):
            w.part = "owner"
            person(w, c + f * 78 + s * e * 34, d, turned(d, f if k % 3 else -f), (A, W.BLUE, B)[(k + e) % 3], C, ((1.5, 1.5), (0.5, 0.5))[k % 2], 0.62)

    def paint(d, i, h):
        y = abs(lat(d))
        if y < WIDE:
            return ("track", W.BLUE, False, 0)
        if y < ROAD + 0.05:
            return ("track", B if (i + h) % 6 else W.BLUE, False, 0)
        b = math.atan2(d @ S2, d @ S1)
        v = ((4 * b + 3.2 * lat(d) + 0.8 * math.sin(2 * b)) / math.tau) % 1.0
        return ("dune", C if v < 0.70 else B, (i + 3 * h) % 6 == 0, 0)
    ground(w, hill, 52, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    race(w)
    desert(w)
    core(w)
    air.fill(w, "crown", "trail", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="camel")
    land.first(w, "robot", "owner", "rug", "leg", "camel", "rail", "pickup", "tent", "track", "dune", "core")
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
    "whole": look(at(1.2, 0.36, 1120), at(1.2, 0.0, 500), 104, UP),
    "race": look(at(0.74, -0.01, 640), at(0.98, 0.04, 590), 104, at(0.8)),
    "side": look(at(1.35, -0.27, 575), at(1.45, 0.10, 590), 104, at(1.4)),
    "window": look(at(2.42, 0.30, 590), at(2.62, -0.12, 570), 104, at(2.5)),
    "dunes": look(at(3.0, 0.9, 760), at(3.7, 0.25, 540), 104, UP),
    "far": look(at(4.4, -0.75, 1120), at(4.4, 0.0, 470), 104, UP),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Insidepyramid", "cytoplasm": ("Mirage", "streams"), "sky": "Oasis"}
FLORA = [
    {"species": "Acacia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lion", "Mass", 1), ("Kangaroo", "Time", 2), ("Zebra", "Space", 2), ("Elephant", "Charge", 2), ("Warthog", "Space", 4))]
HIVES = []
