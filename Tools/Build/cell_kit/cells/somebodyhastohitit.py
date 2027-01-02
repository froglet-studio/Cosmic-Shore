"""A weather station chained to the very top of a mountain, with ice growing sideways on everything, and one man outside with a hammer.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "somebodyhastohitit"
SEED = 4491
NAME = "Somebody Has to Go Out and Hit It"
DESCRIPTION = "The ice up here does not hang down. It grows out sideways, into the wind, in feathers as long as your arm, and by the hour it has eaten the railings, the ladder and the thing that measures the wind. So once an hour, day and night, somebody puts on everything they own, clips on to the chain and goes out and hits it. Then they read the number and come back in and write it down. The house has got chains right over the roof to stop it leaving. There are four of them, and a cat, and a drawer full of jokes that have all been used. The highest number is written over the stove."
ORIGIN = {
    "maker": "the wind, all night",
    "today": "a hammer, four chains and a small hot stove",
    "needs": "four people and a cat",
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


def cone(d):
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    return a


def rise(d):
    a = cone(d)
    q = math.atan2(d @ S, d @ F)
    top = 236 * (1 - smooth(0.17, 1.02, a))
    ridge = 34 * (0.5 + 0.5 * math.cos(5 * q + 0.6)) * smooth(0.18, 0.40, a) * (1 - smooth(0.75, 1.15, a))
    return R + 10 + top + ridge


HT = R + 246.0                                                    # the very top


def T(x, y, z):
    """up here"""
    return UP * (HT + y) + F * x + S * z


WIND = W.unit(F * 0.96 + S * 0.28)                                # where it comes from


def rime(w, c, n, k):
    """it grows out sideways, into the wind, in feathers"""
    w.part = "rime"
    s = np.cross(UP, WIND)
    for m in range(n):
        a = c + UP * 25 * k * (m - (n - 1) / 2) + WIND * 9
        L = (34 + 15 * ((m * 7) % 3)) * k
        v = W.unit(WIND + UP * 0.18 + s * 0.22 * (-1) ** m)
        w.plate(a + v * (L / 2 + 5), W.unit(np.cross(v, s)), v, (13 * k, 5, L), W.BLUE)
        for g in (-1, 1):
            e = W.unit(v + s * 0.9 * g)
            w.plate(a + v * L * 0.62 + e * 21 * k, W.unit(np.cross(v, s)), e, (8 * k, 4, 21 * k), A)


def hut(w):
    w.part = "hut"
    for m in range(5):
        for g in (-1, 1):
            if m == 2 and g > 0:
                w.part = "hutdoor"
                w.plate(T(52 * g, 44, 0), F * g, UP, (40, 7, 84), C)
                w.part = "hut"
                continue
            w.plate(T(52 * g, 40, 46 * (m - 2)), F * g, UP, (44, 9, 78), B if m % 2 else W.BLUE)
            if m in (1, 3):
                w.part = "lit"
                w.plate(T(59 * g, 46, 46 * (m - 2)), F * g, UP, (26, 5, 30), C)
                w.part = "hut"
    for g in (-1, 1):
        for m in range(2):
            w.plate(T(26 * (2 * m - 1), 40, 116 * g), S * g, UP, (50, 9, 78), B)
        for m in range(5):
            w.plate(T(30 * g, 98, 48 * (m - 2)), W.unit(UP + F * g * 0.7), S, (72, 8, 46), C)
    w.part = "chain"                                              # to stop it leaving
    for m in range(4):
        z = 66 * (m - 1.5)
        pts = [T(-152, -14, z), T(-62, 78, z), T(0, 132, z), T(62, 78, z), T(152, -14, z)]
        for a, b in zip(pts, pts[1:]):
            n = max(2, int(float(np.linalg.norm(b - a)) / 19))
            for i in range(n):
                p, v = a + (b - a) * (i + 0.5) / n, W.unit(b - a)
                w.plate(p, S if i % 2 else W.unit(np.cross(S, v)), v, (11, 5, float(np.linalg.norm(b - a)) / n * 0.92), A)
    w.part = "stovepipe"
    w.plate(T(-34, 142, 44), F, UP, (13, 13, 50), B)
    for m in range(5):                                            # sideways
        r = 10 + 4 * m
        hoop(w, T(-50, 172 + 5 * m, 44) - WIND * 34 * m, WIND, UP, r, max(6, int(r / 3)), 30, 5, (W.BLUE,), tilt=-0.12)
    for z in (-92, 0, 92):
        rime(w, T(60, 104, z), 2, 1.1)


def mast(w):
    w.part = "mast"
    c = T(-20, 0, -196)
    for gx in (-1, 1):
        for gz in (-1, 1):
            for m in range(5):
                w.plate(c + F * 17 * gx + S * 17 * gz + UP * (26 + 50 * m), F, UP, (8, 8, 48), C)
    for m in range(9):
        y = 14 + 27 * m
        g = 1 if m % 2 else -1
        for v, t in ((F, S), (S, F)):
            for e in (-1, 1):
                stick(w, c + v * 17 * e + t * 13 * g + UP * (y - 12), c + v * 17 * e - t * 13 * g + UP * (y + 12), 5, 5, C)
    w.part = "cups"                                               # the thing that measures the wind
    o = c + UP * 292
    w.plate(o - UP * 18, F, UP, (9, 9, 46), W.BLUE)
    for m in range(4):
        a = math.tau * m / 4 + 0.3
        v = F * math.cos(a) + S * math.sin(a)
        stick(w, o + UP * 10 + v * 8, o + UP * 10 + v * 60, 6, 6, W.BLUE)
        hoop(w, o + UP * 10 + v * 76, np.cross(UP, v), UP, 15, 8, 15, 5, (C,), tilt=0.7)
    for m in range(5):
        rime(w, c + UP * (34 + 50 * m) + WIND * 24, 2, 0.95)
    # the man outside
    p = T(74, 0, -206)
    f = W.unit(-F * 0.95)
    k = 1.7
    person(w, p, W.unit(UP + WIND * 0.26), f, C, B, (0.9, 2.5), k)
    w.part = "hammer"
    s = np.cross(UP, f)
    h = p + UP * 150 * k * 0.97 + WIND * 30 + s * 30 * k
    stick(w, h - UP * 8, h + UP * 50 - f * 34, 7, 7, W.BLUE)
    w.plate(h + UP * 56 - f * 38, W.unit(UP * 0.6 - f), W.unit(f + UP * 0.6), (21, 21, 42), B)
    w.part = "chain"                                              # clipped on
    a, b = p + UP * 86, T(58, 40, -112)
    for i in range(7):
        w.plate(a + (b - a) * (i + 0.5) / 7 - UP * 22 * math.sin(math.pi * (i + 0.5) / 7), S if i % 2 else UP, W.unit(b - a), (9, 4, 15), A)


def rails(w):
    for m in range(26):                                           # the railing, that it has eaten
        a = math.tau * m / 26
        d = W.unit(UP + (F * math.cos(a) + S * math.sin(a)) * 0.345)
        c = d * (rise(d) + 2)
        w.part = "railing"
        w.plate(c + UP * 26, F * math.cos(a) + S * math.sin(a), UP, (7, 7, 50), C)
        w.plate(c + UP * 52, UP, np.cross(UP, F * math.cos(a) + S * math.sin(a)), (7, 6, 54), C)
        rime(w, c + UP * 38, 2 if m % 2 else 3, 0.8)
    w.part = "screen"                                             # the box with the thermometer in it
    c = T(70, 0, 184)
    for g in (-1, 1):
        stick(w, c + S * 18 * g, c + S * 18 * g + UP * 50, 6, 6, W.BLUE)
    for m in range(4):
        for v, t in ((F, S), (S, F)):
            for e in (-1, 1):
                w.plate(c + UP * (58 + 12 * m) + v * 23 * e, W.unit(v * e + UP * 0.6), t, (13, 4, 42), W.BLUE)
    w.plate(c + UP * 108, UP, F, (56, 6, 56), B)
    person(w, T(118, -2, 176), UP, W.unit(-F), A, C, (0.7, 1.4), 1.2)      # and that one has got to write it down


def path(w):
    w.part = "stair"
    for m in range(44):                                           # there is a way up. it goes round
        a = 0.30 + 1.0 * m / 44
        q = 2.6 + 6.0 * m / 44
        d = W.unit(UP * math.cos(a) + (F * math.cos(q) + S * math.sin(q)) * math.sin(a))
        t = turned(d, np.cross(d, UP))
        w.plate(d * (rise(d) + 13), d, W.unit(np.cross(d, t)), (24, 8, 58), C if m % 2 else B)
    w.part = "cairn"
    for m in range(9):
        a = 0.36 + 0.09 * m
        q = 3.2 + 5.2 * m / 9
        d = W.unit(UP * math.cos(a) + (F * math.cos(q) + S * math.sin(q)) * math.sin(a))
        f = turned(d, F)
        for i in range(4):
            w.plate(d * (rise(d) + 16 + 15 * i) + np.cross(d, f) * 58, d, f, (38 - 8 * i, 14, 36 - 8 * i), B)
        for i in range(2):
            v = W.unit(WIND - d * (WIND @ d))
            w.plate(d * (rise(d) + 32 + 20 * i) + np.cross(d, f) * 58 + v * 36, d, v, (12, 6, 40), W.BLUE)


def city(w):
    def clear(d, x, z):
        return cone(d) < 1.12

    def put(k, d, x, z):
        c = d * (rise(d) + 4)
        f = turned(d, UP)
        if k % 3:
            w.part = "tree"
            w.plate(c + d * 24, f, d, (13, 13, 46), C)
            for m in range(4):
                hoop(w, c + d * (52 + 28 * m), d, f, (40, 32, 22, 11)[m], (9, 7, 6, 5)[m], 30, 9, (A, A, A, W.BLUE), tilt=0.6, off=0.5 * (m % 2))
        else:
            home(w, d, f, W.BLUE, (C, B)[k % 2], 1.2, 1 + k % 2, C)
    spread(w, 116, clear, put)

    def paint(d, i, h):
        a = cone(d)
        if a < 0.36:
            return ("snow", W.BLUE, False, 0)
        if a < 1.0:
            return ("rock", (B if (i * 2 + h) % 5 else A) if a > 0.52 else (W.BLUE if (i + h) % 3 else B), (i + h) % 4 == 0, 0)
        return ("land", (C if d @ F > 0 else A) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 64, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(9 * lat) > -0.4 else (A, 0))


def build(w):
    mast(w)
    hut(w)
    rails(w)
    path(w)
    city(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    mast(w)
    hut(w)
    rails(w)
    path(w)
    city(w)
    core(w)
    air.fill(w, "ladder", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="flake")
    land.first(w, "hat", "arm", "man", "hammer", "cups", "chain", "lit", "hutdoor", "stovepipe", "hut", "railing", "screen", "mast", "rime", "stair", "cairn", "tree", "window", "house", "wall", "roof", "snow", "rock", "land", "core", "core")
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
    "whole": look(F * 780 + S * 560 + UP * 1040, UP * 640, 104, UP),
    "hammer": look(T(230, 150, -110), T(-10, 130, -200), 104, UP),
    "hut": look(T(250, 110, 150), T(-20, 60, -10), 104, UP),
    "under": look(T(-140, 40, -250), T(60, 150, -120), 108, UP),
    "up": look(W.unit(UP + F * 0.95 - S * 0.5) * 720, UP * (HT + 60), 104, UP),
    "far": look(-F * 820 - S * 520 + UP * 960, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Longspoon", "cytoplasm": ("Freshpowder", "streams"), "sky": "Backwards"}
FLORA = [
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "MossCampion", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("YetiCrab", "Charge", 4), ("Hobby", "Time", 3), ("Tapejara", "Space", 2), ("Quetzalcoatlus", "Mass", 2))]
HIVES = []
