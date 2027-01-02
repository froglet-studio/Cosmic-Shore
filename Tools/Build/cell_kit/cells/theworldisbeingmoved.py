"""Removal men are taking the world away, a room at a time, down a ramp.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theworldisbeingmoved"
SEED = 4652
NAME = "That Bit Is Fragile, It Has Got Birds In"
DESCRIPTION = "They have done the hills and most of the lake. The lake is in tea chests. Everything has a number chalked on it and the woods have been rolled up in a blanket. One man is carrying a waterfall and wishes he had gone first. The lorry is very full. Somebody has wrapped every cow in newspaper. They have left the light on. A piano is on the stairs, and it is always on the stairs. There is a lady who is going to sit on the last hill until it is time. Fly up the ramp, along the lorry between the things that are roped down, and out at the front."
ORIGIN = {
    "maker": "four men, and one of them has a list",
    "today": "one world, nearly packed",
    "needs": "a bigger lorry",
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


T0, T1 = -0.62, 0.86                                              # the back of the lorry, and the cab


def rise(d):
    """all this lot has gone already"""
    t = math.atan2(d @ F, d @ UP)
    gone = smooth(-0.9, -0.7, t) * smooth(2.6, 2.2, t)
    hill = 62 * max(0.0, math.sin(3.1 * (d @ X) + 1) * math.cos(2.8 * (d @ S) + 0.4)) + 26 * max(0.0, math.sin(6 * (d @ Z)))
    return R + 9 + hill * (1 - gone)


def lorry(w):
    """it is very full"""
    n = 17
    for i in range(n):
        t = T0 + (T1 - 0.2 - T0) * (i + 0.5) / n
        long_ = (T1 - 0.2 - T0) / n * (R + 90) * 0.95
        for j in range(4):
            p, d, f, s = at_(t, 40 * j - 60, 74)
            w.part = "bed"
            w.plate(p, d, f, (38, 11, long_), W.BLUE if (i + j) % 2 else C)
        for e in (-1, 1):
            p, d, f, s = at_(t, 88 * e, 0)
            w.part = "side"
            for h in range(2):
                w.plate(p + d * (92 + 31 * h), s, f, (29, 8, long_), A if h else W.BLUE)
            if i % 4 == 0:
                w.part = "hoop_"
                for h in range(9):
                    a = math.pi * (h + 0.5) / 9
                    if e > 0:
                        w.plate(p - s * 88 + s * 92 * math.cos(a) + d * (154 + 112 * math.sin(a)), W.unit(s * math.cos(a) + d * math.sin(a)), f, (33, 8, 14), B)
            if i % 5 in (1, 2):
                w.part = "wheel"
                hoop(w, p + d * 36 - s * e * 6, s, f, 25, 9, 19, 17, (B, W.BLUE))
    p, d, f, s = at_(T1 - 0.05, 0, 0)                             # and the light has been left on
    w.part = "cab"
    for h in range(4):
        for j in range(4):
            z = 44 * j - 66
            for x, hue in ((-44, A), (44, A)):
                if h == 2 and x > 0:
                    continue
                w.plate(p + f * x + s * z + d * (56 + 42 * h), f, d, (42, 10, 40), hue if (h + j) % 3 else W.BLUE)
        for e in (-1, 1):
            for x in (-22, 22):
                if h != 2:
                    w.plate(p + f * x + s * 92 * e + d * (56 + 42 * h), s, d, (42, 10, 40), A if h % 2 else W.BLUE)
    for i in range(4):
        w.plate(p + d * 212 + s * (44 * i - 66), d, f, (42, 10, 96), A)
    for e in (-1, 1):
        hoop(w, p + f * 56 + s * 58 * e + d * 66, f, d, 14, 7, 14, 10, (C,))
        w.part = "wheel"
        hoop(w, p + s * 88 * e + d * 34, s, f, 25, 9, 19, 17, (B, W.BLUE))
        w.part = "cab"


def packed(w):
    """the things that are roped down"""
    def P(t, z, y):
        p, d, f, s = at_(t, z, 82 + y)
        return p, d, f, s
    w.part = "hill"                                               # they have done these
    for k, (t, z, k2) in enumerate(((0.52, -34, 1.0), (0.5, 46, 0.8), (0.26, 20, 1.1))):
        p, d, f, s = P(t, z, 0)
        for h in range(3):
            r = (40 - 12 * h) * k2
            hoop(w, p + d * (15 + 27 * h) * k2, d, f, r, 7, 30 * k2, 9, (A, A, W.BLUE) if h < 2 else (W.BLUE,), tilt=0.42)
    w.part = "chest"                                              # and this is the lake
    for k in range(9):
        p, d, f, s = P(0.08 - 0.1 * (k // 3), 50 * (k % 3) - 50, 0)
        for a, v in ((f, s), (s, f)):
            for e in (-1, 1):
                w.plate(p + d * 21 + a * 21 * e, a, d, (40, 6, 40), C)
        w.plate(p + d * 36, d, f, (34, 6, 34), A)
    w.part = "roll"                                               # the woods, in a blanket
    for k, z in enumerate((-46, 4, 54)):
        p, d, f, s = P(-0.32, z, 26)
        for h in range(4):
            hoop(w, p + f * (32 * h - 48), f, d, 21, 7, 30, 8, (B, W.BLUE))
        for h in range(3):
            w.plate(p + f * (78 + 9 * h) + d * (9 * h - 8) + s * (8 - 8 * h), s, W.unit(f + d * 0.3 * (h - 1)), (14, 7, 34), A)
    w.part = "piano"                                              # it is always on these
    p, d, f, s = at_(-0.86, 34, 0)
    up = W.unit(f * 0.9 + d * 0.42)
    n = np.cross(s, up)
    n = n if n @ d > 0 else -n
    c = p + n * 76 + d * 24
    for h in range(3):
        w.plate(c + n * (18 + 27 * h) - up * 14, s, n, (26, 96, 25), B if h != 1 else W.BLUE)
    w.plate(c + n * 38 - up * 40, n, s, (30, 9, 92), W.BLUE)
    for j in range(6):
        w.plate(c + n * 46 - up * 40 + s * (15 * j - 38), n, up, (9, 7, 26), W.BLUE if j % 2 else B)


def ramp(w):
    w.part = "ramp"
    a0, a1 = at_(-1.08, 0, 6), at_(T0 + 0.01, 0, 72)
    for i in range(8):
        u = (i + 0.5) / 8
        t = -1.08 + (T0 + 0.01 + 1.08) * u
        p, d, f, s = at_(t, 0, 8 + 64 * u)
        nn = W.unit(d - f * 0.26)
        for j in range(4):
            w.plate(p + s * (40 * j - 60), nn, f, (38, 9, 31), C if (i + j) % 2 else W.BLUE)
    w.part = "man"
    p, d, f, s = at_(-0.8, -40, 58)                               # he wishes he had gone first
    person(w, p, d, f, B, C, (1.7, 1.7), 1.15)
    w.part = "fall"
    for h in range(6):
        for j in range(3):
            w.plate(p + f * 46 + s * (21 * j - 21) + d * (142 - 27 * h) + f * 1.6 * h * h, W.unit(f + d * 0.12 * h), d, (19, 7, 25), A if (h + j) % 3 else W.BLUE)
    for j in range(4):
        w.plate(p + f * 28 + s * (24 * j - 36) + d * 157, d, f, (22, 13, 40), B if j % 2 else W.BLUE)


def men(w):
    n = 0
    for i in range(16):
        t = -2.35 + 0.105 * i
        p, d, f, s = at_(t, 66 * (-1) ** i + 14 * math.sin(3 * i), 0)
        c = d * (rise(d) + 5)
        n += 1
        w.part = "man"
        person(w, c, d, f, (B, C, A)[n % 3], (C, A, B)[n % 3], (1.6, 1.6), 1.05)
        q = c + d * 68 + f * 44
        w.part = "load"
        if n % 4 == 0:                                            # that bit is fragile
            for h in range(3):
                hoop(w, q + d * (30 + 21 * h), d, f, (24, 31, 19)[h], 7, 23, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(q + d * 5, f, d, (11, 11, 26), C)
            for e in (-1, 1):
                w.plate(q + d * 98 + s * 14 * e, d, W.unit(s * e + d * 0.6), (12, 5, 19), W.BLUE)
        elif n % 4 == 1:                                          # in newspaper
            w.plate(q + d * 12, d, s, (38, 34, 58), W.BLUE)
            w.plate(q + d * 24 + s * 40, d, s, (22, 20, 22), B)
            w.plate(q + d * 12, d, s, (42, 38, 9), C)
        elif n % 4 == 2:                                          # somebody's church
            for h in range(2):
                w.plate(q + d * (12 + 34 * h), f, d, (30, 28, 33), W.BLUE if h else B)
            for e in (-1, 1):
                w.plate(q + d * 72 + s * 8 * e, W.unit(s * e + d * 0.4), d, (30, 7, 34), C)
        else:
            for h in range(3):
                w.plate(q + d * (9 + 20 * h), d, s, (36 - 6 * h, 18, 46 - 8 * h), (C, A, B)[h])
    p, d, f, s = at_(2.42, 0, 0)                                  # until it is time
    q = max((W.unit(at_(2.35 + 0.1 * a, 40 * b)[1]) for a in range(9) for b in range(-6, 7)), key=lambda v: rise(v))
    w.part = "lady"
    g = turned(q, -at_(2.42)[2])
    e = np.cross(q, g)
    c = q * rise(q)
    w.plate(c + q * 34, q, g, (42, 9, 42), C)
    w.plate(c + q * 68 - g * 22, g, q, (42, 9, 62), C)
    for x in (-1, 1):
        w.plate(c + q * 17 + e * 16 * x, e, q, (30, 7, 30), W.BLUE)
    person(w, c + q * 36, q, g, B, A, (1.2, 1.2), 1.3)


def left_(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return -2.5 < t < 1.2 and abs(z) < 132

    def put(k, d, x, z):
        t = math.atan2(d @ F, d @ UP)
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        c = d * rise(d)
        if -0.9 < t < 2.4:                                        # there is a clean patch, and a number
            w.part = "chalk"
            for a, v in ((f, s), (s, f)):
                for e in (-1, 1):
                    w.plate(c + a * 33 * e, d, v, (9, 7, 58), W.BLUE)
            if k % 2:
                w.plate(c, d, f, (9, 7, 38), C)
            else:
                for e in (-1, 1):
                    w.plate(c + s * 10 * e, d, W.unit(f + s * 0.4 * e), (8, 7, 36), C)
        elif k % 3 == 0:
            home(w, d, f, (W.BLUE, C)[k % 2], B, 1.0, 1 + k % 2, C if k % 2 == 0 else A)
        else:
            w.part = "tree"
            w.plate(c + d * 14, f, d, (10, 10, 26), C)
            for h, r in ((0, 24), (1, 31), (2, 19)):
                hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 140, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        if -0.85 < t < 2.35:
            return ("boards", (C, W.BLUE, B)[(h + i // 6) % 3], (i + h) % 3 == 0, 0)
        return ("land", (A, B, A, W.BLUE)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if int(q * 12 / math.tau) % 3 == 0 and abs(lat) < 0.8 else ((B if int((lat + 2) * 5) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    packed(w)
    ramp(w)
    lorry(w)
    men(w)
    left_(w)
    core(w)
    air.fill(w, "parcel", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "man", "fall", "load", "lady", "piano", "roll", "chest", "hill", "wheel", "cab", "ramp", "side", "hoop_", "bed", "chalk", "window", "door", "house", "roof", "tree", "boards", "land", "core", "core")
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
    "whole": look(S * 900 + UP * 700 + F * 200, UP * 470, 104, UP),
    "ramp": look(at_(-1.35, -20, 150)[0], at_(-0.5, 0, 120)[0], 104, at_(-0.95)[1]),
    "in": look(at_(-0.52, 0, 205)[0], at_(0.35, 0, 130)[0], 108, at_(-0.1)[1]),
    "cab": look(at_(1.28, 130, 190)[0], at_(0.72, 0, 110)[0], 104, at_(1.0)[1]),
    "men": look(at_(-1.05, 10, 190)[0], at_(-1.8, 0, 60)[0], 104, at_(-1.4)[1]),
    "lady": look(at_(2.15, 60, 210)[0], at_(2.65, 0, 100)[0], 104, at_(2.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Crazing", "cytoplasm": ("Pockets", "clumps"), "sky": "Neighbour"}
FLORA = [
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Carrot", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Salvinia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gerris", "Charge", 4), ("Salamander", "Time", 4), ("Caddis", "Mass", 4), ("Apalone", "Space", 4), ("Betta", "Space", 4))]
HIVES = []
