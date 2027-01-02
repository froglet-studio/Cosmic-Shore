"""A hall above the clouds where all of the snow is cut out by hand with scissors.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "notwoarethesame"
SEED = 4580
NAME = "No Two the Same or You Start Again"
DESCRIPTION = "Two hundred people sit at long tables with small sharp scissors and a pile of white paper folded in six. When you have done one you hold it up, and a lady with a very big book looks to see if there has been one like it before, and if there has then it goes in the bin. If not it goes down the hole in the middle of the floor. They have an order in for Thursday, and it is for a whole county. Fly down through the hole with the ones that passed."
ORIGIN = {
    "maker": "two hundred people with small sharp scissors",
    "today": "white paper, folded in six",
    "needs": "a lady with a very big book",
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
    return table(d, 470, 0.7) + smooth(0.8, 0.6, d @ UP) * 12 * math.sin(6 * (d @ X)) * math.cos(5 * (d @ Z))


HY = 268                                                          # the floor of the hall
HOLE = 62


def six(w, c, n, u, r, hue, seed, thick=4, arms=6):
    """one of them. It is cut from the seed, so there is not another"""
    s = np.cross(n, u)
    a1, a2 = 0.42 + 0.2 * math.sin(seed), 0.72 + 0.12 * math.cos(2 * seed)
    g1, g2 = 0.36 + 0.14 * math.cos(3 * seed), 0.24 + 0.1 * math.sin(5 * seed)
    for k in range(arms):
        q = math.tau * k / arms
        o = u * math.cos(q) + s * math.sin(q)
        t = np.cross(n, o)
        w.plate(c + o * r * 0.6, n, o, (r * 0.1 + 1, thick, r * 0.8), hue)
        for a, g in ((a1, g1), (a2, g2)):
            for e in (-1, 1):
                x = W.unit(o * 0.5 + t * e * 0.87)
                w.plate(c + o * r * a + x * r * (g * 0.5 + 0.13), n, x, (r * 0.08 + 1, thick, r * g * 0.95), hue if g == g1 else W.BLUE)


def hall(w):
    w.part = "floor"
    for ring in range(6):
        r = HOLE + 26 + 47 * ring
        m = int(math.tau * r / 50 / 6 + 0.5) * 6
        for j in range(m):
            q = math.tau * (j + 0.5 * (ring % 2)) / m
            o = F * math.cos(q) + S * math.sin(q)
            w.plate(G(0, HY, 0) + o * r, UP, o, (math.tau * r / m * 0.96, 10, 45), B if (j + ring) % 3 else W.BLUE)
    w.part = "rail"
    hoop(w, G(0, HY + 22, 0), UP, F, HOLE + 3, 18, 9, 7, (C,))
    for j in range(9):
        q = math.tau * j / 9
        w.plate(G(0, HY + 13, 0) + (F * math.cos(q) + S * math.sin(q)) * (HOLE + 3), UP, F, (6, 22, 6), C)
    w.part = "column"
    for k in range(6):
        q = math.tau * k / 6
        o = F * math.cos(q) + S * math.sin(q)
        for h in range(5):
            hoop(w, G(0, HY + 21 + 35 * h, 0) + o * 300, UP, o, 15, 7, 33, 7, (A, W.BLUE) if h % 2 else (A,), off=0.5 * (h % 2))
    w.part = "roof"                                               # it is one as well
    c = G(0, HY + 192, 0)
    for k in range(6):
        q = math.tau * k / 6
        o = F * math.cos(q) + S * math.sin(q)
        t = np.cross(UP, o)
        for i in range(6):
            w.plate(c + o * (38 + 52 * i) + UP * 4 * (5 - i), UP, o, (30, 13, 50), C if i % 2 else W.BLUE)
        for a, L in ((112, 92), (196, 124), (274, 62)):
            for e in (-1, 1):
                x = W.unit(o * 0.5 + t * e * 0.87)
                for i in range(2):
                    w.plate(c + o * a + x * L * (i + 0.5) / 2 + x * 12 + UP * 4, UP, x, (21, 11, L / 2 * 0.97), W.BLUE if i else C)


def tables(w):
    n = 0
    for ring, r in enumerate((126, 204, 276)):
        m = (4, 7, 9)[ring]
        for k in range(6):
            for j in range(m):
                q = math.tau * (k + (j + 0.5) / m * 0.84 + 0.08) / 6
                o = F * math.cos(q) + S * math.sin(q)
                t = np.cross(UP, o)
                n += 1
                w.part = "table"
                w.plate(G(0, HY + 36, 0) + o * r, UP, t, (32, 6, math.tau * r / 6 * 0.84 / m * 0.97), C)
                if j % 2 == 0:
                    w.plate(G(0, HY + 19, 0) + o * r, o, UP, (8, 8, 28), W.BLUE)
                w.part = "paper"
                w.plate(G(0, HY + 43 + 3 * (n % 3), 0) + o * (r + 6), UP, t, (16, 7 + 5 * (n % 3), 16), W.BLUE)
                w.part = "cutter"
                person(w, G(0, HY + 5, 0) + o * (r + 27), UP, -o, (A, B)[n % 2], (B, A, C)[n % 3], (1.5, 1.2), 0.66)
                if n % 3 == 0:                                    # is there one like it?
                    w.part = "flake"
                    six(w, G(0, HY + 94, 0) + o * (r + 2), W.unit(o + UP * 0.2), t, 25, A, n)


def book(w):
    w.part = "book"
    c = G(-104, HY + 5, 0)
    for h in range(3):
        w.plate(c + UP * (8 + 14 * h), UP, F, (58 - 14 * h, 13, 58 - 14 * h), C if h % 2 == 0 else W.BLUE)
    for e in (-1, 1):
        for k in range(3):
            w.plate(c + UP * (62 + 5 * k) + S * (31 - 2 * k) * e + F * 6, W.unit(UP + F * 0.5 - S * 0.3 * e), S, (74, 4, 58), W.BLUE if k else B)
    w.part = "cutter"
    person(w, c + UP * 42 - F * 26, UP, F, C, B, (0.9, 1.6), 1.0)


def falling(w):
    w.part = "flake"
    for i in range(58):
        t = (i + 0.5) / 58
        y = HY + 96 - (HY + 90) * t if i > 9 else HY + 150 - 5 * i
        q = 2.1 * i
        r = 30 + (10 if i < 12 else 0) + 190 * smooth(0.25, 1.0, t) * (0.45 + 0.55 * ((i * 0.618) % 1))
        o = F * math.cos(q) + S * math.sin(q)
        six(w, G(0, y, 0) + o * r, W.unit(UP + o * math.sin(3 * i) + np.cross(UP, o) * 0.6 * math.cos(2 * i)), W.unit(np.cross(UP, o)), 21 + 11 * ((i * 0.37) % 1), (A, A, C)[i % 3], i + 0.5)
    w.part = "cloud"                                              # and it all stands on these
    for i in range(11):
        q = math.tau * i / 11
        o = F * math.cos(q) + S * math.sin(q)
        g = 74 + 20 * math.sin(4 * i)
        p = G(0, HY - 34 + 9 * math.sin(3 * i), 0) + o * 348
        hoop(w, p + UP * g * 0.4, UP, o, g * 0.62, 8, g * 0.55, 9, (W.BLUE,), tilt=0.85)
        hoop(w, p, UP, o, g * 0.95, 10, g * 0.6, 9, (W.BLUE, C), tilt=0.1)
        hoop(w, p - UP * g * 0.4, UP, o, g * 0.62, 8, g * 0.5, 9, (C, C, W.BLUE), tilt=-0.85)


def county(w):
    def clear(d, x, z):
        return d @ UP > 0.93

    def put(k, d, x, z):
        f = turned(d, UP)
        if k % 2:
            c = d * rise(d)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (10, 10, 26), W.BLUE)
            for h in range(3):
                hoop(w, c + d * (36 + 23 * h), d, f, (25, 17, 8)[h], (7, 6, 4)[h], 25, 7, (B, B, W.BLUE), tilt=0.75)
            return
        home(w, d, f, (C, B, C)[k % 3], W.BLUE, 0.95, 1 + k % 2, C if k % 3 == 1 else A)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        return ("snow", W.BLUE if (i + 2 * h) % 4 else (A if d @ S > 0.3 else B), (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(math.sin(3 * q)) < 0.1 or abs(math.sin(3 * q + 5 * abs(lat))) < 0.12 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    book(w)
    hall(w)
    tables(w)
    falling(w)
    county(w)
    core(w)
    air.fill(w, "scissors", "washing", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, 18, 4, second="flake")
    land.first(w, "flake", "paper", "cutter", "book", "rail", "table", "column", "roof", "floor", "cloud", "tree", "window", "house", "snow", "core", "core")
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
    "whole": look(F * 640 + S * 460 + UP * 960, UP * 690, 104, UP),
    "hall": look(G(276, HY + 121, 47), G(-60, HY + 42, 0), 108, UP),
    "hole": look(G(20, HY + 128, 0), G(0, 0, 0), 112, F),
    "under": look(G(210, 60, 90), G(0, HY, 0), 108, UP),
    "above": look(G(120, HY + 440, 60), G(0, HY + 150, 0), 104, F),
    "far": look(-F * 740 + S * 560 + UP * 760, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Lace", "cytoplasm": ("Snowflake", "even"), "sky": "Frost"}
FLORA = [
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Birch", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Snakefly", "Time", 4), ("Wolf", "Mass", 2), ("Drongo", "Space", 4), ("BarnOwl", "Charge", 4), ("Smilodon", "Space", 2))]
HIVES = []
