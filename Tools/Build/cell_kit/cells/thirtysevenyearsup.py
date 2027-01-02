"""A man who lives on top of a very tall pillar in the desert, to get away from people, and all the people who have come to see him.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thirtysevenyearsup"
SEED = 4524
NAME = "He Went Up There for Some Peace"
DESCRIPTION = "A stone pillar in the desert as high as fifteen houses with a man living on the top of it. He went up to be left alone. Now there is a crowd all round the bottom, a ladder with somebody halfway up asking for advice, and a boy who sends up bread in a basket."
ORIGIN = {
    "maker": "a man who wanted to be by himself",
    "today": "one very tall pillar and a rope",
    "needs": "everybody to go home",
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
    return R + 12 + 34 * smooth(0.6, 0.0, d @ UP) * (1 + 0.8 * math.sin(4 * math.atan2(d @ S, d @ F) + 5 * (d @ UP))) * 0.7


H = 470


def pillar(w):
    w.part = "pillar"
    for h in range(13):
        y = 52 + 32 * h
        r = 47 - 0.55 * h
        for i in range(11):
            a = math.tau * (i + 0.5 * (h % 2)) / 11
            v = F * math.cos(a) + S * math.sin(a)
            w.plate(UP * (R + 12 + y) + v * r, v, UP, (math.tau * r / 11 * 0.93, 11, 30.5), C if (h + 1) % 5 else W.BLUE)
    for k, (y, r, n) in enumerate(((14, 84, 16), (30, 66, 13))):
        hoop(w, UP * (R + 12 + y), UP, F, r, n, 16, 26, (W.BLUE, C))
    for k, (y, r, n) in enumerate(((H, 62, 13), (H + 16, 78, 16))):
        hoop(w, UP * (R + 12 + y), UP, F, r, n, 15, 26, (C, B) if k else (B,))
    for i in range(3):
        for h in range(3):
            w.plate(UP * (R + 12 + H + 28) + F * 48 * (i - 1) + S * 48 * (h - 1), UP, F, (46, 7, 46), W.BLUE)


def him(w):
    o = UP * (R + 12 + H + 32)
    w.part = "him"                                                # he is not at home
    k = 1.0
    v = F
    w.plate(o + UP * 32 * k, v, UP, (34 * k, 21 * k, 52 * k), A)
    w.plate(o + UP * 12 * k + v * 18 * k, UP, S, (22 * k, 20 * k, 62 * k), A)
    w.plate(o + UP * 68 * k, v, UP, (18 * k, 18 * k, 19 * k), C)
    w.part = "beard"
    for i in range(5):                                            # it has been thirty-seven years
        w.plate(o + UP * (57 - 17 * i) * k + v * (15 + 7 * i + (12 if i > 2 else 0)) * k, W.unit(v + UP * 0.3), UP, ((18 - i) * k, 5 * k, 17 * k), W.BLUE)
    w.part = "rail"
    for i in range(12):
        a = math.tau * i / 12
        u = F * math.cos(a) + S * math.sin(a)
        w.plate(o + u * 76 + UP * 14, u, UP, (6, 6, 34), W.BLUE)
        w.plate(o + u * 76 + UP * 35, u, np.cross(UP, u), (6, 7, 38), C)
    w.part = "bird"
    for a in (0.6, 3.9):
        u = F * math.cos(a) + S * math.sin(a)
        w.plate(o + u * 76 + UP * 47, UP, u, (11, 13, 23), B)
        w.plate(o + u * 86 + UP * 57, UP, u, (9, 9, 11), W.BLUE)


def ladder(w):
    a0, b0 = UP * (R + 20) + F * 158, UP * (R + 12 + H - 4) + F * 92
    v = W.unit(b0 - a0)
    n = np.cross(v, S)
    w.part = "ladder"
    L = float(np.linalg.norm(b0 - a0))
    for i in range(12):
        for g in (-1, 1):
            w.plate(a0 + v * L * (i + 0.5) / 12 + S * 21 * g, n, v, (8, 8, L / 12 * 0.95), W.BLUE)
        w.plate(a0 + v * L * (i + 0.95) / 12, n, S, (7, 7, 33), W.BLUE)
    for q, hue in ((0.30, B), (0.55, A), (0.80, B)):              # she only wants to ask about her sister
        person(w, a0 + v * L * q + n * (16 if n @ F > 0 else -16), v, -F, hue, C, (2.4, 1.9), 0.95)
    w.part = "rope"                                               # and that is his dinner
    for i in range(11):
        w.plate(UP * (R + 40 + 41 * i) - S * 112, S, UP, (4, 4, 39), W.BLUE)
    w.plate(UP * (R + 12 + H + 40) - S * 94, UP, S, (8, 8, 46), C)
    c = UP * (R + 300) - S * 112
    w.part = "basket"
    for y, r in ((-30, 14), (-14, 19)):
        hoop(w, c + UP * y, UP, F, r, 8, 15, 5, (C,), tilt=-0.25)
    for e in range(3):
        w.plate(c + UP * 0 + F * 8 * (e - 1), S, W.unit(UP + F * 0.3 * (e - 1)), (7, 7, 30), W.BLUE)
    person(w, UP * (R + 16) - S * 150, UP, S, B, W.BLUE, (2.5, 2.2), 0.95)


def crowd(w):
    n = 0
    for lay in range(6):                                          # they have all come to see how peaceful it is
        r = 196 + 40 * lay
        k = 17 + 4 * lay
        for m in range(k):
            a = math.tau * (m + 0.5 * (lay % 2)) / k
            if lay < 2 and abs(math.atan2(math.sin(a), math.cos(a))) < 0.22:
                continue
            q = r / (R + 12)
            v = F * math.cos(a) + S * math.sin(a)
            d = W.unit(UP * math.cos(q) + v * math.sin(q))
            f = W.unit(UP * math.sin(q) - v * math.cos(q)) * 1.0
            f = W.unit(-v + d * (v @ d))
            n += 1
            hue = (B, C, A)[lay % 3]
            person(w, d * (rise(d) + 5), W.unit(d - f * 0.10), f, hue, (W.BLUE, hue)[n % 2], (0.5, 2.5) if n % 4 == 0 else (0.5, 0.5), 0.88)


def camp(w):
    n = 0
    for m in range(16):                                           # somebody has started selling things
        a = math.tau * m / 16
        q = 1.02 + 0.06 * (m % 2)
        v = F * math.cos(a) + S * math.sin(a)
        d = W.unit(UP * math.cos(q) + v * math.sin(q))
        f = W.unit(UP - d * (UP @ d))
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        n += 1
        w.part = "tent"
        hue = (A, B, C, B)[m % 4]
        for i in range(6):
            b = math.tau * (i + 0.5) / 6
            u = f * math.cos(b) + s * math.sin(b)
            w.plate(c + d * 74 + u * 33, W.unit(u + d * 0.75), W.unit(d - u * 0.75), (39, 7, 66), hue if i % 2 else W.BLUE)
            if i not in (2, 3):
                w.plate(c + d * 26 + u * 58, u, d, (58, 7, 46), W.BLUE if i % 2 else hue)
        w.plate(c + d * 118, f, d, (6, 6, 34), C)

    def clear(d, x, z):
        return d @ UP > 0.28

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (rise(d) + 4)
        s = np.cross(d, f)
        if k % 3 == 0:                                            # and more of them are on the way, on camels
            w.part = "camel"
            hue = (C, B)[k // 3 % 2]
            w.plate(c + d * 58, d, f, (28, 30, 72), hue)
            w.plate(c + d * 84, d, f, (20, 26, 28), hue)
            w.plate(c + d * 74 + f * 50, s, W.unit(d + f * 0.6), (15, 15, 58), hue)
            w.plate(c + d * 102 + f * 74, d, f, (14, 14, 30), hue)
            for e in (-1, 1):
                for g in (-1, 1):
                    w.plate(c + d * 21 + f * 26 * e + s * 9 * g, f, d, (9, 9, 42), hue)
            w.plate(c + d * 114, f, d, (22, 15, 32), A)
            w.plate(c + d * 138, f, d, (15, 15, 15), W.BLUE)
        else:
            w.part = "dune"
            for i in range(-3, 4):
                y = 34 * (1 - (i / 3.6) ** 2)
                w.plate(c + s * 27 * i + d * y * 0.5 - f * 0.9 * i * i * 2, W.unit(d - f * 0.55), s, (56 - 3 * i * i, 10, 26), C if k % 2 else W.BLUE)
    spread(w, 92, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.55:
            return ("trodden", W.BLUE if (i + h) % 4 else C, (i + h) % 4 == 0, 0)
        return ("sand", (C if d @ F > -0.2 else A if d @ S > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(math.sin(1.5 * q)) < 0.25 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    him(w)
    pillar(w)
    ladder(w)
    crowd(w)
    camp(w)
    core(w)
    air.fill(w, "bucket", "rope", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="leaf")
    land.first(w, "beard", "bird", "him", "rail", "basket", "rope", "hat", "arm", "man", "ladder", "pillar", "tent", "camel", "dune", "trodden", "sand", "core", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 960, UP * 720, 104, UP),
    "him": look(UP * (R + 600) + F * 190 - S * 90, UP * (R + 500), 104, UP),
    "up": look(UP * (R + 96) + F * 236 + S * 84, UP * (R + 330) + F * 40, 110, UP),
    "down": look(UP * (R + 660) - F * 130 - S * 70, UP * R + F * 40, 108, F),
    "crowd": look(at_(-0.80, 60, 150)[0], UP * (R + 130), 104, at_(-0.4)[1]),
    "far": look(-F * 820 - S * 460 + UP * 860, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Sunkencity", "cytoplasm": ("Sunnyspell", "layers"), "sky": "Neighbour"}
FLORA = [
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Warthog", "Charge", 4), ("Litocranius", "Mass", 4), ("Monitor", "Space", 4), ("Heloderma", "Time", 4), ("Myrmeleon", "Charge", 4))]
HIVES = []
