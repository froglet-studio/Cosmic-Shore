"""A river practising being a waterfall, on a low step first.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "waterfallpractice"
SEED = 4722
NAME = "Off the Low One First"
DESCRIPTION = "A river has to be a waterfall next week and it has never done one. It is practising down a flight of steps, off the low one first, with armbands on and an old waterfall shouting from the side with a whistle. At the top of the real one there is a small stream with its toes over the edge."
ORIGIN = {
    "maker": "a river that is booked for next week",
    "today": "a flight of steps, and one that is not",
    "needs": "an old one with a whistle",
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


TOP = 1.02
CLIFF = 300


def rise(d):
    t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
    return R + 12 + 6 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z)) * smooth(130, 230, abs(z))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def steps(w):
    """off the low one first"""
    high = [184, 146, 108, 70, 32]
    for k, y in enumerate(high):
        t = -0.66 + 0.2 * k
        for i in range(-3, 4):
            c, d, f, s = put_(t, 48 * i)
            w.part = "tread"
            w.plate(c + d * y, d, f, (46, 13, 0.2 * R * 1.16), C if (i + k) % 4 else W.BLUE)
            m = max(1, round(y / 44))
            for h in range(m):
                w.part = "riser"
                p, d, f, s = put_(t + 0.108, 48 * i)
                w.plate(p + d * (y - 9) * (h + 0.5) / m, f, d, (46, 12, (y - 9) / m * 0.94), W.BLUE if (i + h) % 3 else C)
        for e in (-1, 1):
            for h in range(max(1, round(y / 44))):
                m = max(1, round(y / 44))
                for x in (-1, 1):
                    p, d, f, s = put_(t + 0.05 * x, 176 * e)
                    w.part = "side"
                    w.plate(p + d * (y - 9) * (h + 0.5) / m, s, d, (0.1 * R * 1.1, 12, (y - 9) / m * 0.94), B)
    def level(t):
        k = min(4, max(0, int((t + 0.76) / 0.2)))
        return high[k] if t < 0.24 else 4
    n = 46
    for i in range(n):                                            # a river
        t = -0.74 + 0.86 * i / n
        y = level(t) + 15
        for j in range(3):
            c, d, f, s = put_(t, 29 * (j - 1) + 16 * math.sin(4 * t))
            w.part = "river"
            w.plate(c + d * (y + 4 * (j == 1)), d, f, (28, 11, 0.86 * R / n * 1.1), A if (i + j) % 5 else W.BLUE)
    for k in range(3):                                            # and it goes over
        t = -0.66 + 0.2 * k + 0.13
        y0, y1 = high[k], high[k + 1]
        for j in range(3):
            c, d, f, s = put_(t, 29 * (j - 1) + 16 * math.sin(4 * t))
            w.part = "river"
            w.plate(c + d * ((y0 + y1) / 2 + 12), f, d, (28, 11, 36), A)
    c, d, f, s = put_(0.17, 16 * math.sin(0.6), 40)               # its head, on the edge of the low one
    v = W.unit(d + f * 0.3)
    for i in range(6):
        a = -1.15 + 2.3 * i / 5
        r = 58 * math.cos(a)
        w.part = "head"
        hoop(w, c + d * 62 + v * 54 * math.sin(a), v, f, max(18, r), max(6, round(math.tau * r / 30)), 25, 12, (A, A, A, W.BLUE) if i % 2 else (A,), tilt=-a * 0.8)
    m = c + d * 62
    w.part = "eye"
    for e in (-1, 1):
        o = W.unit(f * math.cos(0.45) + s * math.sin(0.45) * e)
        w.plate(m + o * 65 + v * 17, o, v, (20, 11, 26), W.BLUE)
        w.plate(m + o * 71 + v * 12, o, v, (9, 8, 11), B)
    w.plate(m + f * 65 - v * 20, f, s, (12, 10, 26), B)
    for e in (-1, 1):                                             # with armbands on
        for i in range(5):
            q = i / 4
            p = c + d * (30 + 40 * q) + s * e * (62 + 88 * q)
            g = W.unit(s * e + d * 0.45)
            w.part = "armband" if i in (1, 2) else "arm"
            hoop(w, p, g, d, 38 if i in (1, 2) else 19, 9 if i in (1, 2) else 6, 23, 13, (C, W.BLUE) if i in (1, 2) else (A,), tilt=0)


def old(w):
    """shouting from the side"""
    for i in range(-3, 4):
        for h in range(9):
            c, d, f, s = put_(-0.02 + 0.1 * i, 300 + 14 * math.cos(i))
            q = h / 8
            w.part = "old"
            w.plate(c + d * (20 + 39 * h) - s * 26 * math.sin(math.pi * q * 0.5), W.unit(-s + d * 0.3 * q + f * 0.1 * i), d, (0.1 * R * 1.02, 13, 37), (B if (i * 2 + h) % 5 else W.BLUE) if h < 8 else W.BLUE)
    c, d, f, s = put_(-0.02, 300)
    m = c + d * 262 - s * 44
    w.part = "eye"
    for e in (-1, 1):
        w.plate(m + f * 38 * e + d * 32, -s, d, (30, 13, 24), W.BLUE)
        w.plate(m + f * 38 * e + d * 58 - s * 2, -s, W.unit(f - d * 0.4 * e), (13, 16, 54), A)
        w.plate(m + f * 38 * e + d * 28 - s * 9, -s, d, (11, 9, 13), C)
    w.part = "beard"
    for i in range(9):
        for h in range(3 - abs(i - 4) // 2):
            w.plate(m + f * 17 * (i - 4) - d * (62 + 31 * h) - s * 9, W.unit(-s - d * 0.2), d, (14, 13, 29), W.BLUE)
    w.part = "whistle"
    g = -s
    hoop(w, m + g * 52 - d * 24, f, d, 19, 9, 22, 9, (C,), tilt=0)
    for i in range(3):
        w.plate(m + g * (14 + 14 * i) - d * 14, d, g, (17, 13, 13), C)
    c, d, f, s = put_(0.32, 214)
    w.part = "folk"
    person(w, c, d, W.unit(-s - f * 0.4), B, W.BLUE, (0.5, 0.5), 0.72)


def real(w):
    """a small stream with its toes over the edge"""
    for i in range(-5, 6):
        for h in range(8):
            c, d, f, s = put_(TOP + 0.05 * math.cos(i * 1.3) + 0.03 * math.sin(2.4 * h + i), 47 * i)
            w.part = "cliff"
            w.plate(c + d * (18 + 38 * h), W.unit(-f + s * 0.12 * math.sin(3 * i + h)), d, (47, 21, 39), C if (i * 3 + h * 2) % 7 > 1 else (B if h % 2 else W.BLUE))
        for k in range(7):
            c, d, f, s = put_(TOP + 0.05 + 0.07 * k, 47 * i)
            stream = i == 0
            w.part = "stream" if stream else "top"
            w.plate(c + d * (CLIFF + 9 + 6 * stream - (k == 6) * 14), W.unit(d + f * 0.2 * (k == 6)), f, (45, 13, 0.07 * R * 1.55), A if stream else (B if (i + k) % 4 else W.BLUE))
        for h in range(7):
            c, d, f, s = put_(TOP + 0.55, 47 * i)
            w.part = "cliff"
            w.plate(c + d * (22 + 41 * h), f, d, (47, 17, 40), B if (i + h) % 4 else W.BLUE)
    c, d, f, s = put_(TOP - 0.02, 0)
    m = c + d * (CLIFF + 52) + f * 26
    for i in range(4):
        a = -0.95 + 1.9 * i / 3
        r = 34 * math.cos(a)
        w.part = "head"
        hoop(w, m + d * 32 * math.sin(a), d, f, max(18, r), 7, 22, 10, (A,), tilt=-a * 0.8)
    w.part = "eye"
    for e in (-1, 1):
        o = W.unit(-f * math.cos(0.5) + s * math.sin(0.5) * e)
        w.plate(m + o * 40 + d * 7, W.unit(o - d * 0.4), d, (13, 10, 16), W.BLUE)
    w.part = "toe"
    for i in range(5):
        w.plate(c + d * (CLIFF + 14) - f * (26 - 2 * abs(i - 2)) + s * 13 * (i - 2), d, f, (11, 13, 27), W.BLUE if i % 2 else A)
    for h in range(4):                                            # and a sign that says next week
        w.plate(c + d * (CLIFF + 30 + 24 * h) + s * 92 + f * 28, f, d, (8, 8, 22), C)
    w.part = "sign"
    w.plate(c + d * (CLIFF + 124) + s * 92 + f * 22, -f, d, (74, 9, 42), W.BLUE)
    for i in range(2):
        w.plate(c + d * (CLIFF + 116 + 16 * i) + s * 92 + f * 14, -f, s, (6, 6, 46 - 14 * i), B)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return abs(y) < 212 and -0.9 < t < 0.6 or abs(y) < 290 and 0.6 < t < 1.72 or 240 < y < 366 and abs(t) < 0.5

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 3 % 3], (B, C, C)[k // 3 % 3], 1 + k % 2, 0.95, A)
        elif k % 3 == 1:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (B, B, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
        else:
            w.part = "rock"
            for i in range(3):
                a = 2.1 * i + k
                o = f * math.cos(a) + np.cross(d, f) * math.sin(a)
                w.plate(c + o * 15 + d * 13, W.unit(o + d * 0.9), f, (27, 17, 31), (B, C, W.BLUE)[(i + k) % 3])
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if 0.24 < t < TOP and abs(z) < 90 + 60 * t:
            return ("pool", A if (i + h) % 4 else W.BLUE, False, 0)
        if t < -0.76 and abs(z - 16 * math.sin(4 * t)) < 52:
            return ("pool", A, False, 0)
        return ("land", (B if z > 0 else C) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.cos(q) > 0.75 - 0.3 * lat else ((C if lat < 0 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    steps(w)
    old(w)
    real(w)
    rest(w)
    core(w)
    air.fill(w, "drop", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="leaf")
    land.first(w, "eye", "whistle", "toe", "folk", "armband", "arm", "beard", "sign", "stream", "head", "river", "old", "tread", "riser", "side", "cliff", "top", "window", "door", "house", "roof", "tree", "rock", "pool", "land", "core", "core")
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
    "whole": look(S * -760 + UP * 820 + F * 420, UP * 480, 104, UP),
    "low": look(at_(0.72, -60, 170)[0], at_(-0.1, 0, 130)[0], 106, at_(0.3)[1]),
    "top": look(at_(-1.0, 0, 330)[0], at_(0.2, 10, 90)[0], 104, at_(-0.5)[1]),
    "old": look(at_(-0.1, -80, 330)[0], at_(-0.02, 270, 220)[0], 108, at_(0.0, 100)[1]),
    "real": look(at_(0.5, 40, 130)[0], at_(1.0, 0, 330)[0], 106, at_(0.7)[1]),
    "toes": look(at_(1.5, -130, 440)[0], at_(0.2, 40, 60)[0], 104, at_(1.0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Contours", "cytoplasm": ("Puddle", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Waterscorpion", "Mass", 4), ("Apalone", "Charge", 4), ("Egret", "Space", 4), ("Symphysodon", "Time", 4), ("Manatee", "Space", 2))]
HIVES = []
