"""Workmen rolling up a river like a carpet, with the fish still in it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlythetopoftheriver"
SEED = 4600
NAME = "Mind the Fish at That End"
DESCRIPTION = "It is only while they do the floor underneath. You start at the sea and you go backwards, and it takes forty of them to push it because it is wet, and it gets bigger the further you go. The boats have been put to one side. There are nine bridges with nothing under them, and somebody has found his ring. When it gets up to the hills they will tie it round with string. Fly down the empty bed under the bridges and in through the middle of the roll."
ORIGIN = {
    "maker": "the people who are doing the floor",
    "today": "forty men and some string",
    "needs": "a phone call to the fish",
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


HERE = 0.5                                                        # they have rolled it up as far as this
SEA = -2.5                                                        # and they began here


def mid(t):
    return 0.0


def rise(d):
    z = math.asin(max(-1.0, min(1.0, d @ S))) * R
    bank = smooth(118, 160, abs(z))
    return R - 6 + 58 * bank + smooth(300, 480, abs(z)) * (26 + 15 * math.sin(5 * (d @ F)) * math.cos(4 * (d @ UP)))


def dry(t):
    return SEA < t < HERE


def roll(w):
    """it gets bigger, the further you go"""
    t = HERE + 0.1
    p, d, f, s = at_(t, 0, 0)
    c = p + d * 128
    turns = 3.1
    n = 62
    for i in range(n):
        a = math.tau * turns * (i + 0.5) / n
        r = 30 + 30.5 * a / math.tau * 1.05
        m = np.array(c)
        o = -d * math.cos(a) + f * math.sin(a)                    # from the middle to the outside, and it leaves at the bottom
        g = math.tau * turns * r / n * 0.98
        w.part = "roll"
        for j in range(5):
            z = (j - 2) * 46
            foam = (i * 3 + j * 5) % 7 == 0
            w.plate(m + o * r + s * z, o, s, (g * 1.02, 9, 44), C if foam else (A if j % 2 == 0 else W.BLUE))
        if i % 9 == 4 and i > 10:                                 # with the fish still in it
            w.part = "fish"
            v = W.unit(d * math.sin(a) + f * math.cos(a))
            fish(w, m + o * (r + 13) + s * (124 if i % 2 else -124), v, s, 0.75, C)


def fish(w, c, f, u, k, hue):
    u = W.unit(u - f * (u @ f))
    s = np.cross(u, f)
    w.plate(c + f * 17 * k, s, f, (22 * k, 13 * k, 24 * k), hue)
    w.plate(c - f * 7 * k, s, f, (30 * k, 15 * k, 22 * k), W.BLUE)
    w.plate(c - f * 28 * k, s, f, (17 * k, 11 * k, 18 * k), hue)
    w.plate(c - f * 47 * k, s, u, (17 * k, 6 * k, 38 * k), hue)


def river(w):
    """what there is still to do"""
    w.part = "river"
    a, b = HERE + 0.12, SEA + math.tau
    n = 62
    for i in range(n):
        t = a + (b - a) * (i + 0.5) / n
        for j in range(5):
            z = (j - 2) * 46
            p, d, f, s = at_(t, z, 8 + 5 * math.sin(9 * t + j))
            w.plate(p, W.unit(d + f * 0.12 * math.cos(9 * t + j)), f, (44, 9, (b - a) * R / n * 0.98), C if (3 * i + 5 * j) % 11 == 0 else (A if j % 2 == 0 else W.BLUE))
    w.part = "fish"
    for i in range(9):
        t = a + 0.25 + 0.3 * i
        p, d, f, s = at_(t, 60 * math.sin(2.3 * i), 42 + 12 * (i % 2))
        fish(w, p, W.unit(-f + d * 0.5 * math.cos(i)), d, 0.85, C if i % 2 else B)


def bed(w):
    """and what was under it"""
    w.part = "board"
    a, b = SEA, HERE
    n = 58
    for i in range(n):
        t = a + (b - a) * (i + 0.5) / n
        for j in range(4):
            z = (j - 1.5) * 55
            new = t < -1.4
            p, d, f, s = at_(t, z, -4)
            if not new and (5 * i + 3 * j) % 9 == 0:
                continue                                          # they are only doing the floor
            w.plate(p, d, f, (52, 9, (b - a) * R / n * 0.95), (C if (i + j) % 2 else W.BLUE) if new else (B if (i + j) % 3 else W.BLUE))
    w.part = "found"
    for i in range(26):
        t = -1.3 + 1.6 * ((i * 0.618) % 1)
        p, d, f, s = at_(t, 92 * math.sin(2.4 * i), 8)
        k = i % 5
        q = 1.7 * i
        g = f * math.cos(q) + s * math.sin(q)
        if k == 0:                                                # a boot
            w.plate(p + d * 18, g, d, (15, 13, 28), B)
            w.plate(p + d * 6 + g * 11, d, g, (14, 11, 32), B)
        elif k == 1:                                              # a wheel
            hoop(w, p + d * 9, W.unit(d + g * 0.5), g, 22, 9, 6, 6, (C, W.BLUE))
        elif k == 2:                                              # a kettle
            hoop(w, p + d * 12, d, g, 13, 7, 21, 6, (A,), tilt=0.2)
            w.plate(p + d * 15 + g * 22, np.cross(d, g), W.unit(g + d), (6, 6, 20), A)
        elif k == 3:                                              # somebody has found his ring
            hoop(w, p + d * 17, g, d, 14, 9, 6, 6, (C,))
            w.plate(p + d * 37, g, W.unit(d + np.cross(d, g)), (12, 12, 12), W.BLUE)
        else:                                                     # an anchor
            w.plate(p + d * 9, d, g, (8, 8, 56), W.BLUE)
            for e in (-1, 1):
                w.plate(p + d * 9 - g * 21 + np.cross(d, g) * 16 * e, d, W.unit(np.cross(d, g) * e + g * 0.7), (8, 8, 26), W.BLUE)


def men(w):
    n = 0
    for row in range(5):                                          # it takes forty of them
        for j in range(8 - row % 2):
            z = -98 + 28 * j + 14 * (row % 2)
            p, d, f, s = at_(HERE - 0.24 - 0.085 * row, z, 2)
            n += 1
            person(w, p, W.unit(d + f * 0.25), f, (C, B, A)[n % 3], (A, C, C)[n % 3], (1.7, 1.7), 0.74)
            w.part = "man"
    for i in range(9):                                            # and some with brooms
        p, d, f, s = at_(-1.55 + 0.13 * i, 70 * math.sin(1.9 * i), 2)
        w.part = "man"
        person(w, p, d, f if i % 2 else -s, (B, C)[i % 2], A, (1.0, 1.3), 0.86)
        w.part = "broom"
        g = f if i % 2 else -s
        stick(w, p + d * 62 + g * 22, p + d * 10 + g * 56, 5, 5, C)
        w.plate(p + d * 9 + g * 60, g, np.cross(d, g), (15, 9, 33), W.BLUE)


def bridges(w):
    for k in range(9):
        t = -2.2 + 0.58 * k + (0.16 if k > 4 else 0)
        if k == 8:
            t += 0.2
        hue = (B, C, B)[k % 3]
        w.part = "bridge"
        for i in range(13):
            a = math.pi * (i + 0.5) / 13
            p, d, f, s = at_(t, -186 * math.cos(a), 24 + 118 * math.sin(a))
            v = W.unit(s * math.sin(a) * 186 + d * math.cos(a) * 118)
            for g in (-1, 0, 1):
                w.plate(p + f * 27 * g, W.unit(np.cross(f, v)), v, (25, 13, 42), hue if (i + g) % 3 else W.BLUE)
            w.part = "rail"
            if i % 2 == 0:
                for g in (-1, 1):
                    w.plate(p + f * 38 * g + d * 24, f, v, (9, 7, 78), W.BLUE if hue == C else C)
                    w.plate(p + f * 38 * g + d * 12, f, d, (7, 7, 20), hue)
            w.part = "bridge"
        w.part = "looker"
        for g in (-1, 1):
            p, d, f, s = at_(t, 34 * g, 154)
            person(w, p, d, f * g, (A, C)[k % 2], (C, B)[(k + (g > 0)) % 2], (1.5, 0.6), 0.72)


def banks(w):
    w.part = "boat"                                               # these have been put to one side
    for i in range(11):
        t = -2.15 + 0.24 * i
        e = 1 if i % 2 else -1
        p, d, f, s = at_(t, 238 * e, 62)
        u = W.unit(d - s * e * 0.7)
        q = np.cross(u, f)
        for h in range(5):
            x = -58 + 29 * h
            half = 25 * (1 - (abs(x) / 84) ** 2.4)
            w.plate(p + f * x, u, f, (half * 1.5, 7, 28), W.BLUE)
            for g in (-1, 1):
                w.plate(p + f * x + q * g * half + u * 15, W.unit(q * g - u * 0.45), f, (26, 7, 28), (C, A, B)[i % 3])

    def clear(d, x, z):
        return abs(z) < 330

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3:
            home(w, d, f, (B, C, W.BLUE, B)[k % 4], (C, A, C, A)[k % 4], 1.1, 1 + k % 3, C if k % 4 != 1 else A)
            return
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 24), (1, 32), (2, 20)):
            hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (B, B, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        z = abs(math.asin(max(-1.0, min(1.0, d @ S)))) * R
        if z < 112:
            return None
        return ("bank" if z < 170 else "land", (C if (i + h) % 2 else W.BLUE) if z < 170 else (B, W.BLUE, B, A)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0 and z > 170, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(lat) < 0.3 else (B if int(q * 3) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    men(w)
    roll(w)
    river(w)
    bed(w)
    bridges(w)
    banks(w)
    core(w)
    air.fill(w, "fish", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "broom", "man", "looker", "fish", "found", "rail", "roll", "bridge", "boat", "river", "board", "window", "house", "roof", "tree", "bank", "land", "core", "core")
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
    "whole": look(F * 760 + S * 820 + UP * 760, UP * 330 + F * 120, 104, UP),
    "bed": look(at_(-0.86, -2, 122)[0], at_(-0.1, 0, 60)[0], 104, at_(-0.6)[1]),
    "roll": look(at_(0.41, 311, 135)[0], at_(HERE + 0.1, 0, 128)[0], 104, at_(HERE + 0.1)[1]),
    "over": look(at_(HERE + 0.9, -40, 260)[0], at_(HERE, 0, 90)[0], 106, at_(HERE + 0.4)[1]),
    "floor": look(at_(-2.3, 10, 120)[0], at_(-1.5, 0, 40)[0], 106, at_(-1.9)[1]),
    "far": look(-F * 860 - S * 620 + UP * 520, UP * 120, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Rails", "cytoplasm": ("Pond", "streams"), "sky": "Anglers"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "MermaidCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Mass", 4), ("Chelodina", "Time", 4), ("Dytiscus", "Charge", 4), ("Aix", "Space", 4), ("SlipperLobster", "Time", 4))]
HIVES = []
