"""A bridge across a pond that turns a corner every few steps, because ghosts can only walk in a straight line.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlystraightlines"
SEED = 4528
NAME = "Ghosts Cannot Do Corners"
DESCRIPTION = "A teahouse on legs in the middle of a pond full of lilies, with a red bridge going out to it that turns a corner every few steps so that no ghost can follow you. Several have tried. They are still standing in the water where it bent."
ORIGIN = {
    "maker": "something that everybody knows about ghosts",
    "today": "a pond, some red paint and eleven corners",
    "needs": "tea",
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
    z = abs(d @ S)
    return R + 6 + 20 * smooth(0.46, 0.54, z) + 26 * smooth(0.6, 0.95, z)


ZIG = 74
LEG = 0.262


def bridge(w):
    w.part = "bridge"
    n = 0
    for k in range(20):                                           # along a bit, and across a bit
        t0 = 0.30 + LEG * k
        z = ZIG * (1 if k % 2 else -1)
        for i in range(6):
            t = t0 + LEG * (i + 0.5) / 6
            c, u, f, s = at_(t, z, 40)
            w.plate(c, u, f, (46, 8, 19), C if (i + k) % 5 else W.BLUE)
            for g in (-1, 1):
                if i % 2:
                    w.plate(c + s * 25 * g + u * 17, f, u, (6, 6, 28), C)
                w.plate(c + s * 25 * g + u * 34, u, f, (7, 6, 20.5), C)
            if i in (1, 4):
                for g in (-1, 1):
                    w.plate(c + s * 16 * g - u * 21, f, u, (8, 8, 32), W.BLUE)
        for i in range(5):
            c, u, f, s = at_(t0, (-ZIG + 28 + 30 * i + 0), 40)
            if abs(-ZIG + 28 + 30 * i) > ZIG - 25:
                continue
            w.plate(c, u, s, (44, 8, 28), C if i % 3 else W.BLUE)
            for g in (-1, 1):
                w.plate(c + f * 24 * g + u * 34, u, s, (7, 6, 28), C)


def ghost(w, c, u, f, k, m):
    """the ordinary kind"""
    s = np.cross(u, f)
    w.part = "ghost"
    for y, r, n, t in ((14, 36, 10, 0.15), (40, 31, 9, 0.18), (66, 25, 8, 0.2), (91, 20, 7, 0.35)):
        hoop(w, c + u * (y + (5 * math.sin(3 * m) if y == 14 else 0)) * k, u, f, r * k, n, 27 * k, 6 * k, (W.BLUE,), tilt=t, off=0.5 * (y == 40))
    w.plate(c + u * 107 * k, u, f, (22 * k, 7 * k, 22 * k), W.BLUE)
    for g in (-1, 1):
        w.plate(c + (u * 86 + f * 24 + s * 9 * g) * k, f, u, (9 * k, 6 * k, 15 * k), B)
        v = W.unit(f + s * g * 0.5 + u * 0.15)
        w.plate(c + (u * 64 + s * 24 * g + f * 24) * k, np.cross(v, u), v, (13 * k, 9 * k, 40 * k), W.BLUE)
    w.plate(c + (u * 67 + f * 29) * k, f, u, (9 * k, 6 * k, 10 * k), B)


def ghosts(w):
    for k in range(20):                                           # they went straight on
        if k % 2 and k % 3 == 0:
            continue
        t0 = 0.30 + LEG * k
        z = ZIG * (1 if k % 2 else -1)
        c, u, f, s = at_(t0 - 0.14, z + 4 * math.sin(k), -2)
        ghost(w, c, W.unit(u + f * 0.1), -f, 1.0, k)
    c, u, f, s = at_(0.42, -ZIG, 46)                              # and this one is on the bridge, thinking
    ghost(w, c, u, -f, 0.95, 3)


def teahouse(w):
    c, u, f, s = at_(-0.02, 0, 0)
    w.part = "leg"
    for e in range(4):
        for g in range(4):
            w.plate(c + f * 48 * (e - 1.5) + s * 48 * (g - 1.5) + u * 22, f, u, (11, 11, 46), W.BLUE)
    w.part = "house_"
    for e in range(5):
        w.plate(c + u * 50 + f * 40 * (e - 2), u, s, (38, 9, 200), W.BLUE if e % 2 else C)
    y0 = 54
    for tier, (h, k) in enumerate(((74, 1.0), (56, 0.62))):
        for e in (-1, 0, 1):
            for g in (-1, 1):
                w.plate(c + u * (y0 + h / 2) + (f * 72 * e + s * 72 * g) * k, f, u, (10, 10, h - 4), C)
                if e == 0:
                    w.plate(c + u * (y0 + h / 2) + (f * 72 * g) * k, f, u, (10, 10, h - 4), C)
        w.part = "roof_"
        for ring in range(3):                                     # the corners go up at the ends, to be polite
            r = (112 - 30 * ring) * k
            for q in range(4):
                a = math.tau * q / 4
                v = f * math.cos(a) + s * math.sin(a)
                b = np.cross(u, v)
                for i in range(4 - ring):
                    x = (i - (3 - ring) / 2) / 2.0
                    w.plate(c + u * (y0 + h + 8 + 17 * ring + 16 * max(0, abs(x) - 0.5) * (ring == 0)) + v * r + b * r * x * 1.02, W.unit(u + v * 0.55 - b * x * 0.2), b, (37 * k + 4, 8, r * 0.5), B if (i + ring) % 4 else A)
        w.part = "house_"
        y0 += h + 50
    w.plate(c + u * (y0 + 6), f, u, (12, 12, 40), C)
    w.part = "tea"
    w.plate(c + u * 74 + f * 16, u, f, (44, 7, 60), W.BLUE)
    w.plate(c + u * 86 + f * 16, u, f, (16, 16, 16), A)
    for g in (-1, 1):
        person(w, c + u * 54 + s * 46 * g, u, -s * g, (A, B)[g > 0], W.BLUE, (0.9, 0.9), 0.72)


def pond(w):
    k = 0
    for m in range(150):                                          # lilies
        t = 2.39996 * m
        z = 206 * math.sin(1.31 * m + 0.4)
        if abs(abs(z) - ZIG) < 46 or abs(math.atan2(math.sin(t), math.cos(t))) < 0.34 and abs(z) < 130:
            continue
        k += 1
        c, u, f, s = at_(t, z, 2)
        w.part = "pad"
        w.plate(c, u, f, (34, 6, 34), B)
        w.plate(c + u * 1.5, u, W.unit(f + s), (32, 5, 32), B)
        if k % 3 == 0:
            w.part = "lily"
            for lay, (r, n, tl) in enumerate(((13, 6, 0.9), (8, 5, 0.3))):
                hoop(w, c + u * (12 + 9 * lay), u, f, r, n, 17, 5, (C,) if k % 2 else (W.BLUE, C), tilt=-tl)


def garden(w):
    def clear(d, x, z):
        return abs(d @ S) < 0.62

    def put(k, d, x, z):
        f = turned(d, S * (-1 if d @ S > 0 else 1))
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        if k % 3 == 0:                                            # a stone lantern
            w.part = "lantern"
            w.plate(c + d * 28, f, d, (18, 18, 52), W.BLUE)
            hoop(w, c + d * 70, d, f, 19, 6, 28, 7, (C, W.BLUE))
            hoop(w, c + d * 94, d, f, 26, 6, 24, 7, (W.BLUE,), tilt=0.9)
            return
        w.part = "willow"
        w.plate(c + d * 40, f, d, (17, 17, 78), W.BLUE)
        hoop(w, c + d * 104, d, f, 28, 7, 30, 9, (B,), tilt=0.8)
        for i in range(9):
            a = math.tau * i / 9
            v = f * math.cos(a) + s * math.sin(a)
            for m in range(3):
                w.plate(c + v * (48 + 5 * m) + d * (92 - 27 * m), W.unit(v + d * 0.25), d, (22 - 3 * m, 5, 27), (C if d @ S > 0 else B) if m or i % 2 else W.BLUE)
    spread(w, 108, clear, put)

    def paint(d, i, h):
        if abs(d @ S) < 0.47:
            return ("water", A if (i + h) % 6 else W.BLUE, (i + h) % 3 == 0, 8)
        return ("moss", (C if d @ S > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if (int(q * 2.55 + 9) + int(lat * 3 + 9)) % 4 == 0 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    teahouse(w)
    ghosts(w)
    bridge(w)
    pond(w)
    garden(w)
    core(w)
    air.fill(w, "flower", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="fish")
    land.first(w, "tea", "hat", "arm", "man", "ghost", "lily", "bridge", "roof_", "house_", "leg", "lantern", "willow", "pad", "water", "moss", "core", "core")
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
    "whole": look(S * 660 + F * 420 + UP * 900, UP * 540, 104, UP),
    "bridge": look(at_(1.12, 0, 170)[0], at_(0.42, 0, 60)[0], 106, at_(0.8)[1]),
    "tea": look(at_(0.52, 60, 150)[0], at_(-0.02, 0, 110)[0], 104, at_(0.2)[1]),
    "ghosts": look(at_(2.06, -14, 110)[0], at_(1.55, 30, 50)[0], 106, at_(1.8)[1]),
    "over": look(at_(1.9, 0, 400)[0], at_(1.2, 0, 40)[0], 106, at_(1.5)[2]),
    "far": look(-S * 680 + F * 640 + UP * 700, UP * 440, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Lilypads", "cytoplasm": ("Candlelit", "clumps"), "sky": "Hehasgotone"}
FLORA = [
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Papyrus", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pipa", "Charge", 4), ("Cygnus", "Mass", 4), ("Sunbittern", "Space", 4), ("Heron", "Time", 4), ("Symphysodon", "Space", 4))]
HIVES = []
