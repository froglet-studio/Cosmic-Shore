"""Shepherds and a dog bringing in a flock of clouds off the hills for the night.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "comeby"
SEED = 4603
NAME = "That One Always Hangs About at the Back"
DESCRIPTION = "They have been up there since April. They go all over the place if there is any wind, and you want them in before it is dark, because of the aeroplanes. There are a hundred and six of them and one is black, and that is the one that does the rain. The dog has to jump for it. Down in the yard three of them are being clipped, and it goes into sacks for pillows. Fly along with the flock as it comes down between the walls."
ORIGIN = {
    "maker": "two brothers with long sticks",
    "today": "a dog, and a hundred and six clouds",
    "needs": "a gate that goes up higher",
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


PEN = 1.32                                                        # how far along the yard is


def lane(t):
    """where the middle of it is"""
    return 74 * math.sin(2.3 * t + 0.4)


def wide(t):
    return 96 + 110 * smooth(0.4, -1.5, t)


def rise(d):
    t = math.atan2(d @ F, d @ UP)
    z = math.asin(max(-1.0, min(1.0, d @ S))) * R
    e = abs(z - lane(t)) - wide(t)
    hill = 44 + 38 * math.sin(4 * t + 0.02 * z) + 30 * math.cos(3 * t - 0.013 * z)
    return R + 10 + smooth(10, 210, e) * hill * smooth(3.1, 2.6, abs(t)) + 0 * z


def puff(w, c, u, f, k, hue=None, legs=False):
    s = np.cross(u, f)
    m = (W.BLUE, W.BLUE, A) if hue is None else hue
    for a, b, z, r in ((0, 0, 0, 46), (-40, -7, 6, 31), (40, -5, -5, 33), (10, 25, 3, 29)):
        p = c + (f * a + u * b + s * z) * k
        for h in (-1, 0, 1):
            hoop(w, p + u * r * 0.56 * h * k, u, f, r * k * (1 if h == 0 else 0.68), 8 if r > 40 else 7, r * 0.56 * k, 7, m, tilt=0.75 * h, off=0.4 * h)


def flock(w):
    n = 0
    for i in range(34):
        t = -1.75 + 2.75 * ((i + 0.5) / 34) ** 0.92
        g = (43758.5 * math.sin(12.99 * i)) % 1
        z = lane(t) + (wide(t) - 46) * (2 * ((i * 0.618) % 1) - 1)
        p, d, f, s = at_(t, z, 0)
        c = d * (rise(d) + 82 + 115 * g * smooth(1.0, -0.6, t))
        w.part = "cloud"
        puff(w, c, d, W.unit(f + s * 0.5 * math.sin(5 * i)), 0.72 + 0.3 * ((i * 0.37) % 1))
    for i in range(9):                                            # and some that have not come yet
        t = 2.55 + 0.2 * i
        p, d, f, s = at_(t, 330 * math.sin(2.4 * i), 0)
        puff(w, d * (rise(d) + 170 + 40 * math.sin(3 * i)), d, f, 1.0)
    w.part = "black"                                              # this is the one that does the rain
    p, d, f, s = at_(-1.98, lane(-1.98) - 60, 0)
    c = d * (rise(d) + 190)
    puff(w, c, d, f, 1.25, (B, B, B, W.BLUE))
    w.part = "rain"
    for j in range(26):
        q = 2.4 * j
        w.plate(c + (f * math.cos(q) * 70 + s * math.sin(q) * 46) * math.sqrt((j + 1) / 26) - d * (62 + 105 * ((43758.5 * math.sin(12.99 * j)) % 1)), f, d, (5, 5, 23), A)


def walls(w):
    w.part = "stone"
    for e in (-1, 1):
        n = 74
        for i in range(n):
            t = -2.0 + (PEN - 0.3 + 2.0) * (i + 0.5) / n
            z = lane(t) + e * wide(t)
            p, d, f, s = at_(t, z, 0)
            q = at_(t + 0.02, lane(t + 0.02) + e * wide(t + 0.02), 0)[0]
            v = W.unit(q - p - d * ((q - p) @ d))
            c = d * rise(d)
            for h in range(2):
                w.plate(c + d * (12 + 23 * h), W.unit(np.cross(d, v)), v, (22, 19, 21 if (i + h) % 2 else 17), (C, B, W.BLUE, C)[(i + 2 * h) % 4])
            if i % 2:
                w.plate(c + d * 53, v, d, (18, 9, 17), W.BLUE)
    c0, d0, f0, s0 = at_(PEN, lane(PEN), 0)
    for k in range(40):                                           # the yard
        q = math.tau * (k + 0.5) / 40
        if math.cos(q) < -0.88:
            continue                                              # and the gate
        o = f0 * math.cos(q) + s0 * math.sin(q)
        d = W.unit(c0 + o * 168)
        c = d * rise(d)
        for h in range(3):
            w.plate(c + d * (12 + 23 * h), turned(d, o), np.cross(d, o), (22, 19, 25), (C, B, W.BLUE, C)[(k + 2 * h) % 4])


def yard(w):
    c0, d0, f0, s0 = at_(PEN, lane(PEN), 0)
    for k in range(3):                                            # being clipped
        q = 2.1 * k + 0.5
        o = f0 * math.cos(q) + s0 * math.sin(q)
        d = W.unit(c0 + o * 82)
        c = d * rise(d)
        f = turned(d, np.cross(d0, o))
        w.part = "shorn"
        for h in (-1, 0, 1):
            hoop(w, c + d * (46 + 19 * h), d, f, 27 if h == 0 else 18, 8, 19, 7, (A, W.BLUE), tilt=0.75 * h)
        w.part = "man"
        person(w, c + f * 48, d, -f, (B, C, B)[k], C, (1.5, 1.8), 0.85)
        w.part = "shears"
        for e in (-1, 1):
            w.plate(c + f * 18 + d * (72 + 6 * e), d, W.unit(f + d * 0.3 * e), (6, 5, 34), C)
        w.part = "fluff"
        for i in range(9):
            a = 2.4 * i
            p = c - f * 26 + (f * math.cos(a) + np.cross(d, f) * math.sin(a)) * 9 * math.sqrt(i)
            hoop(w, p + d * (9 + 4 * (i % 3)), d, f, 10, 6, 12, 5, (W.BLUE,), tilt=0.4)
    w.part = "sack"                                               # for pillows
    for i in range(11):
        p, d, f, s = at_(PEN + 0.5 + 0.13 * (i % 4), lane(PEN) - 70 + 62 * (i // 4), 0)
        c = d * rise(d)
        for h in range(3):
            hoop(w, c + d * (15 + 24 * h), d, f, (24, 27, 19)[h], 8, 25, 7, (C, C, B) if i % 3 else (B, W.BLUE), tilt=(0.1, 0, -0.4)[h])
        hoop(w, c + d * 87, d, f, 9, 6, 17, 5, (W.BLUE,), tilt=0.5)


def shepherds(w):
    for t, z, a in ((-0.2, -1, 0.4), (-1.1, 1, 0.5)):
        p, d, f, s = at_(t, lane(t) + z * (wide(t) + 48), 0)
        c = d * rise(d)
        w.part = "shepherd"
        person(w, c, d, W.unit(f - s * z * a), (B, C)[z > 0], (C, B)[z > 0], (0.7, 2.6), 1.35)
        w.part = "crook"
        q = c + d * 6 + np.cross(d, W.unit(f - s * z * a)) * -44 + f * 14
        for h in range(4):
            w.plate(q + d * (22 + 42 * h), f, d, (8, 8, 41), W.BLUE if h % 2 else C)
        for h in range(4):
            b = math.pi * (h + 0.5) / 4
            w.plate(q + d * (176 + 17 * math.sin(b)) + f * (17 - 17 * math.cos(b)), s, W.unit(d * math.cos(b) + f * math.sin(b)), (8, 8, 15), C)
    w.part = "dog"                                                # who has to jump for it
    t = -1.72
    p, d, f, s = at_(t, lane(t) + 24, 0)
    c = d * (rise(d) + 120)
    v = W.unit(f + d * 0.55)
    u = W.unit(d - v * (d @ v))
    for h in range(4):
        hoop(w, c + v * (-34 + 23 * h), v, u, (15, 18, 20, 17)[h], 7, 22, 8, (C, W.BLUE) if h in (0, 3) else (C,))
    w.plate(c + v * 66 + u * 15, u, v, (24, 23, 28), C)
    w.plate(c + v * 88 + u * 10, u, v, (12, 12, 19), W.BLUE)
    for e in (-1, 1):
        w.plate(c + v * 58 + u * 33 + s * 9 * e, v, u, (9, 5, 17), B)
        w.plate(c + v * 42 - u * 21 + s * 9 * e, s, W.unit(v - u * 0.6), (9, 8, 40), W.BLUE)
        w.plate(c - v * 48 - u * 20 + s * 9 * e, s, W.unit(v + u * 0.6), (9, 8, 40), C)
    w.plate(c - v * 60 + u * 17, s, W.unit(u * 0.7 - v), (11, 9, 40), C)


def hills(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return (t < PEN + 0.95 and t > -2.2 and abs(z - lane(t)) < wide(t) + 62)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 5 == 0:
            home(w, d, f, (C, W.BLUE)[k % 2], (B, C)[k % 2], 1.1, 1 + k % 2, A if k % 2 == 0 else C)
            return
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h in range(3):
            hoop(w, c + d * (36 + 23 * h), d, f, (25, 17, 8)[h], (7, 6, 4)[h], 25, 7, (B, B, W.BLUE), tilt=0.75)
    spread(w, 200, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        z = math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z - lane(t)) < wide(t) and -2.05 < t < PEN + 0.2:
            return ("lane", A if (i + h) % 3 else W.BLUE, (i + h) % 3 == 0, 0)
        return ("hill", (B, C, B, W.BLUE, C)[(i // 3 + h // 2) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(3 * q + 2 * math.sin(3 * lat)) > 0.5 else (A if int((lat + 2) * 4) % 2 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    shepherds(w)
    flock(w)
    yard(w)
    walls(w)
    hills(w)
    core(w)
    land.first(w, "dog", "crook", "shepherd", "shears", "man", "fluff", "shorn", "sack", "rain", "black", "cloud", "stone", "window", "house", "roof", "tree", "lane", "hill", "core", "core")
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
    "whole": look(F * 420 - S * 900 + UP * 800, UP * 460, 104, UP),
    "lane": look(at_(-1.5, lane(-1.5), 110)[0], at_(-0.7, lane(-0.7), 110)[0], 104, at_(-1.1)[1]),
    "in": look(at_(0.95, lane(0.95) + 10, 190)[0], at_(PEN + 0.05, lane(PEN), 30)[0], 106, at_(1.1)[1]),
    "dog": look(at_(-1.4, lane(-1.4) + 60, 130)[0], at_(-1.9, lane(-1.9), 170)[0], 104, at_(-1.7)[1]),
    "over": look(at_(0.25, 230, 330)[0], at_(-0.5, 0, 60)[0], 104, at_(0)[1]),
    "far": look(-F * 800 + S * 800 + UP * 420, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Airship", "cytoplasm": ("Meadow", "streams"), "sky": "Masthead"}
FLORA = [
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tipula", "Mass", 4), ("Caligo", "Time", 4), ("Opabinia", "Charge", 4), ("BarnOwl", "Space", 4), ("Rhamphorhynchus", "Time", 4))]
HIVES = []
