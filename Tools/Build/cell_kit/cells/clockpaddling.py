"""The town clock has gone to the seaside for a week.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "clockpaddling"
SEED = 4714
NAME = "It Is Whatever Time You Like"
DESCRIPTION = "It has rolled its trousers up. It has never been anywhere, it could always see where it was. It has put its hands behind its head and nobody at home knows when to have lunch. The bells are having a donkey ride. The pigeons came too. It has sent a card and it will arrive at half past. The tide keeps asking it, and it says that it is not at work. Back in the square there is a square hole with some sky in it, and a man with a gong who is guessing. Fly along the beach between its legs, up round the face, over the bells on their donkeys, and back to the hole where it was."
ORIGIN = {
    "maker": "a week's holiday, and it was owed forty",
    "today": "a beach, and a hole with some sky in it",
    "needs": "it to be whatever time you like",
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
    return R + 12 + 6 * math.sin(6 * (d @ X)) * math.cos(4 * (d @ Z))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def clock(w):
    """its hands are behind its head"""
    c, d, f, s = put_(0.06, 0)
    for e in (-1, 1):                                             # it has rolled its trousers up
        m = c + s * 66 * e + f * 26 * e
        w.part = "shin"
        for h in range(4):
            hoop(w, m + d * (16 + 30 * h), d, f, 22, 7, 30, 10, (W.BLUE,), tilt=0)
        w.plate(m + f * 24 + d * 9, d, f, (36, 17, 66), W.BLUE)
        w.part = "trouser"
        for h in range(3):
            hoop(w, m + d * (134 + 26 * h), d, f, (43, 36, 38)[h], 9, 26, 12, (B,) if h else (C,), tilt=0)
    b = c + d * 206
    for h in range(7):                                            # a tower
        for i in range(4):
            for e in (-1, 1):
                w.part = "tower"
                w.plate(b + d * 38 * h + s * 42 * (i - 1.5) + f * 88 * e, f, d, (40, 14, 36), C if (i + h) % 4 else W.BLUE)
                w.plate(b + d * 38 * h + f * 42 * (i - 1.5) + s * 88 * e, s, d, (40, 14, 36), C if (i + h) % 4 else W.BLUE)
        if h in (0, 6):
            w.part = "ledge"
            for i in range(5):
                for e in (-1, 1):
                    w.plate(b + d * (38 * h + 21 * (1 if h else -1)) + s * 42 * (i - 2) + f * 100 * e, d, s, (22, 11, 40), W.BLUE)
                    if 0 < i < 4:
                        w.plate(b + d * (38 * h + 21 * (1 if h else -1)) + f * 42 * (i - 2) + s * 100 * e, d, f, (22, 11, 40), W.BLUE)
    m = b + d * 124
    for g, o in ((1, f), (-1, -f)):                               # it could always see where it was
        u = np.cross(o, d)
        for r, n in ((22, 5), (49, 11), (75, 17)):
            w.part = "face"
            for i in range(n):
                a = math.tau * i / n
                v = d * math.cos(a) + u * math.sin(a)
                w.plate(m + o * 107 + v * r, o, v, (25, 9, math.tau * r / n * 0.0 + 25), W.BLUE)
        w.part = "tick"
        for i in range(12):
            a = math.tau * i / 12
            v = d * math.cos(a) + u * math.sin(a)
            w.plate(m + o * 117 + v * 76, o, v, (7, 7, 19 if i % 3 else 27), B)
        w.part = "eye"
        for e in (-1, 1):
            w.plate(m + o * 117 + u * 27 * e + d * 20, o, d, (12, 7, 17), B)
        w.part = "smile"
        for i in range(7):
            q = (i - 3) / 3
            w.plate(m + o * 117 + u * 39 * q - d * (30 - 16 * q * q), o, W.unit(u + d * 0.8 * q), (8, 7, 14), B)
    w.part = "hand"
    for e, L in ((-1, 5), (1, 4)):                                # long, and short
        p = m + s * 104 * e + d * 20
        for i in range(L):
            q = i / (L - 1)
            v = W.unit(s * e * (1 - 1.7 * q) + d * (0.75 + 0.5 * q))
            w.plate(p + v * 17, f, v, (25, 17, 32), A)
            p = p + v * 34
        w.plate(p + v * 11, f, v, (12, 14, 22), A)
    top = b + d * 252
    w.part = "cap"                                                # a hanky, with a knot at each corner
    for h in range(4):
        hoop(w, top + d * (14 + 26 * h), d, f + s, 104 - 25 * h, 4, 32, 12, (B, W.BLUE) if h % 2 else (B,), tilt=0.72)
    for x in (-1, 1):
        for z in (-1, 1):
            w.plate(top + f * 101 * x + s * 101 * z + d * 5, W.unit(f * x + s * z), d, (23, 23, 25), W.BLUE)


def donkeys(w):
    """the bells are having a ride"""
    for k in range(7):
        c, d, f, s = put_(0.46 + 0.17 * k, -84 + 34 * math.sin(2 * k))
        w.part = "donkey"
        for i in range(3):
            w.plate(c + d * 43 + f * 20 * (i - 1), f, d, (27, 27, 19), W.BLUE)
        w.plate(c + d * 64 + f * 37, s, W.unit(d + f * 0.7), (15, 15, 34), W.BLUE)
        w.plate(c + d * 78 + f * 58, d, W.unit(f - d * 0.4), (15, 15, 25), W.BLUE)
        for e in (-1, 1):
            w.plate(c + d * 100 + f * 45 + s * 7 * e, f, W.unit(d + s * 0.25 * e), (7, 5, 23), C)
            for g in (-1, 1):
                w.plate(c + d * 15 + f * 20 * g + s * 9 * e, f, d, (8, 8, 28), W.BLUE)
        w.part = "bell"
        r = 21 + 2.6 * k
        for h, q in ((0, 1.3), (1, 1.0), (2, 0.86), (3, 0.6)):
            hoop(w, c + d * (68 + 15 * h * (r / 28)) - f * 6, d, f, r * q, 9, 16 * r / 28, 8, (C,) if h else (B,), tilt=0.3)
    for k in range(9):                                            # the pigeons came too
        c, d, f, s = put_(0.3 + 0.09 * k, 96 + 40 * math.sin(3 * k))
        w.part = "pigeon"
        w.plate(c + d * 15, d, f, (16, 16, 29), A)
        w.plate(c + d * 28 + f * 14, f, d, (11, 11, 13), W.BLUE)
    for k in range(6):
        c, d, f, s = put_(0.34 + 0.19 * k, 232)
        w.part = "chair"
        v = W.unit(d - f * 0.7)
        for i in range(3):
            w.plate(c + d * 20 - f * 20 + v * 24 * i, W.unit(f + d * 0.7), v, (40, 7, 22), (B, W.BLUE, A)[(i + k) % 3])
        w.plate(c + d * 20 + f * 5, d, f, (40, 7, 36), (A, B, C)[k % 3])
        for e in (-1, 1):
            w.plate(c + d * 14 + s * 23 * e, s, W.unit(f + d * 0.4), (7, 6, 52), C)
    for k in range(4):                                            # and a sandcastle, with no clock on it
        c, d, f, s = put_(0.92 + 0.12 * (k // 2), 118 + 44 * (k % 2))
        w.part = "castle"
        for h in range(3):
            hoop(w, c + d * (13 + 22 * h), d, f, 19 - 2 * h, 7, 22, 9, (C,), tilt=0.05)
        w.plate(c + d * 86, f, d, (6, 5, 34), B)


def tide(w):
    """it keeps asking"""
    for j in range(-9, 10):
        for i in range(5):
            q = i / 4
            c, d, f, s = put_(-0.2 - 0.16 * q + 0.03 * math.sin(1.1 * j), 41 * j, 9 + 34 * math.sin(2.4 * q))
            a = 2.4 * q
            w.part = "wave"
            w.plate(c, W.unit(d * math.cos(a * 0.5) + f * math.sin(a - 1.0) * 0.7), s, (23, 9, 39), W.BLUE if i == 0 else A)
    for k in range(5):
        c, d, f, s = put_(-0.8 - 0.3 * k, 130 * math.sin(1.9 * k))
        w.part = "sail"
        for i in range(3):
            w.plate(c + d * (42 + 29 * i), s, d, (58 - 18 * i, 7, 28), B if k % 2 else C)
        for e in (-1, 1):
            w.plate(c + d * 13 + s * 10 * e, W.unit(s * e - d * 0.4), f, (20, 7, 74), W.BLUE)


def square(w):
    """there is a square hole, with some sky in it"""
    c, d, f, s = put_(2.35, 0)
    for h in range(9):
        for i in range(-3, 4):
            if h > 6 and abs(i) < 3 or h == 8 and abs(i) == 3 or 3 < h <= 6 and abs(i) < 2:
                continue
            w.part = "tower"
            w.plate(c + d * (22 + 41 * h) + s * 41 * i, f, d, (39, 17, 39), C if (i + h) % 4 else W.BLUE)
    w.part = "gong"                                               # who is guessing
    q, d, f, s = put_(2.12, -64)
    person(w, q, d, f, B, W.BLUE, (1.4, 2.0), 1.1)
    m = q + f * 62 + d * 70
    hoop(w, m, W.unit(-f), d, 23, 9, 8, 24, (A,), tilt=0)
    for k in range(12):
        q, d, f, s = put_(1.98 - 0.05 * (k % 3), 40 * (k - 4))
        w.part = "folk"
        person(w, q, d, f, (A, B, W.BLUE)[k % 3], (B, W.BLUE, C)[k % 3], (0.4, 2.0), 0.9)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return abs(z) < 290 and -0.5 < t < 2.6 or abs(z) < 220 and -2.4 < t < -0.5

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        t = math.atan2(d @ F, d @ UP)
        if t < -0.2:
            w.part = "wave"
            for i in range(3):
                w.plate(c + f * (22 * i - 22) + d * (8 + 17 * (i == 1)), W.unit(d + f * 0.5 * (i - 1)), S, (24, 8, 58), A if i else W.BLUE)
        elif t < 1.5:
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k % 3], (W.BLUE, B, B)[k % 3], 1, 0.7)
        elif k % 2:
            hs(w, c + d * 3, d, f, (A, W.BLUE, B)[k // 2 % 3], (B, C, A)[k // 2 % 3], 1 + k % 3 // 2, 0.95)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 170, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if -2.7 < t < -0.16 + 0.05 * math.sin(z / 60):
            return ("sea", A if (i + h) % 4 else B, (i + h) % 2 == 0, 0)
        if t > -0.3 and t < 1.6:
            return ("beach", C if (i * 2 + h) % 5 else W.BLUE, (i + h) % 4 == 0, 0)
        return ("town", (B, W.BLUE, A, B)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (B, 0) if abs(lat) < 0.1 or abs(math.sin(q)) < 0.12 else (C if lat > 0 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    clock(w)
    donkeys(w)
    tide(w)
    square(w)
    rest(w)
    core(w)
    air.fill(w, "clock", "flags", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cone")
    land.first(w, "eye", "smile", "tick", "hand", "face", "shin", "trouser", "cap", "ledge", "bell", "donkey", "pigeon", "chair", "castle", "gong", "folk", "sail", "tower", "wave", "window", "door", "house", "roof", "tree", "sea", "beach", "town", "core", "core")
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
    "whole": look(S * 760 + UP * 880 + F * 420, UP * 480, 104, UP),
    "legs": look(at_(-0.42, 0, 120)[0], at_(0.3, 0, 120)[0], 106, at_(0.0)[1]),
    "face": look(at_(0.56, 90, 330)[0], at_(0.06, 0, 340)[0], 104, at_(0.3)[1]),
    "ride": look(at_(1.72, 0, 130)[0], at_(0.8, -30, 90)[0], 106, at_(1.3)[1]),
    "hole": look(at_(1.72, 80, 170)[0], at_(2.35, 0, 210)[0], 104, at_(2.0)[1]),
    "sea": look(at_(-0.95, 160, 170)[0], at_(-0.1, 0, 170)[0], 106, at_(-0.5)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Threeturnsandstop", "cytoplasm": ("Seafront", "clumps"), "sky": "Onlyuptoyourknees"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Charge", 4), ("Fregata", "Time", 4), ("Chimaera", "Mass", 4), ("Hymenocera", "Space", 4), ("BoxJelly", "Space", 4))]
HIVES = []
