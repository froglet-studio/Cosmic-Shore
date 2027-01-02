"""a staircase where the steps have come down to have a sit on the people
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "chairssit"
SEED = 4766
NAME = "They Are Having a Go at Sitting"
DESCRIPTION = "Today the chairs are sitting on the people. It was only fair. There is a hall with four hundred folk on their hands and knees in rows, and a chair on every one, with its legs crossed. The piano has a man each. It is a very long concert and somebody at the back has got cramp."
ORIGIN = {
    "maker": "four hundred chairs, who had been very good about it",
    "today": "a hall, and people with strong backs",
    "needs": "it to be only fair",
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


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


BASE = R + 10.0


def G(x, y, z):
    """a flat floor, laid on the top of the world, so that what stands on it stands up straight"""
    return UP * (BASE + y) + F * x + S * z


def table(d, reach, down):
    """how high the ground is: level out to reach, and then down to the ball by an angle"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = math.atan2(reach, BASE)
    if t < e:
        return BASE / math.cos(t)
    top = BASE / math.cos(e)
    return R + 6 + (top - R - 6) * smooth(down, e, t)


class Bigger:
    """draws what it is given, k times as big, round c"""

    def __init__(self, w, c, k):
        self.w, self.c, self.k = w, c, k

    @property
    def part(self):
        return self.w.part

    @part.setter
    def part(self, name):
        self.w.part = name

    def plate(self, p, n, along, size, team):
        self.w.plate(self.c + (p - self.c) * self.k, n, along, tuple(x * self.k for x in size), team)


def at_(t, z=0.0, y=0.0):
    """t along the street, z across it, y up"""
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(z / R) + S * math.sin(z / R))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (R + 12 + y), d, f, np.cross(d, f)


def hs(w, c, u, f, hue, tile, fl=1, k=1.0, glass=None):
    """a house that can stand on anything"""
    s = np.cross(u, f)
    glass = glass if glass is not None else (C if hue != C else A)
    w.part = "roof"
    for e in (-1, 1):
        w.plate(c + (u * (48 * fl + 22) + s * 21 * e) * k, W.unit(u + s * 0.75 * e), f, (54 * k, 8 * k, 92 * k), tile)
    w.part = "door"
    w.plate(c + (f * 45 + u * 20) * k, f, u, (19 * k, 6 * k, 38 * k), tile)
    w.part = "window"
    for h in range(fl):
        for e in (-1, 1):
            for x in (-22, 22):
                w.plate(c + (s * 38 * e + f * x + u * (27 + 48 * h)) * k, s, u, (17 * k, 6 * k, 22 * k), glass)
            if h or e:
                w.plate(c + (f * 45 + s * 21 * e + u * (28 + 48 * h)) * k, f, u, (12 * k, 6 * k, 20 * k), glass)
    w.part = "house"
    for h in range(fl):
        for e in (-1, 1):
            w.plate(c + (s * 30 * e + u * (24 + 48 * h)) * k, s, f, (45 * k, 8 * k, 78 * k), hue)
            w.plate(c + (f * 37 * e + u * (24 + 48 * h)) * k, f, s, (45 * k, 8 * k, 50 * k), hue)


def rise(d):
    return R + 12


def allfours(w, c, d, f, shirt, legs, k=1.0):
    """somebody, being sat on"""
    s = np.cross(d, f)
    w.part = "folk"
    for i in range(2):
        w.plate(c + f * (17 * i - 8) * k + d * 40 * k, d, f, (30 * k, 19 * k, 17 * k), shirt)
    w.plate(c + f * 30 * k + d * 46 * k, d, f, (19 * k, 20 * k, 20 * k), C if shirt != C else W.BLUE)
    for e in (-1, 1):
        w.plate(c + f * 11 * k + s * 11 * e * k + d * 16 * k, f, d, (9 * k, 9 * k, 28 * k), shirt)
        w.plate(c - f * 14 * k + s * 10 * e * k + d * 16 * k, f, d, (11 * k, 11 * k, 28 * k), legs)
        w.plate(c - f * 28 * k + s * 10 * e * k + d * 5 * k, d, f, (10 * k, 9 * k, 24 * k), legs)


def chair(w, c, d, f, hue, k=1.0, crossed=False):
    """with its legs crossed"""
    s = np.cross(d, f)
    w.part = "seat"
    w.plate(c + d * 6 * k, d, f, (38 * k, 9 * k, 38 * k), hue)
    for h in range(2):
        w.plate(c - f * 19 * k + d * (27 + 25 * h) * k, W.unit(f + d * 0.1), d, (38 * k, 8 * k, 22 * k), hue if h else W.BLUE)
    for e in (-1, 1):
        a = c + f * 20 * k + s * 14 * e * k
        v = W.unit(f * 0.8 - d * 0.6 - s * e * (0.75 if crossed else 0))
        w.part = "leg"
        w.plate(a + v * 17 * k + d * (5 * e * k if crossed else 0), W.unit(np.cross(v, s) + d * 0.01), v, (7 * k, 7 * k, 34 * k), hue)


def rows(w):
    n = 0
    for i in range(17):
        t = 0.46 + 0.142 * i
        for j in range(-5, 6):
            if j == 0:
                continue
            c, d, f, s = at_(t, 62 * j + 14 * (1 if j > 0 else -1), 2)
            hue = (C, A, B)[(i // 2) % 3]
            allfours(w, c, d, W.unit(-f), W.BLUE if hue != B else C, B if hue != B else A)
            chair(w, c + d * 53, d, W.unit(-f), hue, 0.98, (n * 7) % 3 == 0)
            n += 1


def stage(w):
    for i in range(9):
        for j in range(-6, 7):
            c, d, f, s = at_(0.20 - 0.082 * i, 45 * j, 44)
            w.part = "stage"
            w.plate(c, d, f, (46, 17, 0.082 * (R + 56) * 0.97), C if (i + j) % 4 else W.BLUE)
    for j in range(-6, 7):
        c, d, f, s = at_(0.245, 45 * j, 22)
        w.part = "stage"
        w.plate(c, f, d, (44, 13, 42), B if j % 2 else W.BLUE)
    for e in (-1, 1):                                             # curtains
        for k in range(5):
            for h in range(8):
                c, d, f, s = at_(-0.08 + 0.05 * math.sin(2 * k), (292 - 34 * k + 9 * math.sin(h * 0.7) * (h < 5)) * e, 70 + 44 * h)
                w.part = "curtain"
                w.plate(c, W.unit(f + s * 0.4 * math.cos(2 * k)), d, (34 * (R + 60 + 44 * h) / R, 13, 43), A if k % 2 else B)
    for j in range(-7, 8):
        for h in range(2):
            c, d, f, s = at_(-0.03, 42 * j, 402 + 38 * h - (20 if j % 2 and h == 0 else 0))
            w.part = "curtain"
            w.plate(c, f, d, (42 * 1.86, 14, 38), A if (j + h) % 2 else B)
    c, d, f, s = at_(-0.04, 30, 56)                               # the piano has a man each
    for a in (0.6, 2.7, 4.7):
        o = f * math.cos(a) + s * math.sin(a)
        allfours(w, c + o * 74, d, W.unit(-o + s * 0.2), W.BLUE, B, 1.35)
    up = 88
    for i in range(6):
        for j in range(3):
            w.part = "piano"
            q = (i - 2.5) * 36
            wide = 41 if i < 4 else 30 - 7 * (i - 4)
            w.plate(c + f * -q + s * wide * (j - 1) + d * up, d, f, (wide * 0.97, 12, 35), B)
            w.plate(c + f * -q + s * wide * (j - 1) + d * (up + 46), W.unit(d + s * 0.0), f, (wide * 0.97, 10, 35), A)
        for e in (-1, 1):
            w.plate(c + f * -((i - 2.5) * 36) + s * ((41 if i < 4 else 30 - 7 * (i - 4)) * 1.5) * e + d * (up + 23), s, f, (34, 11, 35), B)
    for j in range(14):
        w.part = "key"
        w.plate(c + f * 122 + s * (9 * j - 58) + d * (up + 14), d, f, (8, 9, 34), W.BLUE)
    chair(w, c + f * 176 + d * 58, d, W.unit(-f), C, 1.25)
    allfours(w, c + f * 176 - d * 0, d, W.unit(-f), A, W.BLUE, 1.25)
    c, d, f, s = at_(0.12, -160, 56)                              # and it is conducting
    allfours(w, c, d, f, A, B, 1.3)
    chair(w, c + d * 68, d, f, C, 1.3)
    w.part = "key"
    w.plate(c + d * 170 + s * 34 + f * 20, f, W.unit(d + s * 0.6), (7, 7, 78), W.BLUE)


def rest(w):
    for i in range(10):                                           # lamps, down both sides
        for e in (-1, 1):
            c, d, f, s = at_(0.46 + 0.25 * i, 402 * e, 0)
            for h in range(7):
                w.part = "pillar"
                hoop(w, c + d * (20 + 41 * h), d, f, 25 + 8 * (h in (0, 6)), 7, 40, 13, (C, C, W.BLUE) if h % 3 else (W.BLUE, B), tilt=0)
            for h in range(3):
                w.part = "lamp"
                hoop(w, c + d * (306 + 20 * h), d, f, (17, 27, 15)[h], 6, 19, 10, (A, W.BLUE), tilt=(-0.5, 0, 0.5)[h])

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -0.62 < t < 2.95 and abs(y) < 455

    def put(k, d, x, z):                                          # having a look round outside
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            allfours(w, c, d, f, (C, W.BLUE, A)[k % 3], (A, B, B)[k % 3], 1.3)
            chair(w, c + d * 69, d, f, (B, A, C)[k % 3], 1.3, True)
        else:
            for h in range(3):
                w.part = "tree"
                hoop(w, c + d * (62 + 27 * h), d, f, (25, 34, 22)[h], (6, 8, 6)[h], 27, 12, (A, A, W.BLUE), tilt=0.2 * (h - 1))
            w.plate(c + d * 24, f, d, (12, 12, 46), C)
    spread(w, 170, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if 0.25 < t < 2.95 and abs(y) < 40:
            return ("carpet", A, False, 0)
        if 0.25 < t < 2.95 and abs(y) < 440:
            return ("boards", B if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (C if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(math.sin(4 * q)) < 0.3 else ((C if lat > 0 else A), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rows(w)
    stage(w)
    rest(w)
    core(w)
    air.fill(w, "chair", "steps", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="hat")
    land.first(w, "key", "leg", "folk", "seat", "lamp", "piano", "pillar", "curtain", "stage", "tree", "carpet", "boards", "land", "core", "core")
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
    "whole": look(F * 940 + UP * 760 + S * 380, UP * 340 + F * 180, 106, UP),
    "aisle": look(at_(1.55, 0, 170)[0], at_(0.5, 0, 120)[0], 108, at_(1.0)[1]),
    "rows": look(at_(0.74, 0, 86)[0], at_(1.02, 190, 60)[0], 108, at_(0.9)[1]),
    "stage": look(at_(0.58, -60, 270)[0], at_(-0.05, 0, 190)[0], 106, at_(0.3)[1]),
    "back": look(at_(-0.36, 70, 290)[0], at_(0.75, 0, 40)[0], 108, at_(0.2)[1]),
    "piano": look(at_(0.30, 190, 190)[0], at_(-0.02, 30, 120)[0], 104, at_(0.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Score", "cytoplasm": ("Parade", "even"), "sky": "Nursery"}
FLORA = [
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lyrebird", "Time", 4), ("Velociraptor", "Charge", 2), ("Theraphosa", "Space", 4), ("Centrocercus", "Mass", 4), ("Toucan", "Time", 4))]
HIVES = []
