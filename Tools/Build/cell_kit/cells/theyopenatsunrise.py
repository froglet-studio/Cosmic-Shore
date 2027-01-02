"""Two hundred and fifty umbrellas, each as big as a house, that open all together in the morning.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "theyopenatsunrise"
SEED = 4562
NAME = "It Takes Them Three Minutes and Nobody Talks"
DESCRIPTION = "A white courtyard so wide that it takes a quarter of an hour to walk over it, and so hot that somebody has planted umbrellas in it, two hundred and fifty of them on pillars, which fold up like lilies at sunset and open at sunrise edge to edge. Fly along underneath between the pillars."
ORIGIN = {
    "maker": "somebody who had stood there at midday",
    "today": "two hundred and fifty motors, all very quiet",
    "needs": "the sun, at about ten to six",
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


SUN = W.unit(F * 0.72 + UP * 0.66 + S * 0.12)


def rise(d):
    return R + 8


def awake(d):
    """nought is shut and one is open; the light is on its way round"""
    return smooth(-0.05, 0.62, d @ SUN)


def rows():
    n = 0
    for h in range(-4, 5):
        q = 0.176 * h
        m = 2 * int(math.tau * math.cos(q) / 0.182 / 2)
        for i in range(m):
            t = math.tau * (i + 0.5 * (h % 2)) / m
            n += 1
            yield n, W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q))


def umbrellas(w):
    for n, d in rows():
        f = turned(d, S)
        s = np.cross(d, f)
        c = d * (R + 12)
        w.part = "pillar"
        for h in range(3):
            w.plate(c + d * (15 + 29 * h), f, d, (13 - 2 * h, 13 - 2 * h, 28), W.BLUE if h else B)
        o = awake(d)
        a = 0.10 + 1.18 * o
        w.part = "canopy"
        for k in range(4):
            q = (f, s, -f, -s)[k]
            g = (s, -f, -s, f)[k]
            v = d * math.cos(a) + q * math.sin(a)
            nn = d * math.sin(a) - q * math.cos(a)
            for m in range(4):
                r = 13 + 13.4 * m
                wide = max(11.0 - m, 2 * r * math.sin(a) * 0.99)
                hue = (W.BLUE, C, W.BLUE, C)[m] if o > 0.5 else (B, W.BLUE, B, B)[m]
                w.plate(c + d * 92 + q * 4 + v * r, nn, v, (wide, 7, 12.8), hue)
        if o > 0.93 and n % 2:
            w.part = "lamp"
            w.plate(c + d * 83 + f * 9, f, d, (7, 6, 12), A)


def towers(w):
    for k in range(8):
        e = 1 if k % 2 else -1
        t = math.tau * (k // 2) / 4 + 0.35
        d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(0.92) + S * math.sin(0.92) * e)
        f = turned(d, -S * e)
        c = d * (R + 8)
        w.part = "tower"
        for h in range(11):
            r = (29, 29, 27, 27, 25, 34, 22, 22, 20, 28, 15)[h]
            hoop(w, c + d * (14 + 26 * h), d, f, r, 8, 24 if h not in (5, 9) else 13, 8, (B, W.BLUE) if h in (5, 9) else (C, C, W.BLUE, C), off=0.5 * (h % 2))
        for h in range(4):
            hoop(w, c + d * (302 + 15 * h), d, f, (15, 12, 7, 3)[h], (6, 5, 4, 3)[h], 15, 6, (A,), tilt=(-0.3, 0.5, 1.0, 1.4)[h])
    w.part = "arcade"
    for e in (-1, 1):                                             # all the way round the edge, there is shade in here too
        for i in range(40):
            t = math.tau * i / 40
            u = UP * math.cos(t) + F * math.sin(t)
            f = F * math.cos(t) - UP * math.sin(t)
            q = 0.86
            d = W.unit(u * math.cos(q) + S * e * math.sin(q))
            c = d * (R + 8)
            w.plate(c + d * 28, f, d, (11, 15, 52), C)
            for g in (-1, 1):
                w.plate(c + f * 13 * g + d * 63, W.unit(d + f * g * 1.0), S, (22, 7, 20), B if i % 2 else W.BLUE)
            w.plate(c + d * 80, d, f, (24, 9, 46), C)


def people(w):
    w.part = "man"
    for i, v in enumerate(W.fibonacci(330)):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        if abs(d @ S) > 0.7:
            continue
        o = awake(d)
        if o < 0.2 and i % 4:                                     # they are not up yet
            continue
        up = i % 5 == 0
        person(w, d * (R + 12), d, turned(d, SUN + S * math.sin(3 * i)), (A, B, W.BLUE)[i % 3], (C, W.BLUE, A)[i % 3], (2.5, 2.5) if up else (0.4, 0.4), 0.74 if i % 6 else 0.46)
    w.part = "cart"
    for i in range(9):                                            # somebody has to do the floor, before
        t = math.tau * (i + 0.3) / 9
        d = W.unit(UP * math.cos(t) + F * math.sin(t) + S * 0.1 * math.sin(4 * i))
        f = turned(d, F * math.cos(t) - UP * math.sin(t))
        w.plate(d * (R + 26), d, f, (26, 22, 40), A)
        hoop(w, d * (R + 15) + f * 24, d, f, 11, 7, 6, 7, (W.BLUE,))


def floor(w):
    def paint(d, i, h):
        if abs(d @ S) > 0.79:
            return ("roofs", (B if (i + h) % 3 else W.BLUE), (i + h) % 2 == 0, 0)
        t = math.atan2(d @ F, d @ UP)
        star = abs(math.sin(9 * t) * math.sin(9 * math.asin(max(-1.0, min(1.0, d @ S)))))
        return ("floor", (A if d @ SUN > 0.1 else B if d @ SUN > -0.45 else C) if star > 0.42 else W.BLUE, (i + h) % 4 == 0, 0)
    ground(w, rise, 66, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(4 * q) * math.sin(4 * lat)) > 0.62 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    umbrellas(w)
    towers(w)
    people(w)
    floor(w)
    core(w)
    land.first(w, "hat", "man", "lamp", "cart", "canopy", "pillar", "tower", "arcade", "floor", "roofs", "core", "core")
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
    "whole": look(F * 640 + S * 520 + UP * 640, UP * 60, 104, UP),
    "under": look(SUN * 556 + S * 30, W.unit(SUN + UP * 0.6 - S * 0.02) * 548, 106, SUN),
    "over": look(W.unit(SUN + S * 0.5) * 800, W.unit(SUN - S * 0.1) * 560, 100, SUN),
    "edge": look(W.unit(UP - F * 0.32 + S * 0.24) * 700, W.unit(UP + F * 0.2) * 560, 104, UP),
    "shut": look(W.unit(-F + UP * 0.35 - S * 0.12) * 583, W.unit(-F - UP * 0.2 - S * 0.12) * 562, 104, W.unit(-F + UP * 0.4)),
    "far": look(-F * 620 + S * 480 + UP * 660, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Zellige", "cytoplasm": ("Petal", "even"), "sky": "Elder"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Ocotillo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("AntLion", "Time", 4), ("Ostrich", "Mass", 2), ("DesertLocust", "Space", 4), ("Basilisk", "Charge", 4), ("Fennec", "Charge", 4))]
HIVES = []
