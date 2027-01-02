"""A mountain on a string being flown like a kite by a small boy.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "windkite"
SEED = 4816
NAME = "Let It Out a Bit"
DESCRIPTION = "He has got a mountain on a string. It went up very well. Let it out a bit, says his father, and the snow comes off the top. There are some climbers on it who set off this morning and would like to know how much further it is."
ORIGIN = {
    "maker": "a small boy, and his father",
    "today": "one mountain and a great deal of string",
    "needs": "a bit more wind",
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
    q = math.acos(max(-1.0, min(1.0, float(d @ UP)))) * R            # where it came from
    return R + 24 + 30 * math.exp(-((q - 236) / 46) ** 2) - 16 * (1 - smooth(150, 205, q))


AX = W.unit(UP + F * 0.26 + S * 0.10)
BASE = UP * 850 + F * 20
FX = W.unit(F - AX * (F @ AX))
SX = np.cross(AX, FX)
MTN = ((-96, 60), (-62, 138), (-26, 202), (8, 226), (44, 190), (80, 152), (116, 116), (152, 84), (188, 54), (220, 26))


def ridge(z, q):
    return 1 + (0.15 * math.sin(3 * q + 0.6) + 0.09 * math.sin(7 * q + z / 60)) * (1 if z > 8 else 0.5)


def spot(z, q, r, out=0):
    return BASE + AX * z + (FX * math.cos(q) + SX * math.sin(q)) * (r * ridge(z, q) + out)


def mountain(w):
    for h, (a, b) in enumerate(zip(MTN, MTN[1:])):
        z, r = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        n = max(6, round(math.tau * r / 42))
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            c = spot(z, q, r)
            u = W.unit(spot(b[0], q, b[1]) - spot(a[0], q, a[1]))
            t = W.unit(spot(z, q + 0.05, r) - spot(z, q - 0.05, r))
            L = float(np.linalg.norm(spot(b[0], q, b[1]) - spot(a[0], q, a[1])))
            o = W.unit(np.cross(t, u))
            if o @ (c - BASE - AX * z) < 0:
                o = -o
            wide = math.tau * r * ridge(z, q) / n
            snow = z > 128 + 22 * math.sin(5 * q)
            w.part = "mountain" if z > 0 else "root"
            w.plate(c, o, u, (wide * 0.95, 15, L * 0.96), W.BLUE if snow else ((A if (i + 2 * h) % 6 else W.BLUE) if z > 0 else (C if (i + h) % 4 else B)))
    for k in range(9):                                            # a few trees that came too
        q = 0.7 * k
        z, r = (30, 206) if k % 2 else (62, 174)
        c = spot(z, q, r, 4)
        for h, rr in ((0, 17), (1, 11)):
            w.part = "tree"
            hoop(w, c + AX * (18 + 26 * h), AX, FX, rr, 6 - h, 27, 8, (B, B, W.BLUE), tilt=0.45)
    for k in range(5):                                            # they set off this morning
        q = -0.5 + 0.20 * k
        z, r = 58 + 27 * k, 176 - 27 * k
        o = FX * math.cos(q) + SX * math.sin(q)
        w.part = "climber"
        person(w, spot(z, q, r, 13), AX, -o, (C, B)[k % 2], (B, C)[k % 2], (2.4, 1.6), 0.52)
    for k in range(22):                                           # and the snow comes off
        q = 2.4 * k
        c = spot(150 - 17 * k, q, 96 + 9 * k, 40 + 7 * (k % 5))
        w.part = "snow"
        w.plate(c, W.unit(FX * math.cos(q) + AX * 0.4), W.unit(SX + AX * math.sin(k)), (13, 7, 13), W.BLUE)


HAND = at_(-0.98, 34, 168)[0]


def string(w):
    knot = BASE - AX * 104
    mid = (HAND + knot) / 2 - UP * 96 - F * 42
    pts = [(1 - q) ** 2 * HAND + 2 * q * (1 - q) * mid + q * q * knot for q in [i / 17 for i in range(18)]]
    for a, b in zip(pts, pts[1:]):
        v = W.unit(b - a)
        w.part = "string"
        w.plate((a + b) / 2, W.unit(np.cross(v, S)), v, (11, 11, float(np.linalg.norm(b - a)) * 0.98), C)
    p = BASE - AX * 86 + FX * 60                                  # with a tail on
    for k in range(20):
        q = (k + 1) / 20
        c = p + (F * 520 + S * 120) * q - UP * (30 * q + 260 * q * q) + (S * 54 - F * 14) * math.sin(8 * q)
        if k:
            v = W.unit(c - last)
            w.part = "tail"
            w.plate((c + last) / 2, W.unit(np.cross(v, S)), v, (10, 10, float(np.linalg.norm(c - last)) * 0.9), W.BLUE)
            if k % 3 == 0:
                s = W.unit(np.cross(v, UP))
                for e in (-1, 1):
                    w.part = "bow"
                    w.plate(c + s * 27 * e, W.unit(np.cross(v, s)), s, (32, 9, 34), (B, A, C)[(k // 3) % 3])
                    w.plate(c + s * 51 * e, W.unit(np.cross(v, s)), s, (44, 9, 13), (B, A, C)[(k // 3) % 3])
        last = c


def rest(w):
    mountain(w)
    string(w)
    c, d, f, s = at_(-0.98, 0, 24)
    w.part = "folk"
    person(w, c, d, f, C, B, (2.35, 1.7), 1.75)                   # he has got it
    c, d, f, s = at_(-1.13, -118, 24)
    person(w, c, d, W.unit(f + s * 0.5), B, C, (0.4, 2.4), 2.5)     # his father
    c, d, f, s = at_(-0.80, 0, 24)
    for e in (-1, 1):                                             # the rest of the string
        w.part = "reel"
        hoop(w, c + d * 46 + s * (96 + 34 * e), s, d, 42, 9, 9, 13, (B, W.BLUE), tilt=0)
    hoop(w, c + d * 46 + s * 96, s, d, 28, 8, 54, 10, (C,), tilt=0)
    for k in range(20):                                           # round the place where it was
        a = math.tau * k / 20
        q = 0.62 + 0.05 * (k % 2)
        d = W.unit(UP * math.cos(q) + (F * math.cos(a) + S * math.sin(a)) * math.sin(q))
        w.part = "folk"
        person(w, d * rise(d), d, W.unit(turned(d, UP)), (B, W.BLUE, C)[k % 3], (C, B, B)[k % 3], (0.4, 2.7) if k % 3 == 0 else (0.5, 0.5), 1.0)
    for k in range(7):                                            # it was holding down some odds and ends
        a = 2.39996 * k
        q = 0.06 + 0.036 * k
        d = W.unit(UP * math.cos(q) + (F * math.cos(a) + S * math.sin(a)) * math.sin(q))
        c = d * rise(d)
        f = W.unit(turned(d, F))
        w.part = "odds"
        hoop(w, c + d * 22, d, f, 22 + 4 * (k % 3), 7, 26, 9, ((C, W.BLUE), (A, W.BLUE), (B, C))[k % 3], tilt=0.3 * (-1) ** k)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        return d @ UP > 0.72 or -1.5 < t < 0 and abs(y) < 210

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.3)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (C, W.BLUE)[k % 2], (B, C)[k % 2], 1 + k % 2, 1.05, A)
        elif k % 3 == 1:                                          # some more of them, tied down
            for h, r in ((0, 72), (1, 54), (2, 35), (3, 16)):
                w.part = "mountain"
                hoop(w, c + d * (20 + 42 * h), d, f, r, max(5, round(math.tau * r / 42)), 45, 13, (W.BLUE,) if h == 3 else (A, A, A, W.BLUE), tilt=0.42, off=h % 2)
        else:
            for h, r in ((0, 38), (1, 30), (2, 18)):
                w.part = "tree"
                hoop(w, c + d * (44 + 32 * h), d, f, r, 8 - h, 34, 10, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 14, f, d, (12, 12, 28), C)
    spread(w, 160, clear, put)

    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, float(d @ UP)))) * R
        if q < 285:
            return ("land", C if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (B if d @ UP > -0.35 else C) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 5) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "kite", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cloud")
    land.first(w, "climber", "string", "folk", "bow", "tail", "reel", "snow", "odds", "mountain", "root", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(F * -640 + UP * 640 + S * 880, UP * 600 - F * 60, 106, UP),
    "boy": look(at_(-1.42, 190, 210)[0], UP * 760, 108, at_(-0.9)[1]),
    "under": look(at_(0.58, -103, 131)[0], BASE - F * 60, 112, F),
    "mountain": look(BASE + F * 470 + S * -170 + UP * 60, BASE + UP * 20, 104, UP),
    "top": look(BASE + UP * 250 - F * 300 + S * 60, UP * 640 + F * 60, 110, UP),
    "father": look(at_(-1.62, 40, 190)[0], at_(-0.7, -20, 300)[0], 108, at_(-1.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Itisthatway", "cytoplasm": ("Meadow", "streams"), "sky": "Veil"}
FLORA = [
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Space", 2), ("Kudu", "Mass", 2), ("Dimetrodon", "Charge", 2), ("Pachycephalosaurus", "Time", 2), ("Diplodocus", "Space", 2))]
HIVES = []
