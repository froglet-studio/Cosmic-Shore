"""Four hundred people at four hundred desks in one enormous room, all typing the same letter.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "dearsiragain"
SEED = 4422
NAME = "Dear Sir, With Reference to Yours of the Fourth"
DESCRIPTION = "The room is as long as a street and there is a clock at each end, so that nobody can say they did not see. Four hundred people are sitting in rows and typing. All the bells go at the same time. It is all one letter, and it has been going out every day since March. Nobody has written back. In the ninth row somebody has typed something quite different, and is smiling."
ORIGIN = {
    "maker": "a firm that nobody has ever met",
    "today": "four hundred desks and one letter",
    "needs": "yours of the fourth",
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


LONG = 366.0
WIDE = 214.0
WALLS = 176.0


def rise(d):
    return table(d, 430, 1.0)


def desk(w, x, z, k):
    c = G(x, 6, z)
    odd = k == 97
    w.part = "machine"
    w.plate(c + UP * 34 - F * 2, UP, S, (15, 9, 20), B)
    w.plate(c + UP * 42 - F * 7, F, S, (6, 6, 27), W.BLUE)
    w.part = "letter"
    w.plate(c + UP * 56 - F * 13, W.unit(F + UP * 0.15), UP, (15, 2.5, 14), C if odd else W.BLUE)
    if odd:                                                       # nobody has noticed yet
        for m in range(9):
            q = math.tau * m / 9
            r = 1.0
            hx, hy = 16 * math.sin(q) ** 3, 13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q)
            w.plate(c + UP * (104 + 1.3 * hy) + S * 1.3 * hx - F * 6, F, UP, (9, 4, 9), C)
    w.part = "desk"
    w.plate(c + UP * 27, UP, S, (28, 5, 42), A if (k // 9 + k) % 2 else W.BLUE)
    for g in (-1, 1):
        w.plate(c + UP * 12 + S * 17 * g, S * g, UP, (22, 4, 23), A)
    w.part = "bell"
    if k % 3 == 0:
        w.plate(c + UP * 51 + S * 17, UP, F, (6, 6, 6), C)
    person(w, c + F * 21 - UP * 2, UP, -F, C if odd else (B, W.BLUE)[(k // 9) % 2], C if odd else (W.BLUE, B)[(k // 9) % 2], (1.35, 1.35), 0.58)


def desks(w):
    k = 0
    for i in range(18):
        for j in range(9):
            k += 1
            desk(w, -LONG + 58 + 37.5 * i, 44 * (j - 4), k)
    for x, z, a in ((-120, 154 + 41, (0.4, 0.4)), (170, -195, (1.7, 0.4))):     # somebody is walking up and down
        person(w, G(x, 6, z), UP, F, B, C, a, 0.98)


def room_(w):
    w.part = "clock"
    for g in (-1, 1):
        c = G((LONG - 6) * g, 146, 0)
        v = F * -g
        hoop(w, c + v * 5, v, UP, 50, 20, 9, 8, (C,))
        for m in range(12):
            e = UP * math.cos(math.tau * m / 12) + S * math.sin(math.tau * m / 12)
            w.plate(c + v * 6 + e * 38, v, e, (4, 4, 11), C)
        w.plate(c + v * 8 + UP * 11, v, UP, (6, 4, 27), C)
        e = W.unit(S * g + UP * 0.4)
        w.plate(c + v * 11 + e * 14, v, e, (4, 4, 34), C)
        for r in (12, 27):
            for m in range(6 if r < 20 else 12):
                q = math.tau * m / (6 if r < 20 else 12)
                e = UP * math.cos(q) + S * math.sin(q)
                w.plate(c + e * r, v, e, (14, 5, 14), W.BLUE)
    w.part = "end"
    for g in (-1, 1):
        for i in range(10):
            for h in range(5):
                z, y = 42.8 * (i - 4.5), 24 + 40 * h
                if math.hypot(z, y - 146) < 62 or g > 0 and h < 2 and abs(z) < 60:
                    continue
                w.plate(G((LONG + 4) * g, y, z), F * g, UP, (40, 9, 38), B if (i + h) % 3 else W.BLUE)
    w.part = "column"
    for g in (-1, 1):
        for i in range(10):
            x = -LONG + 36 + 73.2 * i
            for h in range(4):
                w.plate(G(x, 26 + 44 * h, WIDE * g), S * g, UP, (17, 17, 42), C if h % 2 else B)
            w.part = "window_"
            if i < 9:
                for m in (-1, 1):
                    for h in range(3):
                        w.plate(G(x + 36.6 + 13.5 * m, 56 + 41 * h, (WIDE + 4) * g), S * g, UP, (22, 4, 37), A if h != 1 else W.BLUE)
                w.plate(G(x + 36.6, 20, (WIDE + 4) * g), S * g, F, (32, 9, 53), W.BLUE)
            w.part = "column"
    w.part = "roof_"
    for i in range(10):
        x = -LONG + 36 + 73.2 * i
        for m in range(9):
            q = math.pi * (m + 0.5) / 9
            w.plate(G(x, WALLS + 8 + 84 * math.sin(q), (WIDE + 2) * math.cos(q)), W.unit(-S * math.cos(q) * 0.42 - UP * math.sin(q)), F, (72 - 34 * abs(math.cos(q)), 12, 14), C)
    for i in range(9):
        x = -LONG + 72.6 + 73.2 * i
        for m in (0, 1, 2, 6, 7, 8):
            q = math.pi * (m + 0.5) / 9
            w.plate(G(x, WALLS + 10 + 84 * math.sin(q), (WIDE + 2) * math.cos(q)), W.unit(-S * math.cos(q) * 0.42 - UP * math.sin(q)), F, (72 - 34 * abs(math.cos(q)), 7, 55), B if (i + m) % 3 else W.BLUE)
    w.part = "lamp"
    for i in range(6):
        for g in (-1, 1):
            c = G(-LONG + 98 + 107 * i, 0, 88 * g)
            stick(w, c + UP * 148, c + UP * 214, 4, 4, W.BLUE)
            hoop(w, c + UP * 140, UP, F, 15, 8, 15, 5, (C,), tilt=0.7)


def post(w):
    """all of them. every day. since March"""
    w.part = "belt"
    n = 56
    for k in range(n):
        t = 0.66 + (math.tau - 1.32) * k / n
        u = UP * math.cos(t) + F * math.sin(t)
        r = rise(u) + 74 + 0 * k
        f = F * math.cos(t) - UP * math.sin(t)
        w.plate(u * r, u, f, (72, 7, math.tau * r / n * 0.70), B if k % 2 else W.BLUE)
        if k % 4 == 0:
            for g in (-1, 1):
                stick(w, u * (r - 72) + S * 28 * g, u * (r - 6) + S * 28 * g, 8, 8, B)
        w.part = "envelope"
        for m in range(2):
            o = u * (r + 9 + 7 * m) + S * 13 * math.sin(3.1 * k + 2 * m) + f * 9 * m
            e = W.unit(f + S * 0.5 * math.sin(2.3 * k + m))
            w.plate(o, u, e, (38, 4, 25), W.BLUE if m else C)
        w.part = "belt"
    w.part = "envelope"
    for k in range(14):                                           # the front door
        a = k / 13
        w.plate(G(LONG + 24 + 130 * a, 62 + 26 * math.sin(math.pi * a) - 50 * a, 18 * math.sin(2.7 * k)), W.unit(UP + F * math.sin(2 * k) * 0.6), W.unit(F + S * math.sin(3 * k)), (27, 4, 18), C if k % 3 else W.BLUE)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.44 or abs(d @ S) < 0.20

    def put(k, d, x, z):
        f = turned(d, S * math.copysign(1, d @ S) * -1 + UP * 0.2)
        fl = 2 + (k * 5) % 4
        s = np.cross(d, f)
        c = d * (rise(d) + 1)
        hue = (B, A, C)[k % 3]
        w.part = "block"
        for h in range(fl):
            for v, x_ in ((f, s), (-f, s), (s, f), (-s, f)):
                w.plate(c + d * (24 + 47 * h) + v * 34, v, x_, (44, 8, 62), hue if h % 2 else W.BLUE)
        w.plate(c + d * (47 * fl + 4), d, f, (72, 8, 72), hue)
        w.part = "box"                                            # and here is where it stops
        o = c + f * 60
        for h in range(2):
            hoop(w, o + d * (15 + 27 * h), d, f, 13, 8, 26, 5, (C,))
        w.plate(o + d * 58, d, f, (32, 8, 32), C)
        w.plate(o + d * 44 + f * 16, f, s, (5, 4, 17), W.BLUE)
    spread(w, 128, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.44:
            return ("land", C if (i + h) % 4 else W.BLUE, False, 0)
        if d @ S > 0:
            return ("land", A, (i + h) % 2 == 0, 0)
        return ("land", B, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    desks(w)
    room_(w)
    post(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    desks(w)
    room_(w)
    post(w)
    town(w)
    core(w)
    air.fill(w, "page", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="letter")
    land.first(w, "letter", "hat", "arm", "man", "bell", "machine", "desk", "clock", "lamp", "end", "column", "window_", "roof_", "envelope", "belt", "box", "block", "land", "core", "core")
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
    "whole": look(F * 760 + S * 660 + UP * 960, UP * 480, 104, UP),
    "room": look(G(-326, 146, 16), G(200, 60, 0), 104, UP),
    "row": look(G(90, 150, 176), G(-100, 30, -30), 104, UP),
    "odd": look(G(20, 100, 60), G(100, 60, 90), 104, UP),
    "post": look(F * 960 + UP * 420 + S * 170, F * 520 + UP * 160, 104, UP),
    "far": look(-F * 860 - S * 760 + UP * 660, UP * 400, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Script", "cytoplasm": ("Pockets", "even"), "sky": "Knewhewouldcome"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Theraphosa", "Charge", 4), ("Carnotaurus", "Time", 2), ("Lion", "Mass", 2), ("Parasaurolophus", "Space", 2), ("Velociraptor", "Charge", 2))]
HIVES = []
