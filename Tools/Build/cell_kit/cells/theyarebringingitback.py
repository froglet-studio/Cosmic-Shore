"""An island that came loose in the night, being pulled home by nine whales.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theyarebringingitback"
SEED = 4588
NAME = "It Was Only Tied On at One Corner"
DESCRIPTION = "Everybody was in bed. When they got up the sun was coming in at the wrong window and there was snow on the palm trees. It still has its village, its church and its football pitch on it, and there is a goat looking over the edge. Nine whales have been asked, and each one has got a rope round its middle, and they are going quite slowly so as not to spill the pond. Fly in under the island, where the roots hang down, and out along the ropes."
ORIGIN = {
    "maker": "somebody who tied a bow instead of a knot",
    "today": "an island, nine whales and nine ropes",
    "needs": "a longer look at the knot",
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


def swell(d):
    return 15 * math.sin(7 * (d @ F) + 2 * (d @ S)) + 11 * math.sin(5 * (d @ S) - 3 * (d @ UP))


def rise(d):
    return R + 24 + swell(d)


HY = 330                                                          # it is up out of the water, just


def edge_(q):
    return 1 + 0.12 * math.sin(3 * q + 1) + 0.07 * math.sin(5 * q)


def spot(x, z):
    """how high the island is just there"""
    r = math.hypot(x, z) / 285
    return HY + 18 + 74 * math.exp(-((x + 118) ** 2 + (z - 60) ** 2) / 7200) + 7 * math.sin(0.03 * x) * math.cos(0.035 * z) - 16 * smooth(0.75, 1.0, r)


def island(w):
    for i in range(15):
        for j in range(15):
            x, z = -294 + 42 * i, -294 + 42 * j
            q, r = math.atan2(z, x), math.hypot(x, z) / 285
            if r > edge_(q) - 0.03:
                continue
            y = spot(x, z)
            gx, gz = (spot(x + 5, z) - spot(x - 5, z)) / 10, (spot(x, z + 5) - spot(x, z - 5)) / 10
            n = W.unit(UP - F * gx - S * gz)
            w.part = "grass"
            pond = math.hypot(x - 95, z - 105) < 62
            pitch = abs(x - 105) < 85 and abs(z + 100) < 60
            hue = C if r > edge_(q) - 0.19 else W.BLUE if pond else (A if i % 2 else W.BLUE) if pitch else A
            w.plate(G(x, y, z), n, F, (41, 13, 41), hue)
    w.part = "rock"                                               # and all of that was under the water
    for h in range(8):
        t = h / 8
        r = 268 * (1 - t) ** 0.75
        m = max(5, int(math.tau * r / 52))
        for j in range(m):
            q = math.tau * (j + 0.5 * (h % 2)) / m
            o = F * math.cos(q) + S * math.sin(q)
            w.plate(G(0, HY - 18 - 27 * h, 0) + o * r * edge_(q), W.unit(o - UP * (0.5 + t)), np.cross(UP, o), (36, 17, math.tau * r * edge_(q) / m * 0.94), (C, C, B, W.BLUE)[(h + 2 * j) % 4])
    w.part = "root"                                               # it did not want to come
    for k in range(15):
        q = 2.4 * k
        o = F * math.cos(q) + S * math.sin(q)
        r = 56 + 178 * ((k * 0.618) % 1)
        p = G(0, HY - 48 - 165 * (1 - r / 260), 0) + o * r
        for i in range(5):
            v = W.unit(-UP + o * 0.45 * math.sin(1.2 * i + k) + np.cross(UP, o) * 0.4 * math.cos(i + k))
            w.plate(p + v * 14, o, v, (13 - 2 * i, 13 - 2 * i, 28), C)
            p = p + v * 27
    w.part = "drip"
    for k in range(40):
        q = 2.4 * k + 1
        r = 250 * math.sqrt((k + 0.5) / 40)
        w.plate(G(r * math.cos(q), 60 + 120 * ((43758.5 * math.sin(12.99 * k)) % 1), r * math.sin(q)), F, UP, (6, 6, 19), A)


def village(w):
    n = 0
    for x, z, q, k in ((-20, 20, 0, 0.8), (-22, 110, 0.4, 0.75), (40, 30, 1.6, 0.8), (-60, -60, 0.8, 0.8), (-130, -70, 1.2, 0.72), (-28, -140, 2.0, 0.75), (-40, 190, 0.3, 0.72), (-190, 0, 1.4, 0.7), (-110, -150, 0.6, 0.7), (180, 20, 0.2, 0.72)):
        f = F * math.cos(q) + S * math.sin(q)
        s = np.cross(UP, f)
        c = G(x, spot(x, z) + 4, z)
        n += 1
        w.part = "window"
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + UP * 28) * k, f, UP, (17 * k, 5, 23 * k), C)
        w.part = "house"
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + UP * 25) * k, f, s, (46 * k, 9 * k, 84 * k), (W.BLUE, C, C)[n % 3])
            w.plate(c + (s * g * 40 + UP * 25) * k, s, f, (46 * k, 9 * k, 47 * k), (W.BLUE, C, C)[n % 3])
        w.part = "roof"
        for g in (-1, 1):
            w.plate(c + (f * g * 23 + UP * 65) * k, W.unit(UP + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), (C, C, B)[n % 3])
    w.part = "church"
    c = G(-118, spot(-118, 60), 60)
    for h in range(4):
        hoop(w, c + UP * (16 + 28 * h), UP, F, 23, 4, 27, 8, (W.BLUE, B), off=0.5)
    for h in range(4):
        hoop(w, c + UP * (128 + 23 * h), UP, F, 24 - 6 * h, 4, 26, 8, (C,), tilt=0.25, off=0.5)
    w.part = "palm"
    for i in range(17):
        q = math.tau * i / 17 + 0.1
        r = 262 * edge_(q)
        x, z = r * math.cos(q), r * math.sin(q)
        o = F * math.cos(q) + S * math.sin(q)
        p = G(x, spot(x, z) + 4, z)
        for h in range(4):
            v = W.unit(UP + o * 0.14 * h)
            w.plate(p + v * 14, o, v, (9, 9, 26), C)
            p = p + v * 27
        for j in range(6):
            a = math.tau * j / 6 + i
            v = W.unit(o * math.cos(a) + np.cross(UP, o) * math.sin(a) + UP * 0.05)
            w.plate(p + v * 21 + UP * 3, W.unit(UP + v * 0.4), v, (11, 5, 38), A)
        if i % 3 == 0:                                            # snow on the palm trees
            hoop(w, p + UP * 11, UP, F, 9, 5, 15, 6, (W.BLUE,), tilt=1.5)
    w.part = "goal"
    for e in (-1, 1):
        x = 105 + 78 * e
        for z in (-122, -78):
            w.plate(G(x, spot(x, z) + 25, z), F, UP, (6, 6, 38), C)
        w.plate(G(x, spot(x, -100) + 47, -100), UP, S, (6, 6, 50), C)
    w.part = "islander"
    for i, (x, z, q) in enumerate(((80, -110, 0.3), (130, -84, 2.4), (105, -128, 4.4), (10, 72, 1.2), (74, 40, 0.4), (232, -30, 0.1), (226, 62, 0.4), (218, -96, 6.0), (-70, 20, 3), (0, -40, 5))):
        person(w, G(x, spot(x, z) + 5, z), UP, F * math.cos(q) + S * math.sin(q), (B, C)[i % 2], (C, W.BLUE, B)[i % 3], (0.4, 2.5) if i > 3 else (0.6, 0.3), 0.55)
    w.part = "goat"                                               # looking over the edge
    c = G(252, spot(238, 14) + 6, 14)
    w.plate(c + UP * 28, UP, F, (17, 18, 38), W.BLUE)
    for x in (-13, 13):
        for e in (-1, 1):
            w.plate(c + F * x + S * 6 * e + UP * 9, F, UP, (5, 5, 18), W.BLUE)
    w.plate(c + F * 25 + UP * 38, W.unit(F + UP), W.unit(F - UP * 0.8), (12, 13, 24), W.BLUE)
    for e in (-1, 1):
        w.plate(c + F * 17 + S * 5 * e + UP * 52, F, W.unit(UP - F * 0.5), (4, 4, 17), C)


def whales(w):
    for k in range(9):
        a = (k - 4) * 0.2
        t = 1.02 + 0.2 * math.cos(1.9 * a) + (0.1 if k % 2 else 0)
        d = W.unit(W.unit(UP * math.cos(t) + (F * math.cos(a * 1.25) + S * math.sin(a * 1.25)) * math.sin(t)))
        f = turned(d, F * math.cos(a) * 1.0 + S * math.sin(a) * 0.4 - UP * 0.3)
        s = np.cross(d, f)
        f, up = W.unit(f + d * 0.12), W.unit(d - f * 0.12)
        c = d * (rise(d) + 40)
        big = 1.0 + 0.14 * math.sin(3 * k)
        w.part = "whale"
        for h in range(9):
            x = 118 - 31 * h
            r = (27, 43, 51, 52, 47, 38, 27, 17, 10)[h]
            m = 10 if r > 30 else 7
            for j in range(m):
                q = math.tau * (j + 0.5 * (h % 2)) / m
                o = up * math.cos(q) + s * math.sin(q)
                low = math.cos(q) < -0.35
                w.plate(c + (f * x + o * r + up * 0.0016 * (h - 3) ** 3 * 20) * big, W.unit(o + f * (0.5 if h == 0 else 0.12 if h == 1 else -0.2 if h > 4 else 0)), f, (math.tau * r / m * 0.95 * big, 9, 30 * big), W.BLUE if low else B)
        w.part = "fluke"
        for e in (-1, 1):
            w.plate(c + (-f * 176 + s * 32 * e + up * 9) * big, up, W.unit(s * e - f * 0.5), (31 * big, 8, 56 * big), B)
            w.plate(c + (f * 52 + s * 70 * e - up * 26) * big, W.unit(up + s * 0.5 * e), W.unit(s * e - f * 0.7), (24 * big, 8, 62 * big), B)
            w.plate(c + (f * 92 + s * 40 * e + up * 2) * big, s, up, (9, 9, 9), C)
        w.part = "spout"
        if k % 2 == 0:
            for h in range(4):
                hoop(w, c + (f * 70 + up * (72 + 24 * h)) * big, up, f, 6 + 5 * h, 6, 21, 5, (A, W.BLUE), tilt=-0.35)
        w.part = "band"                                           # a rope round the middle
        hoop(w, c + f * 27 * big, f, up, 65 * big, 14, 13, 9, (C,))
        w.part = "rope"
        q = math.atan2(c @ S, c @ F)
        o = F * math.cos(q * 0.9) + S * math.sin(q * 0.9)
        p0 = G(0, HY + 6, 0) + o * 285 * edge_(q * 0.9)
        p1 = c + (f * 24 + up * 66) * big
        for i in range(12):
            a0, a1 = i / 12, (i + 1) / 12
            sag = lambda v: -46 * 4 * v * (1 - v) * 0.6
            stick(w, p0 + (p1 - p0) * a0 + UP * sag(a0), p0 + (p1 - p0) * a1 + UP * sag(a1), 8, 8, C if i % 2 else W.BLUE)
        w.part = "knot"
        hoop(w, p0 + UP * 6, W.unit(np.cross(UP, o)), UP, 14, 7, 14, 8, (C, A))


def sea(w):
    """and here is where it was"""
    w.part = "stump"
    t = -2.2
    for h in range(3):
        for j in range(12):
            q = math.tau * (j + 0.5 * (h % 2)) / 12
            p, d, f, s = at_(t + 0.25 * math.cos(q) * (1 - 0.18 * h), 118 * math.sin(q) * (1 - 0.18 * h), 24 + 24 * h)
            w.plate(p, W.unit(d + f * math.cos(q) + s * math.sin(q)), W.unit(-f * math.sin(q) + s * math.cos(q)), (33, 13, 55), C if h == 2 else B)
    w.part = "post"
    p, d, f, s = at_(t, 0, 20)
    for h in range(5):
        hoop(w, p + d * (20 + 29 * h), d, f, 15, 7, 28, 8, (C, W.BLUE), off=0.5 * (h % 2))
    for i in range(6):
        a = math.tau * i / 6
        w.plate(p + d * (128 - 12 * i) + (f * math.cos(a) + s * math.sin(a)) * (26 + 3 * i), d, W.unit(-f * math.sin(a) + s * math.cos(a)), (9, 9, 27), A)

    def clear(d, x, z):
        return d @ UP > 0.35 or abs(math.atan2(d @ F, d @ UP) + 2.2) < 0.35 and abs(z) < 170

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        c = d * (rise(d) + 6)
        w.part = "berg"                                           # it had got quite a long way north
        r = 26 + 17 * math.sin(3 * k)
        for h in range(4):
            hoop(w, c + d * (12 + 26 * h) + f * 4 * h, d, f, r * (1.25 - 0.27 * h) + 6, 7 if h < 2 else 5, 28, 10, (W.BLUE, A, W.BLUE), tilt=0.3 + 0.1 * h, off=0.3 * h)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        c = swell(d)
        return ("water", (W.BLUE if (i + h) % 2 else A) if c > 14 else (C if c < -13 else B if c < 2 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(2 * lat + q)) < 0.12 else (B if int((lat + 2) * 5) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    village(w)
    island(w)
    whales(w)
    sea(w)
    core(w)
    air.fill(w, "palm", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "goat", "islander", "goal", "church", "window", "house", "roof", "palm", "knot", "band", "rope", "spout", "fluke", "whale", "grass", "rock", "root", "drip", "post", "stump", "berg", "water", "core", "core")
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
    "whole": look(F * 1010 - S * 420 + UP * 860, UP * 560 + F * 160, 104, UP),
    "village": look(G(236, HY + 170, 190), G(-90, HY + 30, 0), 104, UP),
    "under": look(G(-240, 90, -190), G(120, HY - 90, 60), 108, UP),
    "ropes": look(G(307, HY + 106, -24), at_(1.12, 0, 20)[0], 104, UP),
    "whales": look(at_(1.78, -9, 130)[0], G(60, HY, 0), 106, at_(1.3)[1]),
    "far": look(-F * 900 + S * 560 + UP * 860, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Skyislands", "cytoplasm": ("Tideline", "streams"), "sky": "Frost"}
FLORA = [
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Charge", 4), ("Chimaera", "Space", 4), ("Eunice", "Time", 4), ("SandDollar", "Mass", 4), ("BlanketOctopus", "Space", 4))]
HIVES = []
