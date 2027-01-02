"""a mountain pass with a revolving door
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "passdoor"
SEED = 4770
NAME = "Go Round Again, You Were Too Slow"
DESCRIPTION = "They have put a revolving door in the mountain pass, to keep the draught out. The clouds go round in it one at a time. A flock of sheep has got in with a bus. Somebody's grandfather has been going round since Tuesday and has got to like it."
ORIGIN = {
    "maker": "a mountain pass, with a dreadful draught",
    "today": "a door that goes round",
    "needs": "everybody to go one at a time",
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


def hs(w, c, u, f, hue, tile, fl=1, k=1.0, glass=None):
    """a house that can stand on anything"""
    s = np.cross(u, f)
    glass = glass if glass is not None else (C if hue != C else A)
    w.part = "roof"
    for e in (-1, 1):
        w.plate(c + (u * (48 * fl + 22) + s * 21 * e) * k, W.unit(u + s * 0.75 * e), f, (54 * k, 8 * k, 92 * k), tile)
    w.part = "door"
    w.plate(c + (f * 45 + u * 20) * k, f, u, (19 * k, 6 * k, 38 * k), tile)
    w.part = "window"
    for h in range(fl):
        for e in (-1, 1):
            for x in (-22, 22):
                w.plate(c + (s * 38 * e + f * x + u * (27 + 48 * h)) * k, s, u, (17 * k, 6 * k, 22 * k), glass)
            if h or e:
                w.plate(c + (f * 45 + s * 21 * e + u * (28 + 48 * h)) * k, f, u, (12 * k, 6 * k, 20 * k), glass)
    w.part = "house"
    for h in range(fl):
        for e in (-1, 1):
            w.plate(c + (s * 30 * e + u * (24 + 48 * h)) * k, s, f, (45 * k, 8 * k, 78 * k), hue)
            w.plate(c + (f * 37 * e + u * (24 + 48 * h)) * k, f, s, (45 * k, 8 * k, 50 * k), hue)


TALL = 330
WIDE = 232


def rise(d):
    return R + 12


def P(x, y, z):
    return UP * (R + 14 + z) + F * x + S * y


def door(w):
    for i in range(20):                                           # the drum, open at the front and the back
        a = math.tau * (i + 0.5) / 20
        if abs(math.cos(a)) > 0.72:
            continue
        o = F * math.cos(a) + S * math.sin(a)
        for h in range(8):
            w.part = "drum"
            w.plate(P(0, 0, 21 + 41 * h) + o * WIDE, o, UP, (70, 14, 39), C if (i + h) % 4 else W.BLUE)
    for r, n in ((WIDE, 24), (WIDE - 47, 19), (WIDE - 94, 14), (WIDE - 141, 9), (WIDE - 188, 5)):
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            o = F * math.cos(a) + S * math.sin(a)
            w.part = "lid"
            w.plate(P(0, 0, TALL + 16) + o * r, UP, o, (math.tau * r / n * 0.92, 14, 45), C if i % 4 else W.BLUE)
    for h in range(8):                                            # the post
        w.part = "post"
        hoop(w, P(0, 0, 21 + 41 * h), UP, F, 17, 6, 39, 10, (W.BLUE, C), tilt=0)
    for k in range(4):                                            # four leaves, and it is going round
        a = 0.42 + math.pi / 2 * k
        o = F * math.cos(a) + S * math.sin(a)
        n = np.cross(UP, o)
        for h in (0, 3, 7):
            for i in range(4):
                w.part = "leaf"
                w.plate(P(0, 0, 21 + 41 * h) + o * (45 + 46 * i), n, o, (17 if h != 3 else 12, 11, 44), C)
        for i in (0, 4):
            for h in range(8):
                w.part = "leaf"
                w.plate(P(0, 0, 21 + 41 * h) + o * (31 + 44.5 * i), n, UP, (13, 13, 40), C)
        for h in (1, 5):
            for i in range(2):
                w.part = "pane"
                w.plate(P(0, 0, 41 * h + 42) + o * (76 + 88 * i), n, W.unit(o + UP * 0.6), (6, 5, 74), W.BLUE)


def cloud(w, c, g, k, hue, part="cloud"):
    """puffs, and a face"""
    s = np.cross(UP, g)
    BL = [(0, 0, 0, 58), (0, 58, -10, 42), (0, -58, -10, 42), (0, 20, 34, 40)]
    for m, (x, y, z, r) in enumerate(BL):
        for i in range(5):
            la = math.pi * ((i + 0.5) / 5 - 0.5)
            rr = r * math.cos(la)
            n = max(4, round(math.tau * rr / 34))
            for j in range(n):
                a = math.tau * (j + 0.5 * (i % 2)) / n
                o = (g * math.cos(a) + s * math.sin(a)) * math.cos(la) + UP * math.sin(la)
                q = g * x + s * y + UP * z + o * r
                if any(np.linalg.norm(q - (g * X_ + s * Y_ + UP * Z_)) < R_ + 4 for v, (X_, Y_, Z_, R_) in enumerate(BL) if v != m):
                    continue
                w.part = part
                w.plate(c + q * k, o, W.unit(np.cross(o, UP if abs(o @ UP) < 0.9 else s)), (math.pi * r / 5 * 0.95 * k, 11, math.tau * rr / n * 0.93 * k), hue if (i + j) % 4 else W.BLUE)
    for e in (-1, 1):
        w.part = "face"
        w.plate(c + (g * 65 + s * 19 * e + UP * 8) * k, g, UP, (13 * k, 13, 20 * k), B)
    for i in (-1, 0, 1):
        w.plate(c + (g * 66 + s * 9 * i - UP * (15 - 3 * abs(i))) * k, g, s, (6 * k, 11, 9 * k), B)


def inside(w):
    a = 0.42 + math.pi / 4                                        # one cloud
    o = F * math.cos(a) + S * math.sin(a)
    cloud(w, P(0, 0, 205) + o * 138, W.unit(np.cross(UP, o)), 0.82, A)
    a += math.pi / 2                                              # the flock, and a bus
    o = F * math.cos(a) + S * math.sin(a)
    n = np.cross(UP, o)
    c = P(0, 0, 4) + o * 128
    for i in range(3):
        for h in range(2):
            for e in (-1, 1):
                w.part = "bus"
                w.plate(c + n * 40 * (i - 1) + o * 24 * e + UP * (33 + 34 * h), o, UP, (39, 9, 33), B if h == 0 or i % 2 else W.BLUE)
        w.plate(c + n * 40 * (i - 1) + UP * 88, UP, n, (52, 9, 39), B)
    for e in (-1, 1):
        w.plate(c + n * 62 * e + UP * 50, n, UP, (46, 9, 66), B)
        for i in (-1, 1):
            w.plate(c + n * 38 * i + o * 25 * e + UP * 11, o, UP, (22, 11, 22), W.BLUE)
    for k in range(9):
        a1 = a - 0.62 + 0.155 * k
        r = 80 + 95 * ((k * 5) % 9) / 9
        if abs(a1 - a) < 0.35:
            continue
        o1 = F * math.cos(a1) + S * math.sin(a1)
        sheep(w, P(0, 0, 0) + o1 * r, UP, W.unit(np.cross(UP, o1)), 0.8)
    a += math.pi / 2                                              # has got to like it
    o = F * math.cos(a) + S * math.sin(a)
    n = np.cross(UP, o)
    w.part = "folk"
    person(w, P(0, 0, 0) + o * 140, UP, n, C, B, (0.4, 2.2), 1.5)
    w.part = "bus"
    w.plate(P(0, 0, 30) + o * 140 - n * 34, UP, n, (52, 9, 46), A)
    w.plate(P(0, 0, 66) + o * 140 - n * 58, n, UP, (52, 9, 60), A)


def sheep(w, c, d, f, k):
    s = np.cross(d, f)
    w.part = "sheep"
    hoop(w, c + d * 24 * k, f, d, 13 * k, 6, 38 * k, 9, (W.BLUE, W.BLUE, A), tilt=0)
    w.plate(c + d * 32 * k + f * 27 * k, f, d, (15 * k, 13 * k, 18 * k), B)
    for e in (-1, 1):
        for i in (-1, 1):
            w.plate(c + d * 6 * k + f * 12 * i * k + s * 7 * e * k, f, d, (5 * k, 5 * k, 12 * k), B)


def hills(w):
    """the pass"""
    for e in (-1, 1):
        for i in range(9):
            t = -0.96 + 0.24 * i
            for m in range(2):
                y = (WIDE + 118 + 150 * m) * e
                tall = (390 if m == 0 else 480) * (0.86 + 0.2 * math.sin(2.1 * i + m + e))
                if m == 0 and abs(i - 4) < 1:
                    y = (WIDE + 100) * e
                c, d, f, s = at_(t, y, 0)
                c = d * (R + 14)
                for h in range(7):
                    q = (h + 0.5) / 7
                    r = 92 * (1 - q) ** 0.8 + 7
                    w.part = "snow" if q > 0.7 else "hill"
                    hoop(w, c + d * tall * q, d, f, r, max(5, round(math.tau * r / 47)), tall / 7 * 1.02, 14, ((W.BLUE, C) if q > 0.7 else ((B if e > 0 else A),) * 3 + (W.BLUE,)), tilt=0.22, off=0.4 * h)


def queue(w):
    for k, (t, y, z, hue) in enumerate(((0.72, 20, 190, A), (1.05, -30, 230, B), (1.40, 24, 180, A), (-0.75, -10, 200, C))):
        c, d, f, s = at_(t, y, 0)
        cloud(w, c + d * z, W.unit(-f), 0.95, hue)
    for k in range(9):                                            # the ones that are out
        c, d, f, s = at_(-0.70 - 0.09 * k, 60 * math.sin(2.2 * k), 0)
        sheep(w, c, d, W.unit(-f + s * 0.4 * math.sin(k)), 1.25)
    for e in (-1, 1):
        c, d, f, s = at_(0.62, 118 * e, 0)
        w.part = "folk"
        person(w, c, d, W.unit(-f), (A, B)[e > 0], C, (0.4, 1.9 if e > 0 else 0.3), 1.35)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return abs(t) < 1.1 and abs(y) < 640 or abs(t) < 2.0 and abs(y) < 80

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            for h, r in ((0, 30), (1, 22), (2, 13)):
                w.part = "tree"
                hoop(w, c + d * (36 + 27 * h), d, f, r, 7 - h, 30, 9, (B, B, W.BLUE) if k % 4 == 1 else (A, A, W.BLUE), tilt=0.5)
            w.plate(c + d * 14, f, d, (10, 10, 26), C)
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, A)[k // 2 % 3], (B, C, C)[k // 2 % 3], 1, 1.05, A)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(y) < 74 and abs(t) < 2.0:
            return ("road", C, False, 0)
        return ("land", ((B if d @ S > 0 else A) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(lat) < 0.2 else ((C if lat > 0 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    inside(w)
    door(w)
    queue(w)
    hills(w)
    rest(w)
    core(w)
    air.fill(w, "cloud", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="case")
    land.first(w, "face", "pane", "sheep", "folk", "post", "leaf", "bus", "drum", "lid", "cloud", "snow", "hill", "window", "door", "house", "roof", "tree", "road", "land", "core", "core")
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
    "whole": look(F * 960 + UP * 780, UP * 560, 106, UP),
    "door": look(P(520, 40, 230), P(0, 0, 170), 106, UP),
    "in": look(P(215, 60, 190), P(-60, -20, 130), 112, UP),
    "bus": look(P(330, -150, 210), P(-40, 60, 100), 108, UP),
    "queue": look(at_(1.75, 40, 330)[0], at_(0.6, 0, 200)[0], 106, at_(1.2)[1]),
    "out": look(at_(-1.25, 30, 230)[0], at_(-0.35, 0, 170)[0], 108, at_(-0.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Steam", "cytoplasm": ("Meadow", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Charge", 4), ("Rootvole", "Time", 3), ("Tyrannosaurus", "Mass", 2), ("Greyhound", "Space", 4), ("Llama", "Space", 2))]
HIVES = []
