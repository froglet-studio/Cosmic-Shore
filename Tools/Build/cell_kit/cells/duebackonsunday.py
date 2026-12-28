"""Nine camels carrying a library across a desert, with the shelves on their backs and forty children running to meet it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "duebackonsunday"
SEED = 4420
NAME = "This One Is Due Back When the Camel Is"
DESCRIPTION = "There is no road and there are no buses, so the library walks. Nine camels bring it, two boxes to a camel, four hundred books, and a tent to read them in. It comes on a Monday every two weeks. The camels do not think much of books. The one in front has eaten the end of a detective story, and there are forty children who would all like to know who did it."
ORIGIN = {
    "maker": "a teacher with no road",
    "today": "nine camels and four hundred books",
    "needs": "a Monday, every two weeks",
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


def rise(d):
    x, z = flat(d) if d @ UP > 0.05 else (0, 900)
    a = min(1.0, max(0.0, abs(z) - 118) / 120)
    return R + 12 + 78 * a * (0.5 + 0.5 * math.sin(6 * (d @ F) + 3.2 * math.sin(3 * (d @ S)) + 1.1)) ** 1.5


def path(t, z=0.0):
    d = W.unit(UP * math.cos(t) + F * math.sin(t) + S * z / R)
    f = turned(d, F * math.cos(t) - UP * math.sin(t))
    return d * (R + 14), d, f


def camel(w, c, u, f, hue, K, k, load=True, eats=False):
    s = np.cross(u, f)
    P = lambda a, y, b=0.0: c + (f * a + u * y + s * b) * K
    if eats:                                                      # that was the last chapter
        w.part = "eaten"
        o = P(112, 88)
        for g in (-1, 1):
            w.plate(o + s * 10 * g * K, W.unit(s * g * 0.8 - f + u * 0.2), u, (21 * K, 3, 27 * K), W.BLUE)
            w.plate(o + s * 11 * g * K + f * 4 * K, W.unit(s * g * 0.8 - f + u * 0.2), u, (24 * K, 3, 30 * K), C)
        for m in range(7):
            w.plate(o - u * (24 + 12 * m) * K + f * 9 * math.sin(2.1 * m) * K + s * 9 * math.cos(1.7 * m) * K, W.unit(u + f * math.sin(m)), W.unit(s + f * 0.3 * m), (8 * K, 2, 7 * K), W.BLUE)
    w.part = "head"
    w.plate(P(76, 116), u, W.unit(f - u * 0.2), (19 * K, 20 * K, 30 * K), hue)
    w.plate(P(101, 109), u, W.unit(f - u * 0.3), (15 * K, 13 * K, 15 * K), hue)
    for g in (-1, 1):
        w.plate(P(80, 119, 12.5 * g), s * g, f, (6 * K, 3, 8 * K), C if hue != C else B)
        w.plate(P(63, 135, 9 * g), W.unit(s * g + u), u, (7 * K, 4, 9 * K), hue)
    w.part = "neck"
    p = P(38, 66)
    for a, y in ((52, 60), (62, 72), (66, 90), (67, 107)):
        q = P(a, y)
        stick(w, p, q, 17 * K, 17 * K, hue)
        p = q
    w.part = "body"
    for h in range(5):
        hoop(w, P(-36 + 18 * h, 70), f, u, (18, 25, 28, 26, 20)[h] * K, 9, 17.5 * K, 8, (hue,), off=0.5 * (h % 2), tilt=(-0.5, -0.1, 0, 0.1, 0.4)[h])
    w.part = "hump"
    for h in range(2):
        hoop(w, P(0, 101 + 14 * h), u, f, (18 - 9 * h) * K, 7, 15 * K, 6, (hue,), tilt=0.5)
    w.part = "leg"
    st = math.sin(2.2 * k)
    for a in (-32, 30):
        for g in (-1, 1):
            m = 9 * st * g * (1 if a > 0 else -1)
            stick(w, P(a, 54, 12 * g), P(a + m, 29, 12 * g), 11 * K, 11 * K, hue)
            stick(w, P(a + m, 28, 12 * g), P(a + 1.5 * m, 4, 12 * g), 8 * K, 8 * K, hue)
            w.plate(P(a + 1.5 * m + 3, 2, 12 * g), u, f, (13 * K, 4 * K, 16 * K), W.BLUE)
    if not load:
        return
    n = 0
    for g in (-1, 1):                                             # A to K this side
        w.part = "book"
        for h in range(2):
            for m in range(8):
                n += 1
                tall = 17 - 3 * ((n * 5) % 3)
                w.plate(P(-28 + 7.6 * m, 56 + 23 * h - (20 - tall) / 2, 43 * g), s * g, u, (6.2 * K, 13 * K, tall * K), (B, C, W.BLUE, B)[(n * 7) % 4] if hue == A else (A, C, W.BLUE)[(n * 7) % 3])
        w.part = "box"
        w.plate(P(-1, 67, 34 * g), s * g, f, (52 * K, 5 * K, 70 * K), W.BLUE)
        for y in (43, 67.5, 92):
            w.plate(P(-1, y, 43 * g), u, f, (17 * K, 3 * K, 70 * K), B)
        for a in (-36, 34):
            w.plate(P(a, 67, 43 * g), f, u, (17 * K, 3 * K, 52 * K), B)


def line(w):
    for k in range(9):
        t = 0.36 - 0.262 * k
        if k == 0:
            c, u, f = path(0.42, 0)
            camel(w, c, u, f, A, 2.05, 1, True, True)
            person(w, c + f * 196 + np.cross(u, f) * 74, u, -f, W.BLUE, C, (2.4, 1.2), 1.25)
            continue
        c, u, f = path(t - 0.30, 13 * math.sin(2 * k))
        camel(w, c, u, f, A, 1.18 + 0.07 * math.sin(3 * k), k)
        if k % 3 == 1:
            person(w, c + f * 30 + np.cross(u, f) * 84, u, f, W.BLUE, C, (0.6, 1.4), 0.95)
        w.part = "rope_"
        c1, u1, f1 = path(t - 0.30 + 0.262, 13 * math.sin(2 * (k - 1)))
        if k > 1:
            a, b = c + (f * 92 + u * 108) * 1.15, c1 - f1 * 48 + u1 * 80
            for m in range(4):
                x, y = m / 4, (m + 0.93) / 4
                dip = lambda v: a + (b - a) * v - u * 60 * v * (1 - v)
                stick(w, dip(x), dip(y), 4, 4, C)


def children(w):
    for k in range(38):                                           # they saw the dust
        q = 2.4 * k
        c, u, f = path(1.02 + 0.075 * (k % 5) + 0.02 * math.sin(3 * k), 19 * ((k * 5) % 13 - 6))
        person(w, c, u, -f, (B, W.BLUE, C, B)[k % 4], (C, B, W.BLUE)[k % 3], ((2.6, 0.7), (1.9, 1.9), (0.7, 2.6), (2.7, 2.7))[k % 4], 0.52)
    # the tent is up already, over there
    c, u, f = path(0.30, 196)
    c = u * (rise(u) + 2)
    s = np.cross(u, f)
    w.part = "tent"
    for g in (-1, 1):
        for i in range(4):
            for h in range(3):
                t = (h + 0.5) / 3
                w.plate(c + f * 52 * (i - 1.5) + u * (52 + 62 * t) + s * 112 * g * (1 - t), W.unit(s * g * 0.55 + u), f, (41, 5, 49), B if i % 2 else C)
    w.part = "mast"
    for i in range(5):
        a = c + f * 52 * (i - 2)
        stick(w, a, a + u * 116, 6, 6, W.BLUE)
        for g in (-1, 1):
            stick(w, a + s * 108 * g, a + s * 108 * g + u * 50, 5, 5, W.BLUE)
    for k in range(9):                                            # nobody is saying anything
        o = c + f * 40 * (k % 5 - 2) + s * (46 if k < 5 else -40) + u * 3
        person(w, o, u, -s if k < 5 else s, (C, B, A)[k % 3], W.BLUE, (1.1, 1.1), 0.56)
        w.part = "book"
        v = (-s if k < 5 else s)
        for g in (-1, 1):
            w.plate(o + u * 32 + v * 22 + f * 6.5 * g, W.unit(u - v * 0.7 + f * 0.35 * g), W.unit(v + u * 0.7), (12, 3, 16), W.BLUE)


def desert(w):
    def clear(d, x, z):
        return d @ UP > -0.1

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if k % 4 == 0:
            home(w, d, f, (W.BLUE, B)[k // 4 % 2], C, 1.0, 1, C)
            return
        w.part = "palm"
        for h in range(3):
            stick(w, c + d * 34 * h + f * 4 * h * h, c + d * (34 * h + 33) + f * 4 * (h + 1) ** 2, 10 - h, 10 - h, C)
        o = c + d * 104 + f * 36
        for m in range(6):
            v = f * math.cos(math.tau * m / 6) + s * math.sin(math.tau * m / 6)
            w.plate(o + v * 20 + d * 4, W.unit(d - v * 0.2), W.unit(v + d * 0.2), (13, 4, 30), A if d @ S > 0 else B)
            w.plate(o + v * 48 - d * 5, W.unit(d + v * 0.6), W.unit(v - d * 0.6), (10, 4, 28), A if d @ S > 0 else B)
    spread(w, 118, clear, put)

    def paint(d, i, h):
        if d @ UP > -0.1:
            return ("land", C if (i + 2 * h) % 9 else W.BLUE, (i + h) % 5 == 0 and d @ UP < 0.3, 0)
        return ("land", B if d @ S > 0 else A, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    line(w)
    children(w)
    desert(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    line(w)
    children(w)
    desert(w)
    core(w)
    air.fill(w, "book", "road", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="camel")
    land.first(w, "eaten", "head", "hat", "arm", "man", "book", "box", "neck", "hump", "body", "leg", "rope_", "mast", "tent", "palm", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 500 + S * 900 + UP * 860, UP * 360, 104, UP),
    "lead": look(path(1.02, 150)[0] * 1.32, path(0.48, 0)[0] * 1.24, 104, path(0.8)[1]),
    "line": look(path(0.02, 130)[0] * 1.42, path(-0.75, 0)[0] * 1.10, 104, path(-0.2)[1]),
    "tent": look(path(0.80, 196)[0] * 1.36, path(0.28, 200)[0] * 1.22, 104, path(0.4, 200)[1]),
    "run": look(path(1.52, 60)[0] * 1.32, path(0.80, 0)[0] * 1.24, 104, path(1.3)[1]),
    "far": look(-F * 760 + S * 860 + UP * 660, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Caravanserai", "cytoplasm": ("Threewishes", "streams"), "sky": "Nurserywindow"}
FLORA = [
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Ocotillo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Geococcyx", "Space", 4), ("Deathstalker", "Mass", 4), ("Myrmeleon", "Charge", 4), ("Litocranius", "Time", 4), ("Giraffe", "Space", 2))]
HIVES = []
