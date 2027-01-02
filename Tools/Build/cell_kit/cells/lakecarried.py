"""Eight men carrying a lake to the other side of a valley.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lakecarried"
SEED = 4702
NAME = "To Me, To You, Mind the Swan"
DESCRIPTION = "They are doing it flat so that it does not run off. It has all got to go, with the reeds and the island. A swan is sitting in the middle and has not been told. It is slopping at one corner. The one in front is walking backwards and cannot see the stile. A rowing boat has gone right down to one end. When they stopped for a rest they put it on a church. The hole is ready, and it is not quite the right shape. Fly in under it between the men, up over the edge that is slopping, across to the island, and on to where it is going."
ORIGIN = {
    "maker": "eight men, and it had been wetter there",
    "today": "a lake, and somewhere better to put it",
    "needs": "somebody to go first at the stile",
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


TL = -0.12                                                        # how far they have got


def lake_(x, z, y=0.0):
    """they are doing it flat"""
    c, d, f, s = at_(TL, 0, 0)
    v = W.unit(d + s * 0.05)
    g = turned(v, f)
    h = np.cross(v, g)
    return d * (R + 196) + g * x + h * z + v * y, v, g, h


def shore(a):
    return 236 * (1 + 0.13 * math.sin(2 * a + 0.4) + 0.08 * math.sin(5 * a))


def rise(d):
    t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
    a = math.atan2(z, (t - 1.62) * R)                             # the hole is ready
    q = math.hypot(z, (t - 1.62) * R) / (shore(a + 0.6) * 0.98)
    return R + 26 + 8 * math.sin(4 * (d @ X)) * math.cos(3 * (d @ Z)) - 24 * (1 - smooth(0.85, 1.0, q))


def lake(w):
    """with the reeds, and the island"""
    for i in range(-7, 8):
        for j in range(-7, 8):
            x, z = 42 * i + 21 * (j % 2), 38 * j
            q = math.hypot(x, z) / shore(math.atan2(z, x))
            if q > 1.0:
                continue
            slop = 13 * math.sin(0.02 * x + 0.03 * z)
            c, v, g, h = lake_(x, z, 26 + slop)
            w.part = "water"
            w.plate(c, W.unit(v - g * 0.26 * math.cos(0.02 * x + 0.03 * z)), g, (36, 9, 40), A if (i * 2 + j) % 7 else W.BLUE)
            c = lake_(x, z, 2 + 20 * q * q)[0]
            w.part = "lakebed"
            w.plate(c, v, g, (36, 13, 40), C if (i + j) % 4 else B)
    n = 36
    for i in range(n):
        a = math.tau * i / n
        c, v, g, h = lake_(math.cos(a) * (shore(a) + 24), math.sin(a) * (shore(a) + 24), 27)
        o = g * math.cos(a) + h * math.sin(a)
        w.part = "bank"
        w.plate(c, W.unit(o - v * 0.4), W.unit(np.cross(v, o)), (43, 17, math.tau * shore(a) / n * 0.92), B if i % 4 else W.BLUE)
        if i % 3 == 0:
            w.part = "reed"
            for k in range(4):
                w.plate(c - o * (31 + 4 * k) + np.cross(v, o) * 9 * (k - 1.5) + v * (34 + 5 * (k % 2)), o, W.unit(v + np.cross(v, o) * 0.12 * (k - 1.5)), (5, 5, 46), C if k % 2 else B)
    w.part = "island"
    c, v, g, h = lake_(-52, 66, 34)
    for r in range(3):
        hoop(w, c + v * (9 + 17 * r), v, g, 52 - 15 * r, 10 - 2 * r, 19, 10, (C, C, W.BLUE), tilt=0.7)
    w.part = "tree"
    w.plate(c + v * 70, g, v, (9, 9, 32), C)
    for r, k in ((0, 24), (1, 29), (2, 17)):
        hoop(w, c + v * (94 + 20 * r), v, g, k, 8, 21, 8, (B,), tilt=(r - 1) * 0.6)
    c, v, g, h = lake_(62, -30, 40)                               # has not been told
    w.part = "swan"
    for i in range(3):
        w.plate(c + g * (22 * i - 22) + v * (12 + 5 * (i == 0)), g, v, (30, 34 - 8 * abs(i - 1), 21), W.BLUE)
    for i, (x, y) in enumerate(((36, 26), (41, 46), (36, 64))):
        w.plate(c + g * x + v * y, h, W.unit(v + g * 0.3 * (1 - i)), (10, 10, 20), W.BLUE)
    w.plate(c + g * 52 + v * 66, v, g, (9, 8, 17), C)
    c, v, g, h = lake_(186, 40, 34)                               # right down to one end
    w.part = "boat"
    for i in range(3):
        for e in (-1, 1):
            w.plate(c + h * (28 * i - 28) + g * (11 if i != 1 else 16) * e + v * 9, W.unit(g * e - v * 0.4), h, (20, 7, 27), C)
    w.part = "drip"
    for k in range(26):                                           # it is slopping at one corner
        a = 0.62 + 0.34 * math.sin(2.4 * k)
        c, v, g, h = lake_(math.cos(a) * (shore(a) + 28 + 20 * ((k * 0.37) % 1)), math.sin(a) * (shore(a) + 28 + 20 * ((k * 0.7) % 1)), 20 - 150 * ((k * 0.618) % 1))
        w.plate(c, g, v, (8, 8, 26), A)


def men(w):
    """to me, to you"""
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        x, z = math.cos(a) * shore(a) * 0.84, math.sin(a) * shore(a) * 0.84
        c, v, g, h = lake_(x, z)
        d = W.unit(c)
        foot = d * (rise(d) + 1)
        f = turned(d, at_(TL)[2]) * (-1 if k in (0, 7) else 1)    # the one in front cannot see
        L = float(np.linalg.norm(c - foot))
        w.part = "man"
        person(w, foot, d, f, (C, B, W.BLUE, C)[k % 4], (B, C, B, W.BLUE)[k % 4], (2.95, 2.95), L / 122)
    c = lake_(330, 0)[0]
    d = W.unit(c)                                                 # mind the stile
    p, d, f, s = at_(0.74, 0, 0)
    w.part = "stile"
    for h in range(3):
        w.plate(d * (rise(d) + 20 + 25 * h), f, s, (12, 9, 96), C)
    for e in (-1, 1):
        w.plate(d * (rise(d) + 40) + s * 50 * e, f, d, (13, 14, 80), C)
    for e in (-1, 1):
        for i in range(6):
            p, d, f, s = at_(0.74, (84 + 46 * i) * e, 0)
            w.part = "wall"
            for h in range(2):
                w.plate(d * (rise(d) + 14 + 25 * h), f, s, (23, 21, 43), B if (i + h) % 3 else W.BLUE)
    p, d, f, s = at_(-0.86, 40, 0)                                # they had put it on a church
    c = d * rise(d)
    w.part = "church"
    for h in range(4):
        hoop(w, c + d * (18 + 33 * h), d, f, 30, 4, 32, 11, (W.BLUE,), tilt=0)
    for i in range(4):
        w.plate(c + d * (146 + 5 * i) + s * (15 * i - 8), W.unit(s + d * 0.3), d, (30, 9, 28), C)
    w.part = "drip"
    for k in range(20):                                           # you can see the way that they came
        p, d, f, s = at_(-1.0 - 0.07 * k, 60 * math.sin(2.2 * k), 0)
        w.part = "puddle"
        hoop(w, d * (rise(d) + 4), d, f, 21, 7, 6, 21, (A,), tilt=0)


def hole(w):
    """and it is not quite the right shape"""
    for k in range(5):
        a = 0.9 + 1.25 * k
        p, d, f, s = at_(1.62 + 1.17 * shore(a + 0.6) / R * math.cos(a), 1.17 * shore(a + 0.6) * math.sin(a), 0)
        w.part = "digger"
        person(w, d * (rise(d) + 1), d, turned(d, at_(1.62)[1]), (A, C, B)[k % 3], (C, W.BLUE, A)[k % 3], (0.8, 1.2), 1.0)
        w.part = "spade"
        q = d * (rise(d) + 52) + turned(d, at_(1.62)[1]) * 34
        w.plate(q, s, W.unit(d + f * 0.2), (6, 6, 70), C)
        w.plate(q - d * 44, turned(d, at_(1.62)[1]), d, (22, 5, 22), W.BLUE)
        for h in range(3):
            w.part = "heap"
            c = at_(1.62 + 1.42 * shore(a + 0.6) / R * math.cos(a + 0.35), 1.42 * shore(a + 0.6) * math.sin(a + 0.35), 0)[1]
            hoop(w, c * (rise(c) + 12 + 19 * h), c, turned(c, f), 40 - 13 * h, 8 - 2 * h, 21, 12, (C, C, B), tilt=0.7)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return abs(z) < 350 and -0.85 < t < 0.95 or abs(z) < 110 and -2.5 < t < -0.85 or abs(z) < 360 and 0.95 < t < 2.4

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (B, W.BLUE, C)[k // 3 % 3], (C, B, B)[k // 3 % 3], 1 + k % 2, 0.92)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (B, B, W.BLUE) if k % 2 else (A, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 170, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        a = math.atan2(z, (t - 1.62) * R)
        if math.hypot(z, (t - 1.62) * R) < shore(a + 0.6) * 0.98:
            return ("hole", C if (i + h) % 4 else W.BLUE, False, 0)
        if abs(z) < 60 and -2.5 < t < 0.9:
            return ("path", W.BLUE, False, 0)
        return ("land", (B, C, W.BLUE, B)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(7 * lat + math.sin(3 * q)) > 0 else (B if lat < 0 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lake(w)
    men(w)
    hole(w)
    rest(w)
    core(w)
    air.fill(w, "barrel", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="boat")
    land.first(w, "swan", "boat", "drip", "reed", "man", "stile", "puddle", "spade", "digger", "island", "water", "lakebed", "bank", "wall", "church", "heap", "window", "door", "house", "roof", "tree", "hole", "path", "land", "core", "core")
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
    "whole": look(S * 760 + UP * 900 + F * 340, UP * 480, 104, UP),
    "under": look(at_(-0.62, 60, 90)[0], at_(0.2, -20, 110)[0], 108, at_(-0.2)[1]),
    "top": look(at_(-0.42, -170, 540)[0], at_(-0.08, 20, 210)[0], 106, at_(-0.3)[1]),
    "front": look(at_(0.72, 90, 190)[0], at_(0.1, 0, 150)[0], 106, at_(0.4)[1]),
    "hole": look(at_(0.92, -30, 260)[0], at_(1.66, 0, 10)[0], 106, at_(1.3)[1]),
    "way": look(at_(-1.5, 60, 170)[0], at_(-0.5, 0, 170)[0], 106, at_(-1.0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Bulrushes", "cytoplasm": ("Pond", "clumps"), "sky": "Gauze"}
FLORA = [
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Octopus", "Mass", 4), ("WaterBug", "Space", 4), ("Delphinapterus", "Charge", 2), ("Balistoides", "Time", 4), ("Uca", "Charge", 4))]
HIVES = []
