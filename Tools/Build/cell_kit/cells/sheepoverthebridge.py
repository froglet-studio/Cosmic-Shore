"""There is a very old rule, and it says that they are allowed to.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sheepoverthebridge"
SEED = 4133
NAME = "They Are Allowed to Do That"
DESCRIPTION = "Hundreds of sheep being walked across a big city bridge in the morning with every bus and taxi waiting behind them."
ORIGIN = {
    "maker": "a very old rule, that nobody has ever crossed out",
    "today": "eight hundred and forty sheep",
    "needs": "every other person in the city, waiting",
}
G0 = 456.0
H = W.frame([0.21, 0.95, 0.23], [0.93, 0.02, 0.36])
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


FRONT = 5.2
LIFT = 74.0                                                       # the road goes over the river on arches


def wet(b):
    """how much of a river there is under this part of the road"""
    return 0.5 + 0.5 * math.cos(b - FRONT + 0.75) > 0.42


def deck(b, y=0.0):
    p, u, f, s = seat(b, y)
    return p + u * LIFT, u, f, s


def sheep(w, p, u, f, k, K):
    s = np.cross(u, f)
    c = p + u * (39 + 5 * math.sin(2.3 * k)) * K
    col = W.BLUE if k % 9 else B
    w.part = "sheep"
    for m in (-1, 1):
        w.plate(c + s * m * 15 * K, W.unit(s * m + u * 0.3), f, (33 * K, 13 * K, 56 * K), col)
        w.plate(p + s * m * 10 * K + f * (17 if (k + m) % 3 else 9) * K + u * 11 * K, s, W.unit(u + f * 0.3 * m), (6 * K, 6 * K, 23 * K), B)
        w.plate(p + s * m * 10 * K - f * 18 * K + u * 11 * K, s, W.unit(u - f * 0.3 * m), (6 * K, 6 * K, 23 * K), B)
    w.plate(c + u * 19 * K, u, f, (30 * K, 13 * K, 54 * K), A if k % 5 == 0 else col)
    h = c + f * 39 * K + u * (15 if k % 4 else 2) * K
    w.plate(h, W.unit(f - u * 0.4), u, (16 * K, 20 * K, 25 * K), B if col is not B else W.BLUE)
    for m in (-1, 1):
        w.plate(h + s * m * 14 * K + u * 6 * K, u, s, (8 * K, 4 * K, 13 * K), B)


def flock(w):
    for k in range(176):
        b = FRONT - 0.105 - 0.0188 * k
        y = 0.115 * math.sin(2.61 * k) + 0.02 * math.sin(9 * b)
        p, u, f, s = deck(b, y)
        sheep(w, p, u, W.unit(f + s * 0.4 * math.sin(1.7 * k)), k, 0.62 if k % 3 else 0.70)
    for i, y in enumerate((-0.10, 0.0, 0.10)):                    # he has a very good hat, and a piece of paper
        p, u, f, s = deck(FRONT + (0.03 if i == 1 else -0.02), y)
        w.part = "shepherd"
        person(w, p, u, f, (B, C, B)[i], A, ((0.6, 2.2), (2.5, 1.3), (2.2, 0.6))[i], 1.05)
        w.plate(p + u * 122 + s * 0, u, f, (36, 5, 36), A)
        w.plate(p + u * 134, f, u, (21, 21, 21), A)
        w.plate(p + s * 36 + f * 8 + u * 66, s, u, (6, 6, 130), C)
    p, u, f, s = deck(FRONT + 0.115, 0.04)                        # she is the one who is in charge
    w.part = "dog"
    w.plate(p + u * 27, u, f, (21, 23, 52), C)
    w.plate(p + u * 46 + f * 32, u, f, (19, 19, 27), W.BLUE)
    w.plate(p + u * 41 - f * 38, W.unit(u + f), W.unit(u - f), (9, 9, 34), W.BLUE)
    for m in (-1, 1):
        w.plate(p + s * m * 8 + f * 18 + u * 9, s, u, (7, 7, 19), C)
        w.plate(p + s * m * 8 - f * 18 + u * 9, s, u, (7, 7, 19), C)
        w.plate(p + s * m * 8 + f * 27 + u * 60, f, u, (8, 5, 15), C)


def bus(w, b, y, k):
    p, u, f, s = deck(b, y)
    p = p + u * 6
    n = 4
    H = 3 if k % 3 == 0 else 1
    L, D = (176, 60) if H == 3 else (112, 50)
    col = C if H == 3 else (B, A)[k % 2]
    for i in range(n):
        x = (i - 1.5) * L / n
        for m in (-1, 1):
            for h in range(H if H == 3 else 1):
                w.part = "bus"
                w.plate(p + f * x + s * m * D / 2 + u * (28 + 44 * h), s, f, (24, 7, L / n * 0.95), col)
                w.plate(p + f * (x + L / n / 2) + s * m * D / 2 + u * (50 + 44 * h), s, u, (6, 6, 19), col) if h < 2 else None
        w.part = "bus"
        w.plate(p + f * x + u * (133 if H == 3 else 64), u, f, (D, 7, L / n * 0.95 * (1 if H == 3 or i in (1, 2) else 0.4)), col if H == 3 else W.BLUE)
        w.plate(p + f * x + u * (18 if H == 3 else 40), u, f, (D, 7, L / n * 0.95), W.BLUE if H == 3 else col)
    for e in (-1, 1):
        for h in range(H):
            w.plate(p + f * e * L / 2 + u * (28 + 44 * h), f, s, (24, 7, D * 0.9), col)
        for m in (-1, 1):
            w.part = "wheel"
            for t in (0, 1):
                g = math.pi / 4 * t
                w.plate(p + f * e * L * 0.31 + s * m * (D / 2 + 11) + u * 13, s, f * math.cos(g) + u * math.sin(g), (26, 8, 26), B if col is not B else W.BLUE)
    if k % 2:                                                     # he has got out to have a look. That has not helped
        w.part = "driver"
        person(w, p + s * (D / 2 + 34) * (1 if k % 4 == 1 else -1) + f * L * 0.4, u, f, (A, B)[k // 2 % 2], C, ((2.4, 0.9), (0.9, 0.9), (2.7, 2.7))[k // 2 % 3], 0.58)


def road(w):
    flock(w)
    for k in range(17):
        bus(w, FRONT - 3.68 - 0.128 * k, (-0.062, 0.068)[k % 2], k)
    n = 88
    for i in range(n):
        b = math.tau * i / n
        for j in range(5):
            p, u, f, s = deck(b, (j - 2) * 0.079)
            w.part = "deck"
            w.plate(p - u * 6, u, f, (40, 9, math.tau * (R + LIFT) / n * 0.95), B if abs(j - 2) == 2 else W.BLUE)
        for m in (-1, 1):
            p, u, f, s = deck(b, m * 0.205)
            w.part = "wall"
            w.plate(p + u * 13, UP, f, (31, 10, math.tau * (R + LIFT) / n * 0.95), C if wet(b) else W.BLUE)
    n = 28
    for i in range(n):
        b = math.tau * (i + 0.5) / n
        for m in (-1, 0, 1):
            p, u, f, s = seat(b, m * 0.125)
            w.part = "pier"
            w.plate(p + u * 24, f, u, (40, 24, 50), B if wet(b) else W.BLUE)
            for e in (-1, 1):
                w.plate(p + u * 53 + f * e * 23, W.unit(u - f * e * 0.8), W.unit(f * e + u * 0.8), (40, 8, 29), W.BLUE)
        if i % 2:
            for m in (-1, 1):
                p, u, f, s = deck(b, m * 0.232)
                w.part = "lamp"
                for h in range(3):
                    w.plate(p + u * (18 + 36 * h), f, u, (9, 9, 35), B)
                w.plate(p + u * 126, f, u, (22, 22, 22), A)


def city(w):
    d = W.unit(at(FRONT - 0.20, 0.62))                            # the clock says ten past nine
    f = turned(d, at(FRONT - 0.2))
    s = np.cross(d, f)
    c = d * R
    for h in range(9):
        for j in range(4):
            g = math.tau * j / 4
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "clock"
            w.plate(c + o * (34 if h < 7 else 40) + d * (24 + 48 * h), o, d, (62 if h < 7 else 74, 9, 46), (B if h % 2 else W.BLUE) if h < 7 else C)
            if h == 7:
                for t in range(8):
                    q = math.tau * t / 8
                    v = np.cross(d, o) * math.cos(q) + d * math.sin(q)
                    w.plate(c + o * 47 + d * (24 + 48 * 7.5) + v * 27, o, np.cross(o, v), (7, 5, 19), W.BLUE)
                w.plate(c + o * 48 + d * (24 + 48 * 7.5 + 7) + np.cross(o, d) * 9, o, W.unit(d + np.cross(o, d) * 1.4), (6, 5, 27), A)
                w.plate(c + o * 48 + d * (24 + 48 * 7.5) - np.cross(o, d) * 9, o, np.cross(o, d), (6, 5, 19), A)
    for h in range(3):
        for j in range(4):
            g = math.tau * j / 4
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "clock"
            w.plate(c + o * (28 - 11 * h) + d * (456 + 40 * h), W.unit(o + d * 0.35), d, (56 - 22 * h, 8, 40), A if h != 1 else W.BLUE)
    SEEN.clear()
    for k in range(260):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        if abs(lat(e)) < 0.36 or wet(a) and abs(lat(e)) < 0.46 + 0.28 or e @ d > math.cos(0.26) or any(e @ q > math.cos(0.20) for q in SEEN):
            continue
        SEEN.append(e)
        n = len(SEEN)
        f = turned(e, -UP * np.sign(z))
        s = np.cross(e, f)
        c = e * (R + 1)
        H = 2 + n % 4
        col = (W.BLUE, B, W.BLUE, C, W.BLUE)[n % 5]
        for h in range(H):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 33 + e * (23 + 45 * h), f, s, (43, 7, 76), col)
                w.plate(c + s * m * 41 + e * (23 + 45 * h), s, f, (43, 7, 58), col)
            w.part = "window"
            w.plate(c + f * 40 + s * 18 * (-1) ** h + e * (24 + 45 * h), f, e, (17, 5, 26), A)
        if n % 4 == 0:                                            # a dome, on some of the important ones
            for h in range(3):
                for j in range(8):
                    g = math.tau * j / 8
                    o = f * math.cos(g) + s * math.sin(g)
                    t = 0.28 + 0.5 * h
                    w.part = "roof"
                    w.plate(c + e * (45 * H + 40 * math.sin(t)) + o * 38 * math.cos(t), W.unit(o * math.cos(t) + e * math.sin(t)), np.cross(e, o), (21, 7, math.tau * 38 * math.cos(t) / 8 * 0.86), A)
        else:
            for m in (-1, 1):
                w.part = "roof"
                w.plate(c + f * m * 20 + e * (45 * H + 14), W.unit(e + f * m * 0.8), s, (49, 7, 90), B if col is not B else C)
    for k in range(10):                                           # and the boats go underneath, without asking anybody
        b = FRONT - 0.75 + 0.30 * (k - 4.5) * 0.9
        y = 0.40 * (1 if k % 2 else -1)
        p, u, f, s = seat(b, y)
        f, s = W.unit(UP - u * (UP @ u)), None
        s = np.cross(u, f)
        for i in range(4):
            x = 17 - 3.0 * (i - 1.5) ** 2
            for m in (-1, 1):
                w.part = "boat"
                w.plate(p - u * 8 + f * (i - 1.5) * 25 + s * m * x + u * 11, W.unit(s * m - u * 0.3), f, (22, 6, 24), C if k % 3 else B)
        w.plate(p + u * 24 - f * 13, u, f, (22, 24, 34), W.BLUE)
        w.plate(p + u * 49 - f * 13, f, u, (11, 11, 24), A)

    def paint(e, i, h):
        a = math.atan2(e @ S2, e @ S1)
        if wet(a) and abs(lat(e)) < 0.62:
            return ("river", A if (i + 2 * h) % 5 else W.BLUE, False, 0)
        return ("street", (W.BLUE, B, W.BLUE, C)[(i // 2 + h // 2) % 4], abs(lat(e)) > 0.3 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    road(w)
    city(w)
    core(w)
    air.fill(w, "sheep", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "shepherd", "dog", "sheep", "driver", "wheel", "bus", "lamp", "wall", "clock", "deck", "pier", "boat", "window", "roof", "house", "river", "street", "core")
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
    "whole": look(at(FRONT - 0.1, -0.55, 1080), at(FRONT - 0.35, 0.0, 560), 104, at(FRONT - 0.2)),
    "front": look(at(FRONT + 0.50, -0.05, 690), at(FRONT - 0.05, 0.0, 600), 104, at(FRONT + 0.2)),
    "among": look(at(FRONT - 1.5, 0.0, 640), at(FRONT - 1.0, 0.0, 580), 104, at(FRONT - 1.3)),
    "under": look(at(FRONT - 1.55, -0.32, 520), at(FRONT - 1.0, 0.02, 520), 104, at(FRONT - 1.3)),
    "queue": look(at(FRONT - 4.30, 0.0, 800), at(FRONT - 3.7, 0.0, 590), 104, at(FRONT - 4.0)),
    "far": look(at(FRONT - 2.2, 0.75, 1130), at(FRONT - 2.0, 0.0, 500), 104, at(FRONT - 2.1)),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Masonry", "cytoplasm": ("Tracks", "layers"), "sky": "Foothills"}
FLORA = [
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Platypus", "Charge", 3), ("Axolotl", "Time", 3), ("Phyllosoma", "Space", 4), ("Waterscorpion", "Mass", 4), ("Squirrel", "Mass", 3))]
HIVES = []
