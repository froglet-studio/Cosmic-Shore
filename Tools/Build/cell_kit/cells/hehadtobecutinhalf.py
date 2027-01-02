"""The head of a stone king as high as a church, going down a wide river on a raft.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hehadtobecutinhalf"
SEED = 4529
NAME = "He Had to Be Sent in Two Halves"
DESCRIPTION = "The stone head of a king as high as a church going slowly down a wide brown river on a raft of logs, with forty rowing boats pulling in front, birds asleep in his ears and the other half of him coming along behind."
ORIGIN = {
    "maker": "a hill that used to have a king on it",
    "today": "two rafts, forty boats and one long song",
    "needs": "somewhere to put him",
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


def rise(d):
    if abs(d @ S) < 0.46:
        return R + 6 + 4 * math.sin(12 * math.atan2(d @ F, d @ UP) + 4 * (d @ S))
    return R + 26 + 14 * math.sin(5 * math.atan2(d @ F, d @ UP) + 2 * (d @ S > 0))


def raft(w, t0, n):
    w.part = "raft"
    for i in range(n):
        for h in range(5):
            c, u, f, s = at_(t0 + 0.052 * (i - (n - 1) / 2), -88 + 44 * h, 8)
            w.plate(c, u, s, (22, 18, 42), B if (i + h) % 4 else W.BLUE)


def king(w):
    """his head, and it is as high as a church"""
    raft(w, 0.0, 11)
    c, u, f, s = at_(0.0, 0, 22)
    k = 1.0
    w.part = "face"
    e = lambda x, y, z: c + (s * x + u * y + f * z) * k           # across, up, and out towards his nose
    for g in (-1, 1):
        w.plate(e(33 * g, 172, 101), W.unit(f + u * 0.1), s, (13, 12, 40), W.BLUE)            # his eyes
        w.plate(e(33 * g, 172, 106), f, s, (14, 11, 14), B)
        w.plate(e(35 * g, 194, 107), W.unit(f - u * 0.2), W.unit(s - u * 0.12 * g), (12, 18, 50), A)
        w.plate(e(18 * g, 92, 104), f, s, (13, 12, 34), A)                                        # he is smiling a bit
        w.plate(e(40 * g, 98, 97), f, W.unit(s * g + u * 0.5), (11, 12, 18), A)
        w.plate(e(17 * g, 77, 101), f, s, (13, 12, 30), A)
    for m in range(4):
        w.plate(e(0, 180 - 20 * m, 108 + 7 * m), W.unit(f + u * 0.3), u, (17 + 5 * m, 20, 21), C)
    w.part = "head"
    for j in range(9):
        y = 24 + 23 * j
        q = (0.60, 0.76, 0.88, 0.96, 1.0, 1.0, 0.99, 0.97, 0.94)[j]
        for i in range(18):
            a = math.tau * (i + 0.5 * (j % 2)) / 18
            x, z = 84 * q * math.sin(a), 94 * q * math.cos(a)
            nn = W.unit(s * math.sin(a) * 94 + f * math.cos(a) * 84)
            w.plate(e(x, y, z), nn, np.cross(u, nn), (22, 13, math.tau * 89 * q / 18 * 0.95), C)
    w.part = "ear"
    for g in (-1, 1):
        for m in range(4):
            w.plate(e(98 * g, 186 - 25 * m, -4 + 5 * (m % 2)), s, u, (32 - 6 * m, 14, 24), C)
        w.plate(e(104 * g, 206, 0), u, f, (17, 14, 24), B)        # somebody has moved in
        w.plate(e(104 * g, 214, 15), u, f, (10, 10, 11), W.BLUE)
    w.part = "crown"
    for j in range(6):
        r = (1.10, 1.06, 0.98, 0.88, 0.74, 0.54)[j]
        for i in range(16):
            a = math.tau * (i + 0.5 * (j % 2)) / 16
            nn = W.unit(s * math.sin(a) + f * math.cos(a) - u * 0.0)
            w.plate(e(88 * r * math.sin(a), 236 + 27 * j, 94 * r * math.cos(a)), W.unit(nn + u * (0.1 * j)), np.cross(u, nn), (25, 13, math.tau * 91 * r / 16 * 0.94), W.BLUE if j == 1 else A)
    w.plate(e(0, 402, 0), u, f, (52, 30, 52), W.BLUE)
    w.part = "beard"
    for m in range(4):
        w.plate(e(0, 28 - 10 * (m > 1), 92 + 15 * m), W.unit(f + u * 0.2), s, (30, 13, 50 - 6 * m), W.BLUE if m % 2 else A)


def rest(w):
    """and this is the other half, with his arms crossed"""
    t0 = -0.80
    raft(w, t0, 13)
    c, u, f, s = at_(t0, 0, 20)
    w.part = "chest"
    for j in range(7):
        q = (0.62, 0.68, 0.76, 0.86, 0.98, 1.06, 0.86)[j]
        for i in range(18):
            a = math.tau * (i + 0.5 * (j % 2)) / 18
            nn = W.unit(s * math.sin(a) * 62 + f * math.cos(a) * 112)
            w.plate(c + s * 112 * q * math.sin(a) + f * 60 * q * math.cos(a) + u * (16 + 29 * j), nn, np.cross(u, nn), (28, 13, math.tau * 90 * q / 18 * 0.92), C)
    w.part = "arm_"
    for g in (-1, 1):
        for m in range(3):
            w.plate(c + s * (128 - 2 * m) * g + f * (10 * m) + u * (184 - 34 * m), s, W.unit(u - f * 0.3), (42, 34, 38), C)
        for m in range(4):
            w.plate(c + s * (104 - 42 * m) * g + f * (82 + 8 * (g > 0)) + u * (88 + 26 * m), f, W.unit(-s * g + u * 0.6), (30, 24, 46), C)
        w.plate(c - s * 66 * g + f * 96 + u * 202, f, W.unit(-s * g * 0.5 + u), (11, 11, 86), A)
        w.plate(c - s * 82 * g + f * 96 + u * 254, f, s, (24, 11, 34), A)
    w.part = "crown"
    for m in range(3):                                            # that is where he was cut
        w.plate(c + u * 214 + s * 42 * (m - 1), u, f, (40, 9, 66), W.BLUE)


def boats(w):
    n = 0
    for m in range(8):                                            # they are singing, and that is what does it
        for h in range(5):
            n += 1
            t = 0.50 + 0.155 * m
            z = (-150 + 75 * h) * (1 + 0.02 * m)
            c, u, f, s = at_(t + (0.05 if h % 2 else 0), z, 5)
            w.part = "boat"
            for i in range(5):
                x = i - 2
                w.plate(c + f * 17 * x + u * (2.6 * x * x), u, f, (26 - 6 * abs(x), 9, 16), (B, C)[(m + h) % 2])
            w.part = "rower"
            for e in (-1, 1):
                w.plate(c + f * 13 * e + u * 20, f, u, (15, 11, 24), (A, W.BLUE)[(m + h) % 2])
                w.plate(c + f * 13 * e + u * 40, f, u, (11, 11, 12), W.BLUE)
            for g in (-1, 1):
                v = W.unit(s * g - u * 0.35 - f * 0.4)
                w.plate(c + u * 22 + s * 14 * g + v * 22, np.cross(v, f), v, (4, 4, 38), W.BLUE)
    w.part = "rope"
    for g in (-1, 0, 1):
        for m in range(9):
            c, u, f, s = at_(0.24 + 0.034 * m, (60 + 9 * m) * g * 0.9, 30 - 1.5 * m)
            w.plate(c, u, W.unit(f + s * g * 0.45), (6, 6, 19), W.BLUE)


def banks(w):
    n = 0
    for g in (-1, 1):                                             # nobody has gone to work
        for m in range(34):
            t = -1.3 + 2.8 * m / 33
            c, u, f, s = at_(t, 262 * g + 8 * math.sin(3 * m), 0)
            c = u * (rise(u) + 5)
            n += 1
            person(w, c, u, W.unit(-s * g), (B, A, C)[n % 3], (C, W.BLUE)[n % 2], (0.5, 2.4) if n % 3 else (2.4, 2.4), 0.78)

    def clear(d, x, z):
        return abs(d @ S) < 0.62

    def put(k, d, x, z):
        f = turned(d, S * (-1 if d @ S > 0 else 1))
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        if k % 3 == 0:
            home(w, d, f, (C, W.BLUE)[k // 3 % 2], C if k // 3 % 2 else B, 1.3, 1, A)
            return
        w.part = "palm"
        for i in range(4):
            w.plate(c + d * (20 + 38 * i), f, d, (14, 14, 36), W.BLUE)
        for i in range(8):
            a = math.tau * i / 8
            v = f * math.cos(a) + s * math.sin(a)
            w.plate(c + d * 176 + v * 28, W.unit(d - v * 0.2), v, (17, 6, 42), B)
            w.plate(c + d * 162 + v * 62, W.unit(d + v * 0.8), W.unit(v - d * 0.8), (15, 5, 38), B)
    spread(w, 92, clear, put)

    def paint(d, i, h):
        if abs(d @ S) < 0.45:
            return ("river", A if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 8)
        return ("bank", (C if d @ S > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(lat) > 0.75 else (C, 0) if abs(lat) < 0.15 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    king(w)
    rest(w)
    boats(w)
    banks(w)
    core(w)
    air.fill(w, "parcel", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="lamp")
    land.first(w, "face", "beard", "ear", "rope", "rower", "hat", "arm", "man", "arm_", "crown", "head", "chest", "boat", "raft", "palm", "window", "house", "roof", "wall", "river", "bank", "core", "core")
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
    "whole": look(S * 660 + F * 420 + UP * 900, UP * 560, 104, UP),
    "face": look(at_(0.66, 40, 190)[0], at_(0.0, 0, 210)[0], 104, at_(0.3)[1]),
    "rowers": look(at_(1.76, 0, 120)[0], at_(0.9, 0, 70)[0], 106, at_(1.3)[1]),
    "ear": look(at_(0.22, 230, 250)[0], at_(0.0, 60, 190)[0], 104, at_(0.1)[1]),
    "half": look(at_(-0.30, 170, 250)[0], at_(-0.8, 0, 130)[0], 104, at_(-0.5)[1]),
    "far": look(-S * 680 - F * 560 + UP * 720, UP * 500, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Nextplease", "cytoplasm": ("Drop", "streams"), "sky": "Gondolas"}
FLORA = [
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Catfish", "Charge", 4), ("Shoebill", "Mass", 4), ("Betta", "Time", 4), ("Paddlefish", "Space", 4), ("Dytiscus", "Time", 4))]
HIVES = []
