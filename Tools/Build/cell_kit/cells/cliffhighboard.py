"""A cliff on a diving board with its toes over the edge
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cliffhighboard"
SEED = 4901
NAME = "It Is Much Higher From Up Here"
DESCRIPTION = "A cliff is standing at the end of the board with its toes over the edge. All of the sea has moved back a bit. The other cliffs are counting to three again."
ORIGIN = {
    "maker": "a cliff, that only came to watch",
    "today": "a board, with some spring in it",
    "needs": "somebody to say three",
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



def tube(w, pts, r, hue, part, tile=36):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        n = max(1, round(L / 42))
        for m in range(n):
            w.part = part
            hoop(w, a + v * L * (m + 0.5) / n, v, S if abs(v @ S) < 0.9 else F, r, max(6, round(math.tau * r / tile)), L / n * 0.96, 13, hue if m % 2 else hue[:1], tilt=0, off=m % 2)


def puff(w, c, u, f, r, hue, part, seed=0, tile=0.62, n=13, alt=W.BLUE):
    """a lump of cloud"""
    g = np.cross(u, f)
    for j in range(n):
        y = 1 - 2 * (j + 0.5) / n
        b = 2.39996 * j + seed
        q = math.sqrt(1 - y * y)
        o = u * y + f * q * math.cos(b) + g * q * math.sin(b)
        w.part = part
        w.plate(c + o * r, o, turned(o, u + f * 0.4), (r * tile, 12, r * tile), hue if j % 5 else alt)


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def low(x, y):
    return math.sqrt(max(1.0, R * R - x * x - y * y)) - R


def rise(d):
    a = math.acos(max(-1.0, min(1.0, float(d @ W.unit(UP * 1.0 + F * 0.28)))))
    return R + 12 + 74 * math.exp(-((a - 0.92) / 0.13) ** 2)      # the sea has moved back a bit


def cliff(w, c, u, f, wide, deep, tall, hues, mouth, arms=0.0):
    """a cliff: courses of rock, grass on the top of it, and an expression"""
    s = np.cross(u, f)
    n = max(3, round(tall / 46))
    a, b = max(2, round(wide / 44)), max(2, round(deep / 44))
    for h in range(n):
        k = 1.0 + 0.10 * math.sin(2.1 * h)
        q = c + u * tall * (h + 0.5) / n
        hue = hues[h % len(hues)]
        for e in (-1, 1):
            for i in range(a):
                w.part = "rock"
                w.plate(q + f * e * deep * 0.5 * k + s * wide * k * ((i + 0.5) / a - 0.5), f, u, (wide * k / a * 0.96, 17, tall / n * 0.95), hue if (i + h) % 5 else W.BLUE)
            for i in range(b):
                w.part = "rock"
                w.plate(q + s * e * wide * 0.5 * k + f * deep * k * ((i + 0.5) / b - 0.5), s, u, (deep * k / b * 0.8, 17, tall / n * 0.95), hue)
    for i in range(a + 1):
        for j in range(b + 1):
            w.part = "grass"
            w.plate(c + u * (tall + 12) + s * wide * 1.1 * (i / a - 0.5) + f * deep * 1.1 * (j / b - 0.5), W.unit(u + s * 0.3 * (i / a - 0.5) + f * 0.3 * (j / b - 0.5)), f, (wide * 1.1 / a * 0.9, 20, deep * 1.1 / b * 0.9), A)
    g = c + f * (deep * 0.5 + 26)
    for e in (-1, 1):
        w.part = "face"
        w.plate(g + u * tall * 0.78 + s * wide * 0.22 * e, f, u, (wide * 0.13, 11, wide * 0.19), W.BLUE)
        w.plate(g + f * 10 + u * tall * 0.755 + s * wide * 0.2 * e, f, u, (wide * 0.06, 8, wide * 0.08), B)
        w.plate(g + u * tall * 0.9 + s * wide * 0.23 * e, f, W.unit(s * e - u * (0.55 if arms else -0.2)), (8, 12, wide * 0.24), B)
    w.plate(g + u * tall * 0.56, f, s, (wide * (0.07 if not mouth else 0.26), 11, wide * 0.3), B)


def rest(w):
    for i in range(18):                                           # the board
        x = -420 + 34 * i
        z = 226 - 30 * smooth(-100, 190, x) ** 2
        for j in range(3):
            w.part = "board"
            w.plate(P(x, 44 * (j - 1), z), W.unit(UP + F * (0.18 * smooth(-60, 190, x))), F, (43, 15, 33), C if j != 1 or i % 2 else W.BLUE)
    c = P(140, 0, 212)                                            # and the cliff, that is at the end of it
    cliff(w, c, W.unit(UP - F * 0.05), F, 168, 124, 330, (C, C, B), 0, 1)
    for e in (-1, 1):                                             # with its toes over the edge
        for m in range(3):
            w.part = "toe"
            w.plate(P(214, 58 * e + 23 * (m - 1), 216), UP, F, (19, 22, 34), W.BLUE if m % 2 else C)
        tube(w, [c + UP * 200 + S * 98 * e, c + UP * 176 + S * 150 * e + F * 14, c + UP * 214 + S * 190 * e + F * 40], 15, (C, W.BLUE), "arm", 21)
    for e in (-1, 1):                                             # the tower and its ladder
        for g in (-1, 1):
            for h in range(9):
                z = low(-330 + 70 * g, 62 * e) + 26 + 48 * h
                if z > 214:
                    break
                w.part = "tower"
                w.plate(P(-330 + 70 * g, 62 * e, z), F, UP, (24, 24, 46), B if h % 4 else W.BLUE)
        for h in range(4):
            v = W.unit(F * 140 + UP * 90 * (-1) ** h)
            w.part = "tower"
            w.plate(P(-330, 66 * e, -40 + 70 * h), S, v, (11, 10, 128), W.BLUE)
    for h in range(12):
        z = low(-440, 0) + 16 + 30 * h
        if z < 250:
            w.part = "ladder"
            w.plate(P(-446, 0, z), F, S, (9, 9, 62), A)
            for e in (-1, 1):
                w.plate(P(-446, 37 * e, z), F, UP, (9, 9, 29), A)
    for i in range(3):                                            # the next ones are on it already
        w.part = "folk"
        cliff(w, P(-446 - 34, 0, low(-440, 0) + 44 + 84 * i), UP, F, 52, 40, 60, ((A, W.BLUE), (B, C), (A, B))[i], 0)
    u0 = W.unit(UP * 1.0 + F * 0.28)
    x0 = turned(u0, F)
    y0 = np.cross(u0, x0)
    for i in range(9):                                            # the others are counting to three again
        a = -1.25 + 2.5 * i / 8
        r = 0.66 + 0.03 * (i % 2)
        d = W.unit(u0 * math.cos(r) + (x0 * math.cos(a) + y0 * math.sin(a)) * math.sin(r))
        f = turned(d, c + UP * 100 - d * (R + 60))
        cliff(w, d * (rise(d) - 8), d, f, 84, 58, 118 + 22 * (i * 5 % 3), ((A, W.BLUE), (B, B, W.BLUE), (A, B))[i % 3], 1)
        q = d * (rise(d) + 200)
        w.part = "count"
        for m in range((i % 3) + 1):
            w.plate(q + np.cross(d, f) * 19 * (m - (i % 3) / 2), f, d, (9, 9, 38), C)
    for i in range(46):                                           # the edge of the sea is watching from here
        a = math.tau * i / 46
        r = 0.84
        d = W.unit(u0 * math.cos(r) + (x0 * math.cos(a) + y0 * math.sin(a)) * math.sin(r))
        f = turned(d, u0)
        s = np.cross(d, f)
        for m in range(5):
            b = 0.25 + 0.5 * m
            q = d * (R + 34) - f * 74 + d * 66 * math.sin(b * 0.9) + f * 66 * (1 - math.cos(b * 0.9))
            w.part = "wave"
            w.plate(q, W.unit(d * math.cos(b) + f * math.sin(b)), s, (31, 11, 54), A if m < 4 else W.BLUE)
    d = at_(-0.1, 330, 0)[1]                                      # the pool attendant
    f = turned(d, c - d * R)
    s = np.cross(d, f)
    for e in (-1, 1):
        for g in (-1, 1):
            for h in range(4):
                w.part = "chair"
                w.plate(d * (R + 32 + 38 * h) + s * e * (44 - 6 * h) + f * g * (40 - 6 * h), s, d, (11, 11, 37), C)
    w.part = "chair"
    w.plate(d * (R + 184), d, f, (62, 10, 62), C)
    w.plate(d * (R + 216) - f * 34, f, d, (62, 10, 54), C)
    puff(w, d * (R + 226), d, f, 27, W.BLUE, "gull", 3, 0.9, 16, W.BLUE)
    w.part = "gull"
    w.plate(d * (R + 262) + f * 14, d, f, (22, 20, 24), W.BLUE)
    w.plate(d * (R + 260) + f * 37, d, f, (10, 8, 22), C)

    def clear(d1, x, z):
        return d1 @ u0 > 0.52 or d1 @ UP > 0.42

    def put(k, d1, x, z):                                         # the rest of the sea
        f = turned(d1, UP + S * 0.7 * math.sin(k))
        s = np.cross(d1, f)
        c1 = d1 * rise(d1)
        if k % 7 == 0:
            cliff(w, c1, d1, f, 74, 60, 92, ((B, W.BLUE), (C, C, B))[k // 7 % 2], 1)
            return
        for i in range(4):
            for m in range(2):
                a = 0.5 + 0.55 * m
                w.part = "swell"
                w.plate(c1 + s * 33 * (i - 1.5) + d1 * (12 + 24 * m) - f * (9 * m * m), W.unit(d1 * math.cos(a) + f * math.sin(a)), W.unit(f * math.cos(a) - d1 * math.sin(a)), (32, 9, 33), (A if k % 2 else W.BLUE) if m == 0 else (W.BLUE if i % 2 else B))
    spread(w, 104, clear, put)

    def paint(d1, i, h):
        a = math.acos(max(-1.0, min(1.0, float(d1 @ u0))))
        if a < 0.78:
            return ("land", (C if (i + h) % 3 else B) if (i * 7 + h * 3) % 6 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (A if math.sin(17 * a) > 0.05 else (B if (i + h) % 2 else C)), (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "shell", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="duck")
    land.first(w, "face", "toe", "gull", "count", "grass", "folk", "arm", "rock", "ladder", "board", "chair", "tower", "wave", "swell", "land", "core", "core")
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
    "whole": look(P(720, -640, 330), P(60, 0, 200), 108, UP),
    "edge": look(P(420, 150, 330), P(150, 0, 410), 108, UP),
    "along": look(P(-400, 60, 330), P(140, 0, 330), 104, UP),
    "below": look(P(330, -60, 30), P(170, 0, 330), 112, UP),
    "others": look(P(330, 0, 400), P(450, 0, -120), 112, UP),
    "side": look(P(-60, 620, 210), P(-60, 0, 170), 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Thistimeanet", "cytoplasm": ("Puddle", "streams"), "sky": "River"}
FLORA = [
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Puffer", "Time", 4), ("Octopus", "Space", 4), ("Lybia", "Mass", 4), ("Heterocentrotus", "Charge", 4), ("Euprymna", "Mass", 4))]
HIVES = []
