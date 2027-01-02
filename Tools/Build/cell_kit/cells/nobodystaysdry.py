"""A hot city on the first day of the year, when everybody goes out with a bucket and throws water at everybody else.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodystaysdry"
SEED = 4458
NAME = "The Policeman Got the Most"
DESCRIPTION = "It is the hottest week of the whole year, and it is New Year, and there are three days of this. There are tubs on every corner. People ride round and round in the back of open lorries with a barrel of water, throwing it at the ones on the pavement, and the ones on the pavement are throwing it back. It is to wash off the old year. The elephants are allowed to join in and they are extremely good at it. The only person who has stayed dry is a baby, and that will not last."
ORIGIN = {
    "maker": "everybody, all at the same time",
    "today": "tubs, barrels, buckets and three elephants",
    "needs": "the hottest week of the year",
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
    return R + 14


def at_(t, z, h=0.0):
    """so far along the road, so far over to one side"""
    a = z / (R + 18)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(a) + S * math.sin(a)
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (R + 18 + h), d, f, W.unit(S - d * (S @ d))


def splash(w, p, q, up, high, n=9, k=1.0):
    """from a bucket, to somebody"""
    w.part = "water"
    pts = [p + (q - p) * (m / n) + up * 4 * high * (m / n) * (1 - m / n) for m in range(n + 1)]
    for m, (a, b) in enumerate(zip(pts, pts[1:])):
        v = b - a
        L = float(np.linalg.norm(v))
        t = (m + 0.5) / n
        wide = (6 + 26 * t) * k
        w.plate((a + b) / 2, W.unit(np.cross(v, np.cross(up, v))), W.unit(v), (wide, 5, L * 0.86), A if m % 3 else W.BLUE)
    side = W.unit(np.cross(up, q - p))
    for m in range(5):
        a = math.pi * (m + 0.5) / 5
        e = side * math.cos(a) + up * math.sin(a)
        w.plate(q + e * 24 * k, W.unit(np.cross(e, side) + up * 0.1), e, (7 * k, 5, 20 * k), W.BLUE if m % 2 else A)


def lorries(w):
    for j, t in enumerate((0.02, 1.02, 2.2, 3.3, 4.35, 5.4)):
        g = 1 if j % 2 else -1
        c, d, f, s = at_(t, 34 * g)
        f = f * g
        s = np.cross(d, f)
        hue = (C, B, C)[j % 3]
        w.part = "lorry"
        w.plate(c + d * 34 - f * 26, d, f, (56, 7, 104), W.BLUE)
        for e in (-1, 1):
            for m in range(2):
                w.plate(c + d * 52 - f * (2 + 50 * m) + s * 27 * e, s, f, (28, 5, 47), hue)
        w.plate(c + d * 52 - f * 78, f, s, (28, 5, 48), hue)
        w.plate(c + d * 47 + f * 48, d, f, (52, 42, 32), hue)
        w.plate(c + d * 76 + f * 45, d, f, (48, 14, 27), W.BLUE)
        for x in (-56, 46):
            for e in (-1, 1):
                hoop(w, c + d * 16 + f * x + s * 27 * e, s, d, 13, 9, 10, 7, (B if hue != B else C,))
        w.part = "tub"
        hoop(w, c + d * 58 - f * 28, d, f, 15, 9, 38, 5, (C if hue != C else B,))
        w.plate(c + d * 76 - f * 28, d, f, (21, 4, 21), A)
        for k in range(5):
            e = (-1) ** k
            p = c + d * 38 + f * (-62 + 18 * k) + s * 17 * e
            person(w, p, d, W.unit(s * e + f * 0.2), (A, W.BLUE, B)[k % 3], (W.BLUE, C, A)[k % 3], (2.5, 2.3), 0.62)
            q = c + s * (88 + 10 * (k % 2)) * e + f * (-66 + 22 * k) + d * 46
            splash(w, p + d * 58 + s * 14 * e, q, d, 22)


def elephants(w):
    for j, t in enumerate((0.46, 2.72, 4.9)):
        c, d, f, s = at_(t, -26 if j % 2 else 26)
        f = W.unit(f + s * (0.35 if j % 2 else -0.35))
        s = np.cross(d, f)
        w.part = "elephant"
        for m in range(4):
            hoop(w, c + d * 78 + f * (-44 + 27 * m), f, d, (26, 35, 36, 29)[m], 10, 26, 7, (B,))
        for x in (-38, 30):
            for e in (-1, 1):
                for h in range(2):
                    w.plate(c + f * x + s * 17 * e + d * (13 + 25 * h), f, d, (18, 18, 24), B)
        o = c + d * 98 + f * 66
        w.plate(o, W.unit(d + f * 0.2), f, (40, 42, 38), B)
        for e in (-1, 1):
            for m in range(3):
                w.plate(o + s * (31 + 13 * m) * e - f * 6 * m + d * (4 - 6 * m), W.unit(f + s * e * 0.4), d, (13, 5, 48 - 8 * m), C)
            stick(w, o + s * 13 * e + f * 20 - d * 16, o + s * 17 * e + f * 54 - d * 14, 6, 6, W.BLUE)
        w.part = "trunk"
        p, a = o + f * 24 - d * 6, -0.2
        for m in range(7):
            v = f * math.cos(a) + d * math.sin(a)
            w.plate(p + v * 9, np.cross(s, v), v, (15 - 1.3 * m, 15 - 1.3 * m, 17), B)
            p = p + v * 17
            a += 0.27
        w.part = "water"
        for m in range(26):                                       # extremely good at it
            q = 2.4 * m
            r = 0.09 * math.sqrt(m)
            v = W.unit(f * math.cos(a) + d * math.sin(a) + s * r * math.cos(q) * 1.6 + f * r * math.sin(q))
            L = 26 + 7.5 * m
            w.plate(p + v * L - d * 0.0013 * L * L * 1.3, np.cross(v, s), v, (9 + 0.4 * m, 5, 24), A if m % 3 else W.BLUE)
        person(w, c + d * 113 + f * 8, d, f, C, W.BLUE, (2.7, 2.7), 0.7)


def pavement(w):
    n = 0
    for k in range(60):
        g = 1 if k % 2 else -1
        t = math.tau * (k + 0.4 * math.sin(5 * k)) / 60
        c, d, f, s = at_(t, (112 + 16 * (k % 3)) * g, 4)
        n += 1
        person(w, c, d, W.unit(-s * g + f * 0.4 * math.sin(n)), (C, A, W.BLUE, B)[n % 4], (B, C, W.BLUE)[n % 3], ((2.5, 2.3), (2.8, 0.6), (1.2, 1.2))[n % 3], 0.8)
        if n % 3 == 0:
            p = c + d * 76 - s * 18 * g
            splash(w, p, p - s * 74 * g - d * 34 + f * 20 * math.sin(n), d, 26, 6, 0.9)
        if n % 6 == 1:
            c, d, f, s = at_(t + 0.05, 104 * g, 4)
            w.part = "tub"
            hoop(w, c + d * 14, d, f, 22, 10, 26, 6, (C,))
            w.plate(c + d * 24, d, f, (31, 5, 31), A)
    c, d, f, s = at_(0.74, 0, 2)                                  # he has been standing here all day
    w.part = "stand"
    hoop(w, c + d * 9, d, f, 23, 10, 16, 8, (C, W.BLUE))
    person(w, c + d * 18, d, -f, W.BLUE, W.BLUE, (1.5, 2.8), 1.0)
    for a in (-0.09, 0.10, 0.17):
        q, dd, ff, ss = at_(0.74 + a, 60 * (1 if a > 0.1 else -1), 80)
        splash(w, q, c + d * 112, d, 30, 7, 0.9)


def temples(w):
    n = 0
    for g in (-1, 1):
        for k in range(15):
            t = math.tau * (k + 0.25 * g) / 15
            c, d, f, s = at_(t, 206 * g, 0)
            n += 1
            if n % 5 == 0:                                        # roofs on roofs, with their corners turned up
                w.part = "temple"
                for h in range(4):
                    k_ = 1 - 0.2 * h
                    b = c + d * 58 * h
                    for v, u in ((s, f), (-s, f), (f, s), (-f, s)):
                        w.plate(b + v * 48 * k_ + d * 20, v, d, (92 * k_, 7, 36), C if h % 2 else W.BLUE)
                        w.plate(b + v * 54 * k_ + d * 46, W.unit(d + v * 0.55), u, (38 * k_, 7, 118 * k_), B if h % 2 else C)
                        w.plate(b + v * 66 * k_ + u * 62 * k_ + d * 52, W.unit(d - v * 0.4), W.unit(v + u), (8, 6, 26 * k_), C)
                for h in range(3):
                    hoop(w, c + d * (244 + 28 * h), d, f, 13 - 4 * h, 6, 27, 6, (C,), tilt=0.12)
            else:
                home(w, d, -s * g, (W.BLUE, C, B)[n % 3], (B, A, C)[n % 3], 1.45, 2 + n % 3, A if n % 3 else C)
        for k in range(12):
            t = math.tau * (k + 0.5) / 12
            c, d, f, s = at_(t, 388 * g, 0)
            home(w, d, -s * g, (W.BLUE, A)[k % 2], (C, B)[k % 2], 1.2, 1 + k % 3, C)
        for k in range(6):
            c, d, f, s = at_(math.tau * k / 6, 560 * g, 0)
            home(w, d, -s * g, W.BLUE, (B, C)[k % 2], 1.2, 1 + k % 2, A)


def ground_(w):
    def paint(d, i, h):
        a = abs(math.asin(max(-1, min(1, d @ S))))
        if a < 0.175:
            return ("road", W.BLUE if (i + h) % 3 else A, False, 0)
        if a < 0.30:
            return ("kerb", A, False, 0)
        return ("land", B if a < 0.86 else C, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    elephants(w)
    lorries(w)
    pavement(w)
    temples(w)
    ground_(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    elephants(w)
    lorries(w)
    pavement(w)
    temples(w)
    ground_(w)
    core(w)
    air.fill(w, "bucket", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="drop")
    land.first(w, "trunk", "hat", "arm", "man", "elephant", "lorry", "tub", "water", "stand", "temple", "window", "house", "roof", "road", "kerb", "land", "core", "core")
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
    "whole": look(UP * 1060 + F * 360 + S * 460, UP * 420, 104, UP),
    "street": look(at_(-0.52, 0, 120)[0], at_(0.1, 0, 60)[0], 108, at_(-0.52, 0)[1]),
    "lorry": look(at_(-0.16, 74, 150)[0], at_(0.04, -40, 60)[0], 104, UP),
    "elephant": look(at_(0.86, -60, 130)[0], at_(0.44, 26, 90)[0], 104, at_(0.8, 0)[1]),
    "temple": look(at_(2.9, 20, 300)[0], at_(3.5, 60, 60)[0], 104, at_(2.9, 0)[1]),
    "far": look(-F * 800 + S * 660 + UP * 660, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Waterpark", "cytoplasm": ("Orchard", "clumps"), "sky": "Dawn"}
FLORA = [
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "Saguaro", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chameleon", "Time", 3), ("Ostrich", "Mass", 2), ("Upupa", "Charge", 4), ("Giraffe", "Space", 2), ("Heloderma", "Charge", 4))]
HIVES = []
