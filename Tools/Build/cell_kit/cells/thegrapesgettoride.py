"""Vineyards on the side of a river gorge, so steep that the grapes ride up on a train and the people walk.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thegrapesgettoride"
SEED = 4286
NAME = "The Grapes Get to Ride"
DESCRIPTION = "It is all walls. There are more miles of wall here than there are of road in the whole country, and each one holds up a strip of earth with one row of vines on it. A little engine on one rail with teeth goes straight up the side, pulling a cart full of purple grapes, and the people come up after it by the steps that stick out of the walls. The boats wait at the bottom with the barrels. Fly along the river, then up the rail between the rows behind the little train to the house at the top"
ORIGIN = {
    "maker": "a river that would not go round",
    "today": "wall, wall, and more wall",
    "needs": "an engine on one rail, with teeth",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.20, 0.34])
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


STEPS = 10
WET = 0.17
DEEP = 0.066
TALL = 31.0


def level(k):
    return R + 8 + TALL * k


def rise(d):
    y = abs(d @ S)
    if y < WET:
        return R + 2
    return level(min(STEPS, 1 + int((y - WET) / DEEP)))


def onto(t, y, r):
    # t along the river, y out to the side
    return (W.unit(UP * math.cos(t) + F * math.sin(t)) * math.sqrt(max(0.0, 1 - y * y)) + S * y) * r


RAILS = ((0.30, 1), (2.35, 1), (4.3, 1), (1.35, -1), (3.4, -1), (5.45, -1))


def close(t, m, wide):
    return any(m == g and abs(math.atan2(math.sin(t - a), math.cos(t - a))) < wide for a, g in RAILS)


def terraces(w):
    for m in (-1, 1):
        for k in range(1, STEPS + 1):
            y0 = WET + DEEP * (k - 1)
            c = math.sqrt(1 - (y0 + DEEP / 2) ** 2)
            n = max(12, round(math.tau * level(k) * c / 62))
            for j in range(n):
                t = math.tau * (j + 0.5 * (k % 2)) / n
                p = onto(t, m * y0, level(k) - TALL / 2 - 4)
                d = W.unit(p)
                f = turned(d, -S * m)
                s = np.cross(d, f)
                w.part = "wall"
                w.plate(p, f, s, (TALL * 0.94, 13, math.tau * level(k) * math.sqrt(1 - y0 * y0) / n * 0.95), C)
                if k < STEPS:
                    w.part = "earth"
                    q = onto(t, m * (y0 + DEEP * 0.52), level(k))
                    e = W.unit(q)
                    w.plate(q, e, turned(e, s), (DEEP * level(k) * 0.72, 9, math.tau * level(k) * c / n * 0.93), W.BLUE)
                if k < STEPS and not close(t, m, 0.075 / c):
                    q = onto(t, m * (y0 + DEEP * 0.62), level(k))
                    e = W.unit(q)
                    g = turned(e, s)
                    x = np.cross(e, g)
                    w.part = "grape"
                    if (j + k) % 5:
                        w.plate(q + e * 19 - x * m * 3 * 0, W.unit(x + e * 0.2), e, (19, 17, 22), B)
                        w.plate(q + e * 19 + g * 21, W.unit(x - e * 0.2), e, (17, 15, 20), B)
                    w.part = "vine"
                    w.plate(q + e * 40, W.unit(e + x * 0.5 * math.sin(3 * j + k)), g, (24, 11, 47), A)
                    w.plate(q + e * 16 - g * 22, x, e, (7, 7, 30), W.BLUE)
                elif k < STEPS:
                    pass
                if k > 1 and k < STEPS and (3 * j + 5 * k) % 13 == 0 and not close(t, m, 0.10 / c):
                    w.part = "stair"                              # the people walk
                    for h in range(3):
                        w.plate(p + f * 16 + s * (17 * h - 17) + d * (10 * h - 9), d, s, (19, 6, 15), W.BLUE)
                    q = onto(t + 0.03, m * (y0 - DEEP * 0.42), level(k - 1) + 5)
                    e = W.unit(q)
                    person(w, q, e, turned(e, s), (A, B, W.BLUE)[j % 3], C, (2.4, 2.4) if j % 2 else (0.6, 0.6), 0.72)
                    if j % 2:
                        w.part = "basket"
                        w.plate(q + e * 82, e, s, (30, 17, 30), B)


def trains(w):
    for i, (t, m) in enumerate(RAILS):
        a = onto(t, m * (WET - 0.02), R + 46)
        b = onto(t, m * (WET + DEEP * (STEPS - 0.5)), level(STEPS) + 30)
        n = 15
        ps = []
        for j in range(n + 1):
            y = WET - 0.02 + (DEEP * (STEPS - 0.5) + 0.02) * j / n
            ps.append(onto(t, m * y, level(1) + 24 + (level(STEPS) - level(1)) * j / n))
        w.part = "rail"
        for j in range(n):
            v = ps[j + 1] - ps[j]
            u = W.unit(W.unit(ps[j]) - W.unit(v) * (W.unit(ps[j]) @ W.unit(v)))
            w.plate((ps[j] + ps[j + 1]) / 2, u, W.unit(v), (15, 13, float(np.linalg.norm(v)) * 0.97), W.BLUE if j % 2 else C)
        w.part = "train"
        z = (5, 10, 7, 3, 8, 11)[i]
        for g, (x, hue) in enumerate(((0, A), (1, W.BLUE), (2, W.BLUE))):
            j = z - 1.15 * x
            lo = max(0, min(n - 1, int(j)))
            v = W.unit(ps[lo + 1] - ps[lo])
            p = ps[lo] + (ps[lo + 1] - ps[lo]) * (j - lo)
            d = W.unit(p)
            u = W.unit(d - v * (d @ v))
            s = np.cross(u, v)
            if g == 0:
                w.plate(p + u * 27, u, v, (31, 32, 34), A)
                w.plate(p + u * 52 + v * 6, u, v, (17, 17, 17), C)
                w.plate(p + u * 27 + v * 22, v, s, (17, 9, 17), C)
                person(w, p + u * 22 - v * 26, W.unit(d + u), v, B, C, (1.2, 1.2), 0.62)
            else:
                w.plate(p + u * 19, u, v, (40, 8, 40), W.BLUE)
                for q in (-1, 1):
                    w.plate(p + u * 32 + s * q * 20, s, v, (24, 6, 40), C)
                    w.plate(p + u * 32 + v * q * 20, v, s, (24, 6, 34), C)
                w.part = "load"
                for q in range(4):
                    w.plate(p + u * (47 + 4 * (q % 2)) + s * (17 * (q % 2) - 8.5) + v * (17 * (q // 2) - 8.5), W.unit(u + s * 0.3 * math.sin(q)), v, (15, 15, 15), B)
                w.part = "train"


def boats(w):
    for i in range(9):
        t = math.tau * (i + 0.35) / 9
        d = W.unit(onto(t, 0.055 * (-1) ** i, 1.0))
        f = turned(d, onto(t + 0.1, 0, 1.0) - onto(t, 0, 1.0))
        s = np.cross(d, f)
        c = d * (R + 14)
        w.part = "hull"
        for j in range(6):
            x = 33 * j - 82
            y = (12, 21, 25, 25, 21, 11)[j]
            up = (22, 4, 0, 0, 4, 26)[j]
            for m in (-1, 1):
                w.plate(c + f * x + s * m * y + d * (9 + up), W.unit(s * m - d * 0.35), W.unit(f + s * m * 0.14 * (2.5 - j)), (25, 7, 32), B)
            w.plate(c + f * x + d * up * 0.8, d, f, (1.6 * y, 7, 31), W.BLUE)
        w.part = "barrel"
        for j in range(3):
            hoop(w, c + f * (36 * j - 58) + d * 24, f, d, 15, 7, 30, 6, (C, C, W.BLUE))
        w.part = "sail"
        stick(w, c + f * 48 + d * 4, c + f * 48 + d * 172, 9, 9, W.BLUE)
        for h in range(3):
            for m in (-1, 1):
                w.plate(c + f * (55 + 7 * (h == 1)) + s * m * 31 + d * (70 + 35 * h), W.unit(f + s * m * 0.2), s, (33, 6, 58), W.BLUE if h != 1 else A)
        person(w, c - f * 74 + d * 18, d, f, A, C, (1.4, 1.4), 0.8)


def tops(w):
    for m in (-1, 1):                                             # the house at the top
        d = S * m
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (level(STEPS) + 6)
        w.part = "window"
        for z in range(5):
            for h in range(2):
                for g in (-1, 1):
                    w.plate(c + f * g * 48 + s * (46 * z - 92) + d * (30 + 48 * h), f, d, (18, 6, 27), A)
        w.part = "house"
        for z in range(5):
            for h in range(2):
                for g in (-1, 1):
                    w.plate(c + f * g * 41 + s * (46 * z - 92) + d * (24 + 48 * h), f, s, (46, 9, 44), W.BLUE)
        for g in (-1, 1):
            for h in range(2):
                w.plate(c + s * g * 119 + d * (24 + 48 * h), s, f, (46, 9, 74), W.BLUE)
            w.part = "roof"
            for z in range(4):
                w.plate(c + f * g * 25 + s * (64 * z - 96) + d * 116, W.unit(d + f * g * 0.75), s, (62, 9, 61), C)
            w.part = "house"
        for j in range(11):
            a = math.tau * (j + 0.5) / 11
            e = W.unit(d * R + (f * math.cos(a) + s * math.sin(a) * 1.2) * 178)
            w.part = "tree"
            for h in range(3):
                w.plate(e * (level(STEPS) + 28 + 44 * h), turned(e, f), e, (30 - 7 * h, 30 - 7 * h, 43), A)
    w.part = "yard"
    for m in (-1, 1):
        for k in range(4):
            r = 0.75 - 0.18 * k
            y = 0.845 + 0.045 * k
            n = max(6, round(math.tau * level(STEPS) * math.sqrt(1 - y * y) / 66))
            for j in range(n):
                p = onto(math.tau * (j + 0.5 * (k % 2)) / n, m * y, level(STEPS))
                d = W.unit(p)
                w.plate(p, d, turned(d, np.cross(d, S)), (58, 10, math.tau * level(STEPS) * math.sqrt(1 - y * y) / n * 0.93), W.BLUE if (j + k) % 3 else C)


def river(w):
    w.part = "river"
    n = 48
    for z in (-1, 0, 1):
        for j in range(n):
            p = onto(math.tau * (j + 0.5 * (z % 2)) / n, 0.107 * z, R + 2)
            d = W.unit(p)
            w.plate(p, d, turned(d, np.cross(S, d)), (47, 12, math.tau * R / n * 0.95), A)
    for k in range(300):
        z = 0.96 * (1 - 2 * (k + 0.5) / 300)
        t = 2.399963 * k
        if abs(z) < WET + 0.03 or abs(z) > 0.80:
            continue
        d = W.unit(onto(t, z, 1.0))
        w.sow(d * (rise(d) + 9), d, (W.BED, W.CLIMB, W.LEDGE)[k % 3])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    trains(w)
    boats(w)
    tops(w)
    terraces(w)
    river(w)
    core(w)
    land.first(w, "hat", "man", "train", "load", "rail", "basket", "sail", "barrel", "hull", "window", "roof", "tree", "house", "yard", "stair", "grape", "vine", "wall", "earth", "river", "core")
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
    "whole": look(F * 660 + S * 700 + UP * 780, UP * 380, 104, UP),
    "river": look(onto(-0.5, 0, R + 130), onto(0.25, 0, R + 50), 104, onto(-0.2, 0, 1.0)),
    "rail": look(onto(0.42, 0.20, R + 190), onto(0.28, 0.62, R + 300), 104, onto(0.35, 0.1, 1.0)),
    "rows": look(onto(1.15, 0.40, R + 235), onto(1.75, 0.44, R + 175), 104, onto(1.3, 0.3, 1.0)),
    "down": look(onto(2.1, 0.80, R + 440), onto(2.35, 0.25, R + 70), 104, onto(2.2, 0.6, 1.0)),
    "far": look(-F * 700 + S * 860 + UP * 420, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Railway", "membrane": "Grapes", "cytoplasm": ("Foragers", "streams"), "sky": "Poplars"}
FLORA = [
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Axolotl", "Time", 3), ("Sturgeon", "Charge", 4), ("Phoenicopterus", "Space", 4), ("Tapirus", "Mass", 2), ("Mudskipper", "Charge", 4))]
HIVES = []
