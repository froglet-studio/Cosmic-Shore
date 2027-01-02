"""Soldiers in very tall hats, standing in rows in front of a palace on a hot day, and one of them has gone over.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodyistolook"
SEED = 4002
NAME = "Nobody Is to Look"
DESCRIPTION = "A hundred and forty-four of them have been standing still since ten o'clock, in wool, in the sun, with a bear on each head. One has gone over, quite slowly, like a tree. Nobody is to look."
ORIGIN = {
    "maker": "a drum, a whistle, and a great deal of polish",
    "today": "a front garden, for somebody who has a palace",
    "needs": "a glass of water for the third from the left",
}
G0 = 456.0
H = W.frame([0.10, 0.90, 0.42], [0.98, -0.18, 0.08])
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


TOP = 476.0
HAT = Y                                                           # the palace is on the top, naturally


def rise(d):
    c = d @ HAT
    if c > 0.905:
        return TOP / c                                            # flat, so that the palace can stand on it
    return 468.0


def square(w):
    def paint(d, i, h):
        c = d @ HAT
        a = math.atan2(d @ Z, d @ X)
        if c > 0.905:
            return ("gravel", W.BLUE, (i + h) % 9 == 0, 0)
        if abs(c - 0.80) < 0.06 or c < -0.93:
            return ("grass", A, (i + h) % 3 == 0, 0)
        if abs(math.sin(3 * a)) < 0.17:
            return ("road", C, (i + h) % 7 == 0, 0)
        return ("gravel", W.BLUE if h % 4 else A, (i * 3 + h) % 11 == 0, 0)
    ground(w, rise, 34, paint)


def soldier(w, c, u, f, K=1.0):
    s = np.cross(u, f)
    w.part = "soldier"
    w.plate(c + u * 23 * K, f, u, (25 * K, 15 * K, 44 * K), W.BLUE)
    w.plate(c + u * 62 * K, f, u, (31 * K, 18 * K, 34 * K), C)
    w.part = "face"
    w.plate(c + u * 86 * K, f, u, (16 * K, 16 * K, 13 * K), W.BLUE)
    w.part = "hat"
    w.plate(c + u * 114 * K, f, u, (28 * K, 27 * K, 42 * K), B)
    w.plate(c + u * 139 * K, u, f, (21 * K, 9 * K, 20 * K), B)
    w.part = "rifle"
    w.plate(c + u * 72 * K + s * 25 * K + f * 6 * K, s, u, (6 * K, 6 * K, 84 * K), A)


def block(k):
    a = math.tau * (k + 0.5) / 6
    lat = 0.10 if k % 2 else -0.24
    d = W.unit((X * math.cos(a) + Z * math.sin(a)) * math.cos(lat) + HAT * math.sin(lat))
    f = W.unit(HAT - d * (d @ HAT))                               # they all look at the palace
    return d, f, np.cross(d, f)


def rows(w):
    """Third from the left. Do not look."""
    for k in range(6):
        d, f, s = block(k)
        for i in range(6):
            for j in range(4):
                p = W.unit(d * 468 + s * (i - 2.5) * 57 + f * (j - 1.5) * 82)
                ff = W.unit(f - p * (f @ p))
                c = p * 475
                if k == 1 and i == 2 and j == 3:
                    w.part = "fainted"
                    t = W.unit(ff * 0.96 + p * 0.16)
                    q = c + p * 16 - ff * 26
                    n = W.unit(np.cross(np.cross(d, f), t))
                    w.plate(q + t * 14, n, t, (25, 15, 44), W.BLUE)
                    w.plate(q + t * 54, n, t, (31, 18, 34), C)
                    w.plate(q + t * 79, n, t, (16, 16, 13), W.BLUE)
                    w.plate(q + t * 128, n, t, (30, 27, 42), B)   # the hat has rolled off
                    continue
                soldier(w, c, p, ff)
        p = W.unit(d * 468 + f * 236)                             # somebody to shout
        ff = W.unit(f - p * (f @ p))
        soldier(w, p * 475, p, -ff, 1.15)
        w.part = "sword"
        w.plate(p * 475 + p * 128 + np.cross(p, ff) * 36, ff, W.unit(p + np.cross(p, ff) * 0.25), (8, 4, 92), W.BLUE)


def palace(w):
    """It has seven hundred and seventy-five rooms and they are using two."""
    f, s, u = Z, X, HAT
    o = u * (TOP + 8)
    P = lambda x, y, z: o + s * x + f * y + u * z
    for z in (-1, 1):
        for i in range(9):
            for j in range(3):
                x = (i - 4) * 41
                w.part = "palace"
                w.plate(P(x, z * 58, 32 + j * 58), f, u, (39, 10, 55), W.BLUE if (i + j) % 2 else B)
                w.part = "window"
                w.plate(P(x, z * 66, 32 + j * 58), f, u, (18, 6, 34), A)
        for j in range(3):
            w.part = "palace"
            w.plate(P(z * 184, 0, 32 + j * 58), s, u, (106, 10, 55), B)
        for x in (-150, -92, 92, 150):
            w.part = "column"
            w.plate(P(x, z * 80, 88), f, u, (15, 15, 160), C)
    w.part = "roof"
    for i in range(5):
        w.plate(P((i - 2) * 78, 0, 183), u, s, (152, 12, 75), C)
    for i in range(4):
        w.plate(P(0, 76, 190 + 15 * i), f, s, (13, 12, 170 - 42 * i), C)
    w.part = "balcony"
    w.plate(P(0, 90, 60), u, s, (44, 8, 122), C)
    w.plate(P(0, 114, 74), f, s, (22, 6, 122), W.BLUE)
    for i, (x, hue) in enumerate(((-40, A), (-14, B), (14, C), (40, A))):
        w.part = "waving"
        person(w, P(x, 92, 65), u, f, hue, W.BLUE, (0.4, 2.7), 0.62)
    w.part = "flag"
    w.plate(P(0, 0, 262), f, u, (8, 8, 150), W.BLUE)
    for i in range(4):
        w.plate(P(24 + 38 * i, 9 * math.sin(1.3 * i), 312), W.unit(f - s * 0.3 * math.cos(1.3 * i)), s, (62, 5, 36), (C, B)[i % 2])


def flypast(w):
    """They went over a minute early, and had to go round again."""
    n0 = W.unit(X * 0.55 + Y * 0.72 + Z * 0.42)
    e, g = W.tangent_pair(n0)
    n = 74
    for k, hue in enumerate((A, B, C)):
        for i in range(n):
            a = math.tau * 0.86 * i / n
            o = e * math.cos(a) + g * math.sin(a)
            v = g * math.cos(a) - e * math.sin(a)
            r = 965 + 13 * math.sin(9 * a + k)
            w.part = "smoke"
            m = 0.4 + 0.6 * min(1.0, (i + 4) / 18)
            w.plate(o * r + n0 * (k - 1) * 62, o, v, (50 * m, 16 * m, math.tau * 0.86 * r / n * 0.95), hue)
        for j, back in ((0, 0.13),):
            a = math.tau * 0.86 + back - 0.05 * abs(k - 1)
            o = e * math.cos(a) + g * math.sin(a)
            v = g * math.cos(a) - e * math.sin(a)
            c = o * 965 + n0 * (k - 1) * 84
            w.part = "aeroplane"
            w.plate(c, o, v, (17, 16, 112), W.BLUE)
            for z in (-1, 1):
                w.plate(c + n0 * z * 26 - v * 10, o, W.unit(n0 * z - v * 0.7), (35, 5, 46), hue)
            w.plate(c + o * 18 - v * 44, n0, W.unit(o - v * 0.6), (22, 5, 30), hue)


def lookers(w):
    """A boy has looked."""
    for k in range(18):
        a = math.tau * k / 18 + 0.1
        lat = -0.98
        p = W.unit((X * math.cos(a) + Z * math.sin(a)) * math.cos(lat) + HAT * math.sin(lat))
        f = W.unit(HAT - p * (p @ HAT))
        w.part = "lookers"
        person(w, p * 475, p, f, (A, B, A)[k % 3], (C, W.BLUE)[k % 2], (0.4, 2.6 if k % 3 else 0.5), 0.72 if k == 5 else 0.96)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    rows(w)
    lookers(w)
    palace(w)
    flypast(w)
    square(w)
    core(w)
    air.fill(w, "drum", "fence", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="trumpet")
    land.first(w, "fainted", "waving", "flag", "balcony", "window", "column", "roof", "face", "soldier", "hat", "rifle", "sword", "lookers", "aeroplane", "smoke", "palace", "road", "grass", "gravel", "core")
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
    "whole": look(X * 760 + Y * 560 + Z * 720, Y * 60, 104, Y),
    "palace": look(Y * 760 + Z * 640, Y * 570, 96, Y),
    "rows": look((block(1)[0] * 468 - block(1)[1] * 290 + block(1)[2] * 40) * 1.24, block(1)[0] * 520 + block(1)[1] * 120, 104, block(1)[0]),
    "fainted": look(block(1)[0] * 640 + block(1)[1] * 330 - block(1)[2] * 150, block(1)[0] * 500 + block(1)[1] * 110 - block(1)[2] * 30, 92, block(1)[0]),
    "smoke": look(X * 690 - Y * 420 + Z * 560, X * 300 + Y * 700 + Z * 200, 108, Y),
    "far": look(-X * 960 + Y * 420 - Z * 520, Y * 80, 106, Y),
}
PARTS = {"nucleus": "Vault", "membrane": "Swords", "cytoplasm": ("Halfabeatbehind", "layers"), "sky": "Tenpaces"}
FLORA = [
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Deathstalker", "Space", 4), ("Ostrich", "Charge", 2), ("Lycosa", "Mass", 4), ("Oryx", "Time", 2), ("Geococcyx", "Time", 4))]
HIVES = []
