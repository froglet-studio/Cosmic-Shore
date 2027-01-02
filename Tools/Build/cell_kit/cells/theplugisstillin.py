"""Forty bathtubs with engines on, racing across a bay, with people in them bailing.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theplugisstillin"
SEED = 4484
NAME = "Whatever Happens, Leave the Plug In"
DESCRIPTION = "There is only one rule, and it is that it must have been a bath. They start off the beach all together when the mayor drops a towel. A bath is a good shape for sitting in and a very bad shape for going anywhere, so half of them go round in circles and a few go down, with the captain still sitting up straight and saluting. The fast ones have a sort of plank on the front and somebody lying on it. It is a long way to the other side of the bay. The winner gets a golden plug, and everybody else gets very clean."
ORIGIN = {
    "maker": "somebody who had a bath and an engine",
    "today": "forty baths, forty engines and one towel",
    "needs": "a golden plug",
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


def rise(d):
    return R + 10 + 9 * math.sin(9 * (d @ F) + 2 * (d @ S)) * smooth(-0.5, -0.2, d @ F)


def at_(t, z, h=0.0):
    """t is how far across the bay, z is to the side"""
    q = z / (R + 20)
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    f = W.unit(f - d * (f @ d))
    return d * (rise(d) + 4 + h), d, f


def bath(w, c, u, f, k, hue, n, sunk=False):
    s = np.cross(u, f)

    def q(x, y, z=0.0):
        return c + (f * x + u * y + s * z) * k
    M = 14
    w.part = "tub"
    for m in range(M):
        a = math.tau * (m + 0.5) / M
        ca, sa = math.cos(a), math.sin(a)
        r = (abs(ca) ** 3 + abs(sa) ** 3) ** (-1 / 3)
        x, z = 46 * r * ca, 23 * r * sa
        v = W.unit(f * ca / 46 + s * sa / 23)
        L = 2 * math.pi * 36 / M
        hi = 6 if x < -20 else 0
        w.plate(q(x * 0.95, 13 + hi / 2, z * 0.95), W.unit(v - u * 0.22), W.unit(np.cross(u, v)), ((30 + hi) * k, 5 * k, L * k), W.BLUE if m % 7 else hue)
        w.part = "rim"
        w.plate(q(x * 1.03, 31 + hi, z * 1.03), u, W.unit(np.cross(u, v)), (9 * k, 5 * k, L * 0.95 * k), hue)
        w.part = "tub"
    w.plate(q(0, -1), u, f, (34 * k, 5 * k, 74 * k), W.BLUE)
    w.part = "claw"
    for x in (-1, 1):
        for z in (-1, 1):
            w.plate(q(31 * x, -9, 17 * z), W.unit(f * x), u, (9 * k, 9 * k, 12 * k), C)
    w.part = "tap"
    for z in (-1, 1):
        w.plate(q(44, 42, 7 * z), u, f, (6 * k, 14 * k, 6 * k), C)
    w.plate(q(38, 50), u, f, (8 * k, 6 * k, 22 * k), C)
    w.part = "motor"
    w.plate(q(-60, 34), u, f, (22 * k, 24 * k, 20 * k), B if hue != B else A)
    w.plate(q(-62, 6), f, u, (8 * k, 7 * k, 32 * k), W.BLUE)
    arms = ((0.6, 1.2), (2.6, 2.6), (1.4, 0.5), (0.4, 2.7))[n % 4]
    person(w, q(-14, -20), u, f, hue, C if hue != C else W.BLUE, arms, 0.72 * k)
    if n % 4 == 2:                                                 # bailing
        w.part = "bucket"
        hoop(w, q(12, 44, 34), W.unit(s + u * 0.4), f, 8 * k, 7, 13 * k, 4, (C,))
        for m in range(3):
            w.plate(q(12 + 3 * m, 46 - 8 * m * m * 0.6 + 4 * m, 50 + 13 * m), u, s, (9, 5, 13), A)
    if n % 5 == 1:                                                 # the fast ones have a sort of plank
        w.part = "plank"
        w.plate(q(92, 24), u, f, (20 * k, 5 * k, 82 * k), C)
        w.plate(q(140, 26), W.unit(u + f * 0.5), f, (16 * k, 5 * k, 14 * k), C)
    if n % 3 == 0:
        w.part = "flag"
        stick(w, q(-40, 36, 18), q(-44, 104, 18), 4 * k, 4 * k, W.BLUE)
        w.plate(q(-58, 94, 18), s, f, (20 * k, 3 * k, 26 * k), hue)
    w.part = "wake"
    if not sunk:
        for g in (-1, 1):
            for m in range(3):
                w.plate(c - f * (74 + 34 * m) * k + s * g * (20 + 13 * m) * k + u * 3, u, W.unit(f - s * g * 0.38), (13, 8, 31 * k), W.BLUE)


def race(w):
    n = 0
    for i in range(8):
        for j in range(5):
            t = -0.52 + 0.215 * i + 0.09 * (j % 2)
            z = 142 * (j - 2) + 24 * math.sin(2.3 * i + j)
            if t > 0.86 and j in (0, 4):
                continue
            n += 1
            c, d, f = at_(t, z, 6)
            s = np.cross(d, f)
            turn = 0.16 * math.sin(3 * n)
            u = d
            hue = (B, C, B, A)[n % 4]
            if n % 9 == 4:                                         # round in circles
                turn = 2.2
            if n % 13 == 6:                                        # still sitting up straight, and saluting
                u = W.unit(d - f * 0.55)
                c = c - d * 10
            v = W.unit(f * math.cos(turn) + s * math.sin(turn))
            v = W.unit(v - u * (v @ u))
            bath(w, c + d * 8, u, v, 1.42, hue, n, n % 13 == 6)


def tapgate(w):
    """the finish is under this"""
    c, d, f = at_(1.02, 0)
    s = np.cross(d, f)
    X_ = 250.0
    w.part = "gate"
    for m in range(5):
        hoop(w, c + s * X_ + d * (26 + 50 * m), d, f, 34, 10, 47, 11, (C, C, W.BLUE) if m % 2 else (C,), off=0.5 * (m % 2))
    for m in range(9):                                             # over, and down
        a = math.pi * (m + 0.5) / 9
        o = c + d * 262 + s * (X_ - 118 + 118 * math.cos(a)) + d * 104 * math.sin(a)
        v = W.unit(-s * math.sin(a) * 118 + d * math.cos(a) * 104)
        hoop(w, o, v, f, 34, 10, 38, 11, (C,) if m % 3 else (C, W.BLUE), off=0.5 * (m % 2))
    hoop(w, c + d * 236 + s * (X_ - 236), d, f, 42, 11, 30, 11, (C, W.BLUE))
    w.part = "handle"
    o = c + s * (X_ + 6) + d * 330
    w.plate(o - d * 16, f, d, (20, 20, 44), W.BLUE)
    for m in range(4):
        a = math.tau * m / 4 + 0.4
        v = f * math.cos(a) + s * math.sin(a)
        w.plate(o + d * 16 + v * 34, d, v, (18, 16, 46), B)
        w.plate(o + d * 16 + v * 66, d, v, (25, 25, 17), B)
    w.part = "drop"
    for m, r in enumerate((13, 19, 21, 14)):
        hoop(w, c + s * (X_ - 236) + d * (176 - 17 * m), d, f, r, 8, 15, 6, (A,), tilt=(0.7, 0.3, -0.2, -0.8)[m])
    w.part = "chain"
    for m in range(9):                                             # the winner gets it
        a = c - s * (22 + 20 * m) + d * (150 - 54 * math.sin(math.pi * m / 9) + 9 * m)
        hoop(w, a, W.unit(f if m % 2 else d + f * 0.2), s, 8, 6, 5, 4, (C,))
    w.part = "plug"
    o = c - s * 220 + d * 96
    for m in range(2):
        hoop(w, o + d * (12 - 24 * m), d, f, 46 - 13 * m, 12, 21, 13, (C,), tilt=0.12)
    w.plate(o + d * 24, d, f, (58, 6, 58), C)
    w.plate(o - d * 44, f, d, (22, 22, 66), W.BLUE)


def beach(w):
    n = 0
    for i in range(3):
        for j in range(15):
            c, d, f = at_(-0.80 - 0.10 * i, 56 * (j - 7) + 14 * (i % 2))
            n += 1
            person(w, c, d, f, (B, W.BLUE, A, C)[(i * 3 + j) % 4], (C, B, W.BLUE)[n % 3], ((2.6, 2.6), (0.4, 2.6), (0.5, 0.5))[n % 3], 0.85)
    c, d, f = at_(-0.70, -150)                                     # the mayor, with a towel
    s = np.cross(d, f)
    w.part = "stand"
    for g in (-1, 1):
        for x in (-1, 1):
            stick(w, c + f * 32 * x + s * 32 * g, c + f * 22 * x + s * 22 * g + d * 116, 8, 8, W.BLUE)
    w.plate(c + d * 121, d, f, (62, 7, 62), C)
    person(w, c + d * 126, d, f, B, C, (0.6, 2.6), 1.1)
    w.part = "towel"
    for m in range(3):
        w.plate(c + d * (238 - 30 * m) + s * (34 + 5 * m) + f * 5 * (-1) ** m, s, d, (52, 4, 28), A if m % 2 else W.BLUE)
    w.part = "hut"
    for j in range(9):
        c, d, f = at_(-1.22, 82 * (j - 4))
        s = np.cross(d, f)
        hue = (A, B, C)[j % 3]
        for m in range(3):
            w.plate(c + d * 40 + f * 27 + s * 17 * (m - 1), f, d, (15.5, 7, 78), hue if m != 1 else W.BLUE)
        for g in (-1, 1):
            w.plate(c + d * 40 + s * 28 * g, s, d, (48, 6, 78), hue)
            w.plate(c + d * 94 + s * 16 * g, W.unit(d + s * g * 0.9), f, (45, 6, 64), C if hue != C else B)


def city(w):
    def clear(d, x, z):
        return d @ F > -0.93 and not (d @ UP < -0.45 and d @ F < 0.30)

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, B, W.BLUE)[k % 3], (C, B, C)[k % 3], 1.2, 1 + k % 2, A)
    spread(w, 126, clear, put)
    w.part = "buoy"
    for m in range(16):
        t = -0.5 + 1.5 * (m // 2) / 7
        c, d, f = at_(t, 330 * (1 if m % 2 else -1))
        hoop(w, c + d * 12, d, f, 22, 9, 22, 7, (C, W.BLUE))
        w.plate(c + d * 50, f, d, (9, 9, 52), W.BLUE)
        w.plate(c + d * 84, np.cross(d, f), d, (26, 5, 16), C)

    def paint(d, i, h):
        if d @ UP < -0.45 and d @ F < 0.30:
            return ("land", B if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        if d @ F < -0.60:
            return ("sand", C if (i + h) % 4 else W.BLUE, False, 0)
        return ("sea", A if (i + h) % 5 else W.BLUE, (i + h) % 4 == 0, 16)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(8 * lat) > -0.4 else (B, 0))


def build(w):
    race(w)
    tapgate(w)
    beach(w)
    city(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    race(w)
    tapgate(w)
    beach(w)
    city(w)
    core(w)
    air.fill(w, "shell", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="duck")
    land.first(w, "bucket", "tap", "flag", "motor", "plank", "claw", "rim", "hat", "arm", "man", "tub", "wake", "drop", "chain", "plug", "handle", "gate", "towel", "stand", "hut", "buoy", "window", "house", "wall", "roof", "sand", "sea", "land", "core", "core")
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
    "whole": look(F * 420 - S * 760 + UP * 1080, UP * 480 + F * 120, 104, UP),
    "start": look(at_(-0.98, -60, 250)[0], at_(-0.20, 20, 40)[0], 104, at_(-0.7, 0)[1]),
    "among": look(at_(-0.36, 60, 130)[0], at_(0.25, 0, 40)[0], 106, at_(-0.1, 0)[1]),
    "tap": look(at_(0.46, -70, 150)[0], at_(1.02, 0, 200)[0], 106, at_(0.6, 0)[1]),
    "back": look(at_(1.28, 60, 240)[0], at_(0.40, 0, 60)[0], 106, at_(1.0, 0)[1]),
    "far": look(S * 820 + F * 520 + UP * 860, UP * 420 + F * 160, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Steam", "cytoplasm": ("Puddle", "even"), "sky": "Leavingtown"}
FLORA = [
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Salvinia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jacana", "Space", 4), ("Mudskipper", "Charge", 4), ("Apalone", "Time", 4), ("Crocodile", "Mass", 1), ("Pike", "Charge", 2))]
HIVES = []
