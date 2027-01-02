"""The whole school in one photograph, eight hundred of them, and one boy who is in it at both ends.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "heranroundtheback"
SEED = 4254
NAME = "He Is in It Twice"
DESCRIPTION = "The whole school in one photograph, eight hundred of them, and one boy who is in it at both ends. The little ones sit on the grass with their legs crossed, then chairs for the teachers, then benches, and then tables with the biggest standing on top. The camera has clockwork in it and turns round very slowly from left to right, and you must not move until it has gone past you. He waited until it had gone past him, and then he got down off the back and ran."
ORIGIN = {
    "maker": "a school, once a year",
    "today": "a very long bench, and clean collars",
    "needs": "a camera with clockwork in it",
}
G0 = 456.0
H = W.frame([0.26, 0.92, 0.30], [0.92, 0.10, 0.36])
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
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


HALF = 2.42


def rise(d):
    return R + 2


def child(w, c, d, f, row, i, naughty=False):
    s = np.cross(d, f)
    k = 0.86 + 0.05 * row
    coat = C if naughty else B
    w.part = "coat"
    w.plate(c + d * 40 * k, f, d, (32 * k, 19 * k, 42 * k), coat)
    w.part = "face"
    w.plate(c + (d * 75 + s * 1.5 * math.sin(i * 5)) * k, f, d, (20 * k, 19 * k, 22 * k), W.BLUE)
    if (i * 7 + row) % 3 == 0:
        w.part = "hair"
        w.plate(c + d * 89 * k, d, f, (24 * k, 7 * k, 23 * k), (A, C)[(i + row) % 2])
    w.part = "leg"
    if row == 0:
        w.plate(c + (d * 9 + f * 14) * k, d, s, (22 * k, 12 * k, 50 * k), W.BLUE)
    else:
        w.plate(c + d * 9 * k, f, d, (24 * k, 14 * k, 18 * k), W.BLUE)


def school(w):
    # and then tables with the biggest standing on top
    for row in range(6):
        q = 0.74 + 0.085 * row
        n = int(2 * HALF * R * math.sin(q) / (40 + 1.5 * row))
        up = (0, 22, 46, 76, 110, 146)[row]
        for i in range(n):
            a = -HALF + 2 * HALF * (i + 0.5) / n
            d = spot(a, q)
            f = turned(d, UP)
            if row and i % 2 == 0:
                e = spot(a + HALF / n, q)
                w.part = "bench"
                w.plate(e * (R + up), e, np.cross(e, turned(e, UP)), (37, 9, 4 * HALF * R * math.sin(q) / n * 0.96), A)
                if row > 2:
                    w.plate(e * (R + up * 0.5), turned(e, UP), e, (13, 10, up - 14), A)
            if row == 5 and i == n - 1 or row == 5 and i == 0:
                continue
            child(w, d * (R + up + 5), d, f, row, i)
    for m in (-1, 1):                                             # at both ends
        d = spot(m * (HALF + 0.02), 0.74 + 0.085 * 2.2)
        person(w, d * (R + 4), d, turned(d, UP), C, C, (0.4, 2.5) if m > 0 else (0.4, 0.4), 1.7)
    for i in range(15):                                           # he got down off the back and ran
        a = -HALF + 0.12 + (2 * HALF - 0.24) * i / 14
        d = spot(a, 1.33 + 0.02 * math.sin(3 * i))
        f = turned(d, spot(a + 0.05, 1.33) - d)
        s = np.cross(d, f)
        c = d * (R + 4 + 9 * (i % 2))
        k = 0.95
        w.part = "boy"
        lean = W.unit(d + f * 0.45)
        w.plate(c + (d * 50 + f * 6) * k, s, lean, (18 * k, 30 * k, 44 * k), C)
        w.plate(c + (d * 84 + f * 22) * k, f, d, (20 * k, 20 * k, 22 * k), W.BLUE)
        for m in (-1, 1):
            g = m if i % 2 else -m
            stick(w, c + (d * 28 + s * m * 8) * k, c + (d * 6 + f * 32 * g + s * m * 8) * k, 9, 9, C)
            stick(w, c + (d * 62 + f * 10 + s * m * 21) * k, c + (d * 48 - f * 26 * g + s * m * 23) * k, 8, 8, C)


def camera(w):
    c = UP * (R + 4)
    top = c + UP * 236
    a = 0.55
    f = F * math.cos(a) + S * math.sin(a)
    s = np.cross(UP, f)
    w.part = "tripod"
    for j in range(3):
        g = math.tau * j / 3 + a
        o = F * math.cos(g) + S * math.sin(g)
        stick(w, top - UP * 52 + o * 14, c + o * 112, 13, 13, C)
    hoop(w, top - UP * 38, UP, f, 34, 14, 16, 12, (C, A), 0.0)       # it has clockwork in it
    w.part = "camera"
    for m in (-1, 1):
        w.plate(top + s * m * 46, s, f, (92, 9, 118), W.BLUE)
        w.plate(top + UP * m * 46, UP, f, (80, 9, 118), C)
    w.plate(top - f * 60, f, UP, (84, 8, 82), C)
    for j in range(4):
        hoop(w, top + f * (70 + 15 * j), f, UP, 36 - 5 * j, 10, 15, 8, (C if j % 2 else A,), 0.0)
    w.part = "man"
    p = c - f * 176
    person(w, p, UP, f, A, B, (1.5, 1.5), 1.65)
    w.part = "cloth"                                              # there is somebody under there
    w.plate(top - f * 104 + UP * 34, W.unit(UP - f * 0.35), f, (104, 7, 80), A)
    for i in range(26):                                           # until it has gone past you
        g = -HALF + 2 * HALF * i / 25
        d = spot(g, 0.40)
        w.part = "sweep"
        w.plate(d * (R + 9), d, turned(d, -UP), (15, 8, 38), C if i < 17 else W.BLUE)


def building(w):
    for i in range(22):
        a = -HALF + 0.05 + 2 * (HALF - 0.05) * (i + 0.5) / 22
        d = spot(a, 1.62)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 2)
        wide = 2 * HALF * R / 22
        tall = 4 if i % 7 == 3 else 3
        w.part = "school"
        for h in range(tall):
            for m in (-1, 1):
                w.plate(c + s * m * wide * 0.36 + d * (32 + 62 * h), f, d, (wide * 0.22, 18, 58), C)
            w.plate(c + d * (6 + 62 * h), f, s, (12, 18, wide * 0.94), W.BLUE)
            w.part = "window"
            w.plate(c + d * (38 + 62 * h), f, d, (wide * 0.40, 6, 42), A if (i * 3 + h) % 5 == 0 else W.BLUE)
            w.part = "school"
        w.part = "roof"
        w.plate(c + d * (22 + 62 * tall) + f * 18, W.unit(d + f * 0.8), s, (62, 9, wide * 0.94), B)
        w.plate(c + d * (22 + 62 * tall) - f * 20, W.unit(d - f * 0.8), s, (62, 9, wide * 0.94), B)
        if tall == 4:
            for j in range(3):
                w.plate(c + d * (300 + 34 * j), f, d, (44 - 12 * j, 44 - 12 * j, 32), (A, C, B)[j])
    for i in range(72):                                           # the grass at the back that nobody is allowed on
        z = -0.18 - 0.80 * (i + 0.5) / 72
        a = 2.399963 * i
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        if i % 3 == 0:
            w.part = "tree"
            w.plate(c + d * 36, f, d, (15, 15, 70), B)
            for h in range(3):
                hoop(w, c + d * (84 + 32 * h), d, f, 28 - 5 * abs(h - 1), 7, 34, 10, (A,), (0.5, 0.0, -0.6)[h])
        elif i % 3 == 1:
            w.part = "goal"
            for m in (-1, 1):
                w.plate(c + s * m * 44 + d * 36, f, d, (8, 8, 70), W.BLUE)
            w.plate(c + d * 75, d, s, (8, 8, 98), W.BLUE)
        else:
            person(w, c, d, turned(d, F + S * math.sin(i)), B, C, (2.4, 0.6), 0.8)


def lawn(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q < 0.66:
            return ("lawn", W.BLUE, False, 0)
        if q < 1.3:
            return ("lawn", W.BLUE, False, 0)
        return ("grass", C if h % 2 and i % 3 == 0 else W.BLUE, (i + 2 * h) % 2 == 0 and q > 1.8, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    camera(w)
    school(w)
    building(w)
    lawn(w)
    core(w)
    air.fill(w, "chair", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "face", "hair", "man", "boy", "sweep", "coat", "leg", "tripod", "camera", "cloth", "bench", "window", "goal", "tree", "school", "roof", "lawn", "grass", "core")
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
    "whole": look(F * 700 + S * 420 + UP * 930, UP * 480, 104, UP),
    "faces": look(UP * (R + 300) + S * 190, spot(0.25, 0.98) * (R + 90), 104, UP),
    "end": look(spot(HALF + 0.25, 0.62) * (R + 170), spot(HALF - 0.55, 1.0) * (R + 80), 104, spot(HALF, 0.8)),
    "above": look(UP * 1100 + F * 40, UP * 480, 104, F),
    "back": look(spot(0.5, 1.50) * (R + 330), spot(-0.15, 1.22) * (R + 70), 104, spot(0.2, 1.3)),
    "far": look(-F * 940 - S * 260 + UP * 420, UP * 220, 104, UP),
}
PARTS = {"nucleus": "Zoetrope", "membrane": "Paperdolls", "cytoplasm": ("Schoolroom", "layers"), "sky": "Holdstill"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapirus", "Charge", 2), ("Phyllosoma", "Mass", 4), ("Colinus", "Space", 4), ("Badger", "Time", 4), ("Anteater", "Charge", 4))]
HIVES = []
