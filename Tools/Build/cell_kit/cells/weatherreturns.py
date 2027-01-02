"""a complaints desk on the beach where people bring back the weather they were given
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "weatherreturns"
SEED = 4748
NAME = "It Says Fine on the Label"
DESCRIPTION = "There is a counter on the beach where you can bring weather back. A man has a Saturday with a hole in it. A lady wants to change a gale for something with less in it. It has to be in the box it came in, and they need to see the receipt. Nobody has ever brought back a rainbow."
ORIGIN = {
    "maker": "a man, who only ever had one Saturday",
    "today": "a counter, and somebody to need a receipt",
    "needs": "the weather, in the box that it came in",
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


def box(w, c, u, f, a, hue, lid=1.0):
    """the one that it came in"""
    s = np.cross(u, f)
    for e in (-1, 1):
        w.part = "box"
        w.plate(c + s * a * 0.5 * e + u * a * 0.42, s, u, (a * 0.86, 9, a * 0.8), hue)
        w.plate(c + f * a * 0.5 * e + u * a * 0.42, f, u, (a * 0.98, 9, a * 0.8), W.BLUE if e > 0 else hue)
        v = W.unit(s * e * math.sin(lid) + u * math.cos(lid))
        w.part = "flap"
        w.plate(c + s * a * 0.52 * e + u * a * 0.86 + v * a * 0.25, np.cross(v, f), f, (a * 0.44, 7, a * 0.94), hue)


def sort(w, c, u, f, k, r):
    """what is in it"""
    s = np.cross(u, f)
    k = k % 5
    if k == 0:                                                    # a gale
        for i in range(6):
            w.part = "weather"
            hoop(w, c + u * r * 0.5 * i + s * r * 0.35 * math.sin(1.1 * i), u, f, r * (0.3 + 0.24 * i), 6 + i, r * 0.36, 9, (A, W.BLUE), tilt=0.3)
    elif k == 1:                                                  # a Saturday, sunny intervals
        for i in range(4):
            a = -1.05 + 0.7 * i
            w.part = "weather"
            hoop(w, c + u * (r * 1.1 + r * math.sin(a)), u, f, r * math.cos(a), 6 + 2 * (i in (1, 2)), r * 0.62, 11, (C,), tilt=-a * 0.8)
        for i in range(8):
            o = u * math.cos(i * math.tau / 8) + s * math.sin(i * math.tau / 8)
            w.plate(c + u * r * 1.1 + o * r * 1.7, f, o, (r * 0.3, 9, r * 0.6), C)
    elif k == 2:                                                  # a shower
        for x in (-1, 0, 1):
            for i in range(3):
                a = -0.8 + 0.8 * i
                w.part = "weather"
                hoop(w, c + u * (r * 1.9 + r * 0.7 * math.sin(a)) + s * r * 0.95 * x, u, f, r * 0.72 * math.cos(a), 6, r * 0.55, 11, (B, W.BLUE) if i == 1 else (B,), tilt=-a * 0.8)
        for i in range(9):
            w.part = "wet"
            w.plate(c + u * r * (1.0 - 0.28 * (i % 3)) + s * r * 0.8 * (i // 3 - 1) + f * r * 0.2 * math.sin(i), f, u, (7, 7, r * 0.24), A)
    elif k == 3:                                                  # lightning, not used
        p = c
        for i in range(5):
            v = W.unit(u + s * 0.75 * (-1) ** i)
            w.part = "weather"
            w.plate(p + v * r * 0.42, f, v, (r * 0.42, 13, r * 0.84), C)
            p = p + v * r * 0.75
    else:                                                         # snow
        for i in range(3):
            o = u * math.cos(i * math.pi / 3) + s * math.sin(i * math.pi / 3)
            for e in (-1, 1):
                w.part = "weather"
                w.plate(c + u * r * 1.5 + o * r * 0.68 * e, f, o, (r * 0.24, 11, r * 1.1), W.BLUE if i else A)
                for g in (-1, 1):
                    x = W.unit(o * e + np.cross(f, o) * g)
                    w.plate(c + u * r * 1.5 + o * r * 0.85 * e + x * r * 0.32, f, x, (r * 0.17, 9, r * 0.4), A)


def counter(w):
    for j in range(-6, 7):
        for h in range(3):
            c, d, f, s = at_(0.10, 46 * j, 20 + 36 * h)
            w.part = "counter"
            w.plate(c, f, d, (47, 16, 34), C if (j + h) % 3 else W.BLUE)
        c, d, f, s = at_(0.055, 46 * j, 120)
        w.plate(c, d, f, (57, 14, 86), B)
    for j in range(-6, 7):                                        # a striped roof on it
        for i in range(5):
            c, d, f, s = at_(-0.06 + 0.075 * i, 46 * j, 322 - 5 * i * i)
            w.part = "awning"
            w.plate(c, W.unit(d + f * 0.05 * i), f, (46 * 1.65, 12, 60), B if j % 2 else W.BLUE)
        c, d, f, s = at_(0.27, 46 * j, 214)
        w.plate(c, f, d, (46 * 1.5, 11, 36), B if j % 2 else W.BLUE)
    for e in (-1, 1):
        for t in (-0.08, 0.10):
            for h in range(7):
                c, d, f, s = at_(t, 288 * e, 20 + 44 * h)
                w.part = "pole"
                w.plate(c, f, d, (17, 17, 42), W.BLUE)
    for j, hue in ((-3, A), (0, C), (3, A)):                      # they need to see the receipt
        c, d, f, s = at_(-0.02, 46 * j + 10, 48)
        w.part = "clerk"
        person(w, c, d, f, hue, B, (0.6, 0.5), 1.15)
    c, d, f, s = at_(0.06, 74, 130)
    w.part = "bell"
    hoop(w, c + d * 8, d, f, 17, 7, 14, 14, (A,), tilt=0.6)
    for j, k in ((-190, 1), (-88, 2), (165, 0)):                  # being looked into
        c, d, f, s = at_(0.05, j, 130)
        box(w, c, d, f, 62, W.BLUE if k == 1 else C, 1.2)
        sort(w, c + d * 58, d, f, k, 25)
    for i in range(11):                                           # a receipt
        c, d, f, s = at_(0.17 + 0.016 * i, 20, 118 - 12 * i if i < 9 else 14)
        w.part = "paper"
        w.plate(c, W.unit(f + d * 0.5) if i < 9 else d, W.unit(d - f * 0.5) if i < 9 else f, (34, 7, 16), W.BLUE)


def queue(w):
    """behind the rope, please"""
    n = 0
    for lane in (-1, 0, 1):
        for i in range(6):
            t = 0.42 + 0.17 * i + 0.04 * lane
            z = 134 * lane + 12 * math.sin(2 * i)
            c, d, f, s = at_(t, z, 2)
            w.part = "folk"
            person(w, c, d, -f, (A, C, B)[n % 3], (C, B, A)[n % 3], (0.9, 0.9), 1.05)
            q = c - f * 44 + d * 62
            r = 40 + 8 * (n % 3)
            box(w, q, d, -f, r, (C, W.BLUE, B, A)[n % 4], 0.8 + 0.3 * (n % 3))
            sort(w, q + d * r * 0.86, d, -f, n + 1, r * 0.52)
            n += 1
    for e in (-1, 1):
        for i in range(7):
            c, d, f, s = at_(0.36 + 0.16 * i, 67 * e, 34)
            w.part = "rope"
            w.plate(c, f, d, (11, 11, 66), W.BLUE)
            if i < 6:
                for h in range(3):
                    p = at_(0.36 + 0.16 * (i + (h + 0.5) / 3), 67 * e, 58 - 10 * (h == 1))[0]
                    w.plate(p, d, f, (8, 8, 25), C)


def shelves(w):
    """what has been brought back so far"""
    for bay in range(2):
        for j in range(-3, 4):
            for h in range(4):
                t = -0.46 - 0.42 * bay
                c, d, f, s = at_(t, 88 * j, 14 + 84 * h)
                w.part = "shelf"
                w.plate(c, d, s, (62, 11, 88 * (1 + 0.18 * h) * 0.98), B if h % 2 else C)
                if j < 3:
                    e, d2, f2, s2 = at_(t, 88 * j + 44, 53 + 84 * h)
                    w.plate(e, s2, d2, (56, 10, 72), W.BLUE)
                if (j * 3 + h * 2 + bay) % 4:
                    box(w, c + d * 7, d, f, 47, (A, C, B)[(j + h) % 3], 0.5 if (j + h) % 3 else 1.3)
                    if (j + h) % 3 == 0:
                        sort(w, c + d * 44, d, f, j + 2 * h + bay + 9, 15)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -1.15 < t < 1.6 and abs(y) < 330

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        if k % 3 == 0:
            box(w, c, d, f, 74, (A, B, C)[k // 3 % 3], 1.1)       # and some have got out
            sort(w, c + d * 70, d, f, k // 3, 36)
        elif k % 3 == 1:
            hs(w, c + d * 3, d, f, (W.BLUE, C, A)[k // 3 % 3], (B, B, C)[k // 3 % 3], 1, 0.95, A)
        else:
            for h in range(4):
                w.part = "pole"
                w.plate(c + d * (18 + 32 * h), f, d, (8, 8, 31), W.BLUE)
            for r, y, m in ((22, 34, 6), (55, 21, 10)):
                w.part = "awning"
                hoop(w, c + d * (124 + y), d, f, r, m, 13, 38, (C, W.BLUE), tilt=0.35)
    spread(w, 210, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        if d @ S > 0.72:
            return ("sea", A if (i + h) % 4 else W.BLUE, False, 0)
        if -1.2 < t < 0.3 and abs(d @ S) < 0.6:
            return ("sand", A if (i + h) % 2 else W.BLUE, False, 0)
        return ("sand", (C if d @ UP > -0.5 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(4 * q + lat) > 0.6 else ((A if lat > 0 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    counter(w)
    queue(w)
    shelves(w)
    rest(w)
    core(w)
    air.fill(w, "parcel", "road", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="cloud")
    land.first(w, "wet", "bell", "paper", "rope", "weather", "flap", "clerk", "folk", "pole", "box", "shelf", "counter", "awning", "window", "door", "house", "roof", "tree", "sea", "sand", "core", "core")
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
    "whole": look(F * 880 + UP * 800 - S * 280, UP * 480, 104, UP),
    "queue": look(at_(1.42, 60, 230)[0], at_(0.6, 0, 60)[0], 106, at_(1.1)[1]),
    "counter": look(at_(0.52, -66, 200)[0], at_(0.05, -10, 150)[0], 106, at_(0.3)[1]),
    "clerk": look(at_(-0.24, 150, 230)[0], at_(0.3, -40, 90)[0], 108, at_(0.0)[1]),
    "shelves": look(at_(-0.67, 330, 250)[0], at_(-0.67, -100, 130)[0], 108, at_(-0.67)[1]),
    "box": look(at_(0.95, 215, 150)[0], at_(0.62, 60, 100)[0], 106, at_(0.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Rails", "cytoplasm": ("Seafront", "even"), "sky": "Barometer"}
FLORA = [
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owlfly", "Space", 4), ("Quetzalcoatlus", "Charge", 2), ("Yi", "Time", 4), ("Gurnard", "Mass", 4), ("Thunnus", "Time", 4))]
HIVES = []
