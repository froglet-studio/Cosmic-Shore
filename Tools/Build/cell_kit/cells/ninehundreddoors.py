"""A block of flats with nobody on the outside, all balconies and washing, folded round a yard as deep as a well.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "ninehundreddoors"
SEED = 3942
NAME = "Mrs Wu Has Got Her Radio On"
DESCRIPTION = "If you stand at the bottom and look up there is a piece of sky the size of a stamp. All the rest is people. There are ten thousand of them, and everybody's window looks at everybody else's window, so nobody has ever bought a clock. That one is having fish. That one is learning the trumpet, and she has been learning it for eleven years. Every balcony has got a bit more balcony stuck on to it, and a cage with a bird in, and a tree in a bucket, and forty shirts on poles. It drips. There is a boy who can get from the sixth floor to the ground without touching the stairs. When it is somebody's wedding they lower the cake on a rope. At four in the morning there is one light on, and it is the man who makes the dumplings, and by five you can smell what day it is."
ORIGIN = {
    "maker": "a lot of people and not much floor",
    "today": "a well with people all the way up it",
    "needs": "a clock",
}
G0 = 456.0
H = W.frame([0.10, 0.98, -0.18], [0.96, -0.05, 0.26])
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


HALF, FLOORS, BAYS = 690.0, 9, 11
STEP = 88.0


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)


def side_of(k):
    """Outwards, along, and up."""
    e, s = frame(math.pi / 2 * k)
    return e, s, Y


def at_bay(k, b, h):
    e, s, u = side_of(k)
    wide = 2 * HALF / BAYS
    return e * HALF + s * (-HALF + wide * (b + 0.5)) + u * STEP * (h - (FLOORS - 1) / 2)


def flats(w):
    """All the rest is people."""
    wide = 2 * HALF / BAYS
    for k in range(4):
        e, s, u = side_of(k)
        for h in range(FLOORS):
            for b in range(BAYS):
                c = at_bay(k, b, h)
                i = (b * 7 + h * 5 + k * 3) % 11
                hue = (C, B, C, A)[k] if (b // 3) % 2 == 0 else W.BLUE
                w.part = "wall"
                for x in (-1, 1):                                 # wall, window, wall
                    w.plate(c + s * x * wide * 0.36, e, u, (wide * 0.25, 12, STEP * 0.95), hue)
                w.plate(c + u * STEP * 0.36, e, s, (STEP * 0.23, 12, wide * 0.44), hue)
                if i % 3 == 0:
                    w.part = "door"
                    w.plate(c - u * 9 + e * 5, e, u, (wide * 0.40, 7, STEP * 0.68), (A, C, B)[i // 3 % 3])
                w.part = "balcony"
                deep = 44 + 9 * (i % 4)
                w.plate(c - u * STEP * 0.45 - e * (deep / 2 + 8), u, s, (deep, 8, wide * 0.90), W.BLUE)
                w.plate(c - u * STEP * 0.27 - e * (deep + 6), e, s, (26, 6, wide * 0.90), hue if hue != W.BLUE else (B, A, C)[(b + h) % 3])


def lives(w):
    """That one is having fish."""
    wide = 2 * HALF / BAYS
    for k in range(4):
        e, s, u = side_of(k)
        for h in range(FLOORS):
            for b in range(BAYS):
                i = (b * 7 + h * 5 + k * 3) % 11
                c = at_bay(k, b, h) - u * STEP * 0.42 - e * 30
                if b in (0, BAYS - 1):
                    continue
                if i in (1, 5):                                   # forty shirts on poles
                    for g in range(2):
                        p = c + s * (g * 44 - 22) + u * 48 - e * 72
                        w.part = "pole"
                        w.plate(p, u, e, (5, 5, 112), W.BLUE)
                        for j in range(2):
                            t = p - e * (44 * j - 18) - u * 21
                            w.part = "washing"
                            w.plate(t, s, u, (30, 4, 36), (A, C, B)[(g + j + b) % 3])
                elif i in (2, 7):
                    w.part = "people"
                    person(w, c + s * 12, u, -e, (C, A, B)[(b + h) % 3], W.BLUE, (2.6, 0.5) if i == 2 else (1.3, 1.3), 0.62)
                elif i == 4:                                      # a tree in a bucket
                    round_tree(w, c - e * 2, u, 0.50, A)
                elif i == 8:                                      # a cage with a bird in
                    m = c - e * 34 + u * 52
                    for j in range(6):
                        o = s * math.cos(math.tau * j / 6) + e * math.sin(math.tau * j / 6)
                        w.part = "cage"
                        w.plate(m + o * 15, o, u, (4, 4, 32), C)
                    w.plate(m + u * 20, u, s, (24, 5, 24), C)
                    w.part = "bird"
                    w.plate(m - u * 4, W.unit(u + s * 0.4), s, (9, 9, 17), A)
                elif i == 10:                                     # a bit more balcony
                    w.part = "balcony"
                    for x in (-1, 1):
                        w.plate(c - e * 40 + s * x * 42 + u * 34, s, u, (40, 6, 62), (B, C)[(b + h) % 2])
                    w.plate(c - e * 40 + u * 70, W.unit(u - e * 0.25), s, (52, 7, 96), (B, C)[(b + h) % 2])
                elif i == 6 and (b + h) % 2:
                    w.sow(c + u * 9, u, (W.BED, W.CLIMB, W.LEDGE)[(b + h) // 2 % 3])


def corners(w):
    """He can get to the ground without touching the stairs."""
    for k in range(4):
        e, s = frame(math.pi / 2 * k + math.pi / 4)
        c = e * (HALF * 1.414 - 128)
        for h in range(FLOORS):
            y = STEP * (h - (FLOORS - 1) / 2)
            for z in (0, 1):
                w.part = "stair"
                for j in range(4):
                    x = -54 + 36 * j
                    w.plate(c + s * x * (1 if z else -1) + e * (z * 40 - 20) + Y * (y - STEP / 2 + STEP / 2 * (z + (j + 0.5) / 4)), W.unit(Y - s * 0.45 * (1 if z else -1)), e, (37, 7, 34), C if z else W.BLUE)
        for x in (-86, 86):
            w.part = "pipe"
            for h in range(12):
                w.plate(c + s * x + Y * (-360 + 66 * h), e, Y, (17, 17, 62), B if h % 2 else A)
    e, s = frame(math.pi / 4)
    w.part = "people"
    person(w, e * (HALF * 1.414 - 158) + s * 86 + Y * 40, Y, e, C, B, (2.9, 2.9), 0.8)


def cake(w):
    """It is somebody's wedding."""
    c = X * 555 + Z * 90 - Y * 40
    for h in range(11):
        w.part = "rope"
        w.plate(c + Y * (62 + 32 * h), X, Y, (5, 5, 30), W.BLUE)
    for h, r in enumerate((44, 32, 20)):
        n = 10 - 2 * h
        for j in range(n):
            o, t = frame(math.tau * j / n)
            w.part = "cake"
            w.plate(c + o * r + Y * (24 * h - 24), o, t, (22, 9, math.tau * r / n * 0.95), C if h % 2 == 0 else A)
        w.plate(c + Y * (24 * h - 11), Y, X, (r * 1.2, 5, r * 1.2), W.BLUE)
    w.part = "tray"
    w.plate(c - Y * 41, Y, X, (112, 7, 112), B)


def rise(d):
    return 470 + 4 * math.sin(7 * (d @ X)) * math.sin(6 * (d @ Z))


def yard(w):
    def paint(d, i, h):
        a = abs(d @ Y)
        if a > 0.80:
            return ("grass", A if (i + h) % 2 else W.BLUE, (i + h) % 3 == 0, 0)
        return ("yard", (W.BLUE, B, W.BLUE, C)[(i // 2 + h // 2) % 4], (i + 2 * h) % 11 == 0, 0)
    ground(w, rise, 27, paint)
    for i in range(16):                                           # the man who makes the dumplings, and his friends
        q = 2.39996 * i
        d = dirn(q, 0.5 * math.sin(1.7 * i))
        x, y = W.tangent_pair(d)
        c = d * (rise(d) + 6)
        w.part = "table"
        w.plate(c + d * 30, d, x, (44, 7, 62), (A, C, B)[i % 3])
        w.plate(c + d * 14, x, d, (12, 12, 25), W.BLUE)
        w.part = "people"
        for z in (-1, 1):
            person(w, c + x * z * 52, d, -x * z, (B, A, C)[i % 3], W.BLUE, (1.4, 1.4), 0.62)
    for z in (-1, 1):
        for i in range(5):
            d = W.unit(Y * z + 0.34 * frame(math.tau * i / 5)[0])
            round_tree(w, d * (rise(d) + 6), d, 1.1, (A, B)[i % 2])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    cake(w)
    lives(w)
    corners(w)
    flats(w)
    yard(w)
    core(w)
    land.first(w, "people", "bird", "cage", "cake", "tray", "rope", "washing", "pole", "door", "stair", "pipe", "table", "house", "roof", "trunk", "leaf", "balcony", "wall", "yard", "grass", "core")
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
    "whole": look(Y * 1010 + X * 330 + Z * 210, Y * -80, 104, X),
    "yard": look(X * -480 + Z * -440 + Y * 60, X * 560 + Z * 330 + Y * 20, 108, Y),
    "up": look(X * 520 - Y * 330 + Z * 180, X * 610 + Y * 500 - Z * 160, 108, Z),
    "cake": look(X * 510 + Z * 330 + Y * 20, X * 580 + Z * 40, 104, Y),
    "wash": look(Z * 540 - X * 330 + Y * 130, Z * 640 + X * 260 + Y * 60, 104, Y),
    "far": look(-Y * 1020 - X * 200 + Z * 330, Y * 60, 104, Z),
}
PARTS = {"nucleus": "Village", "membrane": "Washing", "cytoplasm": ("Linen", "layers"), "sky": "Downtown"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squirrel", "Mass", 3), ("Cicada", "Time", 5), ("Fregata", "Charge", 4), ("Goose", "Mass", 3), ("Sagittarius", "Space", 4))]
HIVES = []
