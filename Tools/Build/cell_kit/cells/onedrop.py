"""a desert that has found a drop of water and is all standing round it
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onedrop"
SEED = 4779
NAME = "Do Not Anybody Breathe On It"
DESCRIPTION = "The desert has found a drop of water. It is the only one it has ever had. All of the dunes have come from miles away and are standing round it on tiptoe. The oldest has got a hand cupped round it. Do not anybody breathe on it, it says. A camel has gone very quiet at the back."
ORIGIN = {
    "maker": "a desert, which had been good all year",
    "today": "one drop of water, and a cupped hand",
    "needs": "everybody to hold their breath",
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


def P(x, y, z):
    return UP * (R + 14 + z) + F * x + S * y


def drop(w):
    for h in range(3):                                            # a saucer of sand, patted flat
        r = 112 - 22 * h
        w.part = "saucer"
        hoop(w, P(0, 0, 9 + 14 * h), UP, F, r, round(math.tau * r / 40), 25, 13, (C, W.BLUE) if h % 2 else (C,), tilt=0.95)
    n = 11
    for i in range(n):                                            # the only one it has ever had
        q = (i + 0.5) / n
        a = math.pi * q
        r = 84 * math.sin(a) * (1 if q < 0.5 else (1 - (q - 0.5) * 0.9))
        z = 126 - 84 * math.cos(a) + 92 * max(0, q - 0.5) ** 2 * 4
        a1 = math.pi * (q + 0.02)
        w.part = "drop"
        hoop(w, P(0, 0, z), UP, F, max(4, r), max(4, round(math.tau * max(r, 6) / 30)), 26, 11, (A, A, W.BLUE) if i % 2 else (A,), tilt=(q - 0.5) * 2.2)
    for k in range(5):                                            # the light on it
        w.part = "shine"
        a = 0.5 + 0.2 * k
        w.plate(P(82 * math.cos(a - 0.9), 88 * math.sin(a - 0.9) + 0, 150 + 12 * k), W.unit(F * math.cos(a - 0.9) + S * math.sin(a - 0.9)), UP, (14, 9, 20), W.BLUE)


def dune(w, a, dist, tall, hue, hue2, wide):
    """on tiptoe, leaning in"""
    d = W.unit(UP * math.cos(dist / R) + (F * math.cos(a) + S * math.sin(a)) * math.sin(dist / R))
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (R + 14)
    for e in (-1, 1):                                             # toes
        w.part = "toe"
        w.plate(c + s * wide * 0.42 * e + f * 24 + d * 9, W.unit(d + f * 0.2), f, (34, 14, 46), hue2)
        w.plate(c + s * wide * 0.42 * e + d * 34, f, d, (25, 25, 42), hue)
    m = 8 if wide > 70 else 5
    for h in range(m):
        q = (h + 0.5) / m
        r = wide * (1 - q) ** 0.72 + 9
        z = 62 + (tall - 62) * q
        lean = 0.42 * tall * q * q
        w.part = "dune"
        n = max(6, round(math.tau * r / 54))
        for i in range(n):
            b = math.tau * (i + 0.5 * (h % 2)) / n
            o = f * math.cos(b) * 0.72 + s * math.sin(b)
            v = W.unit(d + f * 0.84 * q - W.unit(o) * (0.35 + 0.5 * q))
            nn = W.unit(o - v * (o @ v))
            w.plate(c + d * z + f * lean + o * r, nn, v, (math.tau * r / n * 0.92, 13, (tall - 62) / m * 1.05), hue if (i + 2 * h) % 5 else W.BLUE)
    q = 0.60                                                      # looking at nothing else
    r = wide * (1 - q) ** 0.72 + 9
    e0 = c + d * (62 + (tall - 62) * q) + f * (0.42 * tall * q * q + r * 0.72 + 13)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(e0 + s * 21 * e, W.unit(f - d * 0.2), d, (28, 11, 32), W.BLUE)
        w.plate(e0 + s * 19 * e + f * 9 - d * 7, W.unit(f - d * 0.2), d, (13, 10, 15), hue2)
        w.plate(e0 + s * 23 * e + d * 28, f, W.unit(s * e - d * 0.35), (9, 12, 30), hue2)
    w.plate(e0 - d * 36 + f * 8, W.unit(f - d * 0.2), d, (13, 11, 15), hue2)
    return c, d, f, s


def desert(w):
    for k in range(9):
        a = math.tau * k / 9 + 0.35
        big = k == 4
        c, d, f, s = dune(w, a, 258 + 26 * (k % 2), 330 if big else (252, 290, 226)[k % 3], (C, B, C)[k % 3], (A, A, B)[k % 3], 118 if big else 94)
        if big:                                                   # the oldest, with a hand round it
            for e in (-1, 1):
                p = c + d * 168 + s * 88 * e + f * 40
                g = P(0, 0, 118) - f * 100 + s * 78 * e
                v = W.unit(g - p)
                L = float(np.linalg.norm(g - p))
                for i in range(4):
                    w.part = "arm"
                    hoop(w, p + v * L * (i + 0.5) / 4, v, d, 21 - 2 * i, 6, L / 4 * 0.95, 11, ((C, B, C)[k % 3], W.BLUE), tilt=0)
                for i in range(4):
                    w.part = "hand"
                    z = 68 + 32 * i
                    w.plate(P(0, 0, z) - f * (84 + 6 * abs(i - 1.5)) + s * 92 * e, W.unit(s * e - f * 0.6), W.unit(f + s * 0.35 * e), (27, 13, 58), (C, B, C)[k % 3])


def camel(w, c, d, f, hue, k=1.0):
    s = np.cross(d, f)
    w.part = "camel"
    hoop(w, c + d * 76 * k, f, d, 23 * k, 8, 88 * k, 13, (hue, hue, W.BLUE), tilt=0)
    for i in (-1, 1):
        w.plate(c + d * 108 * k + f * 20 * i * k, W.unit(f * 0.4 * i + d), f, (24 * k, 24 * k, 30 * k), hue)
        for e in (-1, 1):
            w.plate(c + d * 28 * k + f * 34 * i * k + s * 13 * e * k, f, d, (10 * k, 10 * k, 54 * k), hue)
    w.plate(c + d * 98 * k + f * 62 * k, W.unit(f - d * 0.6), W.unit(d + f * 0.6), (16 * k, 16 * k, 60 * k), hue)
    w.plate(c + d * 132 * k + f * 90 * k, d, f, (17 * k, 19 * k, 40 * k), hue)
    w.part = "eye"
    for e in (-1, 1):
        w.plate(c + d * 137 * k + f * 84 * k + s * 11 * e * k, s, d, (8, 6, 9), W.BLUE)


def rest(w):
    for k in range(7):                                            # gone very quiet
        c, d, f, s = at_(1.02 + 0.03 * (k % 2), 118 * (k - 3), 0)
        camel(w, c, d, W.unit(turned(d, UP)), (B, A, C)[k % 3], 1.15)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return d @ UP > 0.63 or abs(t - 1.03) < 0.20 and abs(y) < 430

    def put(k, d, x, z):                                          # still coming, a long way off
        a = math.atan2(d @ S, d @ F)
        dist = math.acos(max(-1.0, min(1.0, float(d @ UP)))) * R
        if k % 3 == 2:
            f = turned(d, UP + F * 0.2)
            c = d * rise(d)
            for h in range(3):                                    # a palm
                w.part = "palm"
                w.plate(c + d * (20 + 38 * h) + f * 5 * h * h, f, W.unit(d + f * 0.25 * h), (12, 12, 38), W.BLUE)
            for i in range(6):
                o = f * math.cos(math.tau * i / 6) + np.cross(d, f) * math.sin(math.tau * i / 6)
                w.plate(c + d * 124 + f * 24 + o * 27, W.unit(d + o * 0.5), W.unit(o - d * 0.5), (17, 7, 46), A)
            return
        dune(w, a, dist, 150 + 24 * (k % 4), (C, B)[k % 2], A, 62)
    spread(w, 208, clear, put)

    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, float(d @ UP)))) * R
        if q < 150:
            return ("near", B if (i + h) % 3 else W.BLUE, False, 0)
        v = math.sin(q / 26 + 2 * math.sin(3 * math.atan2(d @ S, d @ F)))
        return ("sand", (W.BLUE if v > 0.62 else C if q < 760 else A), (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if lat < 0.6 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    drop(w)
    desert(w)
    rest(w)
    core(w)
    air.fill(w, "camel", "road", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, 26, 6, second="cactus")
    land.first(w, "eye", "shine", "drop", "hand", "arm", "toe", "saucer", "camel", "dune", "palm", "near", "sand", "land", "core", "core")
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
    "whole": look(F * 820 + UP * 940 + S * 300, UP * 600, 106, UP),
    "drop": look(P(330, -60, 230), P(0, 0, 120), 106, UP),
    "between": look(at_(0.86, -170, 190)[0], P(0, 0, 130), 104, at_(0.5)[1]),
    "up": look(P(100, 150, 70), P(-160, -120, 230), 112, UP),
    "camels": look(at_(1.42, 60, 210)[0], at_(0.70, 0, 180)[0], 106, at_(1.1)[1]),
    "far": look(at_(-1.55, 60, 260)[0], P(0, 0, 160), 106, at_(-1.1)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Contours", "cytoplasm": ("Dig", "layers"), "sky": "Beacon"}
FLORA = [
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "CenturyPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DragonTree", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lycosa", "Mass", 4), ("Monitor", "Charge", 4), ("Watusi", "Time", 2), ("Solifuge", "Space", 4), ("Heloderma", "Space", 4))]
HIVES = []
