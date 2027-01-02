"""A big wave has stopped at the front door of a house by the sea and does not like to knock.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "waveatthedoor"
SEED = 4688
NAME = "It Has Been Out There Since Breakfast"
DESCRIPTION = "It came up the beach and over the road and then it saw the lights on. It is standing in the garden holding everything it picked up. There is a boat in it, and a bench with two people on, and they have been very good about it. The fish are all at the front so as to see in. A man has come out with a cup of tea and has not decided. The gate is open. The tide has gone home without it. It has brought back a ball from a long time ago. Fly up the path, in at the front of it and through past the bench, and down the back where it is still coming up the road."
ORIGIN = {
    "maker": "the sea, it only wanted to see",
    "today": "one wave, and what it was carrying",
    "needs": "somebody to ask it in",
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


FACE = ((0.25, 4), (0.40, 36), (0.485, 96), (0.505, 168), (0.475, 238), (0.40, 298), (0.29, 336), (0.17, 346), (0.075, 318), (0.03, 268))
BACK = ((0.44, 330), (0.62, 326), (0.82, 282), (1.02, 212), (1.24, 132), (1.48, 62), (1.72, 12))


def rise(d):
    return R + 10


def along(P, q):
    q = min(max(q, 0.0), 0.9999) * (len(P) - 1)
    i = int(q)
    a = q - i
    g = lambda k: P[min(max(k, 0), len(P) - 1)]
    p0, p1, p2, p3 = (np.array(g(i + j), float) for j in (-1, 0, 1, 2))
    return 0.5 * (2 * p1 + (p2 - p0) * a + (2 * p0 - 5 * p1 + 4 * p2 - p3) * a * a + (3 * p1 - p0 - 3 * p2 + p3) * a ** 3)


def sheet(w, P, n, m, part, hue, gap):
    for i in range(n):
        for j in range(-m, m + 1):
            z = 46 * j
            k = math.sqrt(max(0.0, 1 - (j / (m + 0.7)) ** 2)) ** 0.7
            ph = 0.02 * math.sin(0.9 * j)
            a, b = along(P, i / n), along(P, (i + 1) / n)
            if gap(i / n, j):
                continue
            p = at_(a[0] + ph, z, a[1] * k)[0]
            q = at_(b[0] + ph, z, b[1] * k)[0]
            v = q - p
            s = at_((a[0] + b[0]) / 2, z)[3]
            w.part = part
            w.plate((p + q) / 2, W.unit(np.cross(v, s)), W.unit(v), (43, 9, float(np.linalg.norm(v)) * 0.92), hue(i, j))


def wave(w):
    """it is holding everything it picked up"""
    sheet(w, FACE, 18, 7, "water", lambda i, j: W.BLUE if i > 15 or (i + 2 * j) % 7 == 0 else A, lambda q, j: abs(j) < 2 and q < 0.42)
    sheet(w, BACK, 16, 7, "water", lambda i, j: W.BLUE if (i + 3 * j) % 6 == 0 else A, lambda q, j: abs(j) < 2 and q > 0.72)
    w.part = "foam"
    for j in range(-13, 14):                                      # it is trying not to drip on anything
        k = math.sqrt(max(0.0, 1 - (j / 15.5) ** 2)) ** 0.7
        for h in range(3):
            p, d, f, s = at_(0.02 - 0.012 * h + 0.02 * math.sin(0.45 * j), 23.5 * j, (262 - 20 * h * (1 + (j % 3 == 0))) * k)
            w.plate(p, W.unit(-f + d * 0.4 * math.sin(j + h)), d, (18, 13, 19 + 5 * (j % 2)), W.BLUE)


def carried(w):
    p, d, f, s = at_(0.78, -92, 128)                              # they have been very good about it
    w.part = "bench"
    for i in range(3):
        w.plate(p + f * (13 * i - 13), d, s, (11, 6, 104), C)
        w.plate(p + f * 24 + d * (16 + 13 * i), W.unit(-f + d * 0.2), s, (11, 6, 104), C)
    for e in (-1, 1):
        w.plate(p - d * 17 + s * 44 * e, s, d, (36, 7, 28), B)
    w.part = "folk"
    for e in (-1, 1):
        person(w, p - d * 26 + s * 24 * e - f * 2, d, -f, (B, W.BLUE)[e > 0], (C, B)[e > 0], (0.4, 0.5), 0.72)
    p, d, f, s = at_(0.68, 118, 150)                              # and this was on its way somewhere
    w.part = "boat"
    for i in range(5):
        wide = (12, 27, 32, 30, 22)[i]
        q = p - f * (84 - 42 * i)
        for e in (-1, 1):
            w.plate(q + s * wide * e, W.unit(s * e - d * 0.4), f, (34, 8, 41), C)
        w.plate(q - d * 13, d, f, (wide * 1.5, 7, 40), B)
    w.part = "folk"
    person(w, p - d * 8, d, -f, A, W.BLUE, (1.6, 1.6), 0.8)
    w.part = "fish"                                               # they are all at the front, so as to see in
    for k in range(26):
        z = 52 * ((k % 7) - 3) + 20 * (k // 7 % 2)
        y = 84 + 58 * (k // 7) + 9 * math.sin(3 * k)
        if abs(z) < 50 and y < 180:
            continue
        kk = math.sqrt(max(0.05, 1 - (z / 354) ** 2)) ** 0.7
        p, d, f, s = at_(0.57 + 0.014 * (k % 3), z, y * kk)
        w.plate(p, s, -f, (17, 10, 27), (C, B)[k % 2])
        w.plate(p + f * 21, s, W.unit(f + d * 0.8), (12, 5, 13), (C, B)[k % 2])
    w.part = "ball_"
    p, d, f, s = at_(1.02, 60, 96)                                # from a long time ago
    for h in (-1, 0, 1):
        hoop(w, p + d * 15 * h, d, f, 24 - 6 * abs(h), 7, 14, 8, (B, C, W.BLUE), tilt=0.6 * h)


def house_(w):
    """it saw that the lights were on"""
    p, d, f, s = at_(-0.36, 0, 0)
    w.part = "home"
    for h in range(4):
        for i in range(-2, 3):
            for e in (-1, 1):
                if e > 0 and (i == 0 and h < 2 or (i in (-2, 2) and h in (1, 3)) or (i == 0 and h == 3)):
                    continue
                w.plate(p + s * 52 * i + f * 76 * e + d * (24 + 46 * h), f, s, (43, 10, 49), C if (i + h) % 4 else W.BLUE)
        for j in (-1, 0, 1):
            for e in (-1, 1):
                w.plate(p + s * 132 * e + f * 50 * j + d * (24 + 46 * h), s, f, (43, 10, 47), C if (j + h) % 3 else W.BLUE)
    w.part = "light"
    for i, h in ((-2, 1), (2, 1), (-2, 3), (2, 3), (0, 3)):
        w.plate(p + s * 52 * i + f * 74 + d * (24 + 46 * h), f, d, (38, 6, 36), B)
        w.plate(p + s * 52 * i + f * 82 + d * (24 + 46 * h), f, d, (6, 5, 40), W.BLUE)
    w.part = "tiles"
    for e in (-1, 1):
        for h in range(3):
            v = W.unit(d - f * e * 1.15)
            for i in range(-3, 4):
                w.plate(p + f * 88 * e + d * 192 + v * (20 + 41 * h) + s * 43 * i, W.unit(d * 1.15 + f * e), s, (39, 9, 41), B if (i + h) % 4 else W.BLUE)
    for e in (-1, 1):
        w.part = "stack"
        for h in range(3):
            w.plate(p + s * 104 * e + d * (262 + 24 * h), f, d, (26, 26, 22), C)
        w.part = "light"
        w.plate(p + f * 98 + s * 38 * e + d * 58, f, d, (9, 9, 112), W.BLUE)
    w.plate(p + f * 98 + d * 120, d, s, (46, 8, 104), W.BLUE)
    w.part = "folk"                                               # he has not decided
    q, d, f, s = at_(-0.12, 34, 0)
    person(w, q - d * 1, d, f, W.BLUE, B, (0.4, 1.5), 1.05)
    w.plate(q + d * 78 - s * 30 + f * 40, d, f, (13, 13, 13), C)
    q, d, f, s = at_(-0.19, -62, 0)
    person(w, q - d * 1, d, f, B, A, (0.4, 0.4), 0.7)


def garden(w):
    for i in range(15):
        for e in (-1, 1):
            if abs(i - 7) < 1:
                continue
            w.part = "fence"
            p, d, f, s = at_(0.2, 27 * (i - 7), 0)
            if e > 0:
                w.plate(p + d * 18, f, d, (19, 7, 46), W.BLUE)
            else:
                p, d, f, s = at_(-0.5 + 0.048 * i, 212 if i % 2 else -212, 0)
                w.plate(p + d * 18, s, d, (30, 7, 46), W.BLUE)
    for k in range(34):
        t, z = -0.16 + 0.021 * (k % 15), (-1) ** k * (58 + 27 * (k % 6))
        p, d, f, s = at_(t, z, 0)
        w.part = "bloom"
        w.plate(p + d * 11, f, d, (5, 5, 24), A)
        w.plate(p + d * 28, W.unit(d + f * 0.4), f, (15, 8, 15), (C, B)[k // 2 % 2])


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return abs(z) < 345 and -0.62 < t < 1.75

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        t = math.atan2(d @ F, d @ UP)
        if t > 1.75 or t < -2.4:                                  # the rest of it has gone home
            if k % 2:
                w.part = "foam"
                for i in range(4):
                    q = c + np.cross(d, F) * (34 * i - 51)
                    w.plate(q + d * (10 + 5 * (i % 2)), W.unit(d - F * 0.5), W.unit(np.cross(d, F)), (24, 12, 32), W.BLUE)
            return
        if k % 3:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 2 % 3], (B, C, C)[k // 2 % 3], 1 + k % 2, 0.95)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (B, B, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 140, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if t > 1.72 or t < -2.4:
            return ("sea", A if (i + 3 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        if t > 1.2:
            return ("sand", C if (i + 2 * h) % 5 else W.BLUE, (i + h) % 5 == 0, 0)
        if t > 0.92:
            return ("road", W.BLUE, False, 0)
        if abs(z) < 24 and -0.2 < t < 0.92:
            return ("road", C, False, 0)
        return ("land", (B, C, B, W.BLUE)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A if (lat * 3 + math.sin(2 * q)) % 1.4 < 0.8 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    carried(w)
    house_(w)
    garden(w)
    wave(w)
    rest(w)
    core(w)
    air.fill(w, "chair", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "folk", "bench", "boat", "fish", "ball_", "light", "home", "tiles", "stack", "bloom", "fence", "foam", "water", "window", "door", "house", "roof", "tree", "sand", "road", "sea", "land", "core", "core")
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
    "whole": look(S * 900 + UP * 640 - F * 300, UP * 440 + F * 200, 104, UP),
    "path": look(at_(-0.02, 0, 74)[0], at_(0.42, 0, 210)[0], 108, at_(0.2)[1]),
    "inside": look(at_(0.92, 0, 150)[0], at_(0.5, 0, 140)[0], 108, at_(0.7)[1]),
    "door": look(at_(0.19, 96, 214)[0], at_(-0.36, 0, 110)[0], 106, at_(-0.1)[1]),
    "side": look(at_(-0.1, 470, 300)[0], at_(0.3, 60, 170)[0], 102, at_(0.1)[1]),
    "back": look(at_(1.72, 0, 190)[0], at_(1.0, 0, 200)[0], 104, at_(1.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Setittofour", "cytoplasm": ("Seafront", "layers"), "sky": "Thatsnotoneofus"}
FLORA = [
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SandDollar", "Space", 4), ("Amblyrhynchus", "Mass", 4), ("CombJelly", "Time", 4), ("Guitarfish", "Charge", 4), ("Enhydra", "Mass", 4))]
HIVES = []
