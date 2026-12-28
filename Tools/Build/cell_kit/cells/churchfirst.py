"""A whole town being moved two miles down the road on wheels, with the church going first.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "churchfirst"
SEED = 4114
NAME = "Everybody Is Moving, Including the Church"
DESCRIPTION = "There is iron under the town and the ground has started to sink, so they have put every one of the houses on wheels with the lamps still on."
ORIGIN = {
    "maker": "a town that somebody put on top of a mine",
    "today": "wheels, a great many wheels",
    "needs": "a place to put it all down",
}
G0 = 456.0
H = W.frame([0.19, 0.95, 0.24], [0.93, 0.0, -0.37])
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


WIDE = 0.185
FRONT = 5.35


def bogie(w, p, u, f, s, long, wide, col):
    """Two long beams with far too many wheels on."""
    n = max(2, round(long / 58))
    for m in (-1, 1):
        for i in range(n):
            x = (i - (n - 1) / 2) * long / n
            w.part = "beam"
            w.plate(p + s * m * wide * 0.42 + f * x + u * 34, u, f, (18, 13, long / n * 0.95), C)
            w.part = "wheel"
            for t in (0, 1):
                g = math.pi / 4 * t
                w.plate(p + s * m * wide * 0.42 + f * x + u * 14, s, f * math.cos(g) + u * math.sin(g), (27, 20, 27), B)


def tractor(w, b, y=0.0, k=0):
    p, u, f, s = seat(b, y)
    w.part = "tractor"
    for m in (-1, 1):
        w.plate(p + s * m * 25 + u * 44, s, f, (42, 7, 52), A)
        w.plate(p + s * m * 25 + u * 78 - f * 6, s, f, (24, 5, 34), W.BLUE)
        w.plate(p + s * m * 22 + u * 38 + f * 48, s, f, (30, 7, 42), A)
        for e, r in ((-1, 44), (1, 32)):
            w.part = "wheel"
            for t in (0, 1):
                g = math.pi / 4 * t
                w.plate(p + s * m * 36 + f * (e * 36 + 8) + u * r * 0.52, s, f * math.cos(g) + u * math.sin(g), (r, 15, r), B)
        w.part = "tractor"
    w.plate(p + u * 95 - f * 4, u, f, (60, 7, 50), A)
    w.plate(p + u * 56 + f * 48, u, f, (40, 7, 42), A)
    w.plate(p + u * 40 + f * 72, f, s, (30, 6, 42), W.BLUE)
    w.plate(p + u * 84 + f * 44 + s * 15, f, u, (8, 8, 40), C)
    for j in range(4):
        w.part = "rope"
        w.plate(p - f * (44 + 26 * j) + u * (34 - 3 * j), u, f, (7, 7, 24), W.BLUE)


def house(w, b, k):
    """Nobody has got out. It is only two miles."""
    p, u, f, s = seat(b)
    HX, HY = 128 + 16 * (k % 3), 88
    bogie(w, p, u, f, s, HX + 34, HY, C)
    q = p + u * 42
    col = (W.BLUE, C, B, W.BLUE, A)[k % 5]
    H = 1 + k % 2
    n = 3
    for h in range(H):
        for i in range(n):
            x = (i - 1) * HX / 3
            for m in (-1, 1):
                w.part = "wall"
                w.plate(q + f * x + s * m * HY / 2 + u * (26 + 50 * h), s, f, (48, 7, HX / 3 * 0.95), col)
                w.part = "window"
                w.plate(q + f * x + s * m * (HY / 2 + 5) + u * (28 + 50 * h), s, u, (16, 4, 25), (C if col is not C else A) if (i + k + h) % 3 else W.BLUE if col is not W.BLUE else B)
        for e in (-1, 1):
            for m in (-1, 1):
                w.part = "wall"
                w.plate(q + f * e * HX / 2 + s * m * HY / 4 + u * (26 + 50 * h), f, s, (48, 7, HY / 2 * 0.95), col)
    top = q + u * (50 * H + 4)
    for m in (-1, 1):
        for i in range(n):
            w.part = "roof"
            w.plate(top + f * (i - 1) * (HX + 14) / 3 + s * m * 25 + u * 25, W.unit(u + s * m * 0.95), f, (72, 8, (HX + 14) / 3 * 0.95), (B, W.BLUE, C, A, B)[k % 5])
    w.part = "chimney"
    w.plate(top + f * HX * 0.28 + u * 62, f, u, (17, 17, 40), C if k % 5 != 2 else W.BLUE)
    for j in range(5):
        w.part = "smoke"
        w.plate(top + f * (HX * 0.28 - 15 * j) + u * (96 + 17 * j) + s * 7 * math.sin(2 * j + k), W.unit(u + s * math.sin(2 * j)), f, (15 + 5 * j, 12, 17 + 5 * j), W.BLUE if j % 2 else B)
    if k % 3 == 1:                                                # she is still doing the garden
        w.part = "person"
        person(w, p + s * (HY / 2 + 42), u, f, B, C, (1.5, 1.5), 0.64)
    if k % 3 == 2:                                                # the washing, which was nearly dry
        w.part = "washing"
        for j in range(4):
            w.plate(p + s * (HY / 2 + 24) + f * (j - 1.5) * 32 + u * 82, s, u, (25, 4, 34 + 8 * (j % 2)), (C, W.BLUE, A, W.BLUE)[j])
        w.plate(p + s * (HY / 2 + 24) + u * 104, s, f, (5, 5, 136), W.BLUE)


def church(w):
    b = FRONT
    p, u, f, s = seat(b)
    bogie(w, p, u, f, s, 270, 120, C)
    q = p + u * 42
    for i in range(4):
        for m in (-1, 1):
            for h in range(2):
                w.part = "wall"
                w.plate(q + f * (i * 47 - 108) + s * m * 55 + u * (28 + 54 * h), s, f, (52, 8, 45), W.BLUE)
            w.part = "window"
            w.plate(q + f * (i * 47 - 108) + s * m * 61 + u * 50, s, u, (18, 5, 66), (C, A, B, C)[i])
            for h in range(2):
                w.part = "roof"
                w.plate(q + f * (i * 47 - 108) + s * m * (46 - 28 * h) + u * (130 + 38 * h), W.unit(u + s * m * 1.3), f, (44, 8, 45), B)
    c = q + f * 86
    for h in range(5):
        for j in range(4):
            o = f * math.cos(math.tau * j / 4) + s * math.sin(math.tau * j / 4)
            w.part = "wall"
            w.plate(c + o * 33 + u * (27 + 54 * h), o, u, (62, 8, 52), W.BLUE if h != 3 else C)
            if h == 4:
                w.part = "window"
                w.plate(c + o * 39 + u * (27 + 54 * h), o, u, (26, 5, 36), B)
    for h in range(5):
        for j in range(4):
            o = f * math.cos(math.tau * j / 4) + s * math.sin(math.tau * j / 4)
            r = 30 - 6.2 * h
            w.part = "spire"
            w.plate(c + o * r + u * (290 + 38 * h), W.unit(o + u * 0.17), u, (2 * r * 0.96 + 4, 7, 37), B)
    w.part = "spire"
    w.plate(c + u * 494, f, u, (8, 8, 48), C)
    w.plate(c + u * 500, f, s, (8, 8, 34), C)
    for y in (-0.075, 0.075):
        tractor(w, b + 0.50, y)


def road(w):
    church(w)
    for k in range(9):
        b = FRONT - 0.66 - 0.44 * k
        house(w, b, k)
        tractor(w, b + 0.265, 0.0, k)
    for i in range(26):                                           # somebody goes in front, to lift up the wires
        b = math.tau * i / 26
        p, u, f, s = seat(b, 0.27)
        w.part = "pole"
        for h in range(4):
            w.plate(p + u * (26 + 52 * h), f, u, (11, 11, 50), W.BLUE)
        w.plate(p + u * 196, f, s, (9, 9, 52), B)
        p1, u1 = seat(b + math.tau / 26, 0.27)[:2]
        for m in (-1, 1):
            a, z = p + u * 202 + s * m * 21, p1 + u1 * 202 + s * m * 21
            for j in range(2):
                v = z - a
                w.part = "wire"
                w.plate(a + v * (0.25 + 0.5 * j) - u * 6, u, W.unit(v), (4.5, 4.5, np.linalg.norm(v) * 0.47), A)
    for k in range(40):                                           # and everybody has come out to watch themselves go
        b = FRONT + 0.55 - 0.125 * k
        m = -1 if k % 2 else 1
        d = at(b, m * (0.225 + 0.02 * (k % 3)))
        w.part = "person"
        person(w, d * (R + 1), d, turned(d, -UP * m), (A, C, W.BLUE)[k % 3], (C, B, A)[k % 3], ((2.7, 0.6), (0.5, 0.5), (1.5, 1.5))[k % 3], 0.62)


def ground_at(d):
    """It has started to go, where the town was."""
    q = math.acos(max(-1.0, min(1.0, d @ at(0.95, 0.50))))
    return R + 60 * min(1.0, max(0.0, (abs(lat(d)) - 0.36) * 3)) * (0.6 + 0.4 * math.sin(4 * math.atan2(d @ S2, d @ S1) + 6 * lat(d))) * (1 if q > 0.42 else (q / 0.42) ** 2)


def leftover(w):
    for k in range(17):                                           # doorsteps, stairs, and one bath
        d = at(0.95 + 0.66 * math.sin(2.1 * k), 0.50 * (1 if k % 3 else -1) + 0.23 * math.cos(3.3 * k))
        f = turned(d, UP + at(k))
        s = np.cross(d, f)
        c = d * (ground_at(d) + 1)
        w.part = "leftover"
        for m in (-1, 1):
            w.plate(c + f * m * 38 + d * 8, f, s, (17, 9, 74), W.BLUE)
            w.plate(c + s * m * 36 + d * 8, s, f, (17, 9, 62), W.BLUE)
        if k % 2:
            for h in range(4):
                w.plate(c + f * (h * 14 - 20) + d * (10 + 15 * h), d, s, (14, 7, 34), C)
        else:
            w.plate(c + d * 34 - s * 34, s, d, (24, 9, 62), B)
            w.plate(c + d * 70 - s * 34, s, d, (15, 15, 22), B)
    d = at(0.95, 0.50)                                            # and what they were doing underneath it
    f = turned(d, UP)
    s = np.cross(d, f)
    for m in (-1, 1):
        for e in (-1, 1):
            for h in range(5):
                w.part = "mine"
                w.plate(d * (R + 28 + 52 * h) + s * m * (46 - 5 * h) + f * e * (46 - 5 * h), f, d, (13, 13, 51), C)
    for j in range(8):
        g = math.tau * j / 8
        o = d * math.cos(g) + f * math.sin(g)
        w.plate(d * (R + 292) + o * 42, o, np.cross(s, o), (17, 9, 31), A)
        if j < 4:
            w.plate(d * (R + 292), s, o, (6, 6, 74), W.BLUE)
    for k in range(42):                                           # trees, over there
        b = 2.399963 * k
        y = (0.45 + 0.75 * ((k * 0.377) % 1.0)) * (1 if k % 2 else -1)
        d = at(b, y)
        if d @ at(0.95, 0.50) > 0.72 or d @ at(0.95, -0.5) > 0.80:
            continue
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (ground_at(d) - 2)
        for h in range(3):
            for j in range(3):
                g = math.tau * (j + 0.5 * h) / 3
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "tree"
                w.plate(c + d * (32 + 28 * h) + o * (17 - 4 * h), W.unit(o + d * 0.5), W.unit(d - o * 0.5), (34 - 8 * h, 7, 42), A)

    def paint(d, i, h):
        y = abs(lat(d))
        if y < WIDE:
            return ("road", W.BLUE, False, 0)
        if d @ at(0.95, 0.50) > math.cos(0.40):
            return ("hole", B if (i + h) % 2 else C, False, 0)
        return ("field", (A, W.BLUE, B, W.BLUE)[int(5 * y + 1.6 * math.atan2(d @ S2, d @ S1) + 12) % 4], (i + 2 * h) % 3 == 0, 0)
    ground(w, lambda d: ground_at(d) - 3, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    road(w)
    leftover(w)
    core(w)
    air.fill(w, "house", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="bell")
    land.first(w, "window", "chimney", "smoke", "washing", "person", "spire", "tractor", "wall", "roof", "beam", "wheel", "rope", "pole", "wire", "mine", "leftover", "tree", "road", "hole", "field", "core")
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
    "whole": look(at(FRONT - 0.15, -0.62, 1040), at(FRONT - 0.32, 0.0, 600), 104, at(FRONT - 0.25)),
    "front": look(at(FRONT + 0.62, 0.30, 690), at(FRONT + 0.05, 0.0, 660), 104, at(FRONT + 0.3)),
    "beside": look(at(FRONT - 0.40, -0.40, 640), at(FRONT - 0.95, 0.0, 570), 104, at(FRONT - 0.7)),
    "behind": look(at(FRONT - 1.62, 0.05, 700), at(FRONT - 1.0, 0.0, 590), 104, at(FRONT - 1.3)),
    "hole": look(at(1.55, 0.62, 720), at(0.95, 0.48, 540), 104, UP),
    "far": look(at(FRONT - 2.6, -0.6, 1140), at(FRONT - 2.4, 0.0, 520), 104, UP),
}
PARTS = {"nucleus": "Books", "membrane": "Trafficjam", "cytoplasm": ("Zipalong", "streams"), "sky": "Steeples"}
FLORA = [
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Duskbat", "Time", 4), ("Orthocone", "Mass", 4), ("Whale", "Space", 2), ("Dachshund", "Charge", 4), ("BarnOwl", "Mass", 4))]
HIVES = []
