"""A square with a hundred pianos in it, and everybody is allowed to play.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everybodyplayanything"
SEED = 4312
NAME = "You May Play Anything You Like"
DESCRIPTION = "One day in June the pianos come out. There are a hundred of them, out of front rooms and schools and a ship, and they stand all over the square and down the steps. Anybody may sit down. There is a man in a suit playing something very hard, and next to him a girl who knows the first half of one tune. A baker is playing with floury hands. Two old ladies have not stopped since nine. At six o'clock somebody blows a whistle, and they all play the same thing, more or less. Fly along the rows of black and white keys, under a lid that is propped open, and over the notes as they come up"
ORIGIN = {
    "maker": "somebody who thought it was a pity about all these pianos",
    "today": "a hundred pianos and one day in June",
    "needs": "anybody",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 6 + 66 * smooth(0.98, 0.90, q) + 26 * smooth(1.17, 1.14, q) + 22 * smooth(1.07, 1.04, q)


def great(w, d, f, hue, k, z=1.0, big=False):
    # he is playing something very hard
    s = np.cross(d, f)
    c = d * (rise(d) + 3)

    def p(x, y, h):
        return c + (f * x + s * y + d * h) * z
    side = [(0, -62), (0, 62), (96, 62), (150, 36), (196, -6), (222, -44), (196, -62)]
    w.part = "case"
    for i in range(len(side)):
        a, b = side[i], side[(i + 1) % len(side)]
        if i == 0:
            continue
        v = p(b[0], b[1], 72) - p(a[0], a[1], 72)
        w.plate((p(a[0], a[1], 72) + p(b[0], b[1], 72)) / 2, W.unit(np.cross(v, d)), W.unit(v), (34 * z, 8, float(np.linalg.norm(v)) * 0.95), hue)
    w.part = "strings"
    for i in range(6):
        y = -48 + 17 * i
        l = 178 - 21 * max(0, i - 1)
        w.plate(p(20 + l / 2, y, 72), d, f, (7 * z, 5, l * 0.95 * z), C)
    w.part = "lid"
    v = W.unit(s * 0.72 + d * 0.69) if True else s
    for i, (x0, x1, l) in enumerate(((22, 74, 128), (76, 128, 118), (130, 174, 78), (176, 212, 40))):
        w.plate(p((x0 + x1) / 2, -62, 94) + v * l / 2 * z, W.unit(np.cross(f, v)), v, ((x1 - x0) * 0.95 * z, 7, l * z), hue)
    stick(w, p(100, 40, 88), p(100, 14, 166), 6 * z, 6 * z, C)
    keys(w, p, f, s, d, z, 14)
    w.part = "leg"
    for x, y in ((14, -52), (14, 52), (178, -30)):
        w.plate(p(x, y, 27), f, d, (13 * z, 13 * z, 52 * z), hue)
    sit(w, p, f, s, d, z, k)


def upright(w, d, f, hue, k, z=1.0):
    s = np.cross(d, f)
    c = d * (rise(d) + 3)

    def p(x, y, h):
        return c + (f * x + s * y + d * h) * z
    w.part = "case"
    for g in (-1, 1):
        w.plate(p(33, 33 * g, 62), f, d, (62 * z, 24 * z, 114 * z), hue)
    w.plate(p(30, 0, 125), d, s, (40 * z, 7, 138 * z), hue)
    keys(w, p, f, s, d, z, 12)
    w.part = "leg"
    for g in (-1, 1):
        w.plate(p(2, 60 * g, 30), f, d, (9 * z, 9 * z, 56 * z), hue)
    w.part = "music"
    w.plate(p(12, 0, 96), W.unit(f - d * 0.3), s, (22 * z, 4, 34 * z), W.BLUE)
    sit(w, p, f, s, d, z, k)


def keys(w, p, f, s, d, z, n):
    w.part = "white"
    for i in range(n):
        y = -60 + 120 * (i + 0.5) / n
        w.plate(p(-6, y, 66), d, f, (120 / n * 0.86 * z, 7, 31 * z), W.BLUE)
    w.part = "black"
    for i in range(n - 1):
        if i % 7 in (2, 6):
            continue
        w.plate(p(2, -60 + 120 * (i + 1) / n, 73), d, f, (5 * z, 7, 17 * z), B)


def sit(w, p, f, s, d, z, k):
    w.part = "stool"
    w.plate(p(-52, 0, 27), d, s, (28 * z, 8, 54 * z), C)
    w.plate(p(-52, 0, 12), f, d, (12 * z, 12 * z, 22 * z), C)
    two = k % 4 == 1                                              # they have not stopped since nine
    for g in ((-1, 1) if two else (0,)):
        person(w, p(-52, 25 * g, 32), W.unit(d + f * 0.12), f, (A, C, A, W.BLUE)[k % 4], (C, W.BLUE, B)[k % 3], (1.4, 1.0) if k % 2 else (1.0, 1.7), 0.80 * z)
    w.part = "note"                                               # as they come up
    for i in range(3 + k % 2):
        h = 160 + 42 * i
        q = p(20 + 9 * i, 26 * math.sin(1.7 * i + k), h)
        w.plate(q, W.unit(f + s * 0.4 * math.sin(k + i)), W.unit(s + d * 0.4), (13, 8, 18), C if (i + k) % 2 else A)
        w.plate(q + s * 9 + d * 17, f, d, (5, 5, 30), C if (i + k) % 2 else A)


def pianos(w):
    k = 0
    d = UP
    great(w, W.unit(UP - F * 0.16), F, B, 0, 1.55, True)
    for ring, n, q in ((0, 6, 0.50), (1, 11, 0.79), (2, 9, 1.38), (3, 13, 1.66), (4, 10, 1.98), (5, 7, 2.32)):
        for i in range(n):
            a = math.tau * (i + 0.5 * (ring % 2)) / n + 0.2 * ring
            d = spot(a, q)
            f = turned(d, (UP if ring < 2 else -UP) + 0.5 * math.sin(3 * i + ring) * np.cross(UP, d))
            k += 1
            if (i + ring) % 3 == 0:
                great(w, d, f, (B, A, B)[k % 3], k, 0.82)
            else:
                upright(w, d, f, (A, B, C, B)[k % 4], k, 0.95)


def people(w):
    n = 0
    for i in range(330):
        a = 2.399963 * i
        z = 1 - 1.86 * (i + 0.5) / 330
        d = spot(a, math.acos(z))
        q = math.acos(z)
        if min(abs(q - y) for y in (0.50, 0.79, 1.38, 1.66, 1.98, 2.32)) < 0.115 or q < 0.33 or abs(q - 1.05) < 0.10:
            continue
        n += 1
        f = turned(d, F * math.cos(n) + S * math.sin(n))
        c = d * (rise(d) + 3)
        person(w, c, d, f, (W.BLUE, A, W.BLUE, C)[n % 4], (A, C, B)[n % 3], (0.4, 0.4) if n % 4 else (1.8, 2.5), 0.82 if n % 5 else 0.55)
        if n % 11 == 0:
            w.part = "dog"
            w.plate(c + f * 40 + d * 17, d, f, (12, 12, 28), C)
            w.plate(c + f * 57 + d * 29, d, f, (11, 11, 15), C)


def lamps(w):
    for i in range(9):
        d = spot(math.tau * i / 9 + 0.3, 1.05)
        c = d * (rise(d) + 3)
        f = turned(d, UP)
        s = np.cross(d, f)
        w.part = "lamp"
        for h in range(4):
            w.plate(c + d * (24 + 48 * h), f, d, (11, 11, 46), W.BLUE)
        for g in (-1, 1):
            stick(w, c + d * 186, c + d * 200 + s * 36 * g, 7, 7, W.BLUE)
            hoop(w, c + d * 214 + s * 40 * g, d, f, 12, 6, 24, 7, (C,))


def square(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if 0.92 < q < 1.18:
            return ("step", W.BLUE if h % 2 else B, False, 0)
        if q < 0.92:
            return ("stone", C if (i + h) % 2 else W.BLUE, False, 0)
        return ("stone", (A if q > 1.8 else C) if (i + h) % 2 else W.BLUE, (i + 2 * h) % 4 == 1 and q > 1.2, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    pianos(w)
    people(w)
    lamps(w)
    square(w)
    core(w)
    air.fill(w, "trumpet", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="drum")
    land.first(w, "hat", "head", "arm", "man", "black", "white", "note", "music", "strings", "stool", "dog", "leg", "case", "lid", "lamp", "step", "stone", "core")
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
    "whole": look(-F * 560 + S * 560 + UP * 1000, UP * 470, 104, UP),
    "great": look(-F * 330 + S * 170 + UP * 760, UP * 590 + F * 40, 104, UP),
    "keys": look(W.unit(UP - F * 0.42) * 690 - S * 90, W.unit(UP - F * 0.12) * 600, 104, UP),
    "lid": look(W.unit(UP + F * 0.1) * 640 + S * 210, W.unit(UP + F * 0.02) * 600, 104, UP),
    "steps": look(spot(0.6, 1.60) * 690, spot(0.6, 0.80) * 590, 104, UP),
    "far": look(F * 820 - S * 560 + UP * 420, UP * 120, 104, UP),
}
PARTS = {"nucleus": "Pianos", "membrane": "Musicfestival", "cytoplasm": ("Birdsong", "even"), "sky": "Steeples"}
FLORA = [
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Agapornis", "Charge", 4), ("Theraphosa", "Space", 4), ("Elephant", "Mass", 1), ("Toucan", "Time", 4), ("Velociraptor", "Mass", 2))]
HIVES = []
