"""A hill that has pockets, and what was in them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillpockets"
SEED = 4810
NAME = "Turn Out Your Pockets"
DESCRIPTION = "Turn out your pockets, says the policeman, and the hill does. There is a lake, a piece of string, two sheep, half a castle, and somebody's Sunday. It says that it was looking after them."
ORIGIN = {
    "maker": "a hill, for safe keeping",
    "today": "two pockets, and a policeman",
    "needs": "none of it back, really",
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


def rise(d):
    return R + 12


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


PROFILE = ((-52, 270), (-8, 290), (36, 300), (80, 302), (124, 298), (168, 290), (212, 280), (256, 268), (300, 252), (344, 232), (386, 204), (424, 168), (454, 124), (474, 74))


def hill(w):
    for h, (a, b) in enumerate(zip(PROFILE, PROFILE[1:])):
        z, r = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(8, round(math.tau * r / 46))
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            o = F * math.cos(q) + S * math.sin(q)
            u = W.unit(UP * (b[0] - a[0]) + o * (b[1] - a[1]))
            nn = W.unit(o * (b[0] - a[0]) - UP * (b[1] - a[1]))
            if h < 5:
                hue = C if (i + 2 * h) % 5 else W.BLUE
            elif h == 5:                                          # a belt
                hue = B
            else:                                                 # fields
                hue = A if (int(q * 2.4) + h // 3) % 3 else W.BLUE
            w.part = "belt" if h == 5 else ("trouser" if h < 5 else "hill")
            w.plate(UP * (R + 12 + z) + o * r, nn, u, (math.tau * r / n * 0.96, 15, L * 0.97), hue)
    w.part = "belt"
    w.plate(P(308, 0, 190), F, UP, (84, 12, 62), C)
    w.plate(P(318, 0, 190), F, UP, (46, 10, 30), W.BLUE)
    for e in (-1, 1):
        w.part = "face"                                           # it is a little embarrassed
        w.plate(P(278, 74 * e, 330), W.unit(F + UP * 0.35 + S * 0.24 * e), W.unit(UP - F * 0.35), (64, 13, 64), W.BLUE)
        w.plate(P(290, 74 * e + 12, 324), W.unit(F + UP * 0.35 + S * 0.24 * e), W.unit(UP - F * 0.35), (28, 12, 28), B)
        for m in range(3):
            w.plate(P(268 - 4 * abs(m - 1), 74 * e + 25 * (m - 1), 384 + (6 * (m - 1) * -e)), W.unit(F + UP * 0.4), W.unit(S - UP * 0.24 * e), (14, 18, 26), B)
        for m in range(2):
            w.part = "cheek"
            w.plate(P(281 - 8 * m, (128 + 34 * m) * e, 272), W.unit(F + UP * 0.2 + S * 0.6 * e), UP, (28, 12, 32), C)
    for h in range(3):
        w.part = "face"
        w.plate(P(292 + 9 * h, 0, 312 - 24 * h), F, UP, (30 + 11 * h, 32, 23), C)
    for m in range(5):
        w.plate(P(294 - 2 * abs(m - 2), 26 * (m - 2), 238 + 5 * (-1) ** m), F, W.unit(S + UP * 0.3 * (-1) ** m), (14, 13, 27), B)
    for k in range(19):                                           # hair
        a = 2.39996 * k
        r = 30 * math.sqrt(k + 0.3)
        z = 494 - 0.0034 * r * r - 0.10 * r
        c = P(r * math.cos(a), r * math.sin(a), z)
        u = W.unit(UP * 260 + F * r * math.cos(a) + S * r * math.sin(a))
        for h, rr in ((0, 23), (1, 15)):
            w.part = "tree"
            hoop(w, c + u * (18 + 31 * h), u, W.unit(np.cross(u, S)), rr, 6 - h, 33, 9, (B, B, W.BLUE), tilt=0.45)
    for e in (-1, 1):                                             # both of them, please
        pts = (P(0, 306 * e, 130), P(6, 362 * e, 118), P(10, 412 * e, 78), P(12, 440 * e, 20), P(12, 450 * e, -40), P(12, 452 * e, -92))
        rs = (48, 70, 88, 94, 82, 46)
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            v = W.unit(b - a)
            L = float(np.linalg.norm(b - a))
            r = (rs[k] + rs[k + 1]) / 2
            w.part = "pocket"
            hoop(w, (a + b) / 2, v, F, r, round(math.tau * r / 38), L * 0.95, 12, (A, A, W.BLUE) if k % 2 else (A,), tilt=math.atan((rs[k + 1] - rs[k]) / L), off=k % 2)


def sheep(w, c, u, f):
    s = np.cross(u, f)
    for k, (x, r) in enumerate(((-26, 24), (0, 31), (26, 25))):
        w.part = "sheep"
        hoop(w, c + u * 52 + f * x, f, u, r, round(math.tau * r / 21), 25, 11, (W.BLUE, W.BLUE, C), tilt=0)
    w.plate(c + u * 66 + f * 52, f, u, (24, 24, 32), B)
    for e in (-1, 1):
        w.plate(c + u * 78 + f * 52 + s * 20 * e, u, s, (10, 7, 18), B)
        for g in (-1, 1):
            w.plate(c + u * 12 + f * 20 * g + s * 13 * e, f, u, (9, 9, 26), B)


def found(w):
    c, d, f, s = at_(0.98, 0, 0)                                  # a lake
    for m, r in enumerate((20, 56, 92)):
        n = max(5, round(math.tau * r / 36))
        for i in range(n):
            a = math.tau * (i + 0.5 * m) / n
            o = f * math.cos(a) + s * math.sin(a)
            e = W.unit(c + o * r)
            w.part = "lake"
            w.plate(e * (rise(e) + 10), e, W.unit(np.cross(o, e)), (34, 9, math.tau * r / n * 0.95), A)
    for i in range(20):
        a = math.tau * i / 20
        o = f * math.cos(a) + s * math.sin(a)
        e = W.unit(c + o * 122)
        w.part = "rim"
        w.plate(e * (rise(e) + 13), W.unit(e + o * 0.3), W.unit(np.cross(o, e)), (22, 16, 36), C if i % 2 else W.BLUE)
    pts = []                                                      # a piece of string
    for i in range(46):
        q = i / 45
        t = 1.30 + 0.20 * math.sin(11 * q) + 0.10 * q
        y = -290 + 560 * q
        pts.append(at_(t, y, 11)[0])
    for a, b in zip(pts, pts[1:]):
        w.part = "string"
        w.plate((a + b) / 2, W.unit(a), W.unit(b - a), (11, 11, float(np.linalg.norm(b - a)) * 1.0), C)
    for t, y in ((0.86, 172), (1.02, 214)):                       # two sheep
        c, d, f, s = at_(t, y, 0)
        sheep(w, c, d, W.unit(-f + s * 0.6))
    c, d, f, s = at_(1.0, -258, 0)                                # half a castle
    for i in range(3):
        a = -0.9 + 0.9 * i
        p = c + s * 92 * math.sin(a) + f * 62 * math.cos(a)
        for h in range(4 - (i == 2)):
            w.part = "castle"
            hoop(w, p + d * (20 + 38 * h - 4), d, f, 30, 8, 37, 9, (B, B, W.BLUE) if h % 2 else (B,), tilt=0, off=h % 2)
        for m in range(4):
            g = math.tau * m / 4
            w.plate(p + d * (20 + 38 * (4 - (i == 2)) - 9) + (f * math.cos(g) + s * math.sin(g)) * 30, f * math.cos(g) + s * math.sin(g), d, (20, 9, 16), C)
    for i in range(2):
        a = -0.45 + 0.9 * i
        for h in range(2):
            w.plate(c + s * 80 * math.sin(a) + f * 60 * math.cos(a) + d * (18 + 36 * h), W.unit(f * math.cos(a) + s * math.sin(a)), d, (30, 11, 34), C)
    c, d, f, s = at_(1.62, 30, 0)                                 # somebody's Sunday
    for i in range(-2, 3):
        for j in range(-2, 3):
            w.part = "rug"
            w.plate(c + f * 38 * i + s * 38 * j + d * (7 - (i * i + j * j) * 1.5), W.unit(d + (f * i + s * j) * 0.08), f, (36, 7, 36), B if (i + j) % 2 else W.BLUE)
    for k in range(3):
        w.part = "folk"
        a = 2.1 * k
        person(w, c + (f * math.cos(a) + s * math.sin(a)) * 62 + d * 6, d, -W.unit(f * math.cos(a) + s * math.sin(a)), (A, C, A)[k], (C, A, W.BLUE)[k], (1.5, 0.6), 0.9)
    for h in range(2):
        w.part = "cake"
        hoop(w, c + d * (22 + 22 * h), d, f, 26 - 9 * h, 7, 20, 8, (C, W.BLUE), tilt=0.1)


def law(w):
    c, d, f, s = at_(0.80, -128, 0)                               # the policeman
    g = W.unit(-f + s * 0.4)
    w.part = "folk"
    person(w, c, d, g, B, B, (1.4, 1.5), 2.2)
    w.part = "book"
    w.plate(c + d * 176 + g * 66, W.unit(d - g * 0.6), g, (46, 8, 58), W.BLUE)


def rest(w):
    found(w)
    law(w)
    for k in range(13):                                           # just passing
        a = 1.15 + 0.32 * k
        q = 0.98 + 0.07 * (k % 3)
        d = W.unit(UP * math.cos(q) + (F * math.cos(a + 0.5) + S * math.sin(a + 0.5)) * math.sin(q))
        if abs(d @ S) > 0.62 and abs(d @ F) < 0.35:
            continue
        w.part = "folk"
        person(w, d * rise(d), d, W.unit(turned(d, UP)), (C, W.BLUE, A)[k % 3], (B, C, B)[k % 3], (0.6, 2.4) if k % 3 == 1 else (1.2, 1.2), 1.05)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        return d @ UP > 0.44 or 0 < t < 1.95 and abs(y) < 380

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.3)
        c = d * rise(d)
        if k % 3 == 0:
            for h, r in ((0, 70), (1, 58), (2, 38)):              # a smaller one, that has got nothing in its pockets, honestly
                w.part = "hill"
                hoop(w, c + d * (18 + 38 * h), d, f, r, round(math.tau * r / 40), 42, 13, (C, C, W.BLUE) if h == 0 else (A, A, W.BLUE), tilt=(0.1, 0.4, 0.8)[h], off=h % 2)
        elif k % 3 == 1:
            hs(w, c + d * 3, d, f, (B, W.BLUE)[k % 2], (C, B)[k % 2], 1 + k % 2, 1.05, A)
        else:
            for h, r in ((0, 36), (1, 28), (2, 17)):
                w.part = "tree"
                hoop(w, c + d * (44 + 32 * h), d, f, r, 8 - h, 34, 10, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 14, f, d, (12, 12, 28), C)
    spread(w, 158, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", (B if d @ UP > 0.35 else C) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if lat > 0 else B) if int(q * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hill(w)
    rest(w)
    core(w)
    air.fill(w, "button", "rope", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="key")
    land.first(w, "face", "cheek", "book", "folk", "cake", "rug", "sheep", "string", "rim", "lake", "castle", "pocket", "belt", "tree", "trouser", "hill", "window", "door", "house", "roof", "land", "core", "core")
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
    "whole": look(P(860, 330, 470), P(0, 0, 200), 104, UP),
    "front": look(P(610, -20, 330), P(0, 0, 220), 106, UP),
    "turned": look(at_(1.72, 40, 300)[0], P(120, 0, 150), 106, at_(1.1)[1]),
    "pocket": look(P(330, 560, 190), P(0, 380, 20), 106, UP),
    "law": look(at_(1.14, -40, 150)[0], P(200, -40, 260), 110, at_(0.7)[1]),
    "top": look(P(-420, 260, 660), P(0, 0, 400), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Tussock", "cytoplasm": ("Hedgerow", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Space", 4), ("Protoceratops", "Mass", 2), ("Caddis", "Time", 4), ("Anhinga", "Charge", 4), ("Styracosaurus", "Space", 2))]
HIVES = []
