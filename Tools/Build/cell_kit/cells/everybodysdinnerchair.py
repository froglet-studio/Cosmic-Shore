"""Fifteen hundred kitchen chairs filling up the gap where a house used to be.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everybodysdinnerchair"
SEED = 4556
NAME = "Somebody Is Sitting on the Bottom One"
DESCRIPTION = "A street with one house missing, and the hole filled up to the roofs on both sides with fifteen hundred wooden chairs thrown in anyhow, quite flat at the front as if it had been ironed. Fly in between the legs."
ORIGIN = {
    "maker": "an artist with a very long list of junk shops",
    "today": "a house that is not there any more",
    "needs": "nobody to need to sit down",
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
    return table(d, 470, 0.95)


def chair(w, c, u, f, k, hue, seat):
    s = np.cross(u, f)
    w.plate(c + u * 11 * k, u, f, (20 * k, 4 * k, 20 * k), seat)
    w.plate(c - f * 9 * k + u * 23 * k, f, u, (19 * k, 4 * k, 19 * k), hue)
    for e in (-1, 1):
        w.plate(c + s * 9 * e * k + f * 7 * k, f, u, (4 * k, 4 * k, 20 * k), hue)
        w.plate(c + s * 9 * e * k - f * 8 * k, f, u, (4 * k, 4 * k, 18 * k), hue)


def heap(w):
    """up to the roofs, and quite flat at the front"""
    w.part = "chair"
    n = 0
    for j in range(12):
        for i in range(10):
            for q in range(5):
                n += 1
                x, y, z = -121 + 26.9 * i, 12 + 27.5 * j, -132 - 28 * q
                if math.hypot(x - 14, y - 150) < 40 or math.hypot(x + 70 - 9 * q, y - 66) < 26:
                    continue
                if q == 0:                                        # the front ones all behave
                    u = (UP, -UP, F, -F)[(7 * i + 3 * j) % 4]
                    f = S
                    c = G(x, y, z) - u * 13
                else:
                    a, b = 2.1 * n, 1.3 * n
                    u = W.unit(UP * math.cos(a) + F * math.sin(a) * math.cos(b) + S * math.sin(a) * math.sin(b))
                    f = W.unit(np.cross(u, W.unit(F * math.sin(b) + S * math.cos(b) + UP * 0.3)))
                    c = G(x, y, z) - u * 13
                hue = (C, C, B, C, A)[(3 * i + 5 * j + q) % 5] if q else (C, C, C, A)[(3 * i + 5 * j) % 4]
                chair(w, c, u, f, 0.98, hue, W.BLUE if n % 3 else hue)


def houses(w):
    for e in (-1, 1):
        for i in range(9):
            x = -424 + 106 * i
            if e < 0 and abs(x) < 170:
                continue
            z = 150 * e - 0 if e > 0 else -122
            deep = 1 if e > 0 else -1
            high = 5 + (i * 2 + (e > 0)) % 3
            hue = (B, W.BLUE, A, B, C)[(i + 2 * (e > 0)) % 5]
            w.part = "window"
            for h in range(high):
                for g in (-1, 0, 1):
                    w.plate(G(x + 31 * g, 30 + 52 * h, z - 6 * deep), S, UP, (17, 5, 29), C if hue is A else A)
                    if h:
                        w.plate(G(x + 31 * g, 12 + 52 * h, z - 9 * deep), S, F, (5, 12, 24), W.BLUE)
            w.part = "wall"
            for h in range(high):
                for g in (-1, 1):
                    w.plate(G(x + 25 * g, 28 + 52 * h, z + 5 * deep), S, F, (49, 9, 49), hue)
            w.part = "roof"
            w.plate(G(x, 22 + 52 * high, z + 25 * deep), W.unit(UP - S * 0.8 * deep), F, (62, 8, 104), W.BLUE if hue is not W.BLUE else B)
            w.part = "door"
            w.plate(G(x, 22, z - 9 * deep), S, UP, (20, 6, 40), C if hue is not C else B)
    w.part = "side"                                               # you can still see where the stairs went
    for e in (-1, 1):
        for h in range(7):
            for j in range(4):
                w.plate(G(151 * e, 28 + 51 * h, -140 - 37 * j), F, S, (48, 9, 35), B if (h + j) % 3 else W.BLUE)
        for h in range(9):
            w.plate(G(144 * e, 24 + 34 * h, -140 - 13 * h), F, W.unit(S * -0.7 + UP), (9, 5, 36), A)


def street(w):
    w.part = "cart"                                               # there are some more here if you want them
    c = G(190, 6, 20)
    w.plate(c + UP * 22, UP, F, (56, 8, 128), A)
    for x in (-42, 42):
        for e in (-1, 1):
            hoop(w, c + F * x + S * 32 * e + UP * 13, S, UP, 10, 7, 9, 7, (W.BLUE,))
    w.plate(c + F * 84 + UP * 34, UP, F, (50, 46, 34), A)
    w.part = "chair"
    for i in range(14):
        a = 1.9 * i
        chair(w, c + F * (-46 + 25 * (i % 5)) + S * (-14 + 28 * (i % 2)) + UP * (28 + 24 * (i // 5)), UP, W.unit(F * math.cos(a) + S * math.sin(a)), 0.9, (C, B)[i % 2], W.BLUE)
    chair(w, G(-20, 6, -40), UP, S, 1.25, C, C)                   # is this one part of it
    w.part = "man"
    person(w, G(-20, 6, -84), UP, S, A, C, (2.6, 0.3), 0.8)
    for i in range(38):
        x = -390 + 21 * i
        z = -70 + 160 * ((i * 0.618) % 1)
        if abs(x - 190) < 110 and abs(z - 20) < 60 or math.hypot(x + 20, z + 60) < 50:
            continue
        person(w, G(x, 5, z), UP, W.unit(-F * x * 0.8 - S * (z + 170)) if i % 4 else W.unit(F + S * 0.2), (B, A, C)[i % 3], (W.BLUE, C, A)[i % 3], (2.6, 0.4) if i % 7 == 0 else (0.4, 0.4), 0.72 if i % 4 else 0.46)
    w.part = "lamp"
    for i in range(6):
        for e in (-1, 1):
            q = G(-400 + 160 * i, 5, 96 if e > 0 else -96)
            if e < 0 and abs(-400 + 160 * i) < 170:
                continue
            w.plate(q + UP * 50, F, UP, (6, 6, 92), W.BLUE)
            w.plate(q + UP * 104, UP, F, (14, 16, 14), A)


def city(w):
    def clear(d, x, z):
        return d @ UP > 0.6

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (B, W.BLUE, C, A)[k % 4], (C, B, W.BLUE, C)[k % 4], 1.3, 1 + k % 3, W.BLUE if k % 4 == 3 else A)
    spread(w, 138, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.7:
            return ("road", W.BLUE if (i + h) % 4 else B, (i + h) % 4 == 0, 0)
        return ("streets", (B if d @ S > 0 else A) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if (int(6 * q) + int(6 * (lat + 2))) % 5 == 0 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    street(w)
    heap(w)
    houses(w)
    city(w)
    core(w)
    air.fill(w, "chair", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "hat", "man", "door", "window", "lamp", "cart", "chair", "side", "wall", "roof", "house", "road", "streets", "core", "core")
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
    "whole": look(F * 380 + S * 640 + UP * 1010, UP * 560, 102, UP),
    "front": look(G(64, 178, 136), G(-6, 165, -150), 104, UP),
    "into": look(G(14, 152, -76), G(12, 148, -300), 108, UP),
    "up": look(G(-74, 118, -34), G(30, 250, -140), 108, UP),
    "back": look(G(-60, 210, -330), G(20, 140, -140), 104, UP),
    "far": look(-F * 640 - S * 560 + UP * 960, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Spillikins", "cytoplasm": ("Barb", "even"), "sky": "Nothingelseon"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Time", 4), ("Gallus", "Mass", 4), ("Cockroach", "Time", 3), ("WeaverBird", "Space", 4), ("Earwig", "Charge", 4))]
HIVES = []
