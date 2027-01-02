"""A house for the wind's children to be small in, with everything tied down.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "littlebreezes"
SEED = 4678
NAME = "He Has Got the Curtains Again"
DESCRIPTION = "There are five little breezes and a draught. They are supposed to be in bed. The nurse is a stone lady and has rocks in her pockets. One goes round and round the lampshade. The littlest can only do candles. They have had the pages out of all the books. The big one is starting at the coast on Monday and keeps practising on the door. A cot has got a lid. When they have been good they are let out at a kite. Under the bed there is a storm that was not asked. Fly in at the keyhole, round the lamp with the middle one, and over the tied down beds."
ORIGIN = {
    "maker": "their mother, who is out",
    "today": "five small winds and a draught",
    "needs": "their mother, by six",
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


LX, WZ, HI = 344.0, 206.0, 264.0


def rise(d):
    return table(d, 432, 0.42)


def breeze(w, path, n, wide, hue, eyes=True):
    """you can only see what it has got"""
    P = [path(i / n) for i in range(n + 1)]
    w.part = "breeze"
    for i in range(n):
        v = P[i + 1] - P[i]
        L = float(np.linalg.norm(v))
        v = W.unit(v)
        o = turned(v, UP)
        ww = wide * math.sin(math.pi * min(1, (i + 1.2) / (n + 0.6))) ** 0.6
        w.plate((P[i] + P[i + 1]) / 2, o, v, (max(6, ww), 7, L * 0.88), hue if i % 4 else W.BLUE)
    if eyes:
        v = W.unit(P[-1] - P[-2])
        s = np.cross(UP, v)
        s = W.unit(s)
        w.part = "face"
        w.plate(P[-1] + v * 17, v, UP, (30, 26, 28), hue)
        for e in (-1, 1):
            w.plate(P[-1] + v * 32 + s * 8 * e + UP * 5, v, UP, (7, 5, 10), W.BLUE)


def lampshade(w):
    """round and round"""
    w.part = "lamp"
    for i in range(5):
        w.plate(G(0, 262 + 22 * i, 0), F, UP, (6, 6, 20), W.BLUE)
    for h, r in ((0, 62), (1, 50), (2, 37)):
        hoop(w, G(0, 176 + 27 * h, 0), UP, F, r, 11, 29, 7, (C, C, W.BLUE), tilt=0.45)
    w.plate(G(0, 172, 0), F, UP, (22, 22, 26), A)
    breeze(w, lambda q: G(112 * math.cos(5.4 * q), 168 + 40 * q + 12 * math.sin(9 * q), 112 * math.sin(5.4 * q)), 20, 26, A)


BEDS = ((-226, -1), (-76, -1), (74, -1), (224, -1), (-150, 1), (150, 1))


def beds(w):
    for k, (x, e) in enumerate(BEDS):
        z = 148 * e
        c = G(x, 0, z)
        w.part = "bed"
        for g in (-1, 1):
            for h in (-1, 1):
                w.plate(c + F * 37 * g + S * 46 * h + UP * 34, F, UP, (11, 11, 68), C)
            w.plate(c + S * 46 * g * 1 + UP * 52, S, F, (30, 8, 62), C)
        w.part = "quilt"
        for a in range(2):
            for b in range(3):
                w.plate(c + F * (34 * a - 17) + S * (28 * b - 28) + UP * 36, UP, F, (26, 12, 32), (B, A)[(a + b + k) % 2])
        w.part = "strap"
        for g in (-1, 1):
            w.plate(c + S * 16 * g + UP * 47, UP, F, (8, 5, 76), W.BLUE)
        if k == 3:                                                # this one has a lid
            w.part = "lid"
            for i in range(5):
                w.plate(c + F * (18 * i - 36) + UP * 78, UP, S, (10, 7, 98), W.BLUE)
    breeze(w, lambda q: G(-226 + 26 * math.sin(7 * q), 54 + 74 * q, -170 + 74 * q), 9, 19, C)
    breeze(w, lambda q: G(74 - 34 * math.cos(6 * q), 56 + 92 * q, -160 + 34 * math.sin(6 * q) + 34 * q), 12, 19, B)
    w.part = "storm"                                              # it was not asked
    c = G(-76, 14, -148)
    for i in range(5):
        w.plate(c + F * (15 * i - 30) + UP * 3 * (-1) ** i, W.unit(UP + F * 0.3 * (i - 2)), S, (14, 16, 60), W.BLUE if i % 2 else B)
    for i in range(3):
        w.plate(c + S * (58 + 17 * i) + F * 10 * (-1) ** i, UP, W.unit(S + F * 0.9 * (-1) ** i), (9, 6, 23), C)


def candles(w):
    """the littlest can only do these"""
    w.part = "chest"
    c = G(0, 0, 160)
    for g in range(3):
        for h in range(2):
            w.plate(c + F * (40 * g - 40) + UP * (20 + 38 * h) - S * 22, S, F, (34, 8, 37), B)
        w.plate(c + F * (40 * g - 40) + UP * 80, UP, F, (52, 8, 38), B)
    w.part = "candle"
    for i in range(5):
        w.plate(c + F * (22 * i - 44) + UP * 98, F, UP, (8, 8, 28), W.BLUE)
        if i > 1:
            w.plate(c + F * (22 * i - 44) + UP * 120, F, W.unit(UP + F * 0.5), (7, 7, 15), C)
    breeze(w, lambda q: c + F * (-92 + 34 * q) + UP * (92 + 25 * q) + S * 12 * math.sin(6 * q), 5, 12, A)


def curtains(w):
    for k, x in enumerate((-240, -80, 80, 240)):
        for e in (-1, 1):
            w.part = "frame"
            for g in (-1, 1):
                w.plate(G(x + 46 * g, 146, WZ * e), S, UP, (9, 12, 118), W.BLUE)
            w.plate(G(x, 146, WZ * e), S, UP, (6, 8, 118), W.BLUE)
            if e > 0 and k in (1, 2):
                continue
            w.part = "curtain"
            for g in (-1, 1):
                for i in range(5):
                    a = 0.9 * i + k
                    y = 192 + 15 * math.sin(a) - 5 * i
                    w.plate(G(x + (34 + 5 * i) * g, y, (WZ - 24 - 21 * i) * e), W.unit(UP - S * e * 0.6 * math.cos(a)), W.unit(-S * e + UP * 0.6 * math.cos(a) * 0.4), (34, 5, 23), A if i % 2 == 0 else C)


def walls(w):
    for i in range(14):
        x = -LX + 24.6 + 49.2 * i
        for e in (-1, 1):
            for h in range(6):
                y = 22 + 44 * h
                near_ = min(abs(x - q) for q in (-240, -80, 80, 240))
                if near_ < 47 and 88 < y < 205:
                    continue
                w.part = "wall"
                w.plate(G(x, y, WZ * e), S, F, (41, 10, 46), B if (i + 2 * h) % 5 else W.BLUE)
    for j in range(8):
        z = 51 * (j - 3.5)
        for h in range(6):
            y = 22 + 44 * h
            w.part = "wall"
            w.plate(G(-LX - 4, y, z), F, S, (41, 10, 48), B if (j + 2 * h) % 5 else W.BLUE)
            if abs(z) > 80 or h > 4:
                w.plate(G(LX + 4, y, z), F, S, (41, 10, 48), B if (j + 2 * h) % 5 else W.BLUE)
    w.part = "door"                                               # and you come in by the keyhole
    for j in range(5):
        for h in range(5):
            if (j == 2 and h in (2, 3)):
                continue
            z = 32 * (j - 2)
            w.plate(G(LX + 4, 22 + 44 * h, z), F, UP, (30, 13, 41), C)
    hoop(w, G(LX - 8, 136, 0), F, UP, 34, 12, 8, 14, (W.BLUE,), tilt=9)
    w.part = "beam"
    for i in range(7):
        for g in (-1, 0, 1):
            w.plate(G(-300 + 100 * i, HI + 12, 128 * g), UP, S, (16, 13, 122), W.BLUE)


def nurse(w):
    """she has rocks in her pockets"""
    c = G(-LX + 92, 3, 20)
    w.part = "nurse"
    person(w, c, UP, F, W.BLUE, C, (2.3, 0.4), 1.95)
    for e in (-1, 1):
        w.plate(c + UP * 72 + S * 40 * e + F * 14, F, UP, (22, 24, 28), B)
    w.part = "page"                                               # out of all the books
    for k in range(46):
        a = 2.4 * k
        r = 60 + 34 * (k % 5)
        w.plate(G(70 + r * 1.35 * math.cos(a), 88 + 3.4 * k, r * 0.8 * math.sin(a)), W.unit(UP + F * math.sin(a) + S * math.cos(2 * a)), W.unit(F * math.cos(a) + S * math.sin(a)), (15, 3, 20), W.BLUE if k % 3 else C)


def kite(w):
    """when they have been good"""
    c = G(-120, 520, 150)
    n = W.unit(F * 0.5 - UP * 0.75 + S * 0.2)
    u = turned(n, UP)
    s = np.cross(n, u)
    w.part = "kite"
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) + abs(j) < 3:
                w.plate(c + (u * i + s * j) * 33, n, u, (30, 7, 30), C if (i + j) % 2 else A)
    p, d, f, s = at_(-0.86, 120, 0)
    q = d * (rise(d) + 74)
    for i in range(22):
        t0, t1 = i / 22, (i + 1) / 22
        g = lambda t: q + (c - q) * t - UP * 90 * math.sin(math.pi * t) * 0.7 + (-F) * 40 * math.sin(math.pi * t)
        v = g(t1) - g(t0)
        w.part = "string"
        w.plate((g(t0) + g(t1)) / 2, turned(W.unit(v), UP), W.unit(v), (5, 5, float(np.linalg.norm(v)) * 0.9), W.BLUE)
    w.part = "tail"
    for i in range(9):
        w.plate(c - u * (84 + 23 * i) - F * 9 * i + s * 13 * math.sin(i), n, W.unit(u + s * 0.7 * (-1) ** i), (15, 5, 19), (C, B)[i % 2])
    w.part = "nurse"
    person(w, q - d * 72, d, W.unit(f), A, C, (2.7, 2.7), 1.0)
    breeze(w, lambda t: c + n * 60 + u * (60 * math.cos(6 * t)) + s * (60 * math.sin(6 * t)) + n * 70 * t, 14, 20, B)
    breeze(w, lambda t: G(420 - 190 * t, 190 + 150 * math.sin(3 * t), -250 - 60 * math.sin(5 * t)), 11, 32, C)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.64

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        v = W.unit(d + turned(d, F) * 0.55)                       # everything out here leans
        if k % 4 == 0:
            hs(w, c + d * 3, d, f, (W.BLUE, A, B)[k // 4 % 3], (B, C, C)[k // 4 % 3], 1, 0.95)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + v * (34 + 19 * h), v, f if abs(f @ v) < 0.8 else np.cross(d, f), r, 7, 21, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + v * 13, turned(v, S), v, (9, 9, 22), C)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.62 and rise(d) * (d @ UP) > BASE - 1:
            return ("floor", (C, C, W.BLUE)[(i // 2 + h) % 3], False, 0)
        if d @ F > 0.55:                                          # he is starting there on Monday
            return ("sea", A if (i + 3 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (C, B, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A if int((q + 2.2 * lat) * 8 / math.pi) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    candles(w)
    nurse(w)
    lampshade(w)
    beds(w)
    curtains(w)
    kite(w)
    walls(w)
    rest(w)
    core(w)
    air.fill(w, "kite", "washing", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="leaf")
    land.first(w, "face", "candle", "nurse", "page", "storm", "strap", "lid", "lamp", "breeze", "kite", "tail", "string", "curtain", "quilt", "bed", "chest", "frame", "door", "beam", "wall", "window", "house", "roof", "tree", "floor", "sea", "land", "core", "core")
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
    "whole": look(F * 740 + S * 640 + UP * 940, UP * 600, 102, UP),
    "room": look(G(312, 150, 0), G(-160, 118, 0), 108, UP),
    "lamp": look(G(-168, 120, -66), G(10, 188, 0), 106, UP),
    "beds": look(G(-120, 150, 70), G(-40, 40, -150), 108, UP),
    "curtains": look(G(300, 226, -40), G(60, 170, -190), 106, UP),
    "kite": look(G(180, 640, 330), G(-110, 470, 130), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Lace", "cytoplasm": ("Swarm", "streams"), "sky": "Drifters"}
FLORA = [
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Firefish", "Charge", 4), ("Zeus", "Space", 4), ("SeaAngel", "Mass", 4), ("Albatross", "Space", 2))]
HIVES = []
