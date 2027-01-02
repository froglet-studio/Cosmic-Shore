"""A desert railway station that the sand has come into, with a dune going in at the waiting room door.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "dugoutofthesand"
SEED = 4408
NAME = "The Next Train Is After the Wind"
DESCRIPTION = "A little station in the middle of a desert, and the desert has come in. There is a dune in the waiting room as high as the clock and another in the ticket office. The train is in, up to its windows. Nine men with shovels are digging it out from the front, and they have been told not to look at the back."
ORIGIN = {
    "maker": "a railway company with a map and a ruler",
    "today": "a straight line across a desert",
    "needs": "one wind, on a Tuesday",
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


def dune(x, z):
    """how deep it is here"""
    out = max(0.0, abs(x) - 300, abs(z + 10) - 196) / 60          # they have kept this bit clear, more or less
    m = 0.5 + 0.5 * math.sin(x / 78 + 1.3 * math.sin(z / 105) + 0.6)
    return 96 * min(1.0, out) * m ** 1.6


def rise(d):
    x, z = flat(d)
    if d @ UP < 0.25:
        return table(d, 330, 1.0) + 26 * (0.5 + 0.5 * math.sin(9 * (d @ F) + 3 * (d @ S)))
    return table(d, 330, 1.0) + dune(x, z)


def heap(w, c, a, b, h, name, hue=C, out=None):
    """a dune that is not very big yet. a and b are how wide it is each way"""
    w.part = name
    rows = 5
    for i in range(rows):
        t = (i + 0.5) / rows
        n = max(4, int(17 * (1 - t) + 3))
        for k in range(n):
            q = math.tau * (k + 0.5 * (i % 2)) / n
            v = F * math.cos(q) + S * math.sin(q)
            o = c + F * a * math.cos(q) * (1 - t) + S * b * math.sin(q) * (1 - t) + UP * h * (t * (1.5 - 0.5 * t))
            if out is not None and out(o):
                continue
            w.plate(o, W.unit(v + UP * 1.1), np.cross(UP, v), (math.hypot(a, h) / rows * 0.98, 8, math.pi * (a + b) * (1 - t) / n * 0.92), hue if (i + k) % 5 else W.BLUE)


LONG = 244.0


def station(w):
    z0 = -108.0
    w.part = "arcade"
    for g in (-1, 1):
        for k in range(8):
            x = LONG * (2 * (k + 0.5) / 8 - 1)
            for h in range(3):
                w.plate(G(x + 27, 20 + 38 * h, z0 + 74 * g), S * g, UP, (15, 13, 36), W.BLUE if h % 2 else B)
            for m in range(5):
                q = math.pi * (m + 0.5) / 5
                w.plate(G(x - 3 + 23 * math.cos(q), 118 + 21 * math.sin(q), z0 + 74 * g), -F * math.cos(q) - UP * math.sin(q), S, (17, 7, 14), A)
            w.plate(G(x, 158, z0 + 74 * g), S * g, F, (24, 13, 58), B)
    w.part = "beam"
    for k in range(9):
        x = LONG * (2 * k / 8 - 1)
        for g in (-1, 1):
            p, q = G(x, 172, z0 + 78 * g), G(x, 216, z0)
            stick(w, p, q, 8, 8, W.BLUE)
    w.part = "tiles"
    for g in (-1, 1):
        for k in range(12):
            for h in range(3):
                if (k * 5 + h) % 11 == 0:                         # that will be the wind
                    continue
                t = (h + 0.5) / 3
                w.plate(G(LONG * 1.05 * (2 * (k + 0.5) / 12 - 1), 178 + 46 * t, z0 + 94 * g * (1 - t)), W.unit(S * g * 0.45 + UP), F, (32, 6, 40), A if (k + h) % 4 else W.BLUE)
    w.part = "clock"
    c = G(40, 0, z0 + 84)
    for h in range(3):
        for v in (F, -F, S, -S):
            w.plate(c + UP * (240 + 31 * h) + v * 25, v, UP, (52, 6, 29), B if h < 2 else W.BLUE)
    hoop(w, c + UP * 302 + S * 31, S, UP, 21, 10, 7, 5, (C,))
    stick(w, c + UP * 302 + S * 33, c + UP * 316 + S * 33, 4, 4, C)
    stick(w, c + UP * 302 + S * 33, c + UP * 296 + S * 33 + F * 10, 4, 4, C)
    for v in (F, -F, S, -S):
        w.plate(c + UP * 342 + v * 15, W.unit(v + UP * 0.6), W.unit(UP - v * 0.6), (43, 5, 40), A)
    w.part = "bench"
    for k in range(5):
        x = -190 + 62 * k
        w.plate(G(x, 18, z0 - 46), UP, F, (20, 6, 46), A)
        w.plate(G(x, 34, z0 - 57), S, F, (22, 5, 46), A)
    person(w, G(-128, 2, z0 - 40), UP, S, B, C, (1.0, 1.0), 0.8)  # he is not in a hurry
    heap(w, G(186, 0, z0 + 2), 128, 64, 132, "dune")
    heap(w, G(-20, 0, z0 - 14), 62, 42, 46, "dune")
    w.part = "lamp"
    for k in range(3):
        x = -150 + 122 * k
        stick(w, G(x, 170, z0), G(x, 150, z0), 4, 4, W.BLUE)
        hoop(w, G(x, 142, z0), UP, F, 9, 7, 14, 4, (C,), tilt=0.5)
    w.part = "platform"
    for i in range(12):
        for j in range(5):
            w.plate(G(LONG * 1.06 * (2 * (i + 0.5) / 12 - 1), 2, z0 - 74 + 37 * j), UP, F, (35, 9, 41), W.BLUE if (i + j) % 2 else B)


def train(w):
    z0 = 88.0
    Y = lambda x, y, z: G(x, y, z0 + z)
    w.part = "engine"
    for h in range(5):
        hoop(w, Y(150 + 25 * h, 68, 0), F, UP, 31, 11, 24, 8, (A,) if h != 4 else (W.BLUE,), off=0.5 * (h % 2))
    w.plate(Y(268, 68, 0), F, UP, (36, 6, 36), C)
    hoop(w, Y(250, 114, 0), UP, F, 13, 8, 34, 6, (W.BLUE,), tilt=-0.3)
    hoop(w, Y(204, 107, 0), UP, F, 13, 7, 20, 6, (C,), tilt=0.4)
    for g in (-1, 1):
        w.plate(Y(116, 72, 33 * g), S * g, F, (62, 7, 46), A)
        w.plate(Y(116, 128, 33 * g), S * g, F, (10, 7, 46), A)
        for a in (98, 134):
            w.plate(Y(a, 112, 33 * g), S * g, UP, (8, 7, 26), A)
    w.plate(Y(116, 139, 0), UP, F, (80, 7, 58), W.BLUE)
    w.part = "wheel"
    for g in (-1, 1):
        for a in (170, 218):
            hoop(w, Y(a, 27, 37 * g), S, UP, 23, 9, 8, 7, (C, W.BLUE))
        for a in (246, 262):
            hoop(w, Y(a, 15, 34 * g), S, UP, 11, 6, 6, 5, (C,))
        stick(w, Y(166, 27, 45 * g), Y(226, 27, 45 * g), 6, 5, C)
    w.part = "carriage"
    for m in range(3):
        o = 28 - 124 * m
        for g in (-1, 1):
            for k in range(4):
                x = o + 28 * (k - 1.5)
                w.plate(Y(x, 47, 36 * g), S * g, F, (34, 7, 26), B)
                w.plate(Y(x, 113, 36 * g), S * g, F, (11, 7, 26), B)
                w.plate(Y(x + 13, 86, 36 * g), S * g, UP, (6, 7, 38), W.BLUE)
        for k in range(4):
            for h in range(3):
                q = 0.62 * (h - 1)
                w.plate(Y(o + 28 * (k - 1.5), 96 + 31 * math.cos(q), 46 * math.sin(q)), UP * math.cos(q) + S * math.sin(q), F, (27, 6, 26), W.BLUE if h == 1 else A)
        for e in (-1, 1):
            for h in range(2):
                w.plate(Y(o + 57 * e, 50 + 42 * h, 0), F * e, UP, (56, 6, 38), B)
        for k in range(3):
            if (k + m) % 3:
                person(w, Y(o + 30 * (k - 1), 34, 6), UP, S if k % 2 else -S, (C, A)[k % 2], W.BLUE, (0.7, 0.7), 0.62)
    # it has got in under the doors, and over the top at the back
    heap(w, Y(-226, 0, -2), 118, 84, 146, "drift")
    for g in (-1, 1):
        for k in range(5):
            heap(w, Y(66 - 62 * k, 0, 74 * g), 44, 32, 40 + 12 * k, "drift")
    w.part = "rail"
    for g in (-1, 1):
        for k in range(6):
            w.plate(Y(106 + 44 * k, 3, 25 * g), UP, F, (7, 7, 41), W.BLUE)
    for k in range(14):
        w.plate(Y(92 + 19 * k, 0, 0), UP, S, (9, 5, 78), B)


def digging(w):
    for k in range(9):
        g = 1 if k % 2 else -1
        x, z = 172 + 21 * k, 88 + g * (74 + 7 * math.sin(3 * k))
        v = W.unit(F * (0.7 - 0.2 * (k % 3)) - S * g)
        c = G(x, 2, z)
        s = np.cross(UP, v)
        person(w, c, UP, v, (A, B, W.BLUE)[k % 3], W.BLUE if k % 3 != 2 else C, ((1.0, 1.4), (1.9, 1.7))[k % 2], 0.76)
        w.part = "shovel"
        e = W.unit(v * 0.9 + UP * (-0.7 if k % 2 == 0 else 0.9))
        o = c + UP * 46 + v * 24
        stick(w, o - e * 20, o + e * 30, 4, 4, A)
        w.plate(o + e * 40, W.unit(np.cross(e, s)), e, (17, 4, 20), A)
        if k % 2:
            for m in range(6):                                    # up, and mostly back down again
                w.part = "spray"
                w.plate(o + e * (58 + 11 * m) + UP * (5 * m - 1.7 * m * m) + s * 5 * math.sin(3 * m), UP, v, (6, 6, 6), C)
    w.part = "tower"                                              # there is water in this
    c = G(-20, 0, 214)
    for g in (-1, 1):
        for e in (-1, 1):
            stick(w, c + F * 30 * g + S * 26 * e, c + F * 24 * g + S * 20 * e + UP * 112, 9, 9, B)
    for h in range(3):
        hoop(w, c + UP * (130 + 29 * h), UP, F, 41, 12, 28, 7, (A, W.BLUE) if h == 1 else (A,), off=0.5 * (h % 2))
    hoop(w, c + UP * 212, UP, F, 28, 9, 28, 6, (B,), tilt=0.9)


def desert(w):
    def paint(d, i, h):
        if d @ UP > 0.2:
            return ("land", C, False, 0)
        if d @ S > 0.1:
            return ("land", A, (i + h) % 2 == 0, 0)
        return ("land", B, (i + h) % 2 == 0, 0)
    ground(w, rise, 66, paint, S)
    w.part = "pole"                                               # the other line. this one works
    for k in range(9):
        d, f, s = axes(-520 + 130 * k, 268)
        c = d * (rise(d) - 6)
        stick(w, c, c + d * 142, 8, 8, B)
        w.plate(c + d * 128, d, s, (6, 6, 46), B)

    def clear(d, x, z):
        return d @ UP > 0.30

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) - 2)
        if k % 4 == 0:
            home(w, d, f, (B, W.BLUE)[k % 2], C, 0.9, 1, A)
            return
        w.part = "palm"
        for h in range(3):
            stick(w, c + d * 34 * h + f * 4 * h * h, c + d * (34 * h + 33) + f * 4 * (h + 1) ** 2, 10 - h, 10 - h, C)
        o = c + d * 104 + f * 36
        for m in range(6):
            v = f * math.cos(math.tau * m / 6) + s * math.sin(math.tau * m / 6)
            w.plate(o + v * 20 + d * 4, W.unit(d - v * 0.2), W.unit(v + d * 0.2), (13, 4, 30), A if d @ S <= 0.1 else B)
            w.plate(o + v * 48 - d * 5, W.unit(d + v * 0.6), W.unit(v - d * 0.6), (10, 4, 28), A if d @ S <= 0.1 else B)
    spread(w, 132, clear, put)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    digging(w)
    train(w)
    station(w)
    desert(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    digging(w)
    train(w)
    station(w)
    desert(w)
    core(w)
    air.fill(w, "palm", "train", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="anchor")
    land.first(w, "hat", "arm", "man", "shovel", "spray", "clock", "lamp", "bench", "engine", "wheel", "carriage", "rail", "tower", "arcade", "beam", "tiles", "platform", "drift", "dune", "pole", "window", "house", "roof", "palm", "land", "core", "core")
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
    "whole": look(F * 700 + S * 780 + UP * 960, UP * 560, 104, UP),
    "front": look(G(420, 150, 210), G(120, 70, 60), 104, UP),
    "room": look(G(-215, 96, -112), G(120, 80, -106), 104, UP),
    "train": look(G(110, 230, 20), G(-190, 90, 90), 104, UP),
    "dune": look(G(-330, 260, 210), G(0, 70, 0), 104, UP),
    "far": look(-F * 760 - S * 820 + UP * 760, UP * 440, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Bazaar", "cytoplasm": ("Onduty", "streams"), "sky": "Brisk"}
FLORA = [
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Porcupine", "Space", 3), ("DesertLocust", "Mass", 4), ("Monitor", "Time", 4), ("Phrynosoma", "Charge", 4), ("Upupa", "Space", 4))]
HIVES = []
