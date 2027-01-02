"""A bride has got to the church, and her veil is still coming out of the front door at home.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stillcomingoutofthehouse"
SEED = 4516
NAME = "The Other End Has Not Left the House Yet"
DESCRIPTION = "A bride who has reached the church door on the hill, with a veil so long that it goes all the way back through the village, held up by eighty children, and out of the front door of her house."
ORIGIN = {
    "maker": "a quarter past eleven, at home",
    "today": "three miles of net and everybody's children",
    "needs": "the other end",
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
    z = d @ S
    if abs(z) < 0.26:
        return R + 10
    return R + 10 + 26 * smooth(0.26, 0.6, abs(z)) * (1 + 0.5 * math.sin(3 * math.atan2(d @ F, d @ UP) + 2 * (z > 0)))


END = math.tau - 1.75                                             # that is where the house is


def bend(t):
    return 40 * math.sin(2 * t) * smooth(0.1, 0.6, t) * smooth(0.0, 0.5, END - t)


def veil(w):
    w.part = "veil"
    n = 72
    for m in range(n):                                            # all of this is veil
        t = -(0.09 + (END - 0.05) * (m + 0.5) / n)
        q = smooth(0.0, 0.25, -t)
        for i in range(3):
            z = bend(-t) + (i - 1) * (20 + 26 * q)
            sag = 9 * abs(i - 1) + 5 * math.sin(m * 1.57 + i)
            p, u, f, s = at_(t, z, 44 + 36 * (1 - q) + sag)
            w.plate(p, W.unit(u - s * 0.2 * (i - 1)), f, (20 + 25 * q, 5, (R + 60) * END / n * 0.97), A if (m * 2 + i * 3) % 7 else W.BLUE)


def children(w):
    n = 0
    for m in range(42):
        t = -(0.42 + (END - 0.62) * m / 41)
        for g in (-1, 1):
            n += 1
            p, u, f, s = at_(t, bend(-t) + 92 * g, 0)
            person(w, p, u, W.unit(f - s * g * 0.5), (C, B, C, W.BLUE)[n % 4], (B, C, W.BLUE)[n % 3], (1.4, 1.4), 0.70)


def bride(w):
    p, u, f, s = at_(0.0, 0, 0)
    w.part = "dress"
    for m in range(5):
        hoop(w, p + u * (14 + 25 * m), u, f, 48 - 7.6 * m, 13 - 2 * m, 26, 8, (W.BLUE, W.BLUE, A), tilt=0.32, off=0.5 * (m % 2))
    w.part = "bride"
    w.plate(p + u * 146, f, u, (34, 24, 40), W.BLUE)
    w.plate(p + u * 186, f, u, (23, 23, 26), C)
    w.plate(p + u * 204 - f * 4, u, f, (31, 13, 31), B)
    for g in (-1, 1):
        w.plate(p + u * 136 + s * 24 * g + f * 12, s, W.unit(u - f * 0.5), (10, 10, 48), C)
    hoop(w, p + u * 118 + f * 34, f, u, 12, 7, 14, 9, (C, B))
    w.part = "father"                                             # he has been told not to look at his watch
    person(w, at_(0.02, 78, 0)[0], u, f, B, W.BLUE, (0.6, 1.5), 1.7)


def church(w):
    c, u, f, s = at_(0.46, 0, 0)
    w.part = "door"
    w.plate(c - f * 81 + u * 58, f, u, (58, 6, 104), B)
    w.part = "church"
    for g in (-1, 1):                                             # the tower
        for h in range(5):
            w.plate(c + s * 52 * g + u * (44 + 86 * h), s, f, (84, 12, 122), C if h != 4 else W.BLUE)
            w.plate(c + f * 66 * g + u * (44 + 86 * h), f, s, (84, 12, 92), C if h != 4 else W.BLUE)
    w.part = "bell_"
    for h in range(3):
        hoop(w, c - f * 84 + u * (278 + 0 * h), f, u, 12 + 13 * h, 7 + 4 * h, 6, 8, (B if h % 2 else W.BLUE,))
    w.part = "spire"
    for m in range(6):
        hoop(w, c + u * (446 + 35 * m), u, W.unit(f + s), 62 - 10 * m, 8, 36, 9, (B,), tilt=0.28)
    w.plate(c + u * 664, f, u, (8, 8, 46), W.BLUE)
    w.plate(c + u * 668, f, s, (8, 8, 30), W.BLUE)
    b, u, f, s = at_(0.94, 0, 0)                                  # and the rest of it, behind
    w.part = "nave"
    for g in (-1, 1):
        for x in range(4):
            q = b + f * (66 * (x - 1.5) - 14) + s * 74 * g
            w.plate(q + u * 66 + s * 7 * g, s, u, (26, 4, 84), B)
            w.plate(q + u * 70, s, f, (142, 9, 63), C)
        for x in range(3):
            w.plate(b + f * (88 * (x - 1) - 14) + s * 42 * g + u * 176, W.unit(u + s * g * 0.85), f, (112, 9, 87), B if x % 2 else W.BLUE)


def house(w):
    c, u, f, s = at_(-END - 0.14, 0, 0)                           # it is still coming out of there
    w.part = "home"
    for g in (-1, 1):
        w.plate(c + s * 92 * g + u * 64 + f * 40, f, u, (62, 10, 128), W.BLUE)
        w.plate(c + s * 92 * g + u * 74 + f * 47, f, u, (30, 5, 40), A)
        for h in (0, 1):
            w.plate(c + s * 126 * g + u * (48 + 96 * h) - f * 24, s, f, (94, 10, 118), C)
        w.plate(c + s * 58 * g + u * 160 + f * 40, f, s, (60, 10, 114), W.BLUE)
        w.plate(c + s * 58 * g + u * 160 + f * 47, f, u, (36, 5, 42), A)
        w.plate(c + s * 68 * g + u * 236 - f * 24, W.unit(u + s * g * 0.75), f, (164, 11, 150), B)
    w.part = "aunt"
    person(w, c + f * 84 + s * 96, u, f, B, C, (2.4, 0.5), 1.0)


def village(w):
    n = 0
    for m in range(25):
        t = 2.0 + (math.tau - 2.0 - 0.36) * m / 24
        for g in (-1, 1):
            n += 1
            if t > math.tau - 0.35:
                continue
            c, u, f, s = at_(t, 186 * g, 0)
            home(w, u, -s * g, (C, B, W.BLUE, C, B)[n % 5], (B, C, C, B, A)[n % 5], 1.24, 1 + n % 2, A)

    def clear(d, x, z):
        return abs(d @ S) < 0.55

    def put(k, d, x, z):
        f = turned(d, S)
        c = d * (rise(d) + 4)
        w.part = "olive"
        for m in range(3):
            hoop(w, c + d * (38 + 25 * m), d, f, (33, 38, 22)[m], (8, 9, 6)[m], 27, 9, (B, B, W.BLUE), tilt=(-0.4, 0, 0.6)[m], off=0.5 * (m % 2))
        w.plate(c + d * 14, f, d, (13, 13, 26), C)
    spread(w, 96, clear, put)

    def paint(d, i, h):
        if abs(d @ S) < 0.25:
            return ("street", W.BLUE if (i + h) % 4 else C, (i + h) % 4 == 0, 0)
        return ("hill", (C if d @ S > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(10 * lat) > 0.3 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bride(w)
    veil(w)
    children(w)
    church(w)
    house(w)
    village(w)
    core(w)
    air.fill(w, "flower", "flags", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="bell")
    land.first(w, "bride", "father", "aunt", "hat", "arm", "man", "dress", "veil", "door", "bell_", "window", "spire", "church", "nave", "home", "house", "roof", "wall", "olive", "street", "hill", "core", "core")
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
    "whole": look(S * 620 - F * 460 + UP * 960, UP * 560, 104, UP),
    "bride": look(at_(-0.36, 96, 190)[0], at_(0.12, 0, 150)[0], 106, at_(0)[1]),
    "along": look(at_(-1.5, 0, 200)[0], at_(-0.8, 20, 50)[0], 108, at_(-1.2)[1]),
    "home": look(at_(-END + 0.62, 20, 190)[0], at_(-END - 0.1, 0, 110)[0], 106, at_(-END)[1]),
    "over": look(at_(-0.7, 0, 520)[0], at_(-0.15, 0, 60)[0], 106, F),
    "far": look(-S * 660 + F * 620 + UP * 740, UP * 460, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Dollshouse", "cytoplasm": ("Petal", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Ginkgo", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Monstera", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Time", 4), ("Greyhound", "Space", 4), ("WeaverBird", "Charge", 4), ("Dachshund", "Mass", 4), ("Corgi", "Mass", 4))]
HIVES = []
