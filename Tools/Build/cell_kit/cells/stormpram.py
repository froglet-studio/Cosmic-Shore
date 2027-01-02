"""A small storm in a pram being pushed round the park until it goes off.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stormpram"
SEED = 4843
NAME = "It Has Just Gone Off"
DESCRIPTION = "Do not stop. It has just gone off. It is a very small storm and it has got its father's thunder. They push it round and round the lake, and the ducks have to walk on their toes. If a wheel squeaks it all starts again."
ORIGIN = {
    "maker": "a thunder, for its first one",
    "today": "one pram, and a flat path",
    "needs": "it not to stop",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)



def rise(d):
    t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
    return R + 16 + 20 * smooth(150, 230, abs(y))


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def puff(w, c, u, f, r, hue, part, seed=0, tile=0.62):
    """a lump of cloud"""
    n = 15
    for j in range(n):
        y = 1 - 2 * (j + 0.5) / n
        b = 2.39996 * j + seed
        q = math.sqrt(1 - y * y)
        o = u * y + f * q * math.cos(b) + np.cross(u, f) * q * math.sin(b)
        w.part = part
        w.plate(c + o * r, o, turned(o, u + f * 0.4), (r * tile, 13, r * tile), hue if j % 5 else W.BLUE)


def bolt(w, c, u, s, k, hue=C):
    for m in range(4):
        w.part = "bolt"
        w.plate(c - u * 27 * m * k + s * 11 * (-1) ** m * k, np.cross(u, s), W.unit(u + s * 0.85 * (-1) ** m), (13 * k, 9, 37 * k), hue)


def wheel(w, c, s, u, r):
    f = np.cross(s, u)
    hoop_n = round(math.tau * r / 38)
    w.part = "wheel"
    hoop(w, c, s, u, r, hoop_n, 20, 17, (W.BLUE, B), tilt=0)
    for m in range(8):
        a = math.tau * m / 8
        o = u * math.cos(a) + f * math.sin(a)
        w.part = "wheel"
        w.plate(c + o * r * 0.52, s, o, (8, 8, r * 0.72), C)
    w.plate(c, s, u, (28, 28, 28), C)


def rest(w):
    for e in (-1, 1):
        for x, r in ((-120, 84), (134, 72)):
            wheel(w, P(x, 122 * e, r - 26), S, UP, r)
    for x, r in ((-120, 84), (134, 72)):
        for m in range(6):
            w.part = "spring"
            w.plate(P(x, 40 * (m - 2.5), r - 26), UP, S, (14, 14, 39), W.BLUE)
    for i in range(9):                                            # the pram
        x = -192 + 48 * i
        dip = 1 - 0.9 * abs(i - 4) ** 2.6 / 4 ** 2.6 * 0.62
        for m in range(9):
            a = math.pi + math.pi * m / 8
            o = S * math.cos(a) + UP * math.sin(a) * dip
            n = W.unit(S * math.cos(a) + UP * math.sin(a) / max(dip, 0.4))
            w.part = "pram"
            w.plate(P(x, 0, 236) + S * math.cos(a) * 104 + UP * math.sin(a) * 118 * dip, n, F, (43, 15, 46), A if (i + m) % 6 else W.BLUE)
        for e in (-1, 1):
            w.part = "trim"
            w.plate(P(x, 108 * e, 246), S, F, (22, 20, 46), C if i % 2 else W.BLUE)
    for m in range(5):                                            # its hood, up
        b = 0.25 + 0.40 * m
        for j in range(9):
            a = math.pi * j / 8
            o = S * math.cos(a) + (UP * math.sin(b) - F * math.cos(b) * -1) * math.sin(a)
            v = S * math.cos(a) * 112 + (UP * math.sin(b) + F * math.cos(b)) * 176 * math.sin(a)
            w.part = "hood"
            w.plate(P(48, 0, 250) + v, W.unit(v / 100 + S * math.cos(a)), W.unit(np.cross(S, W.unit(UP * math.sin(b) + F * math.cos(b)))), (47, 12, 74), (A, W.BLUE)[m % 2] if j % 4 else B)
    baby = P(-76, 0, 262)                                         # it is a very small storm
    for m, (x, y, z, r) in enumerate(((0, 0, 0, 62), (46, 32, -14, 42), (46, -34, -12, 42), (-48, 30, -16, 40), (-48, -30, -16, 40), (4, 0, 44, 44))):
        puff(w, baby + F * x + S * y + UP * z, UP, F, r, B, "storm", m, 0.74)
    g = W.unit(-F + UP * 0.75)
    q = np.cross(UP, g)
    for e in (-1, 1):
        w.part = "face"
        w.plate(baby + g * 84 + S * 23 * e + UP * 20, g, W.unit(S * e - UP * 0.5), (10, 12, 27), C)
        w.plate(baby + g * 88 + S * 41 * e - UP * 4, g, UP, (10, 10, 20), A)
    w.part = "face"
    hoop(w, baby + g * 88 - UP * 8, g, UP, 19, 9, 11, 13, (C,), tilt=0)
    for k in range(5):                                            # it has just gone off
        a = 0.6 + 1.2 * k
        o = F * math.cos(a) * 1.0 + S * math.sin(a)
        bolt(w, baby + UP * 150 + o * 62, UP, W.unit(np.cross(UP, o)), 0.8)
    for e in (-1, 1):                                             # the handle
        for m in range(5):
            w.part = "handle"
            w.plate(P(-214 - 33 * m, 92 * e, 246 + 21 * m), S, W.unit(-F + UP * 0.64), (15, 15, 39), W.BLUE)
    for m in range(5):
        w.part = "handle"
        w.plate(P(-366, 42 * (m - 2), 334), F, S, (24, 24, 41), C)
    c, d, f, s = at_(-1.13, 0, 0)                                 # its father
    b = d * (R + 24)
    for e in (-1, 1):
        for h in range(3):
            w.part = "legs"
            hoop(w, b + s * 58 * e + d * (24 + 41 * h) + f * 14 * e, d, f, 31, 8, 40, 13, (B, W.BLUE), tilt=0, off=h % 2)
        w.plate(b + s * 58 * e + d * 6 + f * (26 + 14 * e), d, f, (54, 20, 86), C)
    for m, (x, y, z, r) in enumerate(((0, 0, 196, 104), (10, 88, 186, 66), (10, -88, 186, 66), (-64, 0, 206, 74), (16, 52, 276, 70), (16, -52, 276, 70), (12, 0, 340, 74))):
        puff(w, b + f * x + s * y + d * z, d, f, r, B if m < 6 else A, "father", m, 0.70)
    hd = b + d * 344 + f * 12
    for e in (-1, 1):                                             # he has not slept
        w.part = "face"
        w.plate(hd + f * 80 + s * 27 * e + d * 12, f, s, (10, 12, 34), C)
        w.plate(hd + f * 80 + s * 27 * e - d * 7, f, s, (6, 11, 30), W.BLUE)
    w.part = "face"
    w.plate(hd + f * 82 - d * 34, f, s, (10, 12, 38), C)
    hand = P(-372, 0, 340)
    for e in (-1, 1):
        a, z = b + s * 96 * e + d * 236 + f * 40, hand + S * 74 * e
        v = W.unit(z - a)
        L = float(np.linalg.norm(z - a))
        n = max(1, round(L / 40))
        for m in range(n):
            w.part = "legs"
            hoop(w, a + v * L * (m + 0.5) / n, v, s, 24, 7, L / n * 0.96, 12, (B, W.BLUE), tilt=0, off=m % 2)

    for k in range(16):                                           # the ducks walk on their toes
        t = 0.78 + 0.13 * k
        c, d, f, s = at_(t, 66 * (-1) ** k, 0)
        c = d * (rise(d) + 3)
        g = f * (1 if k % 2 else -1)
        q = np.cross(d, g)
        for e in (-1, 1):
            w.part = "duck"
            w.plate(c + q * 11 * e + d * 19 + g * 9 * e, g, d, (6, 6, 35), C)
            w.plate(c + q * 11 * e + d * 3 + g * (13 + 9 * e), d, g, (12, 6, 17), C)
        for m in range(3):
            w.part = "duck"
            hoop(w, c + d * 54 + g * 23 * (m - 1), g, d, (15, 22, 14)[m], 7, 22, 10, (W.BLUE, A) if k % 3 else (A,), tilt=0, off=m % 2)
        orb(w, c + d * 86 + g * 28, d, g, 15, ((A,), (W.BLUE,)) if k % 3 else ((B,), (B,)), "duck", 3, 16)
        w.part = "duck"
        w.plate(c + d * 84 + g * 50, d, g, (15, 6, 19), C)
    for i in range(22):                                           # round and round the lake
        for j in range(5):
            for e in (-1, 1):
                t = 0.62 + 5.0 * i / 21
                c, d, f, s = at_(t, (250 + 40 * j) * e, 0)
                if (j == 0 or j == 4) and i % 3 == 0:
                    continue
                w.part = "lake"
                w.plate(d * (rise(d) + 15), d, f, (39, 9, 88), A if (i + j) % 4 else W.BLUE)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        return abs(y) < 160 or d @ UP > 0.72 or 215 < abs(y) < 430

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.3)
        s = np.cross(d, f)
        c = d * rise(d)
        for h, r in ((0, 40), (1, 33), (2, 20)):
            w.part = "tree"
            hoop(w, c + d * (44 + 35 * h), d, f, r, 9 - h, 37, 11, ((C, C, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
        w.part = "tree"
        w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 210, clear, put)
    for k in range(18):                                           # benches, and everybody on them has a finger up
        t = 0.95 + 0.255 * k
        e = -1 if k % 2 else 1
        c, d, f, s = at_(t, 186 * e, 0)
        c = d * (rise(d) + 3)
        for m in range(3):
            w.part = "bench"
            w.plate(c + f * 34 * (m - 1) + d * 27, d, f, (34, 8, 32), C)
            w.plate(c + f * 34 * (m - 1) + d * 50 + s * 17 * e, s, f, (28, 7, 32), C if m != 1 else W.BLUE)
        w.part = "folk"
        person(w, c + s * -22 * e, d, -s * e, (A, B)[k % 2], (C, W.BLUE)[k % 3 == 0], (2.0, 0.4), 0.8)

    def paint(d, i, h):
        y = abs((d @ S) * R)
        return ("land", (B if y < 146 and d @ UP > -0.4 else B if y < 100 else C if (h // 2) % 4 else A) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, F)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if math.sin(6 * lat + math.sin(2 * q)) > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "wheel", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="toy")
    land.first(w, "face", "bolt", "folk", "duck", "bench", "trim", "handle", "storm", "hood", "pram", "wheel", "spring", "legs", "father", "lake", "tree", "land", "core", "core")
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
    "whole": look(P(330, 760, 400), P(-60, 0, 210), 104, UP),
    "pram": look(P(-330, 250, 420), P(-20, 0, 250), 104, UP),
    "baby": look(P(-300, -30, 420), P(-60, 0, 270), 98, UP),
    "father": look(P(60, -430, 330), P(-330, 0, 180), 106, UP),
    "front": look(P(640, -160, 130), P(80, 0, 200), 104, UP),
    "lake": look(at_(1.9, 0, 210)[0], at_(1.2, 30, 40)[0], 110, at_(1.6)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Lightning", "cytoplasm": ("Puddle", "streams"), "sky": "Afteryounow"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PampasGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sagittarius", "Mass", 4), ("Tapejara", "Charge", 2), ("Tipula", "Time", 4), ("Quetzalcoatlus", "Space", 2), ("Draco", "Time", 4))]
HIVES = []
