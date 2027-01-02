"""A golden peacock as big as a tree, sitting in a golden tree, that opens its tail when the clock strikes.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wednesdaysatseven"
SEED = 4396
NAME = "He Only Does It on Wednesdays Now"
DESCRIPTION = "A prince gave it to a queen, and it came in boxes, and somebody had lost a good many of the bits. First the owl turns its head, and rings some bells. Then he stretches his neck, and up it goes, all of it, and he turns right round, so that you see the back as well, which is silver. Then the cockerel crows. The mushroom is the clock. Everybody always misses the mushroom."
ORIGIN = {
    "maker": "a prince who wanted a queen to remember him",
    "today": "a golden bird, a golden tree, and some boxes",
    "needs": "somebody who could find the rest of the bits",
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


HIGH = 236.0                                              # where he sits


def rise(d):
    return table(d, 350, 1.0)


def peacock(w):
    c = G(0, HIGH, 0)
    P = lambda a, y, b=0.0: c + S * a + UP * y + F * b            # a is out towards you, b is across
    w.part = "body"
    for h, (a, y, r) in enumerate(((-6, 16, 24), (6, 34, 33), (18, 56, 33), (28, 78, 25))):
        v = W.unit(UP + S * (0.4 - 0.12 * h))
        hoop(w, P(a, y), v, F, r, 11, 25, 8, (C, C, W.BLUE) if h % 2 else (C,), off=0.5 * (h % 2), tilt=(-0.4, -0.1, 0.1, 0.4)[h])
    w.part = "neck"
    for h in range(5):
        a, y = 34 + 9 * math.sin(0.7 * h), 98 + 21 * h
        hoop(w, P(a, y), UP, F, 16 - 1.4 * h, 8, 20, 6, (C, W.BLUE, C, C), off=0.5 * (h % 2))
    w.part = "head"
    hoop(w, P(46, 208), S, UP, 14, 8, 25, 6, (C,))
    w.plate(P(66, 206), S, UP, (13, 14, 15), C)
    w.plate(P(80, 203), UP, S, (8, 8, 19), W.BLUE)
    for g in (-1, 1):
        w.plate(P(51, 212, 17 * g), F * g, UP, (9, 5, 9), B)
    w.part = "crest"
    for m in range(5):
        v = W.unit(UP + F * 0.27 * (m - 2) - S * 0.2)
        stick(w, P(42, 222) + v * 2, P(42, 222) + v * 30, 3.4, 3.4, C)
        w.plate(P(42, 222) + v * 36, S, v, (9, 4, 11), A)
    w.part = "leg"
    for g in (-1, 1):
        stick(w, P(4, -26, 13 * g), P(4, 4, 13 * g), 7, 7, W.BLUE)
    # and up it goes, all of it
    n = 21
    for i in range(n):
        q = math.pi * (0.03 + 0.94 * i / (n - 1))
        v = F * math.cos(q) + UP * math.sin(q)
        s = np.cross(v, S)
        long = 262 + (16 if i % 2 else 0)
        for h in range(4):
            r = 58 + (long - 74) * h / 4
            t = (long - 74) / 4
            o = P(-16 - 0.05 * r, 44) + v * (r + t / 2)
            wide = math.pi * 0.94 / (n - 1) * (r + t / 2)
            w.part = "feather"
            w.plate(o, S, v, (wide * 0.90, 6, t * 0.92), A if (h + i) % 2 else B)
            w.part = "silver"                                     # so that you see the back as well
            w.plate(o - S * 13, -S, v, (wide * 0.62, 5, t * 0.8), W.BLUE)
        w.part = "eye"
        o = P(-30, 44) + v * long
        hoop(w, o, S, v, 15, 8, 9, 6, (C,))
        w.plate(o + S * 2, S, W.unit(v + s), (14, 7, 14), A if i % 2 else B)


def tree(w):
    pts = [G(0, 0, -8), G(14, 62, -14), G(-10, 128, -4), G(4, 190, -8), G(0, 214, -4)]
    w.part = "trunk"
    for k in range(4):
        v = W.unit(pts[k + 1] - pts[k])
        for h in range(2):
            hoop(w, pts[k] + (pts[k + 1] - pts[k]) * (h + 0.5) / 2, v, F, 40 - 6 * k, 9, np.linalg.norm(pts[k + 1] - pts[k]) / 2 * 0.95, 9, (C, C, W.BLUE), off=0.5 * h)
    for g, y, far, up in ((-1, 104, 190, 60), (1, 82, 200, 74), (-1, 170, 118, -34), (1, 164, 126, -30)):
        w.part = "bough"
        p = G(0, y, -6)
        for k in range(5):
            q = G(g * far * (k + 1) / 5, y + up * math.sin(math.pi / 2 * (k + 1) / 5), 9 * math.sin(2 * k + g))
            stick(w, p, p + (q - p) * 0.96, 21 - 2.6 * k, 21 - 2.6 * k, C)
            w.part = "leaf"
            for m in range(4):
                u = W.unit(UP * math.cos(1.7 * m + k) + S * math.sin(1.7 * m + k) + F * g * 0.5)
                w.plate(q + u * 25, W.unit(np.cross(u, F)), u, (17, 4, 27), (C, W.BLUE, A)[(m + k) % 3])
            w.part = "bough"
            p = q


def others(w):
    c = G(-190, 172, 6)                                           # the owl goes first
    w.part = "cage"
    for k in range(12):
        q = math.tau * k / 12
        v = F * math.cos(q) + S * math.sin(q)
        for h in range(4):
            e = -1.0 + 0.62 * h
            u = v * math.cos(e) + UP * math.sin(e)
            w.plate(c + UP * 34 + u * 45, u, W.unit(np.cross(np.cross(v, UP), u)), (4, 4, 27), W.BLUE)
    w.part = "owl"
    hoop(w, c + UP * 24, UP, S, 15, 8, 33, 6, (C, B))
    w.plate(c + UP * 53, UP, S, (30, 22, 25), C)
    for g in (-1, 1):
        w.plate(c + UP * 54 + S * 15 + F * 8 * g, S, UP, (12, 5, 12), A)
    w.part = "chime"
    for k in range(8):
        q = math.tau * k / 8
        hoop(w, c + UP * (-22 - 5 * (k % 2)) + F * 30 * math.cos(q) + S * 30 * math.sin(q), UP, F, 7, 6, 13, 3, (C,), tilt=-0.4)
    c = G(206, 176, 4)                                            # and he goes last
    w.part = "cockerel"
    for h, (a, y, r) in enumerate(((-9, 16, 15), (4, 30, 18), (14, 49, 12), (17, 65, 9))):
        hoop(w, c + S * a + UP * y, W.unit(UP + S * 0.3), F, r, 8, 18, 6, (B, C, B, W.BLUE), off=0.5 * (h % 2))
    w.plate(c + S * 24 + UP * 81, S, UP, (13, 19, 15), B)
    w.plate(c + S * 38 + UP * 83, W.unit(UP - S * 0.4), S, (6, 6, 13), C)
    for m in range(3):
        w.plate(c + S * (15 + 8 * m) + UP * 94, F, UP, (7, 4, 12), C)
    for m in range(5):
        v = W.unit(-S * (0.4 + 0.25 * m) + UP * (1.1 - 0.2 * m))
        w.plate(c - S * 13 + UP * 24 + v * 32, W.unit(np.cross(v, F)), v, (9, 5, 48), (A, C)[m % 2])
    w.part = "mushroom"                                           # you missed it
    for x, k in ((-62, 1.0), (-104, 0.6), (74, 0.7)):
        o = G(x, 0, 92)
        hoop(w, o + UP * 26 * k, UP, F, 10 * k, 7, 50 * k, 6, (W.BLUE,))
        for h in range(3):
            hoop(w, o + UP * (52 + 9 * h) * k, UP, F, (37 - 10 * h) * k, 11, 17 * k, 6, (C, W.BLUE) if h == 1 else (C,), tilt=0.35 + 0.35 * h)
    w.part = "dial"
    for k in range(12):
        q = math.tau * k / 12
        v = S * math.cos(q) + F * math.sin(q)
        w.plate(G(-62, 87, 92) + v * 15, UP, v, (3.5, 4, 8), A if k % 3 else B)


def pavilion(w):
    w.part = "column"
    for k in range(12):
        q = math.tau * (k + 0.5) / 12
        x, z = 316 * math.cos(q), 316 * math.sin(q)
        for h in range(6):
            hoop(w, G(x, 24 + 46 * h, z), UP, F, 13, 7, 44, 6, (W.BLUE, B), off=0.5 * (h % 2))
        w.part = "rib"
        v = F * math.cos(q) + S * math.sin(q)
        for h in range(5):
            e = 0.12 + 0.27 * h
            u = v * math.cos(e) + UP * math.sin(e) * 0.95
            t = W.unit(-v * math.sin(e) + UP * math.cos(e) * 0.95)
            w.plate(G(0, 278, 0) + u * 318, W.unit(v * math.cos(e) + UP * math.sin(e)), t, (12, 12, 82), B)
        w.part = "column"
    w.part = "ring"
    for r, y in ((316, 286), (62, 578)):
        n = 24 if r > 100 else 9
        hoop(w, G(0, y, 0), UP, F, r, n, 24, 11, (C, B))


def visitors(w):
    w.part = "floor"
    for r in range(3):
        n = 14 + 8 * r
        for k in range(n):
            q = math.tau * (k + 0.5 * (r % 2)) / n
            v = F * math.cos(q) + S * math.sin(q)
            w.plate(G(0, 3, 0) + v * (134 + 58 * r), UP, v, (math.tau * (134 + 58 * r) / n * 0.93, 5, 54), (B, W.BLUE)[(k + r) % 2])
    for k in range(22):
        q = -0.55 + 1.1 * k / 21 + math.pi / 2 + 0.6 * math.sin(2.4 * k)
        r = 214 + 40 * math.sin(3.3 * k)
        v = F * math.cos(q) + S * math.sin(q)
        person(w, G(0, 6, 0) + v * r, UP, -v, (A, C, B)[k % 3], (W.BLUE, C)[k % 2], ((0.4, 2.2), (0.4, 0.4), (1.5, 1.5))[k % 3], 0.62)


def palace(w):
    def clear(d, x, z):
        return d @ UP > 0.50

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        if k % 4 == 1:                                            # the garden
            w.part = "bush"
            for h in range(3):
                hoop(w, c + d * (16 + 25 * h), d, f, 27 - 8 * h, 8, 24, 6, (A,), tilt=0.4)
            return
        home(w, d, f, (W.BLUE, B)[k % 2], (C, A)[k % 2], 0.95, 1 + k % 3, C)
    spread(w, 150, clear, put)


def ground_(w):
    def paint(d, i, h):
        if d @ UP > 0.50:
            return ("land", A if (i + h) % 4 else W.BLUE, False, 0)
        if d @ S > 0:
            return ("land", B, (i + h) % 2 == 0, 0)
        return ("land", C if d @ F > 0 else A, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    peacock(w)
    others(w)
    tree(w)
    pavilion(w)
    visitors(w)
    palace(w)
    ground_(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    peacock(w)
    others(w)
    tree(w)
    pavilion(w)
    visitors(w)
    palace(w)
    ground_(w)
    core(w)
    air.fill(w, "feather", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="tree")
    land.first(w, "hat", "arm", "man", "eye", "crest", "head", "neck", "leg", "body", "dial", "mushroom", "owl", "chime", "cage", "cockerel", "feather", "silver", "bough", "trunk", "leaf", "ring", "rib", "column", "floor", "bush", "window", "roof", "house", "land", "core", "core")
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
    "whole": look(F * 420 + S * 1000 + UP * 1010, UP * 640, 104, UP),
    "tail": look(G(50, 190, 278), G(0, 290, -10), 104, UP),
    "under": look(G(-120, 70, 200), G(0, 330, 0), 104, UP),
    "silver": look(G(70, 300, -260), G(0, 300, 0), 104, UP),
    "mushroom": look(G(-120, 122, 168), G(-40, 90, 60), 104, UP),
    "far": look(-F * 860 - S * 700 + UP * 760, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Firebird", "cytoplasm": ("Showingoff", "even"), "sky": "Moonrise"}
FLORA = [
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phyllosoma", "Charge", 4), ("Corythosaurus", "Space", 2), ("Ichneumon", "Mass", 4), ("Manatee", "Time", 2), ("Colinus", "Time", 4))]
HIVES = []
