"""A beach on the first hot day, with every ice cream van in the county arriving at the same time and each one playing a tune.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "differentkeys"
SEED = 4504
NAME = "All Eleven of Them at Once, in Different Keys"
DESCRIPTION = "It is the first hot day, and they have all had the same idea. There is one road to the beach, and there are eleven vans on it, nose to tail, and every one has a cone as big as a tree on the roof and a tune coming out of it. It is not the same tune. Nobody will turn round, because then somebody else would get the good place by the steps. The children have stopped digging. They are standing perfectly still, all down the sand, with their faces turned the same way, like birds. One of them has just remembered where Dad put his trousers."
ORIGIN = {
    "maker": "the first hot day of the year",
    "today": "eleven vans, eleven tunes and one road",
    "needs": "somebody to turn round first",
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
    s = d @ S
    if s > 0.42:
        return R + 6 + 7 * math.sin(7 * (d @ F) + 5 * s)          # the sea
    if s < -0.35:
        return R + 24 + 26 * smooth(-0.35, -0.9, s) * (1 + 0.6 * math.sin(5 * (d @ F)))
    return R + 22


def at_(t, z=0.0, y=0.0):
    """t along the only road, z towards the sea, y up"""
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(z / R) + S * math.sin(z / R))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (rise(d) + 4 + y), d, f, np.cross(d, f)


def vans(w):
    for k in range(11):
        t = 1.28 - 0.262 * k
        c, u, f, s = at_(t, -40)
        hue = (B, C, A)[k % 3]
        o2 = (C, A, B)[k % 3]
        q = lambda x, y, z=0.0: c + f * x + u * y + s * z
        w.part = "van"
        for g in (-1, 1):
            for x in range(3):
                w.plate(q(-30 + 32 * x, 24, 27 * g), s, f, (32, 7, 30), hue)
                w.plate(q(-30 + 32 * x, 72, 27 * g), s, f, (16, 7, 30), hue)
                if x == 2 or g < 0:
                    w.plate(q(-30 + 32 * x, 52, 26 * g), s, f, (22, 5, 24), W.BLUE)
        w.plate(q(-46, 44), f, s, (70, 7, 46), hue)
        w.plate(q(52, 24), f, s, (32, 9, 46), hue)
        w.plate(q(50, 54), W.unit(f + u * 0.4), s, (28, 5, 44), W.BLUE)
        for x in range(3):
            w.plate(q(-30 + 32 * x, 83), u, f, (58, 6, 30), W.BLUE)
            w.plate(q(-30 + 32 * x, 7), u, f, (50, 6, 30), W.BLUE)
        for g in (-1, 1):
            w.plate(q(58, 26, 16 * g), f, u, (9, 6, 9), C if hue != C else A)
        w.part = "wheel"
        for x in (-26, 32):
            for g in (-1, 1):
                hoop(w, q(x, 2, 28 * g), s, f, 9, 7, 8, 7, (B if hue != B else W.BLUE,))
        w.part = "cone"                                           # a cone as big as a tree on the roof
        for m in range(4):
            hoop(w, q(0, 100 + 24 * m), u, f, 9 + 8 * m, 6 + m, 24, 6, (C, W.BLUE) if hue != C else (B, W.BLUE), tilt=-0.32, off=0.5 * (m % 2))
        w.part = "scoop"
        for m in range(4):
            hoop(w, q(0, 194 + 17 * m), u, f, (40, 36, 25, 11)[m], (11, 10, 8, 5)[m], 19, 10, (o2 if o2 != C else W.BLUE,), tilt=(0.1, 0.45, 0.85, 1.1)[m], off=0.5 * (m % 2))
        w.plate(q(14, 250, 8), f, W.unit(u + s * 0.4), (13, 13, 58), C)
        w.part = "tune"                                           # and it is not the same tune
        for m in range(5):
            a = 0.9 * m + k
            p = q(-20 + 14 * math.sin(a), 290 + 44 * m, 50 * math.cos(a) * (0.6 + 0.15 * m))
            w.plate(p, f, W.unit(s + u * 0.3), (15, 8, 21), hue)
            w.plate(p + s * 10 + u * 22, f, u, (5, 5, 40), hue)
            if m % 2:
                w.plate(p + s * 28 + u * 8, f, W.unit(s + u * 0.3), (15, 8, 21), hue)
                w.plate(p + s * 38 + u * 30, f, u, (5, 5, 40), hue)
                w.plate(p + s * 24 + u * 46, f, s, (9, 5, 34), hue)
        w.part = "seller"
        w.plate(q(-14, 44, 8), s, u, (22, 14, 30), W.BLUE)
        w.plate(q(-14, 66, 8), s, u, (13, 13, 12), W.BLUE)
        w.plate(q(-14, 61, 40), W.unit(u + s * 0.4), f, (30, 4, 56), o2)


def children(w):
    for k in range(46):                                           # perfectly still, like birds
        t = 1.36 - 0.058 * k + 0.02 * math.sin(3 * k)
        z = 62 + 26 * (k % 4) + 9 * math.sin(2 * k)
        c, u, f, s = at_(t, z)
        look_ = W.unit(-s + f * 0.35 * math.sin(k))
        person(w, c, u, look_, (A, C, B)[k % 3], (C, W.BLUE, A, B)[k % 4], (0.35, 0.35) if k % 6 else (0.35, 2.6), 0.66 + 0.08 * (k % 3))
    for k in range(12):
        c, u, f, s = at_(1.30 - 0.24 * k, 148 + 26 * (k % 2))
        w.part = "parasol"
        w.plate(c + u * 42, f, u, (6, 6, 80), W.BLUE)
        hoop(w, c + u * 84, u, f, 27, 8, 32, 6, ((A, W.BLUE), (C, W.BLUE), (B, W.BLUE))[k % 3], tilt=1.05)
        w.part = "towel"
        w.plate(c + u * 2 + f * 40, u, s, (26, 4, 64), (C, B, A)[k % 3])
        w.plate(c + u * 10 + f * 40, u, s, (17, 12, 46), W.BLUE)
        if k % 3 == 1:                                            # the children have stopped digging
            w.part = "castle"
            for e in (-1, 1):
                for g in (-1, 1):
                    hoop(w, c - f * 46 + f * 19 * e + s * 19 * g + u * 14, u, f, 9, 6, 26, 6, (C,), tilt=0.15)
            w.plate(c - f * 46 + u * 20, u, f, (24, 38, 24), C)
            w.plate(c - f * 46 + u * 52, f, u, (4, 4, 28), W.BLUE)


def shore(w):
    w.part = "road"
    n = 60
    for m in range(n):
        t = math.tau * m / n
        for z in (-66, -40, -14):
            c, u, f, s = at_(t, z, -1)
            w.plate(c, u, f, (25, 6, (R + 22) * math.tau / n * 0.94), W.BLUE if z != -40 or m % 2 else B)
    w.part = "wave"
    for lay in range(3):
        for m in range(30):
            t = math.tau * (m + 0.5 * lay) / 30
            c, u, f, s = at_(t, 236 + 74 * lay + 9 * math.sin(3 * t + lay), 10)
            w.plate(c, W.unit(u - s * 0.8), f, (28, 8, 80 - 12 * lay), W.BLUE if lay == 0 else A)

    def clear(d, x, z):
        return d @ S > -0.26

    def put(k, d, x, z):
        home(w, d, turned(d, S), (W.BLUE, C, A)[k % 3], B, 1.3, 1 + k % 3, C)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        s = d @ S
        if s > 0.42:
            return ("sea", A if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 10)
        if s > -0.02:
            return ("sand", C if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", B if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 62, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(5 * q) * math.sin(4 * lat) > 0.2 else (W.BLUE, 0))


def build(w):
    vans(w)
    children(w)
    shore(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    vans(w)
    children(w)
    shore(w)
    core(w)
    air.fill(w, "cone", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="note")
    land.first(w, "hat", "arm", "man", "seller", "wheel", "scoop", "cone", "van", "tune", "parasol", "castle", "towel", "road", "wave", "window", "house", "wall", "roof", "sea", "sand", "land", "core", "core")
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
    "whole": look(S * 760 + F * 200 + UP * 860, UP * 560, 104, UP),
    "queue": look(at_(1.0, 60, 150)[0], at_(0.1, -30, 90)[0], 106, at_(0.6)[1]),
    "cones": look(at_(0.52, -36, 330)[0], at_(-0.3, -40, 150)[0], 108, at_(0.1)[1]),
    "beach": look(at_(-0.3, 230, 110)[0], at_(0.05, 0, 90)[0], 104, at_(-0.2)[1]),
    "tunes": look(at_(0.2, 150, 420)[0], at_(-0.2, -40, 330)[0], 104, UP),
    "far": look(S * 700 - F * 700 + UP * 640, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Onlysomuch", "cytoplasm": ("Tideline", "streams"), "sky": "Nurserywindow"}
FLORA = [
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "DragonTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Acacia", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Deathstalker", "Mass", 4), ("Harlequin", "Space", 4), ("Enhydra", "Time", 4), ("Heterocentrotus", "Charge", 4), ("Chiton", "Space", 4))]
HIVES = []
