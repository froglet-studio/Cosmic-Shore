"""The tide has come all the way in and forgotten what it came for.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "tideforgot"
SEED = 4721
NAME = "It Will Come to Me in a Minute"
DESCRIPTION = "The tide has come right up into the town and stopped, because it cannot remember what it came in for. It has looked under the beds and in the bread bin. It has a finger on its chin. Everybody has suggested things. It was the bucket, and the bucket is behind it."
ORIGIN = {
    "maker": "the sea, standing in the high street",
    "today": "a town, that it has come right up into",
    "needs": "somebody to say that it was the bucket",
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


def edge(z):
    """it comes up the high street further than anywhere"""
    return -0.95 + 1.02 * math.exp(-(z / 120) ** 2) + 0.06 * math.sin(z / 60)


def rise(d):
    t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
    return R + 12 + (9 * smooth(0.0, 0.2, t - edge(z)))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def sea(w):
    """it has a finger on its chin"""
    c, d, f, s = put_(-0.12, 0)
    v = W.unit(d + f * 0.12)
    for h in range(9):
        q = h / 8
        r = 104 - 46 * math.sin(math.pi * min(1, q * 1.15) * 0.62) + (30 * (h == 0))
        w.part = "body"
        hoop(w, c + v * (20 + 34 * h) + s * 9 * math.sin(h), v, f, r, max(9, round(math.tau * r / 38)), 36, 14, (A,) if h % 3 else (A, A, W.BLUE), tilt=0.1)
    m = c + v * 372 + f * 6
    n = 13
    for i in range(6):
        a = -1.2 + 2.5 * i / 5
        r = 88 * math.cos(a)
        w.part = "head"
        hoop(w, m + v * 82 * math.sin(a), v, f, max(18, r), max(6, round(math.tau * r / 36)), 36, 13, (A, A, A, W.BLUE) if i % 2 else (A,), tilt=-a * 0.8)
    w.plate(m + v * 88, v, f, (58, 13, 58), A)
    w.part = "curl"                                               # there is a bit that will not lie down
    for i in range(9):
        a = 0.42 * i
        k = 62 - 5 * i
        w.plate(m + v * (104 + k * math.sin(a)) + f * (34 - k * math.cos(a) * 0.9), W.unit(v * math.sin(a) - f * math.cos(a)), W.unit(v * math.cos(a) + f * math.sin(a)), (64 - 5 * i, 11, 24), W.BLUE if i > 5 else A)
    w.part = "eye"
    for e in (-1, 1):
        o = W.unit(f * math.cos(0.42) + s * math.sin(0.42) * e)
        w.plate(m + o * 98 + v * 22, o, v, (25, 13, 33), W.BLUE)
        w.plate(m + o * 106 + v * 30, o, v, (11, 9, 14), B)
        w.plate(m + o * 100 + v * (54 + 6 * e), o, W.unit(np.cross(v, o) + v * 0.4 * e), (10, 12, 44), B)
    w.part = "mouth"
    for i in range(5):
        w.plate(m + f * (98 - abs(i - 2) * 3) - v * 24 + s * (15 * (i - 2) + 8), f, W.unit(s + v * 0.25 * (-1) ** i), (9, 11, 15), B)
    w.part = "arm"
    p0 = c + v * 236 + s * 88
    p1 = c + v * 168 + s * 118 + f * 126
    p2 = m - v * 82 + f * 116 + s * 24
    for a, b, k in ((p0, p1, 6), (p1, p2, 6)):
        g = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        for i in range(k):
            hoop(w, a + g * L * (i + 0.5) / k, g, v, 26 - 1.3 * i * (a is p1), 7, L / k * 0.95, 11, (A, W.BLUE) if i % 3 == 1 else (A,), tilt=0)
    w.part = "finger"
    for i in range(3):
        w.plate(p2 + v * (15 * i) + f * 4, f, v, (15, 14, 15), W.BLUE)
    w.part = "arm"
    for i in range(7):                                            # and the other one behind it
        q = i / 6
        p = c + v * (228 - 118 * q) - s * (92 + 42 * math.sin(math.pi * q)) - f * 74 * q
        hoop(w, p, W.unit(-v * 1.0 - s * 0.7 * math.cos(math.pi * q) - f * 0.5), f, 24, 7, 24, 11, (A,), tilt=0)


def bucket(w):
    c, d, f, s = put_(-0.52, 26, 4)                               # it is behind it
    v = W.unit(d + s * 0.14)
    for h in range(5):
        r = 46 + 8.5 * h
        w.part = "bucket"
        hoop(w, c + v * (17 + 31 * h), v, f, r, 13, 32, 11, (C,) if h != 3 else (W.BLUE, C), tilt=-0.25)
    w.part = "handle"
    for i in range(13):
        a = math.pi * (i + 0.5) / 13
        o = s * math.cos(a) + v * math.sin(a)
        w.plate(c + v * 154 + o * 92, o, W.unit(v * math.cos(a) - s * math.sin(a)), (15, 11, 22), W.BLUE)
    p, d, f, s = put_(-0.44, -106, 6)
    g = W.unit(d * 0.35 + f * 0.6 + s * 0.7)
    n = np.cross(g, s)
    w.part = "spade"
    for i in range(5):
        w.plate(p + g * (96 + 26 * i) + d * 6, W.unit(n), g, (11, 11, 24), W.BLUE)
    for i in range(3):
        w.plate(p + g * (22 + 27 * i) + d * 6, W.unit(n), g, (62 - 7 * i, 10, 26), C)


def looked(w):
    """in the bread bin"""
    for k, (t, z) in enumerate(((0.5, -200), (0.72, 196), (1.12, 40))):
        c, d, f, s = put_(t, z)
        g = W.unit(f * math.cos(0.5 * k) + s * math.sin(0.5 * k))
        x = np.cross(d, g)
        for i in range(6):                                        # under the beds
            for j in range(3):
                w.part = "under"
                w.plate(c + g * (30 * i - 88) + x * 34 * (j - 1) + d * (6 + 4 * ((i + j) % 2)), d, g, (31, 9, 27), A if (i + j) % 3 else W.BLUE)
        b = c + d * (64 + 9 * math.sin(k))
        for e in (-1, 1):
            for m, tall in ((-1, 2), (1, 3)):
                for h in range(tall + 1):
                    w.part = "bedpost"
                    w.plate(b + g * 86 * m + x * 58 * e + d * (30 * h - 42), g, d, (13, 13, 28), C)
        for i in range(3):
            w.part = "bedpost"
            w.plate(b + g * 86 + x * 34 * (i - 1) + d * 34, g, d, (28, 10, 34), C)
        for i in range(5):
            for j in range(3):
                w.part = "quilt"
                w.plate(b + g * (30 * i - 60) + x * 35 * (j - 1) + d * (8 + 5 * (j == 1)), W.unit(d + x * 0.2 * (j - 1)), g, (34, 12, 28), (W.BLUE if i == 4 else (B if (i + j) % 2 else C)))
        w.plate(b + g * 58 + d * 23, d, x, (32, 14, 74), W.BLUE)
    c, d, f, s = put_(0.94, -108)
    for h in range(3):
        for i in range(4):
            w.part = "bin"
            w.plate(c + s * 27 * (i - 1.5) + d * (17 + 31 * h) + f * -30, f, d, (25, 11, 29), C if h != 1 else W.BLUE)
    for i in range(4):
        w.plate(c + s * 27 * (i - 1.5) + d * (108 + 26) - f * 32, W.unit(f + d * 0.2), d, (25, 10, 40), B)
        w.part = "under"
        w.plate(c + s * 26 * (i - 1.5) + f * 14 + d * (15 + 9 * (i % 2)), d, s, (54, 11, 24), A)
    for k in range(9):                                            # everybody has suggested things
        c, d, f, s = put_(0.2 + 0.05 * (k % 3), 52 * (k // 3 - 1) + 14 * (k % 2) - 6)
        w.part = "folk"
        person(w, c, d, -f, (B, C, W.BLUE)[k % 3], (C, W.BLUE, B)[(k * 2) % 3], ((2.4, 0.5), (0.5, 0.5), (1.5, 1.5))[k % 3], 0.74)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        near = any(abs(t - a) < 0.27 and abs(y - b) < 112 for a, b in ((0.5, -200), (0.72, 196), (1.12, 40), (0.94, -108)))
        return t - edge(y) < 0.05 or near or abs(y) < 116 and -1 < t < 0.45

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if t - edge(y) < 0.05:
            return
        hs(w, c + d * 3, d, f, (B, W.BLUE, C, B)[k % 4], (C, B, B, C)[k % 4], 1 + (k * 7 % 5) // 2, 0.98, A)
    spread(w, 210, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if t < edge(z):
            return ("sea", A if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (W.BLUE if (i + h) % 4 == 0 else (C if t < 0.9 else B)), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if lat < 0.3 + 0.1 * math.sin(6 * q) else ((C if lat < 0.8 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sea(w)
    bucket(w)
    looked(w)
    rest(w)
    core(w)
    air.fill(w, "shell", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="crab")
    land.first(w, "eye", "mouth", "finger", "curl", "handle", "folk", "under", "bedpost", "quilt", "bin", "spade", "arm", "bucket", "head", "body", "window", "door", "house", "roof", "tree", "sea", "land", "core", "core")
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
    "whole": look(F * 820 + UP * 860 + S * 300, UP * 480, 104, UP),
    "face": look(at_(0.62, -40, 330)[0], at_(-0.1, 0, 330)[0], 106, at_(0.3)[1]),
    "bucket": look(at_(-1.05, 150, 230)[0], at_(-0.4, 0, 150)[0], 106, at_(-0.7)[1]),
    "folk": look(at_(0.36, 90, 120)[0], at_(-0.1, 0, 200)[0], 108, at_(0.1)[1]),
    "beds": look(at_(0.2, -330, 230)[0], at_(0.62, -160, 50)[0], 106, at_(0.4)[1]),
    "bin": look(at_(1.3, -160, 210)[0], at_(0.8, 0, 90)[0], 106, at_(1.0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Ripples", "cytoplasm": ("Tideline", "streams"), "sky": "Gauze"}
FLORA = [
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cocoa", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FanWorm", "Space", 4), ("WhaleShark", "Mass", 2), ("Mola", "Charge", 2), ("Gurnard", "Time", 4), ("Porpita", "Charge", 4))]
HIVES = []
