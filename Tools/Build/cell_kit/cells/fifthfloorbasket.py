"""A street of old houses eight floors high with no lifts in them, and a basket on a string hanging from every window.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "fifthfloorbasket"
SEED = 4525
NAME = "Two Lemons, and Mind My Washing"
DESCRIPTION = "A very tall narrow street where nobody comes down for the shopping. From every window there is a basket on a string, going up with bread, or coming down with the money, or stuck on the line of washing belonging to the people on the third floor."
ORIGIN = {
    "maker": "eight floors and no lift",
    "today": "a basket, a good knot and somebody at the bottom",
    "needs": "change for a note",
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


ZW = 124


def fronts(w):
    n = 0
    M = 22
    for m in range(M):
        t = math.tau * (m + 0.5) / M
        for g in (-1, 1):
            n += 1
            hue = (C, B, A, C, W.BLUE, B, A)[(m * 3 + (g > 0) * 2) % 7]
            pale = W.BLUE if hue != W.BLUE else C
            fl = 5 + (m * 5 + (g > 0) * 3) % 2
            for h in range(fl):
                y = 38 + 74 * h
                c, u, f, s = at_(t, ZW * g, 0)
                v = -s * g
                c = c + u * y
                L = (R + 12 + y) * math.tau / M * 0.97
                if h:
                    for e in (-1, 1):
                        q = c + f * L * 0.25 * e + v * 6
                        w.part = "window"
                        w.plate(q, v, u, (24, 5, 44), pale)
                        w.part = "shutter"
                        for i in (-1, 1):
                            w.plate(q + f * 21 * i + v * 2, v, u, (14, 5, 46), B if hue != B else A)
                        if (n * 3 + h * 5 + e) % 4 == 0:          # somebody is in
                            w.part = "neighbour"
                            w.plate(q + v * 9 - u * 6, v, u, (18, 11, 24), (A, C, B)[(n + h) % 3] if (A, C, B)[(n + h) % 3] != hue else W.BLUE)
                            w.plate(q + v * 11 + u * 13, v, u, (13, 13, 14), W.BLUE)
                    if (n + h) % 3 == 0:
                        w.part = "balcony"
                        w.plate(c - u * 28 + v * 20, u, f, (30, 6, L * 0.8), W.BLUE)
                        for i in range(5):
                            w.plate(c - u * 14 + v * 33 + f * L * 0.18 * (i - 2), v, u, (5, 5, 21), W.BLUE)
                w.part = "house"
                w.plate(c, v, f, (71, 9, L), hue)
            c, u, f, s = at_(t, (ZW + 34) * g, 74 * fl + 14)
            w.part = "roof"
            w.plate(c, W.unit(u - s * g * 0.4), f, (74, 9, (R + 90 + 74 * fl) * math.tau / M * 0.9), C if hue != C else B)


def baskets(w):
    k = 0
    for m in range(44):
        t = math.tau * (m + 0.5) / 44 + 0.012 * math.sin(5 * m)
        g = 1 if m % 2 else -1
        for e in range(2):
            k += 1
            z = (ZW - 34 - 24 * e) * g * (1 if e == 0 else -1)
            top = 150 + 74 * ((k * 3) % 3) + 36
            y = 46 + ((k * 61) % 100) / 100 * (top - 96)
            c, u, f, s = at_(t + 0.035 * e, z, 0)
            w.part = "string"
            L = top - y - 26
            nn = max(1, int(L / 44))
            for i in range(nn):
                w.plate(c + u * (y + 26 + L * (i + 0.5) / nn), f, u, (3.5, 3.5, L / nn * 0.97), W.BLUE)
            w.part = "basket"
            hoop(w, c + u * y, u, f, 15, 8, 20, 5, (C,) if k % 3 else (B,), tilt=-0.25)
            w.plate(c + u * (y - 9), u, f, (17, 5, 17), C)
            for i in (-1, 1):
                w.plate(c + u * (y + 19) + f * 6 * i, s, W.unit(u - f * 0.5 * i), (4, 4, 20), C)
            w.part = "shopping"
            for i in range(3):                                    # bread, bread, and two lemons
                if k % 2:
                    w.plate(c + u * (y + 12 + 4 * i) + s * 7 * (i - 1), f, W.unit(u + s * 0.3 * (i - 1)), (7, 7, 28), C)
                else:
                    w.plate(c + u * (y + 10) + s * 9 * (i - 1), u, f, (9, 9, 9), (C, B, C)[i])


def washing(w):
    k = 0
    for m in range(18):                                           # that one belongs to the third floor
        t = math.tau * (m + 0.26) / 18
        y = 236 + 40 * (m % 3)
        for i in range(8):
            z = -91 + 26 * i
            c, u, f, s = at_(t, z, y - 12 * math.cos(z / 62))
            w.part = "line"
            w.plate(c, u, s, (4, 4, 25), W.BLUE)
            if (m * 3 + i) % 5 == 0:
                continue
            k += 1
            w.part = "washing"
            L = (30, 44, 24)[k % 3]
            w.plate(c - u * (4 + L / 2), f, u, (22, 4, L), (W.BLUE, W.BLUE, A, B, W.BLUE, C)[(k + m) % 6])


def street(w):
    n = 0
    for m in range(46):
        t = math.tau * m / 46
        z = 40 * math.sin(2.4 * m)
        c, u, f, s = at_(t, z, 0)
        n += 1
        up = n % 3 == 0                                           # shouting
        person(w, c, W.unit(u - f * 0.15) if up else u, f * (1 if n % 2 else -1), (B, A, C)[n % 3], (C, W.BLUE, B)[(n // 2) % 3], (2.5, 1.6) if up else (0.5, 0.6), 0.72)
    for m in range(12):
        t = math.tau * (m + 0.4) / 12
        c, u, f, s = at_(t, 62 * (-1) ** m, 0)
        w.part = "barrow"
        w.plate(c + u * 34, u, f, (44, 7, 74), W.BLUE)
        for e in (-1, 1):
            hoop(w, c + u * 15 + s * 21 * e, s, f, 13, 7, 6, 6, (B,))
        for i in range(6):
            w.plate(c + u * 46 + f * 22 * (i % 3 - 1) + s * 10 * (1 if i > 2 else -1), u, f, (17, 14, 19), (C, A, C)[i % 3] if m % 2 else (C, B, B)[i % 3])


def country(w):
    def clear(d, x, z):
        return abs(d @ S) < 0.60

    def put(k, d, x, z):
        f = turned(d, S * (-1 if d @ S > 0 else 1))
        c = d * (rise(d) + 4)
        if k % 3:
            home(w, d, f, (C, W.BLUE, A)[k % 7 % 3], B, 1.3, 2, C if k % 7 % 3 != 0 else A)
            return
        w.part = "lemon"
        w.plate(c + d * 24, f, d, (12, 12, 44), W.BLUE)
        for m in range(3):
            hoop(w, c + d * (58 + 22 * m), d, f, (28, 33, 20)[m], (8, 9, 6)[m], 25, 9, (B, C, B), tilt=(-0.4, 0, 0.6)[m], off=0.5 * (m % 2))
    spread(w, 92, clear, put)

    def paint(d, i, h):
        if abs(d @ S) < 0.24:
            return ("stones", W.BLUE if (i + h) % 4 else A, (i + h) % 4 == 0, 0)
        return ("hill", (A if d @ S > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if (int(q * 4) + int(lat * 4 + 9)) % 3 == 0 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    baskets(w)
    washing(w)
    street(w)
    fronts(w)
    country(w)
    core(w)
    land.first(w, "shopping", "basket", "string", "line", "washing", "hat", "arm", "man", "neighbour", "barrow", "window", "shutter", "balcony", "house", "roof", "lemon", "wall", "stones", "hill", "core", "core")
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
    "whole": look(S * 620 + F * 420 + UP * 1000, UP * 600, 104, UP),
    "street": look(at_(-0.34, 6, 90)[0], at_(0.3, 0, 170)[0], 110, at_(0)[1]),
    "up": look(at_(0.655, 4, 92)[0], at_(0.90, 0, 330)[0], 112, at_(0.7)[1]),
    "window": look(at_(1.52, 14, 322)[0], at_(1.95, 50, 130)[0], 106, at_(1.7)[1]),
    "over": look(at_(-0.55, 0, 560)[0], at_(0.30, 0, 120)[0], 106, F),
    "far": look(-S * 660 - F * 560 + UP * 800, UP * 500, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Ivy", "cytoplasm": ("Kitchen", "even"), "sky": "Justcameinformilk"}
FLORA = [
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Charge", 4), ("Cockroach", "Time", 3), ("Goose", "Mass", 3), ("Quetzal", "Space", 4), ("Corgi", "Charge", 4))]
HIVES = []
