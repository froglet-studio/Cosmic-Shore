"""A long pole sticking out over a harbour, covered in soap, with a flag on the very end.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theysoapeditthismorning"
SEED = 4215
NAME = "They Put the Soap On This Morning"
DESCRIPTION = "A long pole sticking out over a harbour, covered in soap, with a flag on the very end. All you have to do is walk along it and bring back the flag. Forty people have had a go since lunch, and here they all are, swimming about underneath and shouting advice. The band is on a boat. One of them has got further than anybody, and has just this moment noticed."
ORIGIN = {
    "maker": "a harbour, a holiday, and a mast that nobody was using",
    "today": "soap",
    "needs": "somebody to get the flag",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.93, 0.02, 0.36])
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


def rise(d):
    if quay(d):
        return R + 76
    return R - 10 + 9 * math.sin(8 * d @ F + 2 * d @ S) + 6 * math.sin(9 * d @ S - 2 * d @ UP)


def quay(d):
    return d @ F < -0.17 + 0.05 * abs(d @ S) and d @ UP > -0.05


def bather(w, c, u, f, n, up=1.0):
    # shouting advice
    s = np.cross(u, f)
    w.part = "man"
    w.plate(c + u * 14, f, u, (34, 20, 30), (B, C, A)[n % 3])
    w.plate(c + u * 41, f, u, (21, 21, 22), W.BLUE)
    w.plate(c + u * 54, u, f, (23, 7, 23), (C, B, W.BLUE)[n % 3])
    for m in (-1, 1):
        a = 1.1 if (n + (m > 0)) % 3 else -0.2
        v = W.unit(s * m * math.cos(a) + u * math.sin(a) * up + f * 0.2)
        stick(w, c + u * 24 + s * m * 17, c + u * 24 + s * m * 17 + v * 40, 9, 9, W.BLUE)


def pole(w):
    w.part = "pole"
    for i in range(18):                                           # somebody's mast. They have asked for it back
        x = -150 + 32 * i
        r = 30 - 0.8 * i
        for j in range(3):
            a = math.tau * j / 3 + 0.5
            w.plate(P(x, 0, 128) + (UP * math.cos(a) + S * math.sin(a)) * r * 0.32, UP * math.cos(a) + S * math.sin(a), F, (r * 0.98, 10, 30.5), (C, C, W.BLUE)[(i // 2) % 3])
    w.part = "soap"
    for i in range(11):
        w.plate(P(-10 + 40 * i, 9 * math.sin(2 * i), 143), W.unit(UP + S * 0.3 * math.sin(i)), F, (17, 7, 26), A if i % 3 else W.BLUE)
        if i % 2:
            w.plate(P(-10 + 40 * i, 12, 98), S, UP, (8, 7, 25), A)
    w.part = "flag"
    q = P(412, 0, 128)
    stick(w, q, q + UP * 118, 8, 8, B)
    for i in range(4):
        w.plate(q + UP * (92 + 4 * math.sin(1.7 * i)) + F * (16 + 26 * i) + S * 8 * math.sin(1.5 * i), W.unit(S + F * 0.4 * math.cos(1.5 * i)), F, (52, 8, 25), A if i % 2 else C)
    # he has got further than anybody
    c, k = P(292, 0, 142), 1.5
    w.part = "man"

    def at(x, z, y):
        return c + (F * x + S * z + UP * y) * k
    stick(w, at(0, 0, 2), at(-4, -6, 40), 13 * k, 14 * k, W.BLUE)
    stick(w, at(-4, 8, 40), at(24, 14, 26), 13 * k, 13 * k, W.BLUE)
    stick(w, at(24, 14, 26), at(34, 16, 2), 11 * k, 11 * k, W.BLUE)
    for h in range(2):
        w.plate(at(-6 - 3 * h, 2, 52 + 16 * h), W.unit(F + UP * 0.2), W.unit(UP - F * 0.2), (31 * k, 19 * k, 15 * k), B if h else W.BLUE)
    w.plate(at(-9, 2, 84), F, UP, (18 * k, 18 * k, 18 * k), C)
    w.plate(at(1, 2, 80), F, S, (5 * k, 5 * k, 7 * k), B)         # oh
    w.plate(at(-9, 2, 96), UP, F, (20 * k, 6 * k, 20 * k), B)
    for m in (-1, 1):
        stick(w, at(-8, 2 + m * 17, 70), at(-8 + 9 * m, 2 + m * 56, 78 + 20 * m), 9 * k, 9 * k, C)
    # and those are the last three
    for i, (x, z, y, a) in enumerate(((196, 74, 60, 0.9), (120, -86, 30, 2.4), (60, 62, 96, -0.6))):
        e = P(x, z, y)
        u = W.unit(-UP * math.cos(a) + S * math.sin(a) + F * 0.3)
        person(w, e, u, W.unit(np.cross(u, S) + F * 0.1), (A, C, B)[i], (B, A, C)[i], (2.6, 1.6), 1.05)
        w.part = "splash"
        for j in range(7):
            b = math.tau * j / 7
            g = W.unit(P(x, z, 0) + (F * math.cos(b) + S * math.sin(b)) * 34)
            if i == 1:
                w.plate(g * (R + 26), W.unit(F * math.cos(b) + S * math.sin(b) + UP * 0.3), W.unit(UP + (F * math.cos(b) + S * math.sin(b)) * 0.5), (18, 7, 36), A if j % 2 else W.BLUE)


def swimmers(w):
    n = 0
    for i in range(60):
        a = 2.4 * i
        r = 0.09 + 0.62 * math.sqrt((i + 0.5) / 60)
        d = spot(a, r)
        if quay(d) or d @ F < -0.05 or abs(d @ S) > 0.45:
            continue
        n += 1
        c = d * (R - 6)
        bather(w, c, d, turned(d, P(292, 0, 160) - c), n)
        w.part = "ring"
        hoop(w, c + d * 6, d, turned(d, F), 33, 6, 11, 6, (W.BLUE, A), 1.8)


def boats(w):
    for q, (a, r, long) in enumerate(((1.05, 0.66, 1.35), (-0.95, 0.62, 1.0), (0.30, 0.92, 1.0), (-0.35, 1.05, 0.9), (1.55, 1.05, 1.0), (-1.6, 1.0, 1.1), (0.8, 1.5, 1.0), (-0.7, 1.65, 1.1), (2.4, 2.2, 1.0), (4.0, 2.3, 1.2), (0.1, 2.35, 1.0))):
        d = spot(a, r)
        f = turned(d, np.cross(d, UP) * (1 if q % 2 else -1) + UP * 0.3)
        s = np.cross(d, f)
        c = d * (R - 4)
        k = long * 1.1
        w.part = "boat"
        for i in range(6):
            b = (18, 30, 34, 34, 27, 12)[i] * k
            for m in (-1, 1):
                w.plate(c + f * (i - 2.5) * 33 * k + s * m * b * 0.92 + d * 20, W.unit(s * m - d * 0.35 + f * 0.18 * (i - 2.5) * abs(i - 2.5) / 2), W.unit(f - s * m * 0.2 * (i - 2.5) * abs(i - 2.5) / 2), (34, 9, 32 * k), (C, B, A)[q % 3])
            if 0 < i < 5:
                w.plate(c + f * (i - 2.5) * 33 * k + d * 18, d, f, (b * 1.35, 8, 31 * k), W.BLUE)
        if q == 0:                                                # the band is on a boat
            for i in range(5):
                e = c + f * (i - 2) * 38 + s * 12 * (-1) ** i + d * 22
                person(w, e, d, turned(d, UP), B, C, (1.6, 1.6), 0.82)
                w.part = "brass"
                for j in range(3):
                    w.plate(e + turned(d, UP) * (28 + 12 * j) + d * (58 + 5 * j), turned(d, UP), d, ((9, 15, 27)[j], 10, (9, 15, 27)[j]), A)
        elif q in (1, 2, 3):
            for i in range(3):
                person(w, c + f * (i - 1) * 40 + d * 20, d, turned(d, UP), (A, C, B)[(i + q) % 3], (B, W.BLUE, C)[i], ((2.6, 0.5), (0.5, 0.5), (2.5, 2.5))[(i + q) % 3], 0.78)
        else:
            stick(w, c + d * 16, c + d * 190, 10, 10, B)
            for h in range(5):
                w.plate(c + d * (52 + 28 * h) - f * (32 - 6 * h) * 0.9, W.unit(s + f * 0.25), f, (26, 7, 82 - 14 * h), (A, W.BLUE, C)[(h + q) % 3])


def town(w):
    # everybody who has had a go, and everybody who is going to
    for row in range(4):
        for i in range(17):
            z = (i - 8) * 0.10 + 0.05 * (row % 2)
            x = -0.215 - 0.075 * row + 0.03 * abs(z)
            if abs(z) < 0.06 and row < 3 or (i * 5 + row * 3) % 7 == 0:
                continue
            d = W.unit(UP * math.sqrt(max(0.05, 1 - x * x - z * z)) + F * x + S * z)
            person(w, d * (R + 79), d, turned(d, F), (A, C, B, W.BLUE)[(i + row) % 4], (C, B, A)[(2 * i + row) % 3], ((2.6, 0.4), (0.4, 0.4), (2.4, 2.7), (0.4, 1.8))[(i + 3 * row) % 4], 0.66)
    for i in range(24):
        a = math.pi + (i % 12 - 5.5) * 0.24
        r = 0.66 if i < 12 else 0.98
        d = spot(a, r)
        if not quay(d):
            continue
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 72)
        many, col = 2 + (i * 5) % 3 + (i > 11), (C, B, W.BLUE, A, C)[(i * 3) % 5]
        for h in range(many):
            w.part = "house"
            w.plate(c + d * (28 + 54 * h), f, d, (78, 11, 51), col)
            for m in (-1, 1):
                if h % 2 == 0:
                    w.plate(c + d * (54 + 54 * h) + s * m * 39 - f * 32, s, d, (54, 10, 104), col)
                w.part = "window"
                w.plate(c + d * (30 + 54 * h) + s * m * 18 + f * 9, f, d, (18, 7, 30), A if col != A else B)
                w.part = "house"
        w.part = "roof"
        for m in (-1, 1):
            w.plate(c + d * (54 * many + 16) - f * (30 - 26 * m), W.unit(d + f * m * 0.7), s, (54, 9, 82), C if col != C else B)
    w.part = "wall"
    for i in range(22):                                           # mind the edge
        z = (i - 10.5) * 0.085
        x = -0.17 + 0.05 * abs(z)
        d = W.unit(UP * math.sqrt(1 - x * x - z * z) + F * x + S * z)
        f = turned(d, F)
        for h in range(2):
            w.plate(d * (R + 12 + 42 * h) + f * 6, f, d, (43, 12, 41), (W.BLUE, C)[(i + h) % 2])
        if i % 3 == 0:
            hoop(w, d * (R + 36) + f * 20, f, d, 17, 7, 9, 8, (B,))


def sea(w):
    def paint(d, i, h):
        if quay(d):
            return ("quay", W.BLUE if (i + 2 * h) % 3 else B, d @ UP < 0.5 and (i + h) % 3 == 0, 0)
        if d @ F < -0.12 and d @ F > -0.23 and d @ UP > 0.1:
            return None
        k = math.sin(8 * d @ F + 2 * d @ S) + 0.7 * math.sin(9 * d @ S - 2 * d @ UP)
        return ("sea", A if k > 0.9 else W.BLUE, (i + 2 * h) % 4 == 0 and d @ UP < 0.4, 0)
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    pole(w)
    swimmers(w)
    boats(w)
    town(w)
    sea(w)
    core(w)
    air.fill(w, "barrel", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "man", "soap", "flag", "brass", "pole", "splash", "ring", "boat", "window", "roof", "house", "wall", "quay", "sea", "core")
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
    "whole": look(F * 700 + S * 520 + UP * 760, UP * 560 + F * 100, 104, UP),
    "along": look(P(-30, 26, 220), P(330, 0, 170), 104, UP),
    "him": look(P(470, -96, 190), P(260, 0, 190), 104, UP),
    "water": look(P(330, 110, 22), P(200, 0, 170), 104, UP),
    "low": look(spot(0.4, 1.35) * 560, UP * 600, 104, UP),
    "far": look(-F * 800 - S * 560 + UP * 560, UP * 400, 104, UP),
}
PARTS = {"nucleus": "Turbine", "membrane": "Carpstreamers", "cytoplasm": ("Bathtime", "clumps"), "sky": "Perfectlysafe"}
FLORA = [
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "SeaLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Uca", "Time", 4), ("Zanclus", "Mass", 4), ("HorseshoeCrab", "Charge", 4), ("Torpedo", "Space", 4), ("BoxJelly", "Space", 4))]
HIVES = []
