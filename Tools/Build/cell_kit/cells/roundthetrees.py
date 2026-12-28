"""They were not allowed to cut down the trees, so they put the building over the top.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "roundthetrees"
SEED = 4123
NAME = "The Trees Were Here First"
DESCRIPTION = "A palace made out of glass and iron with whole elm trees inside it, a crystal fountain in the middle, and sparrows that nobody can get to leave."
ORIGIN = {
    "maker": "a park, and three very old elm trees that everybody liked",
    "today": "a drawing that somebody did on a piece of blotting paper",
    "needs": "a hawk. It is about the sparrows",
}
G0 = 456.0
H = W.frame([0.25, 0.94, 0.24], [0.93, -0.03, 0.37])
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
L, S = X, Z                                                       # L is along the great long hall
R = 462.0
FLOOR = 484.0


def low(p):
    q = R * R - p @ p
    return math.sqrt(q) if q > 0 else 0.0


def vault(w, axis, across, half, wide, spring, n, part, skip):
    """Hoops and ribs, and nothing at all between them, which is what glass is."""
    m = 9
    for i in range(n + 1):
        x = -half + 2 * half * i / n
        if abs(x) < skip:
            continue
        for j in range(m):
            g = math.pi * (j + 0.5) / m
            o = across * math.cos(g) + UP * math.sin(g)
            w.part = part
            w.plate(axis * x + UP * spring + o * wide, o, np.cross(axis, o), (11, 11, math.pi * wide / m * 0.95), A)
        for e in (-1, 1):
            base = max(low(axis * x + across * e * wide) - 6, 90.0)
            k = max(1, round((spring - base) / 62))
            for h in range(k):
                w.part = "pillar"
                w.plate(axis * x + across * e * wide + UP * (base + (spring - base) * (h + 0.5) / k), across, UP, (13, 13, (spring - base) / k * 0.95), W.BLUE if h % 2 else A)
    for i in range(n):
        x = -half + 2 * half * (i + 0.5) / n
        if abs(x) < skip:
            continue
        for j in range(m + 1):
            g = math.pi * j / m
            o = across * math.cos(g) + UP * math.sin(g)
            w.part = "rib"
            w.plate(axis * x + UP * spring + o * wide, o, axis, (6, 6, 2 * half / n * 0.86), W.BLUE if j % 3 else B)
        for e in (-1, 1):
            for y in (FLOOR + 76, spring - 30):
                w.part = "gallery"
                w.plate(axis * x + across * e * (wide - 16) + UP * y, UP, axis, (24, 7, 2 * half / n * 0.86), C if y > FLOOR + 80 else B)
                w.plate(axis * x + across * e * wide + UP * (y + 17), across, axis, (6, 6, 2 * half / n * 0.86), A)


def fan(w, axis, across, x, wide, spring):
    """the end of it, like a sun coming up"""
    for j in range(7):
        g = math.pi * (j + 0.5) / 7
        o = across * math.cos(g) + UP * math.sin(g)
        for r in (0.36, 0.72):
            w.part = "fan"
            w.plate(axis * x + UP * spring + o * wide * r, axis, o, (9, 9, wide * 0.31), C if j % 2 else W.BLUE)
    for r in (0.18, 0.55):
        for j in range(7):
            g = math.pi * (j + 0.5) / 7
            o = across * math.cos(g) + UP * math.sin(g)
            w.plate(axis * x + UP * spring + o * wide * r, o, np.cross(axis, o), (9, 9, math.pi * wide * r / 7 * 0.82), A)


def elm(w, p, H, k):
    n = 6
    for h in range(n):
        w.part = "trunk"
        t = 40 - 4.4 * h
        w.plate(p + UP * (H * 0.62 * (h + 0.5) / n) + L * 7 * math.sin(h + k), S, UP, (t, t, H * 0.62 / n * 0.96), B)
    for j in range(7):
        g = math.tau * j / 7 + k
        o = L * math.cos(g) + S * math.sin(g)
        v = W.unit(o + UP * 0.75)
        b = p + UP * H * (0.36 + 0.04 * (j % 3))
        for i in range(2):
            w.part = "trunk"
            w.plate(b + v * (18 + 42 * i), np.cross(v, S), v, (14 - 4 * i, 14 - 4 * i, 40), B)
        for i in range(4):
            q = b + v * (74 + 9 * i) + (L * math.cos(2.4 * i + j) + S * math.sin(2.4 * i + j)) * 27 + UP * (10 + 24 * i)
            w.part = "leaves"
            w.plate(q, W.unit(o * 0.7 + UP + L * 0.5 * math.sin(3 * i + j)), W.unit(S + L * math.sin(i)), (47, 11, 47), C)
    for i in range(5):
        g = math.tau * i / 5
        w.part = "leaves"
        w.plate(p + UP * H * 0.94 + (L * math.cos(g) + S * math.sin(g)) * 30, W.unit(UP + (L * math.cos(g) + S * math.sin(g)) * 0.7), L, (43, 11, 43), C)


def palace(w):
    for i in range(3):                                            # the elms, who were here first
        elm(w, UP * (FLOOR - 12) + S * (i - 1) * 176 + L * 22 * (-1) ** i, (356, 392, 356)[i], i)
    for h in range(5):                                            # and a fountain, all of glass
        r = (62, 20, 42, 13, 25)[h]
        for j in range(6):
            g = math.tau * j / 6 + 0.5 * h
            o = L * math.cos(g) + S * math.sin(g)
            for m in (-1, 1):
                w.part = "fountain"
                w.plate(UP * (FLOOR + 14 + 27 * h) + L * m * 214 + o * r, W.unit(o + UP * (0.8 if h % 2 == 0 else 0)), np.cross(UP, o), (23, 6, r * 0.93), A if h % 2 else W.BLUE)
    for k in range(26):                                           # sparrows
        g = 2.399963 * k
        p = UP * (FLOOR + 150 + 250 * ((k * 0.377) % 1.0)) + S * 185 * math.cos(g) * 0.9 + L * 80 * math.sin(g)
        v = W.unit(L * math.cos(3 * k) + S * math.sin(3 * k) + UP * 0.2)
        t = W.unit(np.cross(UP, v))
        w.part = "sparrow"
        w.plate(p, UP, v, (10, 9, 21), B)
        for m in (-1, 1):
            w.plate(p + t * m * 15 + UP * 5, W.unit(UP - t * m * 0.6), t, (12, 4, 22), W.BLUE)
    for i in range(17):
        for j in (-1, 0, 1):
            x = (i - 8) * 54.0
            w.part = "floor"
            w.plate(L * x + S * j * 66 + UP * FLOOR, UP, L, (62, 9, 51), B if (i + j) % 2 else W.BLUE)
    for i in range(6):
        for m in (-1, 1):
            w.part = "floor"
            w.plate(S * m * (126 + 50 * i) + UP * FLOOR, UP, S, (150, 9, 47), B if i % 2 else W.BLUE)
    for k in range(50):                                           # six million people came. Here are some
        x = -430 + 17.6 * k
        z = 74 * math.sin(2.9 * k)
        w.part = "visitor"
        person(w, L * x + S * z + UP * (FLOOR + 6), UP, W.unit(L * math.cos(k) + S * math.sin(k)), (A, B, C, W.BLUE)[k % 4], (C, W.BLUE, A)[k % 3], ((0.4, 0.5), (2.5, 0.5), (1.5, 0.4))[k % 3], 0.54)
    for k in range(10):                                           # and the things that they came to see
        x = (-392, -330, -286, -140, -96, 96, 140, 286, 330, 392)[k]
        w.part = "exhibit"
        c = L * x + S * 34 * (-1) ** k + UP * (FLOOR + 5)
        w.plate(c + UP * 13, UP, L, (40, 25, 40), W.BLUE)
        for t in range(3):
            g = math.pi / 3 * t
            if k % 2:
                w.plate(c + UP * 62, S, L * math.cos(g) + UP * math.sin(g), (9, 13, 66), (C, A, B)[t])
            else:
                w.plate(c + UP * (38 + 25 * t), UP, W.unit(L * math.cos(t) + S * math.sin(t)), (30 - 8 * t, 22, 30 - 8 * t), (C, A, B)[t])
    vault(w, S, L, 330, 132, FLOOR + 296, 8, "arch", 0)           # the tall one, for the trees
    vault(w, L, S, 470, 128, FLOOR + 118, 14, "arch", 150)
    for e in (-1, 1):
        fan(w, S, L, e * 334, 132, FLOOR + 296)
        fan(w, L, S, e * 474, 128, FLOOR + 118)
        for i in range(3):
            w.part = "flag"
            q = S * e * (330 - 165 * i if i < 2 else 0) + UP * (FLOOR + 296 + 132)
            if i == 2 and e < 0:
                continue
            w.plate(q + UP * 42, L, UP, (7, 7, 76), W.BLUE)
            for j in range(2):
                w.plate(q + UP * 66 + L * (17 + 25 * j), W.unit(S + L * 0.3 * (-1) ** j), L, (31, 5, 24), C if j else B)


def park(w):
    for k in range(84):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = L * z + (S * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z)
        if d @ UP > 0.50:
            continue
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        if k % 4 == 0:                                            # a carriage, and it is a shilling day
            for m in (-1, 1):
                for e in (-1, 1):
                    w.part = "carriage"
                    for t in (0, 1):
                        g = math.pi / 4 * t
                        w.plate(c + s * m * 25 + f * e * 24 + d * 17, s, f * math.cos(g) + d * math.sin(g), (32, 6, 32), B)
                w.plate(c + s * m * 17 + d * 45, s, f, (28, 6, 52), C)
            w.plate(c + d * 32, d, f, (28, 6, 54), C)
            person(w, c + d * 36, d, f, A, B, (0.9, 0.9), 0.55)
            for i in range(2):
                w.part = "horse"
                w.plate(c + f * (62 + 25 * i) + d * 42, d, f, (22, 24, 24), W.BLUE)
                for m in (-1, 1):
                    w.plate(c + f * (56 + 36 * i) + s * m * 8 + d * 15, s, d, (7, 7, 29), W.BLUE)
            w.plate(c + f * 106 + d * 62, W.unit(f - d), W.unit(d + f * 0.6), (15, 15, 34), W.BLUE)
            w.plate(c + f * 125 + d * 76, d, f, (13, 13, 26), W.BLUE)
        else:
            for h in range(2):
                w.part = "tree"
                w.plate(c + d * (20 + 39 * h), f, d, (17 - 4 * h, 17 - 4 * h, 38), B)
            for h in range(3):
                for j in range(4 if h < 2 else 1):
                    g = math.tau * j / 4 + h
                    o = f * math.cos(g) + s * math.sin(g)
                    w.plate(c + d * (86 + 30 * h) + o * (27 if h < 2 else 0), W.unit(o + d) if h < 2 else d, np.cross(d, o), (44, 9, 44), C if k % 3 else A)

    def paint(d, i, h):
        if abs(d @ S) < 0.10 or abs(d @ L) < 0.10:
            return ("path", W.BLUE, False, 0)
        return ("grass", (A, W.BLUE, B)[(i // 2 + h // 3) % 3], (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 2, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    palace(w)
    park(w)
    core(w)
    air.fill(w, "tree", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boot")
    land.first(w, "sparrow", "fountain", "trunk", "leaves", "visitor", "exhibit", "flag", "arch", "rib", "pillar", "gallery", "fan", "floor", "carriage", "horse", "tree", "path", "grass", "core")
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
    "whole": look(S * 860 + L * 560 + UP * 860, UP * 610, 104, UP),
    "hall": look(L * -440 + UP * (FLOOR + 122), L * 100 + UP * (FLOOR + 130), 104, UP),
    "elms": look(S * 300 + UP * (FLOOR + 90) - L * 70, UP * (FLOOR + 240) - S * 60, 104, UP),
    "up": look(UP * (FLOOR + 60) + S * 86 + L * 40, UP * (FLOOR + 400) - S * 30, 104, L),
    "end": look(L * 640 + UP * 640 + S * 110, L * 200 + UP * 620, 104, UP),
    "far": look(L * 900 - S * 620 + UP * 560, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Signposts", "membrane": "Canopy", "cytoplasm": ("Feather", "layers"), "sky": "Nearlythrough"}
FLORA = [
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Equus", "Charge", 2), ("StagBeetle", "Time", 4), ("Colinus", "Space", 4), ("LeafInsect", "Mass", 4), ("Micromys", "Time", 4))]
HIVES = []
