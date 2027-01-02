"""a street caught in the middle of a sneeze, with everything blown off it at once
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "streetsneeze"
SEED = 4802
NAME = "It Is the Pepper Works Again"
DESCRIPTION = "It is the pepper works again. The whole street has gone. That is the church, with its hat off, and those are all of the doors. It is going to be very loud in a minute. The man from number nine is over the canal with his tea, and he has not spilled it yet. Bless you, says the bus."
ORIGIN = {
    "maker": "the pepper works, again",
    "today": "one street, all at once",
    "needs": "a handkerchief",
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


def rnd(k, m=0):
    return math.modf(abs(math.sin(12.9898 * k + 78.233 * m)) * 437.585)[0]


def works(w):
    """it is always them"""
    c, d, f, s = at_(-1.12, 0, 0)
    for j in range(-4, 5):
        for h in range(4):
            if h == 3 and abs(j) > 2:
                continue
            w.part = "works"
            hole = abs(j) < 2 and h < 2
            if not hole:
                w.plate(c + s * 46 * j + d * (24 + 48 * h), f, d, (44, 16, 46), B if (j + h) % 4 else W.BLUE)
            w.plate(c - f * 150 + s * 46 * j + d * (24 + 48 * h), f, d, (44, 16, 46), B)
    for e in (-1, 1):
        for i in range(3):
            for h in range(3):
                w.plate(c - f * (26 + 48 * i) + s * 208 * e + d * (24 + 48 * h), s, d, (46, 16, 46), B if (i + h) % 3 else W.BLUE)
        for h in range(7):
            w.part = "stack"
            hoop(w, c - f * 76 + s * 118 * e + d * (170 + 40 * h), d, f, 27 - h, 7, 39, 12, (C, W.BLUE) if h % 3 == 2 else (C,), tilt=0.02)
    for k, (x, r) in enumerate(((40, 86), (96, 118), (170, 146), (262, 168), (372, 184), (500, 194))):    # the sneeze
        t = -1.12 + x / (R + 120)
        q, d1, f1, s1 = at_(t, 0, 128 + 8 * k)
        n = round(math.tau * r / 46)
        for i in range(n):
            a = math.tau * (i + 0.5 * (k % 2)) / n
            o = d1 * math.cos(a) + s1 * math.sin(a)
            z = float((q + o * r) @ d1) - 0
            if float(np.linalg.norm(q + o * r)) < R + 24:
                continue
            w.part = "gust"
            w.plate(q + o * (r + 9 * math.sin(5 * a + k)), W.unit(o - f1 * 0.5), W.unit(f1 + o * 0.5), (math.tau * r / n * 0.92, 11, 36), A if (i + k) % 5 else W.BLUE)
    for k in range(150):                                          # pepper
        x = 60 + 780 * rnd(k)
        r = 40 + (60 + 0.20 * x) * rnd(k, 1)
        a = math.tau * rnd(k, 2)
        q, d1, f1, s1 = at_(-1.12 + x / (R + 120), 0, 140)
        p = q + (d1 * math.cos(a) + s1 * math.sin(a)) * r
        if float(np.linalg.norm(p)) > R + 30:
            w.part = "pepper"
            w.plate(p, W.unit(f1 + s1 * math.sin(k)), W.unit(d1 + f1 * math.cos(k)), (8, 8, 10), B if k % 3 else W.BLUE)


def house(w, i, e):
    t = -0.72 + 0.185 * i
    c, d, f, s = at_(t, 176 * e, 0)
    g = -s * e
    hue = (C, A, W.BLUE)[(i + (e > 0)) % 3]
    top = 3 + (i * 3 + (e > 0)) % 2
    push = 1.0 - 0.055 * i
    for h in range(top):
        for j in (-1, 1):
            if h == 0 and j > 0:                                  # there was a door there
                w.part = "gap"
                for m in (-1, 1):
                    w.plate(c + d * 26 + f * (20 + 17 * m), g, d, (8, 15, 50), W.BLUE if hue != W.BLUE else C)
                continue
            w.part = "wall"
            w.plate(c + d * (26 + 52 * h) + f * 21 * j, g, d, (40, 14, 50), hue)
            if h:
                w.part = "pane"
                w.plate(c + d * (26 + 52 * h) + f * 21 * j + g * 11, g, d, (22, 6, 30), W.BLUE if hue != W.BLUE else B)
        for m in (-1, 1):
            w.part = "wall"
            w.plate(c + d * (26 + 52 * h) + f * 49 * m - g * 42, f, d, (66, 13, 50), hue)
    blow = 26 + 92 * push * (0.7 + 0.6 * rnd(i, 3 + e))           # that is its roof
    q = c + d * (52 * top + blow) + f * (30 + 60 * push * rnd(i, 5 + e)) - g * 24
    u = W.unit(d + f * (0.25 + 0.5 * rnd(i, 7 + e)) - g * 0.3 * math.sin(i))
    x = W.unit(np.cross(u, s))
    x = W.unit(f - u * (f @ u))
    y = np.cross(u, x)
    for m in (-1, 1):
        for j in (-1, 1):
            w.part = "roof"
            w.plate(q + y * 25 * m + x * 24 * j, W.unit(u + y * 0.75 * m), x, (60, 11, 46), B if hue != B else C)
    w.plate(q + u * 42 + x * 22 + y * 20, y, u, (20, 20, 36), C if hue != C else W.BLUE)
    p = c + g * (46 + 60 * rnd(i, 9 + e)) + d * (46 + 120 * rnd(i, 11 + e)) + f * (60 + 40 * rnd(i, 13 + e))    # and its door
    v = W.unit(d + f * math.sin(3 * i + e) + s * 0.5 * math.cos(2 * i))
    n = W.unit(np.cross(v, W.unit(s + f * 0.4)))
    w.part = "door"
    w.plate(p, n, v, (28, 7, 50), (B, C, A)[(i + (e > 0)) % 3])
    w.plate(p + n * 7 + W.unit(np.cross(n, v)) * 9, n, v, (6, 7, 6), W.BLUE)


def church(w):
    """with its hat off"""
    c, d, f, s = at_(0.86, 250, 0)
    for h in range(5):
        for e in (-1, 1):
            w.part = "wall"
            w.plate(c + f * 40 * e + d * (24 + 46 * h), f, d, (66, 14, 44), C if h % 2 else W.BLUE)
            w.plate(c + s * 40 * e + d * (24 + 46 * h), s, d, (66, 14, 44), C)
    q = c + d * 330 + f * 66
    u = W.unit(d + f * 0.45 - s * 0.2)
    for h in range(5):
        w.part = "roof"
        hoop(w, q + u * 38 * h, u, s, 50 - 9.6 * h, max(5, 8 - h), 40, 12, (B, B, W.BLUE), tilt=0.24)
    w.plate(q + u * 200, f, u, (8, 8, 38), C)
    w.part = "bell"
    p = c + d * 268 + f * 20
    for h, r in ((0, 24), (1, 17), (2, 9)):
        hoop(w, p + W.unit(d - f * 0.5) * 17 * h, W.unit(d - f * 0.5), s, r, 7, 18, 8, (C,), tilt=0.3)


def rest(w):
    works(w)
    church(w)
    for e in (-1, 1):
        for i in range(8):
            house(w, i, e)
    for k in range(18):                                           # heads back
        t = -0.55 + 1.5 * (k + 0.5) / 18
        c, d, f, s = at_(t, (-96, 88, -40, 48)[k % 4], 0)
        g = -f
        hue, leg = (A, C, W.BLUE, B)[k % 4], (W.BLUE, B, C, W.BLUE)[k % 4]
        w.part = "folk"
        for e in (-1, 1):
            w.plate(c + s * 9 * e + d * 20, g, d, (14, 15, 38), leg)
        u = W.unit(d - g * 0.5)
        n = W.unit(g + d * 0.5)
        for m in range(2):
            w.plate(c + d * 42 + u * (14 + 25 * m), n, u, (32, 19, 24), hue)
        w.plate(c + d * 42 + u * 68 - n * 6, n, u, (22, 22, 22), C if hue != C else W.BLUE)
        for e in (-1, 1):
            w.plate(c + d * 42 + u * 40 + s * 22 * e + n * 16, s, W.unit(n + u * 0.7), (9, 10, 34), hue)
        w.part = "hat"                                            # and there it goes
        q = c + d * (150 + 90 * rnd(k, 21)) + f * (30 + 70 * rnd(k, 22))
        v = W.unit(d + f * math.sin(2 * k) + s * math.cos(3 * k))
        w.plate(q, v, W.unit(np.cross(v, f)), (42, 6, 42), B if k % 2 else W.BLUE)
        w.plate(q + v * 13, v, W.unit(np.cross(v, f)), (24, 17, 24), B if k % 2 else W.BLUE)
    c, d, f, s = at_(1.30, -30, 0)                                # over the canal, with his tea
    c = c + d * 210
    w.part = "folk"
    person(w, c, W.unit(d + f * 0.5), W.unit(-f + d * 0.5), W.BLUE, B, (1.5, 2.6), 1.2)
    w.part = "bell"
    hoop(w, c + d * 118 - f * 46 - s * 24, d, f, 13, 6, 18, 8, (C, W.BLUE), tilt=-0.2)
    c, d, f, s = at_(1.02, -96, 0)                                # bless you
    for i in range(4):
        for e in (-1, 1):
            for h in range(3):
                w.part = "bus"
                w.plate(c + f * 42 * (i - 1.5) + s * 34 * e + d * (30 + 38 * h), s, d, (41, 12, 37), C if h != 1 else W.BLUE)
        w.plate(c + f * 42 * (i - 1.5) + d * 134, d, f, (74, 11, 41), C)
        for e in (-1, 1):
            if i in (0, 3):
                w.part = "wheel"
                hoop(w, c + f * 42 * (i - 1.5) + s * 43 * e + d * 18, s, d, 17, 7, 12, 11, (B, W.BLUE), tilt=0)
    for e in (-1, 1):
        w.part = "bus"
        w.plate(c + f * 90 * e + d * 68, f, d, (66, 12, 112), C)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return abs(y) < 300 and -1.75 < t < 1.5

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            for h, r in ((0, 32), (1, 25), (2, 15)):
                w.part = "tree"
                hoop(w, c + d * (38 + 30 * h) + F * 6 * h, W.unit(d + F * 0.25), f, r, 7 - h, 32, 10, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, A)[k % 3], (B, C, B)[k % 3], 1 + k % 3, 1.0, A)
    spread(w, 172, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if 1.16 < t < 1.44 and abs(y) < 520:                      # the canal
            return ("road", A if i % 4 else W.BLUE, False, 0)
        if abs(y) < 126 and abs(t) < 1.2:
            return ("road", C if i % 4 else W.BLUE, False, 0)
        return ("land", ((C if y > 0 else B) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C, A, B)[int((lat + 1.6) * 3) % 3], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "feather", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "pepper", "hat", "door", "bell", "folk", "wheel", "bus", "pane", "gap", "roof", "wall", "stack", "works", "gust", "window", "house", "tree", "road", "land", "core", "core")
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
    "whole": look(F * 900 + UP * 820 + S * 380, UP * 540, 106, UP),
    "street": look(at_(1.05, 0, 170)[0], at_(-0.2, 0, 160)[0], 112, at_(0.5)[1]),
    "works": look(at_(-0.29, 17, 187)[0], at_(-1.12, 0, 130)[0], 112, at_(-0.7)[1]),
    "out": look(at_(-0.99, -22, 170)[0], at_(-0.3, 0, 170)[0], 114, at_(-0.7)[1]),
    "church": look(at_(0.42, 40, 330)[0], at_(0.9, 230, 260)[0], 104, at_(0.7)[1]),
    "tea": look(at_(1.62, 80, 330)[0], at_(1.05, -30, 190)[0], 104, at_(1.3)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Spillikins", "cytoplasm": ("Kitchen", "streams"), "sky": "Undertheotherarm"}
FLORA = [
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Cherry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Time", 4), ("Goose", "Mass", 3), ("WeaverBird", "Space", 4), ("Raccoon", "Charge", 3), ("Anhinga", "Space", 4))]
HIVES = []
