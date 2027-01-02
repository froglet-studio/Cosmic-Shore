"""A hand as high as a church, sticking up out of the sand, with nothing else for forty miles.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisnotwavingatyou"
SEED = 4390
NAME = "It Is Not Waving at You"
DESCRIPTION = "A man made it, out of iron and cement, and he has never said what it is for. People stop the car. They stand underneath it and hold theirs up beside it, and somebody takes a picture, and then they stand there a bit longer than they meant to. It is the left one. Somebody has worked out where the elbow must be, and nobody has liked to dig."
ORIGIN = {
    "maker": "a man with some iron and some cement, and no explanation",
    "today": "one hand, and all that sand",
    "needs": "forty miles of nothing",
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


ROADX = 196.0


def rise(d):
    x, z = flat(d)
    dune = 26 * (0.5 + 0.5 * math.sin(x / 74 + 1.7 * math.sin(z / 150))) * smooth(150, 330, math.hypot(x, z))
    if abs(x - ROADX) < 44 and d @ UP > -0.2:
        return R + 10
    return R + 10 + dune


def digit(w, p, v, n, rs, long, side):
    """a finger. n is the way the nail looks"""
    b = np.cross(v, n)
    k = 0
    for m, step in enumerate(long):
        for h in range(3):
            r = rs[0] + (rs[1] - rs[0]) * k / (3 * len(long) - 1)
            w.part = "finger"
            hoop(w, p + v * step * (h + 0.5) / 3, v, b, r, 11, step / 3 * 0.93, 9, (B,) if h else (B, W.BLUE), off=0.5 * (k % 2), tilt=(-0.10, 0, 0.10)[h])
            k += 1
        p = p + v * step
        w.part = "crease"
        if m < len(long) - 1:
            for g in (-1, 0, 1):
                w.plate(p - n * (rs[0] * 0.95) + v * 9 * g, -n, b, (4, 7, rs[0] * 1.1), W.BLUE)
            v = W.unit(v - n * 0.10)                              # they are not quite straight
            b = np.cross(v, n)
            n = np.cross(b, v)
    w.part = "tip"
    hoop(w, p + v * 9, v, b, rs[1] * 0.74, 8, 22, 9, (B,), tilt=0.9)
    w.plate(p + v * 23, v, b, (rs[1] * 0.9, 8, rs[1] * 0.9), B)
    w.part = "nail"
    w.plate(p + n * (rs[1] + 8) - v * 9, W.unit(n + v * 0.12), v, (rs[1] * 1.15, 6, 40), W.BLUE)


def hand(w):
    # it is the left one
    wide = S
    n = -F                                                        # the back of it
    w.part = "palm"
    for h in range(7):
        r = (62, 64, 72, 84, 92, 96, 92)[h]
        hoop(w, UP * (R + 16 + 29 * h), UP, wide, r, 18, 27.5, 10, (B, B, W.BLUE) if h % 2 else (B,), off=0.5 * (h % 2), flat=0.50)
    w.part = "line"                                               # whoever it was, they had a long life
    for k in range(9):
        q = -0.9 + 0.2 * k
        w.plate(UP * (R + 128 + 46 * math.sin(q)) + S * (-40 + 64 * math.cos(q)) + F * 55, F, W.unit(UP * math.cos(q) - S * math.sin(q)), (6, 7, 19), W.BLUE)
    for k in range(7):
        w.plate(UP * (R + 172 + 4 * math.sin(k)) + S * (22 * (k - 3)) + F * 55, F, W.unit(S + UP * 0.15), (6, 7, 21), W.BLUE)
    for z, lean, long, r in ((-70, -0.20, (62, 48, 40), (22, 17)), (-24, -0.06, (76, 58, 46), (24, 18)), (24, 0.06, (82, 62, 48), (24, 18)), (70, 0.19, (74, 56, 46), (24, 18))):
        digit(w, UP * (R + 208 - 0.0024 * z * z) + S * z, W.unit(UP + S * lean), n, r, long, z)
    digit(w, UP * (R + 86) + S * 84, W.unit(UP * 0.72 + S * 0.86 + F * 0.12), W.unit(-F * 0.8 + S * 0.35 - UP * 0.2), (28, 21), (70, 56), 1)


def people(w):
    n = 0
    for k in range(16):                                           # they all do this
        q = math.tau * k / 16 + 0.1 * math.sin(3 * k)
        r = 142 + 28 * math.sin(2.7 * k)
        d, f, s = axes(r * math.cos(q), r * math.sin(q))
        to = W.unit(UP - d * (UP @ d))
        n += 1
        person(w, d * (rise(d) + 5), d, to, (A, W.BLUE)[n % 2], (A, W.BLUE)[(n // 2) % 2], (0.3, 2.8) if n % 4 else (1.5, 1.5), 0.62)
        w.part = "shadow"
        w.plate(d * (rise(d) + 5) - f * 0 + s * 0 - to * 46, d, to, (17, 4, 42), W.BLUE)
    for k in range(9):                                            # it was only going to be five minutes
        z = -590 + 148 * k
        g = 1 if k % 2 else -1
        d, f, s = axes(ROADX + 16 * g, z)
        c = d * (R + 14)
        hue = (A, W.BLUE, A)[k % 3]
        w.part = "car"
        w.plate(c + d * 14, d, s, (27, 15, 62), hue)
        w.part = "glass"
        w.plate(c + d * 29, d, s, (23, 14, 32), W.BLUE if hue != W.BLUE else A)
        w.part = "tyre"
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + d * 6 + s * 19 * a + f * 15 * b, f, d, (13, 5, 13), B)


def road(w):
    for k in range(44):
        z = 60 * (k - 21.5)
        if abs(z) > 1010:
            continue
        d, f, s = axes(ROADX, z)
        w.part = "stripe"
        w.plate(d * (R + 13), d, s, (5, 4, 27), C)
        w.part = "road"
        for g in (-1, 1):
            w.plate(d * (R + 11) + f * 21 * g, d, s, (36, 5, 57), W.BLUE)


def foot(w):
    # nobody has been round this side
    w.part = "sole"
    for h in range(5):
        hoop(w, -UP * (R + 20 + 25 * h) + F * 6 * h, -UP, F, (58, 57, 56, 60, 66)[h], 15, 24, 9, (B, B, W.BLUE) if h % 2 else (B,), off=0.5 * (h % 2), flat=0.62)
    for m in range(5):
        r = (20, 15, 14, 13, 11)[m]
        c = -UP * (R + 148 - 5 * m) + S * (44 - 23 * m - (m > 0) * 5) + F * 20
        w.part = "toe"
        for h in range(2):
            hoop(w, c - UP * (12 + 21 * h), -UP, F, r - 2 * h, 8, 20, 7, (B,), tilt=0.5 * h)
        w.part = "nail"
        w.plate(c - UP * 24 + F * (r + 7), F, UP, (r, 5, 17), W.BLUE)


def scrub(w):
    def clear(d, x, z):
        return d @ UP > 0.86 or d @ UP < -0.86 or abs(x - ROADX) < 90 and d @ UP > -0.3

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.3)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if k % 5 == 4:                                            # it is very big, and there is only one of everything
            w.part = "stone"
            for m in range(3):
                w.plate(c + f * 24 * (m - 1) + d * 12, W.unit(d + s * math.sin(2 * m + k)), f, (31, 25, 25), C if m % 2 else W.BLUE)
            return
        tall = 74 + 26 * (k % 3)
        w.part = "cactus"
        hoop(w, c + d * tall / 2, d, f, 13, 7, tall, 7, (A, A, W.BLUE))
        hoop(w, c + d * (tall + 6), d, f, 8, 6, 16, 6, (A,), tilt=0.8)
        for g in (-1, 1):
            if (k + g) % 3 == 0:
                continue
            a = c + d * tall * (0.45 + 0.1 * g) + s * g * 31
            w.plate(a - s * g * 9, d, s, (13, 13, 22), A)
            w.plate(a + d * 25, f, d, (14, 14, 40), A)
    spread(w, 104, clear, put)


def sand(w):
    def paint(d, i, h):
        x, z = flat(d)
        if d @ F < -0.30:                                         # it was a lake, once
            return ("land", A if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        if d @ S > 0.36:                                          # and this side is stones
            return ("land", B, (i + h) % 2 == 0, 0)
        return ("land", C, (i + h) % 3 == 0 and d @ UP < 0.86, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    hand(w)
    foot(w)
    people(w)
    road(w)
    scrub(w)
    sand(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hand(w)
    foot(w)
    people(w)
    road(w)
    scrub(w)
    sand(w)
    core(w)
    air.fill(w, "cactus", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="camel")
    land.first(w, "hat", "arm", "man", "nail", "crease", "line", "tip", "finger", "palm", "toe", "sole", "glass", "tyre", "car", "stripe", "shadow", "road", "cactus", "stone", "land", "core", "core")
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
    "whole": look(F * 1000 + S * 520 + UP * 860, UP * 600, 104, UP),
    "under": look(at(190, 60, 60), UP * (R + 260), 104, axes(190, 0)[0]),
    "palm": look(UP * (R + 250) + F * 280 + S * 60, UP * (R + 230), 104, UP),
    "fingers": look(UP * (R + 500) - F * 60 - S * 40, UP * (R + 60) + F * 150, 104, F),
    "foot": look(-UP * (R + 210) + F * 280 - S * 150, -UP * (R + 80), 104, -UP),
    "far": look(-F * 900 - S * 700 + UP * 560, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Caravanserai", "cytoplasm": ("Fourlegsatdawn", "layers"), "sky": "Starfield"}
FLORA = [
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Porpita", "Mass", 4), ("Solaster", "Charge", 4), ("Cyanea", "Space", 4), ("Balistoides", "Time", 4), ("Lybia", "Charge", 4))]
HIVES = []
