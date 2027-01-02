"""A narrow old street with two hundred open umbrellas hanging on wires over it, all the way along, and not a cloud in the sky.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "noteventheshopkeepers"
SEED = 4514
NAME = "It Has Not Rained Here Since April"
DESCRIPTION = "A narrow old street with nearly two hundred open umbrellas hung on wires above it from roof to roof, so that people can shop in the shade underneath. Every one of them is a different height, and a waiter with a tray is the only person looking up."
ORIGIN = {
    "maker": "a street that gets the sun all day",
    "today": "two hundred umbrellas and a tall ladder",
    "needs": "one cloud, please",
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
    return R + 10


def band(t):
    """the umbrellas come in lengths of one colour"""
    return (A, C, B)[int((t % math.tau) / math.tau * 9) % 3]


def umbrella(w, p, u, f, r, hue, shut=False):
    s = np.cross(u, f)
    if not shut:
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            v = f * math.cos(a) + s * math.sin(a)
            w.plate(p + v * r * 0.76 - u * r * 0.14, W.unit(u + v * 0.42), v, (r * 0.42, 4, r * 0.46), hue if i % 4 else W.BLUE)
    if not shut:
        w.plate(p + u * r * 0.05, u, f, (r * 0.72, 4, r * 0.72), hue)
    w.plate(p + u * r * 0.27, f, u, (6, 6, 15), W.BLUE)
    w.plate(p - u * r * 0.52, f, u, (4, 4, r * 0.72), W.BLUE)
    w.plate(p - u * r * 0.92 + f * 6, u, f, (4, 6, 17), hue)


N = 46


def over(w):
    k = 0
    for m in range(N):                                            # all the way along, and all the way round
        t = math.tau * m / N
        w.part = "umbrella"
        for i in range(4):
            z = -114 + 76 * i + (19 if m % 2 else -19)
            k += 1
            p, u, f, s = at_(t, z, 232 + 26 * math.sin(2.4 * k) + 10 * math.cos(z * 0.03))
            tip = W.unit(u + f * 0.16 * math.sin(1.7 * k) + s * 0.16 * math.cos(2.9 * k))
            umbrella(w, p, tip, W.unit(f - tip * (f @ tip)), 41, band(t))
        if m % 2 == 0:
            w.part = "wire"
            for i in range(4):
                z = -114 + 76 * i
                p, u, f, s = at_(t + math.pi / N, z, 262 - 0.0011 * (160 * 160 - z * z))
                w.plate(p, u, W.unit(s + u * 0.0022 * -z * -1), (4, 4, 70), W.BLUE)


def street(w):
    n = 0
    for m in range(30):                                           # tall thin houses with a shop in the bottom of each
        t = math.tau * (m + 0.5) / 30
        for g in (-1, 1):
            n += 1
            hue = (B, C, A, W.BLUE, C, A, B)[(m * 2 + (g > 0) * 3) % 7]
            c, u, f, s = at_(t, 206 * g, 0)
            v = -s * g
            L = (R + 10) * math.tau / 30 * 0.94
            hi = 3 + (m * 7 + g) % 2
            w.part = "window"
            for h in range(1, hi):
                for e in (-1, 0, 1):
                    w.plate(c + v * 6 + u * (34 + 78 * h) + f * L * 0.29 * e, v, u, (15, 5, 38), W.BLUE if hue != W.BLUE else A)
            w.part = "shop"
            w.plate(c + v * 6 + u * 36 - f * L * 0.2, v, u, (40, 5, 46), W.BLUE if hue != W.BLUE else C)
            w.plate(c + v * 6 + u * 32 + f * L * 0.3, v, u, (22, 5, 60), C if hue != C else B)
            for e in range(4):
                w.plate(c + v * 24 + u * 74 + f * L * 0.24 * (e - 1.5), W.unit(u + v * 0.5), v, (L * 0.225, 5, 44), hue if e % 2 else W.BLUE)
            w.part = "house"
            for h in range(hi):
                w.plate(c + u * (36 + 78 * h), v, f, (76, 9, L), hue)
                for e in (-1, 1):
                    w.plate(c - v * 30 + u * (36 + 78 * h) + f * L * 0.47 * e, f, v, (76, 8, 50), hue)
            w.part = "roof"
            w.plate(c - v * 26 + u * (78 * hi + 14), W.unit(u + v * 0.5), f, (72, 9, L * 1.02), C if hue != C else B)


def shoppers(w):
    n = 0
    for m in range(84):                                           # and not one of them is wet
        t = math.tau * m / 84
        z = 96 * math.sin(2.4 * m)
        c, u, f, s = at_(t, z, 0)
        n += 1
        v = W.unit(f * (1 if z > 0 else -1) + s * 0.3 * math.sin(m))
        person(w, c, u, v, (B, A, W.BLUE, C)[n % 4], (C, W.BLUE, B)[n % 3], (0.5, 1.2) if n % 3 else (0.4, 0.5), 0.72)
        if n % 3 == 0:
            w.part = "bag"
            w.plate(c + u * 14 + np.cross(u, v) * 23, v, u, (18, 9, 22), C)
    for m in range(16):                                           # somewhere to sit
        t = math.tau * (m + 0.4) / 16
        c, u, f, s = at_(t, (-30, 34)[m % 2], 0)
        w.part = "table"
        w.plate(c + u * 38, u, f, (40, 6, 40), W.BLUE)
        w.plate(c + u * 18, f, u, (6, 6, 32), B)
        for e in (-1, 1):
            w.plate(c + f * 36 * e + u * 20, u, f, (20, 5, 20), C)
            w.plate(c + f * 47 * e + u * 36, f, u, (20, 5, 28), C)
    c, u, f, s = at_(0.10, 0, 0)                                  # the waiter is the only one looking up
    person(w, c, W.unit(u - f * 0.14), f, W.BLUE, B, (2.4, 0.5), 1.35)
    w.part = "bag"
    w.plate(c + u * 142 + s * 32, u, f, (52, 5, 52), C)
    for e in (-1, 1):
        w.plate(c + u * 156 + s * 32 + f * 12 * e, f, u, (11, 11, 21), A)


def country(w):
    def clear(d, x, z):
        return abs(d @ S) < 0.60

    def put(k, d, x, z):
        f = turned(d, S * (-1 if d @ S > 0 else 1))
        c = d * (rise(d) + 4)
        if k % 3 == 0:
            home(w, d, f, (C, A, B)[k % 9 // 3], C if k % 9 // 3 else B, 1.25, 2, W.BLUE)
            return
        w.part = "tree"                                           # an orange tree, with a table's worth on it
        w.plate(c + d * 24, f, d, (12, 12, 44), W.BLUE)
        for m in range(3):
            hoop(w, c + d * (58 + 22 * m), d, f, (28, 33, 20)[m], (8, 9, 6)[m], 25, 9, (B, B, C), tilt=(-0.4, 0, 0.6)[m], off=0.5 * (m % 2))
    spread(w, 104, clear, put)

    def paint(d, i, h):
        if abs(d @ S) < 0.34:
            return ("stones", W.BLUE if (i + h) % 4 else C, (i + h) % 4 == 0, 0)
        return ("hill", (C if d @ S > 0 else A) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(8 * q) > 0.3 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    over(w)
    street(w)
    shoppers(w)
    country(w)
    core(w)
    air.fill(w, "brolly", "washing", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="parcel")
    land.first(w, "umbrella", "wire", "bag", "hat", "arm", "man", "table", "window", "shop", "roof", "house", "tree", "wall", "stones", "hill", "core", "core")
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
    "whole": look(S * 620 + F * 420 + UP * 960, UP * 560, 104, UP),
    "under": look(at_(-0.30, 10, 96)[0], at_(0.3, 0, 190)[0], 108, at_(0)[1]),
    "up": look(at_(0.72, -4, 74)[0], at_(0.98, 10, 250)[0], 112, at_(0.7)[1]),
    "waiter": look(at_(0.42, 36, 120)[0], at_(0.10, 0, 100)[0], 104, at_(0.2)[1]),
    "over": look(at_(-0.55, 0, 480)[0], at_(0.35, 0, 160)[0], 106, F),
    "far": look(-S * 640 - F * 620 + UP * 760, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Departmentstore", "cytoplasm": ("Petal", "layers"), "sky": "Well"}
FLORA = [
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hollyhock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cherry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Earwig", "Charge", 4), ("Tapejara", "Time", 2), ("WeaverBird", "Space", 4), ("Dachshund", "Mass", 4), ("Rhamphorhynchus", "Time", 4))]
HIVES = []
