"""Four stone kings and their temple, sawn into a thousand numbered blocks and halfway through being put back together at the top of the cliff.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "higherupthehill"
SEED = 4156
NAME = "Would You Mind Going Up a Bit"
DESCRIPTION = "He has been sitting there for three thousand years with three others exactly like him, and now they are building a dam, and the river is going to come up over his head. So they have sawn him into blocks, very carefully, and written a number on every one, and they are putting him back together sixty five metres higher up, facing the same way. His face has just gone past on a crane. Go up the cliff beside it, and in through the door between the kings, where the sun still gets to the back wall twice a year."
ORIGIN = {
    "maker": "a river, a very long time ago",
    "today": "a saw, a great many cranes, and a number on every block",
    "needs": "the water, which is on its way",
}
G0 = 456.0
H = W.frame([0.23, 0.94, 0.25], [0.92, 0.03, -0.39])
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
F, S = X, Z
R = 464.0
LEV = R + 8.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def king(w, z, upto, col):
    """twenty one metres, sitting down. He is only finished as far as upto"""
    c = UP * LEV + F * 60 + S * z

    def bit(h, *q):
        if h <= upto:
            w.plate(*q)
    w.part = "king"
    for m in (-1, 1):
        for h in range(3):                                        # shins
            bit(h, c + F * 62 + S * m * 23 + UP * (20 + 31 * h), F, UP, (32, 34, 29), col)
        bit(0, c + F * 92 + S * m * 23 + UP * 9, UP, F, (31, 16, 42), col)
        for j in range(2):                                        # and his lap, with his hands flat on it
            bit(3, c + F * (52 - 37 * j) + S * m * 23 + UP * 110, UP, F, (40, 28, 35), col)
        bit(4, c + F * 44 + S * m * 23 + UP * 130, UP, F, (21, 10, 44), W.BLUE)
        for h in range(3):
            bit(5 + h, c + F * 8 + S * m * 54 + UP * (142 + 29 * h), F, UP, (22, 26, 27), col)
    for h in range(3):                                            # the throne
        for m in (-1, 1):
            bit(h, c + F * 12 + S * m * 23 + UP * (20 + 31 * h), F, S, (29, 44, 44), W.BLUE if col is not W.BLUE else B)
    for h in range(3):
        for m in (-1, 1):
            bit(5 + h, c + S * m * 20 + UP * (142 + 29 * h) + F * 4, F, UP, (38, 40, 27), col)
    if upto >= 8:
        head(w, c + UP * 262 + F * 14, F, col)


def head(w, c, f, col):
    s = np.cross(UP, f)
    w.part = "face"
    for m in (-1, 1):
        w.plate(c + f * 24 + s * m * 13 + UP * 20, f, UP, (24, 8, 19), col)
        w.plate(c + f * 29 + s * m * 12 + UP * 7, f, s, (8, 5, 16), A if col is not A else W.BLUE)
        w.plate(c + f * 24 + s * m * 16 - UP * 11, f, UP, (18, 8, 26), col)
    w.plate(c + f * 32 - UP * 5, f, UP, (9, 9, 24), col)
    w.plate(c + f * 27 - UP * 22, f, s, (8, 6, 23), B if col is not B else C)
    w.plate(c + f * 30 - UP * 48, f, UP, (13, 13, 32), W.BLUE)
    w.part = "crown"
    w.plate(c + UP * 6, f, UP, (52, 34, 62), col)
    for m in (-1, 1):                                             # that is a cloth, and it is folded very neatly
        for h in range(4):
            w.plate(c + s * m * (36 + 5 * h) + UP * (26 - 19 * h) + f * 8, W.unit(f + s * m * 0.3), s, (17, 15, 23 + 5 * h), W.BLUE if h % 2 else A)
    for h in range(3):
        w.plate(c + UP * (45 + 17 * h), f, s, (16, 44 - 5 * h, 58 - 9 * h), A if h % 2 == 0 else W.BLUE)
    w.plate(c + UP * 40 + f * 28, f, UP, (9, 9, 30), C if col is not C else B)


def temple(w):
    for k, (z, up, col) in enumerate([(-214, 9, C), (-82, 9, C), (82, 4, C), (214, 6, C)]):
        king(w, z, up, col)
    rows = 8                                                      # the front, and then a cliff to put it in
    for h in range(rows):
        for i in range(12):
            z = (i - 5.5) * 47 + (8 if h > 2 and h % 2 else 0)
            if abs(z) < 30 and h < 3:
                continue
            if h > 5 and (z > 40 and (i + h) % 2 or z > 170):     # not yet
                continue
            w.part = "front"
            w.plate(UP * (LEV + 21 + 42 * h) + S * z + F * (24 - 3 * h), F, S, (40, 24, 45), B if (i + h) % 5 else W.BLUE)
    for i in range(13):
        if i < 8:
            w.part = "baboon"                                     # there is a row of baboons along the top
            w.plate(UP * (LEV + 21 + 42 * rows) + S * ((i - 5.5) * 47) + F * 6, F, UP, (22, 22, 38), A)
            w.plate(UP * (LEV + 50 + 42 * rows) + S * ((i - 5.5) * 47) + F * 12, F, UP, (16, 20, 16), W.BLUE)
    for i in range(6):                                            # inside. It goes a long way back
        x = -28 - 52 * i
        for m in (-1, 1):
            w.part = "pillar"
            for h in range(3):
                w.plate(UP * (LEV + 21 + 39 * h) + S * m * 54 + F * x, S, UP, (25, 25, 37), W.BLUE if h % 2 else C)
            w.plate(UP * (LEV + 64) + S * m * 38 + F * x, S, UP, (13, 8, 60), A)
            w.part = "hall"
            for h in range(3):
                w.plate(UP * (LEV + 21 + 42 * h) + S * m * 106 + F * x, S, F, (40, 14, 50), B)
        for j in range(5):
            w.part = "roof"
            w.plate(UP * (LEV + 138) + S * (j - 2) * 44 + F * x, UP, F, (42, 12, 50), A if j == 2 else W.BLUE if (i + j) % 2 else B)
    for j in range(4):                                            # and twice a year the sun gets to these four
        q = UP * LEV - F * 330 + S * (j - 1.5) * 46
        w.part = "god"
        w.plate(q + UP * 26, F, UP, (32, 32, 46), C)
        w.plate(q + UP * 70, F, UP, (30, 22, 38), A if j else W.BLUE)
        w.plate(q + UP * 101, F, UP, (18, 18, 20), C)
        w.plate(q + UP * 47 + F * 21, UP, F, (30, 12, 40), C)
    for h in range(4):
        for j in range(5):
            w.part = "hall"
            w.plate(UP * (LEV + 21 + 36 * h) - F * 362 + S * (j - 2) * 44, F, S, (34, 12, 42), B if (h + j) % 2 else W.BLUE)


def works(w):
    for i in range(11):                                           # everything stands on this
        for j in range(12):
            x, z = 176 - 47 * i, (j - 5.5) * 47
            if x < 0 and abs(z) > 130:
                continue
            w.part = "floor"
            w.plate(UP * (LEV - 6) + F * x + S * z, UP, F, (45, 12, 45), W.BLUE if (i + j) % 2 else C)
    for k, (x, z, a, H, load) in enumerate([(215, 345, 3.91, 9, 1), (-60, 345, 4.4, 9, 2), (200, -330, 2.4, 7, 0)]):
        d = W.unit(UP * R + F * x + S * z)
        c = d * (R + 2)
        for h in range(H):
            for m in (-1, 1):
                w.part = "crane"
                w.plate(c + UP * (22 + 42 * h) + S * m * 13, F, UP, (9, 24, 40), A)
                w.plate(c + UP * (22 + 42 * h), S, W.unit(UP + F * m * 0.5), (6, 6, 42), W.BLUE)
        o = F * math.cos(a) + S * math.sin(a)
        t = c + UP * 42 * H
        L = 6
        for i in range(-2, L):
            w.part = "crane"
            w.plate(t + o * (i + 0.5) * 39 + UP * 9, UP, o, (15, 13, 37), A if i % 2 else W.BLUE)
        w.plate(t - o * 82 - UP * 16, UP, o, (34, 34, 34), B)
        hook = t + o * (L - 0.7) * 39
        drop = 80 if load != 1 else 96
        for i in range(2):
            w.part = "cable"
            w.plate(hook - UP * (drop * (i + 0.5) / 2), o, UP, (5, 5, drop / 2 * 0.92), W.BLUE)
        if load == 1:                                             # that is his face
            head(w, hook - UP * (drop + 78), W.unit(F + S * 0.35), C)
        elif load == 2:
            w.part = "block"
            w.plate(hook - UP * (drop + 20), F, UP, (42, 30, 36), C)
    for k in range(26):                                           # every one of them has got a number on
        a = -1.25 + 0.33 * (k % 9)
        r = 0.72 + 0.17 * (k // 9)
        d = spot(a, r)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 2)
        for h in range(1 + (k * 5) % 3):
            w.part = "block"
            q = c + d * (17 + 33 * h) + s * 5 * (-1) ** h
            w.plate(q, d, f, (47, 31, 38), (C, B, C, W.BLUE)[(k + h) % 4])
            w.plate(q - f * 22, f, d, (9, 4, 19), A)
        if k % 2:
            w.part = "mason"
            person(w, spot(a + 0.13, r) * (R + 4), spot(a + 0.13, r), turned(spot(a + 0.13, r), s if k % 4 == 1 else UP), W.BLUE if k % 3 else B, A, ((0.6, 2.6), (1.4, 1.4))[k % 2], 0.72)
    for k in range(6):
        w.part = "mason"
        person(w, UP * (LEV + 2) + F * (156 - 9 * (k % 3)) + S * (k * 74 - 190), UP, -F if k % 2 else S, W.BLUE, A, ((2.7, 0.6), (1.4, 1.4), (0.6, 0.6))[k % 3], 0.72)


def river(w):
    SEEN.clear()
    for k in range(230):                                          # palms, as many as could be moved
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.48 or d @ F > 0.34 and z < 0.35 or any(d @ q > math.cos(0.25) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        for h in range(4):
            w.part = "palm"
            w.plate(c + d * (17 + 32 * h) + s * 3 * h * h, s, W.unit(d + s * 0.19 * h), (15 - 1.5 * h, 15 - 1.5 * h, 31), W.BLUE if h % 2 else B)
        t = c + d * 138 + s * 34
        for j in range(8):
            g = math.tau * j / 8
            o = f * math.cos(g) + s * math.sin(g)
            for i in range(2):
                w.part = "frond"
                w.plate(t + o * (24 + 34 * i) + d * (7 - 17 * i), W.unit(d + o * (0.05 + 0.8 * i)), W.unit(o - d * (0.05 + 0.8 * i)), (17 - 4 * i, 5, 35), A)
    for k in range(5):                                            # and boats, going past to have a look
        d = spot((k - 2) * 0.42, 1.62 + 0.14 * (k % 2))
        f = turned(d, spot((k - 2) * 0.42 + 0.2, 1.62) - d)
        s = np.cross(d, f)
        c = d * (R + 2)
        w.part = "boat"
        for i in range(5):
            w.plate(c + f * (i - 2) * 27 + d * (15 + 2.2 * (i - 2) ** 2), d, W.unit(f + d * 0.16 * (i - 2)), (34 - 5 * abs(i - 2), 15, 27), C if k % 2 else B)
        for i in range(4):
            w.plate(c + d * (36 + 34 * i) + s * 2, f, d, (7, 7, 33), W.BLUE)
        for h in range(4):
            for j in range(4 - h):
                w.plate(c + d * (46 + 31 * h) - f * (17 + 25 * j) + s * 5 * j, W.unit(s + f * 0.2), d, (24, 4, 29), W.BLUE if (h + j) % 2 else A)

    def paint(d, i, h):
        r = math.acos(max(-1, min(1, d @ UP)))
        if d @ F > 0.28 and d @ UP < 0.36:
            return ("water", A if (i + 2 * h) % 6 else W.BLUE, False, 0)
        return ("rock", (B, W.BLUE, B, C)[(i // 2 + h) % 4], r > 1.2 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    temple(w)
    works(w)
    river(w)
    core(w)
    air.fill(w, "parcel", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="boat")
    land.first(w, "face", "king", "crown", "baboon", "god", "cable", "crane", "mason", "block", "pillar", "front", "hall", "roof", "floor", "palm", "frond", "boat", "water", "rock", "core")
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
    "whole": look(F * 760 + S * 330 + UP * 860, UP * 600, 104, UP),
    "kings": look(UP * (LEV + 210) + F * 400 - S * 60, UP * (LEV + 170), 104, UP),
    "hall": look(UP * (LEV + 66) + F * 6 + S * 4, UP * (LEV + 62) - F * 300, 104, UP),
    "face": look(UP * (LEV + 290) + F * 330 - S * 10, UP * (LEV + 205) + F * 60 + S * 190, 104, UP),
    "lap": look(UP * (LEV + 215) + F * 215 - S * 330, UP * (LEV + 170) + F * 90 + S * 180, 104, UP),
    "far": look(F * 980 - S * 420 + UP * 280, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Bismuth", "membrane": "Insidepyramid", "cytoplasm": ("Waiting", "even"), "sky": "Pyramids"}
FLORA = [
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.05},
    {"species": "RockJasmine", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triops", "Space", 4), ("Cygnus", "Mass", 4), ("Jacana", "Charge", 4), ("Heron", "Time", 4), ("Macrochelys", "Space", 4))]
HIVES = []
