"""A horse race over hedges and ditches, with several people already sitting on the grass.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stillgoing"
SEED = 4102
NAME = "He Is Winning, but He Has Not Got Anybody on Him"
DESCRIPTION = "Horses in the air over a hedge, a grandstand full of hats, and one horse in front who got rid of his rider at the first."
ORIGIN = {
    "maker": "a field, a church in the distance, and a bet about it",
    "today": "nine hedges with nothing soft on the other side",
    "needs": "somebody on top of the horse, usually",
}
G0 = 456.0
H = W.frame([0.20, 0.94, 0.27], [0.92, 0.03, -0.38])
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


WIDE = 0.30
HEDGES = [0.35 + math.tau * i / 9 for i in range(9)]


def course(b):
    return 0.22 * math.sin(2 * b)


def spot(b, y=0.0):
    y = y + course(b)
    d = at(b, y)
    f = turned(d, at(b + 0.02, y - course(b) + course(b + 0.02)) - d)
    return d * (R + 4), d, f, np.cross(d, f)


def horse(w, b, y, k, up=0.0, tilt=0.0, rider=True, K=1.18):
    p, d, f0, s = spot(b, y)
    f = f0 * math.cos(tilt) + d * math.sin(tilt)
    u = np.cross(f, s)
    u = u if u @ d > 0 else -u
    c = p + d * (up + 72 * K)
    col = (B, W.BLUE, B, A)[k % 4]
    w.part = "horse"
    for i in range(3):
        w.plate(c + f * (i - 1) * 30 * K, u, f, ((36, 32, 38)[i] * K, (38, 34, 40)[i] * K, 28 * K), col)
    n = W.unit(f + u * 0.9)
    w.plate(c + f * 48 * K + u * 24 * K + n * 14 * K, W.unit(f - u), n, (22 * K, 24 * K, 46 * K), col)
    h = c + f * 48 * K + u * 24 * K + n * 40 * K
    w.plate(h + f * 18 * K, W.unit(u + f * 0.35), W.unit(f - u * 0.35), (18 * K, 20 * K, 48 * K), col)
    for m in (-1, 1):
        w.plate(h + u * 15 * K + s * m * 6 * K, f, u, (6 * K, 6 * K, 14 * K), col)
    w.plate(c + f * 34 * K + u * 38 * K, s, n, (24 * K, 7 * K, 44 * K), C if k % 2 else W.BLUE)
    w.plate(c - f * 60 * K + u * 8 * K, u, W.unit(-f + u * 0.2), (13 * K, 11 * K, 42 * K), C if k % 2 else W.BLUE)
    for m in (-1, 1):                                             # legs. All four of them are off the ground
        for e in (-1, 1):
            q = c + f * e * 34 * K + s * m * 11 * K - u * 16 * K
            g = 0.95 * e + 0.25 * m + 0.2 * math.sin(k + m)
            v = -u * math.cos(g) + f * math.sin(g)
            w.plate(q + v * 16 * K, s, v, (15 * K, 13 * K, 32 * K), col)
            g2 = g - (1.5 if e > 0 and up > 20 else 0.6 * e)
            v2 = -u * math.cos(g2) + f * math.sin(g2)
            w.plate(q + v * 33 * K + v2 * 16 * K, s, v2, (10 * K, 10 * K, 32 * K), W.BLUE if col is not W.BLUE else B)
    w.part = "saddle"
    w.plate(c + u * 19 * K - f * 3 * K, u, f, (40 * K, 6 * K, 32 * K), C if k % 3 else A)
    if rider:
        silk, cap = ((C, A), (A, C), (C, W.BLUE), (A, B))[(k * 3) % 4]
        w.part = "jockey"
        q = c + u * 34 * K - f * 6 * K
        for m in (-1, 1):
            w.plate(q + s * m * 20 * K - u * 8 * K, s, W.unit(u + f * 0.5), (12 * K, 10 * K, 34 * K), W.BLUE)
            w.plate(q + s * m * 13 * K + f * 28 * K + u * 16 * K, s, W.unit(f - u * 0.2), (9 * K, 9 * K, 30 * K), silk)
        w.plate(q + u * 21 * K + f * 6 * K, W.unit(u - f * 0.7), W.unit(f + u * 0.7), (27 * K, 19 * K, 38 * K), silk)
        w.plate(q + u * 41 * K + f * 27 * K, f, u, (20 * K, 21 * K, 20 * K), cap)
        w.plate(q + u * 39 * K + f * 41 * K, u, f, (18 * K, 5 * K, 12 * K), cap)


def race(w):
    H = HEDGES
    horse(w, H[3] + 0.62, 0.02, 3, 0, 0.0, False, 1.35)           # and there he goes
    over = ((0, -0.18, 0.0), (0, 0.02, 0.10), (0, 0.17, -0.12), (1, -0.08, -0.03), (1, 0.12, 0.06), (2, -0.15, 0.0), (2, 0.06, -0.10), (3, 0.0, 0.02), (6, -0.1, 0.0), (6, 0.13, 0.08))
    for k, (h, y, x) in enumerate(over):
        t = max(-1, min(1, x / 0.14))
        horse(w, H[h] + x, y, k, 96 * (1 - t * t) + 4, -0.42 * t)
    for k, (b, y) in enumerate(((0.62, 0.1), (0.70, -0.09), (1.36, 0.0), (1.44, 0.17), (2.05, -0.12), (3.95, 0.05), (4.85, -0.05))):
        horse(w, b, y, k + 1)
    for k, (b, y) in enumerate(((2.68, 0.16), (2.78, -0.15), (0.60, 0.235), (4.72, 0.18), (3.30, -0.18))):
        p, u, f, s = spot(b, y)                                   # and these are sitting this one out
        f = turned(u, f * math.cos(k) + s * math.sin(k))
        s = np.cross(u, f)
        w.part = "jockey"
        for m in (-1, 1):
            w.plate(p + f * 26 + s * m * 11 + u * 8, u, f, (13, 13, 44), W.BLUE)
            w.plate(p + s * m * 24 + u * 30, s, W.unit(-u + f * 0.5), (10, 10, 40), C if k % 2 else A)
        w.plate(p + u * 27, f, u, (34, 21, 42), C if k % 2 else A)
        w.plate(p + u * 60, f, u, (22, 22, 23), B)


def hedges(w):
    for k, b in enumerate(HEDGES):
        for j in range(11):
            y = -0.27 + 0.054 * j
            p, d, f, s = spot(b, y)
            w.part = "hedge"
            w.plate(p + d * 22, f, s, (46, 34, 23.5), A if (j + k) % 5 else B)
            w.plate(p + d * (57 + 6 * (j % 2)), f, W.unit(d + s * 0.2 * (-1) ** j), (22, 27, 26), A if j % 3 else W.BLUE)
            w.plate(p + d * 10 - f * 30, W.unit(d * 0.7 - f), s, (20, 9, 23.5), C)
            if k % 3 == 1:
                w.part = "ditch"
                w.plate(p + f * 52 + d * 2, d, s, (56, 8, 23.5), W.BLUE if j % 2 else A)
    n = 96
    for i in range(n):
        b = math.tau * (i + 0.5) / n
        for m in (-1, 1):
            p, d, f, s = spot(b, m * WIDE)
            w.part = "rail"
            w.plate(p + d * 46, s, f, (8, 7, math.tau * R / n * 0.94), W.BLUE)
            if i % 2:
                w.plate(p + d * 21, s, d, (7, 7, 42), W.BLUE)


STANDS = ((0.72, 1), (5.10, -1))


def stand(w, b0, m):
    for i in range(9):
        b = b0 + (i - 4) * 0.125
        d = at(b, course(b) + m * 0.47)
        f = turned(d, -UP * m)
        s = np.cross(d, f)
        c = d * (R + 2)
        for h in range(5):
            q = c - f * 30 * h + d * (16 + 31 * h)
            w.part = "stand"
            w.plate(q, d, s, (31, 7, 58), W.BLUE if h % 2 else B)
            w.plate(q - d * 13 + f * 14, f, s, (24, 5, 58), B)
            for e in (-1, 1):
                k = i * 10 + h * 3 + e
                w.part = "hat"
                x = q + s * (e * 14 + 4 * math.sin(k)) + d * 4
                w.plate(x + d * 16, f, d, (17, 12, 29), (A, B, C)[k % 3])
                w.plate(x + d * 38, f, d, (12, 12, 13), W.BLUE)
                r = 15 + 8 * (k * 0.37 % 1.0)
                w.plate(x + d * 47, W.unit(d + s * 0.2 * math.sin(k)), f, (2 * r, 5, 2 * r), (C, A, C, B)[k % 4])
                w.plate(x + d * 54, d, s, (12, 9, 12), (B, C, W.BLUE)[k % 3])
        w.part = "roof"
        for j in range(3):
            w.plate(c - f * (12 + 52 * j) + d * (252 - 9 * j * j + 12 * j), W.unit(d + f * (0.25 - 0.18 * j)), f, (59, 7, 50), C if i % 2 else W.BLUE)
        if i % 4 == 0:
            for h in range(4):
                w.plate(c - f * 128 + d * (28 + 56 * h), f, d, (12, 12, 54), B)


def field(w):
    for b, m in STANDS:
        stand(w, b, m)
    for k in range(46):
        b = math.tau * ((k * 0.618) % 1.0)
        m = -1 if k % 2 else 1
        if any(abs((b - g + math.pi) % math.tau - math.pi) < 0.72 and m == e for g, e in STANDS):
            continue
        d = at(b, course(b) + m * (0.37 + 0.05 * (k % 3)))
        w.part = "person"
        person(w, d * (R + 1), d, turned(d, -UP * m), (A, B, C)[k % 3], (C, C, A)[k % 3], ((0.5, 1.5), (2.7, 0.6), (1.5, 1.5))[k % 3], 0.62)
    for k in range(13):                                           # tents, for lunch
        b = 2.399963 * k
        y = (-1 if k % 2 else 1) * (0.86 + 0.13 * (k % 3))
        d = at(b, y)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        col = (C, A, B)[k % 3]
        for j in range(8):
            g = math.tau * j / 8
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "tent"
            w.plate(c + o * 46 + d * 24, o, d, (35, 6, 46), W.BLUE if j % 2 else col)
            w.plate(c + o * 26 + d * 70, W.unit(o + d * 0.75), W.unit(d - o * 0.75), (27, 6, 62), col if j % 2 else W.BLUE)
        w.plate(c + d * 122, f, d, (6, 6, 44), W.BLUE)
        w.plate(c + d * 134 + s * 17, f, s, (18, 5, 28), col)

    def paint(d, i, h):
        b = math.atan2(d @ S2, d @ S1)
        y = lat(d) - course(b)
        if abs(y) < WIDE:
            return ("turf", A if int((b + math.pi) / math.tau * 36) % 2 else W.BLUE, False, 0)
        return ("field", (B, B, W.BLUE, B)[int(2.6 * abs(y) + 1.3 * b + 9) % 4], (i + 2 * h) % 4 == 0, 0)
    ground(w, lambda d: R - 3, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    race(w)
    hedges(w)
    field(w)
    core(w)
    air.fill(w, "hat", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="boot")
    land.first(w, "jockey", "saddle", "horse", "ditch", "hedge", "rail", "hat", "person", "stand", "roof", "tent", "turf", "field", "core")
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
    "whole": look(at(1.45, 0.10, 1130), at(1.2, 0.05, 480), 104, UP),
    "hedge": look(spot(HEDGES[0] + 0.60, 0.05)[0] + spot(HEDGES[0] + 0.60, 0.05)[1] * 120, spot(HEDGES[0], 0.0)[0] + spot(HEDGES[0], 0)[1] * 130, 104, at(0.6)),
    "below": look(spot(HEDGES[1] + 0.26, -0.22)[0] + spot(HEDGES[1] + 0.26, 0)[1] * 48, spot(HEDGES[1], 0.05)[0] + spot(HEDGES[1], 0)[1] * 170, 104, at(HEDGES[1])),
    "stand": look(at(0.72, -0.12, 640), at(0.72, 0.72, 590), 104, at(0.72, 0.2)),
    "loose": look(spot(3.70, 0.12)[0] + spot(3.70, 0)[1] * 110, spot(HEDGES[3] + 0.62, 0.0)[0] + spot(3.06, 0)[1] * 70, 104, at(3.4)),
    "far": look(at(4.6, 0.75, 1120), at(4.6, 0.1, 470), 104, UP),
}
PARTS = {"nucleus": "Bells", "membrane": "Trojanhorse", "cytoplasm": ("Farriery", "streams"), "sky": "Tipis"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coneflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MoleCricket", "Mass", 4), ("StagBeetle", "Time", 4), ("Toucan", "Space", 4), ("Wasp", "Charge", 4), ("Lyrebird", "Mass", 4))]
HIVES = []
