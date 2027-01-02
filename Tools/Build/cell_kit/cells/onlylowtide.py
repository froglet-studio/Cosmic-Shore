"""Fishing ships standing on their keels in the sand, and the sea they belong to is eighty miles away.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlylowtide"
SEED = 4066
NAME = "It Has Been Low Tide Since Nineteen Seventy"
DESCRIPTION = "The harbour master is still at the desk. It is going to look very silly if it comes back and nobody is there."
ORIGIN = {
    "maker": "two rivers that somebody turned off to grow cotton",
    "today": "nine ships with nowhere to go, and a harbour with nothing in it",
    "needs": "camels, who like the shade",
}
G0 = 456.0
H = W.frame([0.21, 0.93, 0.31], [0.90, 0.05, -0.43])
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


UP = Y                                                            # what is left of the sea is at -UP
S1, S2 = X, Z
R = 500.0


def at(a, b, r=1.0):
    """a up from the last of the water, b round it."""
    return (-UP * math.cos(a) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(a)) * r


def away(d):
    return math.acos(max(-1.0, min(1.0, -(d @ UP)))), math.atan2(d @ S2, d @ S1)


def shore(d):
    """Which year it was when the edge of it was here."""
    a, b = away(d)
    return a + 0.07 * math.sin(3 * b + 1) + 0.045 * math.sin(5 * b)


SEA, OLD = 0.62, 2.16


def rise(d):
    q = shore(d)
    if q < SEA:
        return R - 62
    if q > OLD:
        return R + 34
    return R - 52 + 8 * math.floor((q - SEA) / (OLD - SEA) * 9) + 7 * math.sin(9 * q)


def ship(w, a, b, turn, hue, lean, K=1.0):
    d = at(a, b)
    f = turned(d, at(a + 0.1, b) - d)
    s = np.cross(d, f)
    f = f * math.cos(turn) + s * math.sin(turn)
    s = np.cross(d, f)
    u = W.unit(d * math.cos(lean) + s * math.sin(lean))
    s = np.cross(u, f)
    c = d * (rise(d) + 4) + s * 16 * abs(math.sin(lean)) + u * 6
    L = 6
    wide = (16, 28, 34, 34, 27, 9)
    for i in range(L):
        x = (i - (L - 1) / 2) * 43 * K
        w0, w1 = wide[i], wide[min(L - 1, i + 1)]
        for m in (-1, 1):
            for h in range(3):
                if h == 1 and i in (2, 3) and m > 0 and K > 0.95:   # the hole is where somebody took a plate for a roof
                    w.part = "rib"
                    for r in (-1, 1):
                        w.plate(c + f * (x + 11 * r * K) + s * m * 27 * K + u * 38 * K, s, u, (6, 6, 30 * K), B)
                    continue
                o = w0 * (0.42 + 0.29 * h) * K
                w.part = "hull"
                w.plate(c + f * x + s * m * o + u * (12 + 25 * h) * K, W.unit(s * m - u * 0.36), f, (26 * K, 7, 41 * K), (hue, C, C)[h] if (i + h) % 4 else W.BLUE)
        w.part = "deck"
        w.plate(c + f * x + u * 77 * K, u, f, (1.6 * w0 * K, 6, 41 * K), W.BLUE if i % 2 else B)
    w.part = "hull"
    w.plate(c + f * 136 * K + u * 48 * K, s, W.unit(u + f * 0.35), (22 * K, 9, 84 * K), hue)
    w.part = "cabin"
    for h in range(2):
        w.plate(c - f * 66 * K + u * (98 + 34 * h) * K, u, f, (44 * K, 31 * K, (62 - 16 * h) * K), (A, W.BLUE)[h])
    w.plate(c - f * 66 * K + u * 153 * K, u, f, (50 * K, 6, 58 * K), hue)
    w.plate(c - f * 96 * K + u * 142 * K, f, u, (20 * K, 20 * K, 52 * K), C)
    w.part = "mast"
    w.plate(c + f * 34 * K + u * 140 * K, s, u, (9, 9, 122 * K), B)
    for m in (-1, 1):
        w.plate(c + f * (34 + 36 * m) * K + u * 146 * K, s, W.unit(u * 1.2 - f * m), (5, 5, 104 * K), A)


FLEET = ((1.10, 0.35, 0.5, A, 0.34, 1.0), (1.22, 1.30, 2.4, B, -0.42, 1.0), (1.02, 2.35, 1.2, A, 0.22, 0.85), (1.34, 3.05, 3.7, C, 0.38, 1.1),
         (1.12, 3.95, 0.2, B, -0.30, 1.0), (1.42, 4.75, 5.1, A, 0.30, 1.1), (1.06, 5.55, 2.0, B, 0.45, 0.9), (1.62, 0.85, 4.0, B, 0.26, 1.0), (1.66, 2.25, 0.9, A, -0.24, 1.05))


def ships(w):
    for x in FLEET:
        ship(w, *x)


def camel(w, c, d, f, k, lying=False):
    s = np.cross(d, f)
    c = c - d * (19 if lying else 0)
    w.part = "camel"
    for x in (-1, 1):
        for y in (-1, 1):
            if not lying:
                w.plate(c + f * x * 20 + s * y * 9 + d * 18, s, d, (8, 8, 38), B)
    w.plate(c + d * 47, d, f, (22, 22, 58), B)
    w.plate(c + d * 65, d, f, (14, 12, 27), C)
    for j in range(2):
        w.plate(c + f * (37 + 8 * j) + d * (56 + 20 * j), s, W.unit(d + f * 0.4), (10, 10, 22), B)
    w.plate(c + f * 56 + d * 90, d, W.unit(f - d * 0.15), (12, 12, 27), B)


def herd(w):
    k = 0
    for a, b, t, hue, lean, K in FLEET:
        for j in range(3):
            k += 1
            x = b + (0.17 + 0.13 * j) * (1 if lean > 0 else -1) / math.sin(a)
            d = at(a + 0.13 * (j - 1), x)
            camel(w, d * (rise(d) + 5), d, turned(d, at(a + 0.2 * math.cos(2.0 * k), x + 0.3 * math.sin(2.0 * k)) - d), k, j == 1)


def harbour(w):
    for m in range(3):                                            # three piers, all the way out over nothing
        b = 0.30 + math.tau * m / 3
        for j in range(8):
            a = OLD + 0.06 - 0.088 * j
            d = at(a, b)
            v = turned(d, at(a - 0.1, b) - d)
            s = np.cross(d, v)
            w.part = "pier"
            w.plate(d * (R + 45), d, v, (62, 8, 42), W.BLUE if j % 2 else A)
            for x in (-1, 1):
                H = R + 41 - rise(d) + 6
                w.plate(d * (R + 41 - H / 2) + s * x * 25, s, d, (10, 10, H), B)
        d = at(OLD - 0.02, b)                                     # a crane, with the hook still down
        v = turned(d, at(1.0, b) - d)
        s = np.cross(d, v)
        c = d * (R + 50)
        w.part = "crane"
        for h in range(4):
            for x in (-1, 1):
                w.plate(c + s * x * (20 - 3 * h) + d * (22 + 43 * h), s, d, (11, 11, 41), C)
            w.plate(c + d * (40 + 43 * h), v, s, (8, 8, 30), C)
        for j in range(4):
            w.plate(c + d * (188 + 9 * j) + v * (-14 + 39 * j), d, W.unit(v + d * 0.23), (13, 11, 37), C)
        w.plate(c + d * 132 + v * 112, s, d, (5, 5, 158), W.BLUE)
        w.plate(c + d * 42 + v * 112, d, v, (24, 18, 24), A)
        d = at(OLD + 0.16, b + 0.17)                              # and the office. It is open
        f = turned(d, at(1.0, b + 0.17) - d)
        s = np.cross(d, f)
        c = d * (R + 38)
        w.part = "house"
        for x in (-1, 1):
            w.plate(c + s * x * 44 + d * 38, s, f, (72, 7, 62), A)
            w.plate(c + s * x * 33 + f * 34 + d * 38, f, s, (72, 7, 22), A)
        w.plate(c - f * 34 + d * 38, f, s, (72, 7, 82), A)
        w.plate(c + d * 80, d, s, (84, 8, 104), C)
        w.plate(c + f * 38 + d * 102, f, s, (26, 7, 84), W.BLUE)
        w.part = "person"
        person(w, c - f * 4 + d * 2, d, f, B, C, (1.2, 1.2), 0.72)
        d = at(OLD - 0.50, b + 0.055)                             # looking out for it
        w.part = "person"
        person(w, at(OLD - 0.50, b) * (R + 50), d, turned(d, at(1.0, b) - d), C, B, (2.6, 0.5), 0.95)


def town(w):
    for k in range(38):
        a = OLD + 0.16 + (math.pi - OLD - 0.2) * math.sqrt((k + 0.5) / 38)
        b = 2.399963 * k
        d = at(a, b)
        if shore(d) < OLD + 0.1 or any(np.linalg.norm(d - at(OLD + 0.16, 0.47 + math.tau * m / 3)) < 0.24 for m in range(3)):
            continue
        f = turned(d, at(1.0, b) - d)
        s = np.cross(d, f)
        c = d * (R + 37)
        H = 44 + 12 * (k % 3)
        hue = (W.BLUE, A, B)[k % 3]
        for m in (-1, 1):
            w.part = "house"
            w.plate(c + f * m * 27 + d * H / 2, f, s, (H, 7, 66), hue)
            w.plate(c + s * m * 31 + d * H / 2, s, f, (H, 7, 46), hue)
        w.part = "roof"
        w.plate(c + d * (H + 5), d, s, (64, 8, 74), C if k % 4 == 0 else W.BLUE)


def sand(w):
    def paint(d, i, h):
        q = shore(d)
        if q < SEA:
            return ("sea", A, False, 0)
        if q > OLD:
            return ("town", B if (i + h) % 2 else W.BLUE, (i * 3 + h) % 5 == 0, 0)
        y = int((q - SEA) / (OLD - SEA) * 9)                      # one line for every few years
        return ("sand", (C, W.BLUE)[y % 2], (i * 7 + h * 3) % 13 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    harbour(w)
    herd(w)
    ships(w)
    town(w)
    sand(w)
    core(w)
    air.fill(w, "anchor", "rope", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="shell")
    land.first(w, "person", "camel", "mast", "cabin", "rib", "hull", "deck", "crane", "pier", "roof", "house", "sea", "sand", "town", "core")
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
    "whole": look(at(1.2, 0.9, 1130), UP * 40, 104, UP),
    "ship": look(at(1.30, 3.60, 600), at(1.36, 3.05, 540), 104, at(1.3, 3.3)),
    "shade": look(at(1.12, 0.92, 560), at(1.10, 0.42, 525), 104, at(1.1, 0.6)),
    "pier": look(at(OLD - 0.86, 0.36, 590), at(OLD, 0.28, 590), 104, at(OLD - 0.4, 0.3)),
    "fleet": look(at(0.72, 4.35, 660), at(1.32, 4.4, 530), 104, at(1.0, 4.35)),
    "far": look(-UP * 1120 + S1 * 260, UP * 0, 104, S2),
}
PARTS = {"nucleus": "Peaks", "membrane": "Captainsbeard", "cytoplasm": ("Angling", "streams"), "sky": "Backintheday"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Uca", "Charge", 4), ("Flounder", "Mass", 4), ("Chelmon", "Time", 4), ("Zalophus", "Space", 2), ("Chimaera", "Time", 4))]
HIVES = []
