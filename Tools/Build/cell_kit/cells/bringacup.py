"""An iceberg as big as a town being pulled by six small ships up to a hot sandy beach, where everybody is waiting with a cup.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "bringacup"
SEED = 4473
NAME = "It Was Bigger When We Set Off"
DESCRIPTION = "It has not rained here for eleven years. So a man with a map said, there is a great deal of perfectly good water at the bottom of the world and nobody is using it. It took them five months. They put a skirt on it to keep it cool, and walked it round the corner of Africa. It was a mile long to begin with. Now you can see it from the beach, all blue, with a bit of its own fog, and there are penguins on it who did not want to come. The whole town is down on the sand with buckets and jugs and one man has got a slice of lemon."
ORIGIN = {
    "maker": "a man with a map",
    "today": "six small ships, a long rope and a skirt",
    "needs": "a town with eleven dry years behind it",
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


T1 = -0.30                                                        # where it has got to
SHORE = 0.62                                                      # and where the sand is


def rise(d):
    x = math.atan2(d @ F, d @ UP) if d @ F > 0 or d @ UP > 0 else -math.pi
    a = d @ W.unit(F + UP * 0.05)
    return R + 8 + 30 * smooth(0.50, 0.78, a) + 5 * math.sin(9 * (d @ S)) * smooth(0.6, 0.9, a)


BERG = W.unit(UP * math.cos(T1) + F * math.sin(T1))
BF = W.unit(F - BERG * (F @ BERG))
BS = np.cross(BERG, BF)


def edge(h, q):
    """how far out the ice is, at this height, this way round"""
    r = 236 - 0.17 * h - 0.0007 * h * h
    r *= 1 + 0.17 * math.sin(2 * q + 0.7) + 0.10 * math.sin(3 * q + 2.0 + h * 0.006) + 0.06 * math.sin(7 * q)
    return r


def P(x, y, z):
    return BERG * (R + 8 + y) + BF * x + BS * z


def peak(q):
    return 250 + 90 * math.sin(q + 0.6) + 46 * math.sin(3 * q)


def berg(w):
    M = 26
    w.part = "ice"
    for j in range(9):
        y = -18 + 42 * (j + 0.5)
        for m in range(M):
            q = 2 * math.pi * (m + 0.5 * (j % 2)) / M
            if y > peak(q) + 10:
                continue
            v = BF * math.cos(q) + BS * math.sin(q)
            r = edge(y, q)
            if abs(r * math.sin(q)) < 62 and y < 150:             # the sea has gone right through it
                continue
            q2 = q + 0.02
            t = W.unit((BF * math.cos(q2) + BS * math.sin(q2)) * edge(y, q2) - v * r)
            u = W.unit(BERG - v * (0.17 + 0.0014 * y))
            nn = W.unit(np.cross(u, t))
            nn = nn if nn @ v > 0 else -nn
            wide = 2 * math.pi * r / M
            w.plate(P(0, y, 0) + v * r, W.unit(nn + t * 0.24 * (-1) ** m + BERG * 0.12 * math.sin(3 * m + j)), u, (wide * 0.88, 14, 40), A if (m + 2 * j) % 5 else W.BLUE)
    w.part = "crown"                                              # and the top
    for i in range(9):
        for j in range(9):
            x, z = 44 * (i - 4), 44 * (j - 4)
            q = math.atan2(z, x)
            r = math.hypot(x, z)
            y = peak(q) * (0.45 + 0.55 * smooth(0, 150, r)) + 60 * (1 - smooth(0, 150, r))
            if r > edge(y, q) - 24:
                continue
            w.plate(P(x, y + 8, z), W.unit(BERG + BF * 0.3 * math.sin(2 * i + j) + BS * 0.3 * math.cos(i - 2 * j)), BF, (41, 12, 41), W.BLUE if (i + j) % 3 else A)
    w.part = "tunnel"
    for m in range(8):
        x = -180 + 51 * m
        for j in range(7):
            a = math.pi * (j + 0.5) / 7
            v = BS * math.cos(a) + BERG * math.sin(a) * 1.5
            t = W.unit(-BS * math.sin(a) + BERG * math.cos(a) * 1.5)
            nn = W.unit(np.cross(t, BF))
            w.plate(P(x, 6, 0) + v * (58 + 4 * math.sin(2 * m + j)), nn, BF, (32, 9, 48), W.BLUE if (m + j) % 4 else B)
    w.part = "skirt"                                              # to keep it cool
    for m in range(30):
        q = 2 * math.pi * (m + 0.5) / 30
        r = edge(0, q) + 24
        v = BF * math.cos(q) + BS * math.sin(q)
        p = W.unit(P(0, 0, 0) + v * r)
        w.plate(p * (rise(p) + 14), W.unit(v + BERG * 0.7), W.unit(np.cross(BERG, v)), (36, 6, 2 * math.pi * r / 30 * 0.92), C if m % 2 else B)


def penguins(w):
    """nobody asked them"""
    n = 0
    for k in range(60):
        q = 2.39996 * k
        r = 24 * math.sqrt(k)
        y = peak(q) * (0.45 + 0.55 * smooth(0, 150, r)) + 60 * (1 - smooth(0, 150, r))
        if r > edge(y, q) - 34:
            continue
        n += 1
        c = P(r * math.cos(q), y + 26, r * math.sin(q))
        f = W.unit(BF + BS * math.sin(3 * k))
        s = np.cross(BERG, f)
        w.part = "penguin"
        w.plate(c + BERG * 17, f, BERG, (19, 17, 32), B)
        w.plate(c + BERG * 16 + f * 11, f, BERG, (13, 4, 25), W.BLUE)
        w.plate(c + BERG * 40, f, BERG, (13, 14, 12), B)
        w.plate(c + BERG * 40 + f * 13, BERG, f, (5, 5, 11), C)
        for g in (-1, 1):
            w.plate(c + BERG * 20 + s * 14 * g, s, W.unit(BERG - s * g * 0.5), (9, 4, 24), B)


def spotr(t, z, h=0.0):
    q = z / (R + 20)
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    f = W.unit(f - d * (f @ d))
    return d * (rise(d) + 4 + h), d, f, np.cross(d, f)


def ships(w):
    for k in range(6):
        c, d, f, s = spotr(0.32 + 0.05 * (k % 2), -290 + 116 * k, 4)
        hue = (C, B)[k % 2]
        w.part = "hull"
        for m in range(5):
            x = -52 + 26 * m
            wide = (30, 40, 42, 36, 18)[m]
            for g in (-1, 1):
                w.plate(c + f * x + s * wide * 0.5 * g + d * 13, W.unit(s * g + d * 0.25), f, (24, 7, 25), hue)
            w.plate(c + f * x + d * 24, d, f, (wide - 8, 6, 24), W.BLUE)
        w.part = "bridge"
        w.plate(c - f * 4 + d * 42, f, d, (26, 32, 28), W.BLUE)
        w.plate(c - f * 4 + d * 61, d, s, (38, 6, 32), hue)
        for m in range(2):
            hoop(w, c - f * 34 + d * (44 + 20 * m), d, f, 9, 6, 19, 5, (C if m else B,))
        w.part = "smoke"
        for m in range(6):
            w.plate(c - f * (40 + 13 * m) + d * (94 + 17 * m), W.unit(d + f * math.sin(m)), s, (12 + 4 * m, 7, 14 + 4 * m), W.BLUE)
        w.part = "rope"
        a = c - f * 62 + d * 22
        q = -0.62 + 0.25 * k
        b = P(0, 26, 0) + (BF * math.cos(q) + BS * math.sin(q)) * (edge(20, q) + 14)
        for m in range(6):
            stick(w, a + (b - a) * (m + 0.04) / 6, a + (b - a) * (m + 0.95) / 6, 5, 5, C)


def beach(w):
    n = 0
    for k in range(84):
        t = 0.70 + 0.13 * ((k * 5) % 7) / 7 + 0.05 * abs(math.sin(k))
        z = -430 + 860 * ((k * 31) % 84) / 84
        c, d, f, s = spotr(t, z)
        n += 1
        person(w, c, d, W.unit(-f + s * 0.4 * math.sin(n)), (A, B, W.BLUE, A)[n % 4], (B, W.BLUE, A)[n % 3], ((1.3, 1.3), (2.6, 0.5), (2.5, 2.5))[n % 3], 0.78)
        if n % 3 == 0:
            w.part = "bucket"
            hoop(w, c - f * 26 + d * 42, d, f, 8, 6, 14, 4, (B if n % 2 else A,), tilt=-0.2)
        elif n % 3 == 2:
            w.part = "bucket"
            hoop(w, c + d * 92, d, f, 11, 7, 15, 4, (W.BLUE,), tilt=-0.2)
    c, d, f, s = spotr(0.74, 20, 0)                               # with a slice of lemon
    w.part = "lemon"
    for m in range(8):
        a = 2 * math.pi * m / 8
        w.plate(c + d * 112 + (d * math.cos(a) + s * math.sin(a)) * 11, f, W.unit(d * math.cos(a) + s * math.sin(a)), (7, 4, 15), W.BLUE if m % 2 else A)


def town(w):
    def clear(d, x, z):
        return d @ F < 0.72 or d @ UP > 0.62

    def put(k, d, x, z):
        if k % 4 == 0:
            w.part = "palm"
            c = d * rise(d)
            f = turned(d, UP)
            s = np.cross(d, f)
            for m in range(4):
                w.plate(c + d * (14 + 26 * m) + f * 2 * m * m, W.unit(f - d * 0.1 * m), W.unit(d + f * 0.16 * m), (9, 9, 25), B)
            for j in range(7):
                a = 2 * math.pi * j / 7
                v = f * math.cos(a) + s * math.sin(a)
                for m in range(2):
                    w.plate(c + d * (112 - 13 * m) + f * 20 + v * (18 + 27 * m), W.unit(d + v * (0.2 + 0.7 * m)), W.unit(v - d * (0.2 + 0.7 * m)), (13, 4, 28), A)
            return
        home(w, d, turned(d, UP), (W.BLUE, B, W.BLUE)[k % 3], (B, W.BLUE, A)[k % 3], 1.1, 1 + k % 2, A if k % 3 else B)
    spread(w, 330, clear, put)

    def paint(d, i, h):
        if d @ F > 0.56 + 0.03 * math.sin(8 * (d @ S)):
            return ("sand", C if (i + h) % 6 else W.BLUE, (i + h) % 2 == 0 and d @ F > 0.8, 0)
        if d @ F < -0.74 + 0.03 * math.sin(9 * (d @ S)):             # nobody lives on that side
            return ("sand", C if (i + h) % 6 else W.BLUE, False, 0)
        return ("sea", (B if d @ F > -0.25 else A) if (i * 3 + h) % 5 else W.BLUE, (i + h) % 4 == 0, 6 + 6 * math.sin(9 * (d @ F) + 5 * (d @ S)))
    ground(w, rise, 60, paint, F)
    for k in range(26):                                           # bits that came off on the way
        t = -0.95 - 0.02 * k
        c, d, f, s = spotr(t, 330 * math.sin(2.4 * k), 4)
        w.part = "floe"
        for m in range(1 + k % 3):
            w.plate(c + d * 13 * m + f * 9 * m, W.unit(d + f * 0.15 * math.sin(k)), W.unit(f + s * math.sin(5 * k)), (44 - 12 * m, 12, 54 - 14 * m), A if m else W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if lat > -0.1 else (A, 0))


def build(w):
    penguins(w)
    berg(w)
    ships(w)
    beach(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    penguins(w)
    berg(w)
    ships(w)
    beach(w)
    town(w)
    core(w)
    air.fill(w, "barrel", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "lemon", "penguin", "bucket", "hat", "arm", "man", "rope", "smoke", "bridge", "hull", "skirt", "tunnel", "crown", "ice", "floe", "palm", "window", "house", "roof", "sand", "sea", "core", "core")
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
    "whole": look(-S * 900 + F * 380 + UP * 900, UP * 380, 104, UP),
    "beach": look(spotr(0.84, -60, 190)[0], P(120, 130, 0), 104, spotr(0.5, 0)[1]),
    "tunnel": look(P(-330, 74, 6), P(200, 60, 0), 108, BERG),
    "top": look(P(-230, 400, 120), P(60, 260, -20), 104, BERG),
    "rope": look(spotr(0.42, 170, 120)[0], P(160, 110, 0), 104, spotr(0.2, 0)[1]),
    "far": look(F * 760 + UP * 860 + S * 620, UP * 330, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Hehasgotoff", "cytoplasm": ("Seafront", "even"), "sky": "Likeitnoted"}
FLORA = [
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hymenocera", "Mass", 4), ("BoxJelly", "Charge", 4), ("Hammerhead", "Space", 2), ("FeatherStar", "Time", 4), ("Physalia", "Time", 4))]
HIVES = []
