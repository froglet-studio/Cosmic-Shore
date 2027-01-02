"""sunset kept in a chest of drawers with one drawer stuck
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "eveningdrawers"
SEED = 4753
NAME = "The Bottom One Sticks"
DESCRIPTION = "This is where the evenings are kept. They are folded up in a chest of drawers, with paper between them, and Tuesdays are at the top. The bottom one sticks. A corner of a very good one has got shut in it, and two people are pulling with a foot against the front."
ORIGIN = {
    "maker": "somebody tidy, who never throws one out",
    "today": "tissue paper, and Tuesdays at the top",
    "needs": "the bottom one, to stop sticking",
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


ROWS = ((26, 104, 0.05), (142, 104, 0.52), (258, 92, 1.0), (362, 80, 0.30), (454, 66, 0.78))
WIDE = 236
FRONT = 86


def P(x, y, z):
    """x along, y across, z up, on a level floor"""
    return UP * (R + 14 + z) + F * x + S * y


def drawer(w, k, y, h, out):
    x1 = FRONT + 176 * out
    n = 3 if h > 90 else 2
    for j in range(-4, 5):
        for i in range(n):
            w.part = "drawer"
            w.plate(P(x1, 50 * j, y + h * (i + 0.5) / n), F, UP, (49, 15, h / n * 0.95), C if (abs(j) == 4 or (j + i + k) % 4) else W.BLUE)
    for e in (-1, 1):
        w.part = "knob"
        w.plate(P(x1 + 18, 118 * e, y + h * 0.5), F, UP, (26, 22, 26), A)
        w.plate(P(x1 + 34, 118 * e, y + h * 0.5), F, UP, (36, 13, 36), W.BLUE)
    if out > 0.2:
        m = max(1, round(176 * out / 44))
        for i in range(m):
            for e in (-1, 1):
                w.part = "drawer"
                w.plate(P(FRONT + 8 + 176 * out * (i + 0.5) / m - 8, 222 * e, y + h * 0.45), S, F, (h * 0.8, 11, 176 * out / m * 0.95), B)
        folds = max(1, int(176 * out / 40))
        for i in range(folds):                                    # with paper between them
            for j in range(-3, 4):
                x = FRONT + 22 + 36 * i
                w.part = "evening"
                hue = (C, B, A)[(i + k) % 3]
                w.plate(P(x, 58 * j, y + h * (0.78 + 0.06 * math.sin(2 * j + i))), W.unit(UP + F * 0.3 * math.sin(j)), S, (32, 20, 57), hue if (j + i) % 3 else W.BLUE)


def chest(w):
    for k, (y, h, out) in enumerate(ROWS):
        drawer(w, k, y, h, out)
    top = 530
    for i in range(12):
        for e in (-1, 1):
            for x in range(-2, 2):
                w.part = "chest"
                w.plate(P(43 * x + 22, WIDE * e, 22 + 44 * i), S, UP, (42, 15, 43), C if (i + x) % 4 else W.BLUE)
        for j in range(-4, 5):
            w.part = "chest"
            w.plate(P(-86, 50 * j, 22 + 44 * i), F, UP, (49, 14, 43), C if (i + j) % 4 else W.BLUE)
    for j in range(-5, 6):
        for x in range(-2, 3):
            w.part = "chest"
            w.plate(P(44 * x + 6, 48 * j, top + 10), UP, F, (47, 18, 43), B if (x + j) % 4 else W.BLUE)
    for y, h, out in ROWS[1:]:
        for j in range(-4, 5):
            w.part = "chest"
            w.plate(P(FRONT - 2, 50 * j, y - 6), F, S, (10, 13, 49), B)
    for e in (-1, 1):
        for x in (-70, 70):
            w.part = "foot"
            hoop(w, P(x, 205 * e, 4), UP, F, 22, 7, 24, 13, (B,), tilt=0.2)
    c = P(-10, -120, top + 20)                                    # and a lamp on it
    for h in range(3):
        w.part = "lamp"
        hoop(w, c + UP * (16 + 26 * h), UP, F, (32, 19, 13)[h], 7, 26, 12, (A, W.BLUE), tilt=0.3)
    for h in range(3):
        hoop(w, c + UP * (98 + 24 * h), UP, F, 56 - 12 * h, 10 - h, 25, 11, (C, C, W.BLUE), tilt=0.45)
    c = P(0, 110, top + 20)                                       # somebody's photograph of the sea
    for i in (-1, 0, 1):
        for h in range(3):
            w.part = "lamp"
            w.plate(c + S * 31 * i + UP * (20 + 31 * h) - F * 7 * h, W.unit(F + UP * 0.22), UP, (30, 11, 30), A if h == 0 else (W.BLUE if i or h == 1 else C))


def good(w):
    """a corner of a very good one"""
    n = 30
    for i in range(n):
        q = i / (n - 1)
        t = 0.30 + 1.02 * q
        for j in range(-4, 5):
            z = (38 + 19 * smooth(0, 0.35, q)) * j + 34 * math.sin(2.6 * q) - 40
            y = 26 + 82 * (1 - smooth(0, 0.13, q)) + (18 + 20 * q) * (1 + math.sin(9 * q + 0.7 * j)) * smooth(0.02, 0.2, q)
            c, d, f, s = at_(t, z, y)
            c2, d2 = at_(t + 0.01, z, 26 + 82 * (1 - smooth(0, 0.13, q + 0.01)) + (18 + 20 * q) * (1 + math.sin(9 * (q + 0.01) + 0.7 * j)) * smooth(0.02, 0.2, q))[:2]
            v = W.unit(c2 - c)
            nn = np.cross(v, s)
            nn = nn if nn @ d > 0 else -nn
            band = j + 4 + int(2 * q)
            w.part = "sunset"
            w.plate(c, nn, v, (38 + 18 * smooth(0, 0.35, q), 11, 21.5), (B, B, A, W.BLUE, C, C, C, W.BLUE, B, B, B)[band])
    for i in range(3):                                            # with the sun still in it
        for a in range(8):
            t0 = 0.94
            c, d, f, s = at_(t0, 24, 98)
            r = (12, 38, 0)[i]
            if not r:
                continue
            o = f * math.cos(math.tau * a / 8) + s * math.sin(math.tau * a / 8)
            w.part = "sun"
            w.plate(c + o * r + d * 6 * (i == 0), d, o, (r * 0.76, 13, 24), C)


def pulling(w):
    for k, (z, e) in enumerate(((-66, -1), (62, 1))):             # with a foot against the front
        c, d, f, s = at_(0.44, z, 84)
        u = W.unit(d * 0.72 + f * 0.7)
        w.part = "folk"
        person(w, c, u, W.unit(-f * 0.75 + d * 0.65), (A, B)[k], (C, A)[k], (1.5, 1.5), 1.5)
    for k in range(5):
        c, d, f, s = at_(0.62 + 0.18 * k, 268 * (-1) ** k, 2)     # and some who came to give advice
        w.part = "folk"
        person(w, c, d, W.unit(-f - s * 0.4 * (-1) ** k), (C, W.BLUE, B, A, C)[k], (B, C, A, B, A)[k], (0.5, 1.3), 1.2)
    for k in range(4):                                            # ones that have been got out to look at
        c, d, f, s = at_(-0.62 - 0.27 * k, 96 * (-1) ** k, 4)
        for h in range(4 + k % 2):
            for i in (-1, 0, 1):
                w.part = "evening"
                w.plate(c + d * (12 + 21 * h) + s * 41 * i, d, f, (40, 19, 88), ((C, B, A)[(h + k) % 3]) if i else W.BLUE if h % 2 else (C, B, A)[(h + k) % 3])


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -1.65 < t < 1.55 and abs(y) < 330

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        if k % 2:                                                 # smaller ones, for afternoons
            for h in range(3):
                for j in (-1, 0, 1):
                    w.part = "small"
                    w.plate(c + f * (34 + 24 * (h == k % 3)) + s * 36 * j + d * (24 + 38 * h), f, d, (35, 12, 36), (A, B, C)[k % 3] if j else W.BLUE)
                for e in (-1, 1):
                    w.plate(c + s * 56 * e + d * (24 + 38 * h), s, d, (64, 11, 37), (A, B, C)[k % 3])
            for j in (-1, 0, 1):
                w.plate(c + s * 38 * j + d * 126, d, f, (37, 12, 78), W.BLUE if j else (A, B, C)[k % 3])
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 2 % 3], (B, C, A)[k // 2 % 3], 1, 0.95, A)
    spread(w, 200, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z) < 330 and -1.7 < t < 1.7:
            return ("carpet", A if (i // 2 + h // 2) % 2 else W.BLUE, False, 0)
        return ("land", (B if d @ UP > -0.3 else A) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, B, W.BLUE, C, C, B)[int((lat + 1.6) / 3.2 * 5.99)], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    chest(w)
    good(w)
    pulling(w)
    rest(w)
    core(w)
    air.fill(w, "sock", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "knob", "sun", "lamp", "foot", "folk", "evening", "sunset", "drawer", "small", "chest", "window", "door", "house", "roof", "tree", "carpet", "land", "core", "core")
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
    "whole": look(F * 880 + UP * 860 + S * 340, UP * 600 + F * 60, 104, UP),
    "front": look(at_(0.95, 40, 330)[0], P(90, 0, 250), 104, UP),
    "drawers": look(P(420, -250, 560), P(100, 20, 260), 106, UP),
    "pulling": look(at_(0.78, 190, 170)[0], P(110, 0, 90), 106, at_(0.5)[1]),
    "sunset": look(at_(1.55, -40, 270)[0], at_(0.85, 0, 60)[0], 106, at_(1.2)[1]),
    "top": look(P(-260, 200, 760), P(0, -30, 560), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Ithasmymoney", "cytoplasm": ("Birdsong", "clumps"), "sky": "Afterglow"}
FLORA = [
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Saguaro", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
    {"species": "DragonTree", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Watusi", "Space", 2), ("Cordylus", "Time", 4), ("Gazelle", "Charge", 4), ("Phrynosoma", "Mass", 4), ("Litocranius", "Space", 4))]
HIVES = []
