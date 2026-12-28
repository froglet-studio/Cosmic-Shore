"""a very big wave asking to be stroked, like a cat; the sea purring
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "seapurring"
SEED = 4789
NAME = "It Only Wants Its Ears Doing"
DESCRIPTION = "The sea has come up on to the quay and put its head in the harbour master's lap. It only wants its ears doing. If you stop, it looks at you. It is purring, and all the masts are going like knitting needles, and nobody is able to get to the fish."
ORIGIN = {
    "maker": "the sea, being good",
    "today": "a lap, and one free hand",
    "needs": "you not to stop",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)


def P(x, y, z):
    return UP * (R + 14 + z) + F * x + S * y


def sea(w):
    """it has come up on to the quay"""
    n = 17
    for i in range(n):
        t = -0.30 - 0.092 * i
        q = i / (n - 1)
        r = 112 + 42 * math.sin(math.pi * q) - 20 * q
        y = 44 * math.sin(5.2 * q) * q
        m = 9
        for j in range(m):
            a = -0.12 + (math.pi + 0.24) * (j + 0.5) / m
            c, d, f, s = at_(t, y + r * math.cos(a), 0)
            z = r * 1.10 * math.sin(a)
            p = c + d * (z + 6)
            nn = W.unit(s * math.cos(a) + d * math.sin(a))
            w.part = "sea"
            w.plate(p, nn, f, ((math.pi + 0.24) * r / m * 1.02, 15, 0.092 * (R + z) * 0.97), W.BLUE if (i + j) % 6 == 0 or (i % 4 == 0 and j % 2) else A)
        if i % 2 == 0:                                            # its fur is up, along the back
            c, d, f, s = at_(t, y, r * 1.10 + 8)
            for e in (-1, 1):
                w.part = "foam"
                w.plate(c + s * 19 * e + d * 12, W.unit(s * e + d * 0.3), W.unit(d - f * 0.5 + s * 0.4 * e), (28, 9, 34), W.BLUE)
    for k in range(15):                                           # and its tail
        a = 0.30 * k
        t = -1.84 - 0.062 * k
        c, d, f, s = at_(t, 26 + 92 * math.sin(a * 0.8), 40 + 128 * smooth(4, 14, k))
        c2, d2, f2, s2 = at_(t - 0.062, 26 + 92 * math.sin((a + 0.3) * 0.8), 40 + 128 * smooth(4, 14, k + 1))
        v = W.unit(c2 - c)
        w.part = "tail"
        hoop(w, (c + c2) / 2, v, d, 40 - 1.6 * k, 7, float(np.linalg.norm(c2 - c)) * 0.94, 12, (W.BLUE,) if k > 12 else (A, A, W.BLUE), tilt=0)
    c = P(-6, 0, 172)                                             # its head, in a lap
    g = W.unit(F + UP * 0.12)
    orb(w, c, W.unit(UP - F * 0.1), g, 108, ((A,), (A, A, W.BLUE)), "head", 9, 42)
    for e in (-1, 1):
        for k in range(4):                                        # ears
            w.part = "ear"
            w.plate(c + UP * (92 + 25 * k) + S * (64 + 4 * k) * e - F * 6, W.unit(F + S * 0.3 * e), W.unit(UP + S * 0.12 * e), (66 - 16 * k, 14, 25), A if k < 3 else W.BLUE)
        w.plate(c + UP * 102 + S * 66 * e + F * 6, W.unit(F + S * 0.3 * e), UP, (30, 8, 34), C)
        for k in (-1, 0, 1):                                      # shut
            w.part = "eye"
            w.plate(c + g * 104 + S * (44 * e + 15 * k) + UP * (24 - 6 * abs(k)), g, W.unit(S - UP * 0.4 * k), (9, 15, 18), B)
        for k in range(3):
            v = W.unit(S * e + UP * 0.28 * (k - 1) + F * 0.25)
            w.part = "whisker"
            for m in range(2):
                w.plate(c + g * 98 + S * 34 * e - UP * 22 + v * (34 + 52 * m), W.unit(np.cross(v, F)), v, (6, 6, 50), W.BLUE)
        w.plate(c + g * 108 + S * 12 * e - UP * 38, g, W.unit(S * e - UP * 0.5), (8, 13, 24), B)
        w.part = "paw"
        for k in range(3):
            w.plate(P(96, (132 + 22 * (k - 1)) * e, 96), UP, F, (20, 26, 88), A if k != 1 else W.BLUE)
    w.part = "eye"
    w.plate(c + g * 113 - UP * 14, g, S, (18, 15, 27), C)


def master(w):
    """who has not got any work done"""
    c, d, f, s = at_(0.30, 0, 0)
    for j in (-2, -1, 0, 1, 2):                                   # a bench
        w.part = "bench"
        w.plate(c + s * 62 * j + f * 60 + d * 62, d, s, (92, 14, 60), W.BLUE if j % 2 else B)
    for e in (-1, 1):
        w.plate(c + s * 128 * e + f * 60 + d * 28, s, d, (80, 14, 54), B)
        for k in range(4):                                        # knees
            w.part = "leg"
            w.plate(c + s * 46 * e + f * (36 - 38 * k) + d * 88, d, f, (52, 38, 37), B if k % 2 else W.BLUE)
    for h in range(5):
        r = (74, 78, 74, 64, 46)[h]
        w.part = "coat"
        hoop(w, c + f * 78 + d * (92 + 41 * h), d, W.unit(-f), r, round(math.tau * r / 40), 40, 14, ((C, C, W.BLUE), (C,))[h % 2], tilt=0.05 * h)
    q = c + f * 72 + d * 334
    orb(w, q, d, W.unit(-f), 48, ((W.BLUE, C), (W.BLUE,)), "face", 6, 34)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(q - f * 53 + s * 17 * e + d * 6, -f, d, (11, 9, 17), B)
    for k in range(11):
        w.part = "beard"
        a = 2.4 * k
        w.plate(q - f * (46 - 0.8 * k) - d * (26 + 2.6 * k) + s * 6 * math.sqrt(k) * 2.4 * math.cos(a), W.unit(-f - d * 0.4), d, (15, 9, 27), W.BLUE)
    w.part = "cap"
    hoop(w, q + d * 48, d, f, 55, 11, 24, 13, (B,), tilt=0)
    hoop(w, q + d * 72, d, f, 48, 9, 30, 12, (W.BLUE, C), tilt=0.9)
    w.plate(q + d * 38 - f * 66, W.unit(d - f * 0.3), s, (30, 9, 72), B)
    p = c + f * 60 + d * 262 - s * 74                             # doing its ears
    e1 = P(-10, -44, 306)
    v = W.unit(e1 - p)
    L = float(np.linalg.norm(e1 - p))
    for k in range(4):
        w.part = "coat"
        hoop(w, p + v * L * (k + 0.5) / 4, v, d, 23 - k, 7, L / 4 * 0.95, 12, (C, C, W.BLUE), tilt=0)
    for k in range(4):
        w.part = "hand"
        w.plate(e1 + v * 26 + S * 15 * (k - 1.5) - UP * 6, W.unit(UP + F * 0.2), W.unit(v - UP * 0.3), (13, 13, 44), C)


def boat(w, c, d, f, hue, lean):
    s = np.cross(d, f)
    for i in range(4):
        q = (i - 1.5) / 1.5
        wide = 46 * (1 - 0.55 * max(0, q) ** 2)
        for e in (-1, 1):
            w.part = "boat"
            w.plate(c + f * 34 * (i - 1.5) + s * wide * 0.52 * e + d * 18, W.unit(s * e - d * 0.4 + f * 0.4 * max(0, q)), f, (34, 10, 33), hue)
    v = W.unit(d + s * lean)                                      # going like knitting needles
    for k in range(5):
        w.part = "mast"
        w.plate(c + d * 24 + v * (22 + 44 * k), f, v, (10, 10, 43), W.BLUE)
    w.part = "mast"
    w.plate(c + d * 24 + v * 92 - f * 30, s, f, (8, 8, 62), W.BLUE)


def quay(w):
    for k in range(10):
        for e in (-1, 1):
            c, d, f, s = at_(-0.98 + 0.17 * k, (252 + 26 * (k % 2)) * e, 0)
            if k > 5:                                             # nobody is able to get to the fish
                for m in range(3):
                    w.part = "box"
                    w.plate(c + s * 40 * (m - 1) + d * (16 + 26 * (m % 2)), d, f, (36, 24, 50), (B, W.BLUE)[(m + k) % 2])
                    w.part = "fish"
                    w.plate(c + s * 40 * (m - 1) + d * (34 + 26 * (m % 2)), s, f, (13, 9, 34), A)
            else:
                boat(w, c, d, f, (C, B)[k % 2], 0.42 * (-1) ** k)
    for k in range(7):                                            # the people who wanted them
        c, d, f, s = at_(0.98 + 0.05 * (k % 2), 78 * (k - 3), 0)
        w.part = "folk"
        person(w, c, d, W.unit(-f), (A, C, B, W.BLUE)[k % 4], B if k % 4 != 2 else C, (0.6, 0.6) if k % 2 else (1.5, 0.4), 1.45)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -2.95 < t < 1.15 and abs(y) < (350 if t > -1.15 else 170)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if d @ F < -0.30:
            boat(w, c, d, f, (C, B)[k % 2], 0.42 * (-1) ** k)
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, A)[k % 3], (B, C, C)[k % 3], 1 + k % 3, 1.0, A)
    spread(w, 178, clear, put)

    def paint(d, i, h):
        if d @ F < -0.34 + 0.04 * math.sin(9 * (d @ S)):
            return ("water", A if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        if d @ UP > 0.1:
            return ("stones", B if (i + h) % 2 else W.BLUE, False, 0)
        return ("land", (B if d @ UP < -0.35 else C) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if lat > 0.25 * math.sin(4 * q) else (C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sea(w)
    master(w)
    quay(w)
    rest(w)
    core(w)
    air.fill(w, "gulls", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "eye", "whisker", "hand", "beard", "fish", "folk", "box", "cap", "face", "ear", "paw", "foam", "head", "coat", "leg", "bench", "tail", "sea", "mast", "boat", "window", "door", "house", "roof", "water", "stones", "land", "core", "core")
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
    "whole": look(S * 860 + UP * 860 + F * 260, UP * 500, 106, UP),
    "head": look(P(330, 330, 300), P(20, 0, 210), 104, UP),
    "back": look(at_(-1.55, 60, 330)[0], P(-40, 0, 230), 106, at_(-1.0)[1]),
    "lap": look(P(-250, -270, 390), P(70, 0, 250), 106, UP),
    "masts": look(at_(-1.20, -380, 190)[0], at_(-0.5, -120, 150)[0], 106, at_(-0.9)[1]),
    "tail": look(at_(-2.85, 190, 260)[0], at_(-2.0, 0, 130)[0], 106, at_(-2.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Netting", "cytoplasm": ("Tideline", "even"), "sky": "Hush"}
FLORA = [
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "MushroomCoral", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Parthenope", "Charge", 4), ("Cotylorhiza", "Time", 4), ("Octopus", "Mass", 4), ("Flounder", "Space", 4), ("SpanishDancer", "Charge", 4))]
HIVES = []
