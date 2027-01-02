"""A waterfall that is a pair of curtains, and what is behind them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lakecurtains"
SEED = 4812
NAME = "Is Anybody In Yet"
DESCRIPTION = "The waterfall is a pair of curtains. There is a man each side with a rope. Behind it there is a stage, and everybody on it is ready, and one tree is being sick. Is anybody in yet, they say. There are two ducks and a fisherman."
ORIGIN = {
    "maker": "the manager, a river and two men with a rope",
    "today": "a waterfall that opens in the middle",
    "needs": "one more duck",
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


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


WIDE = 372
TALL = 520


def fall(w):
    """drawn back a bit at the bottom, so that they can look"""
    rows = 13
    for e in (-1, 1):
        for h in range(rows):
            z = TALL * (h + 0.5) / rows - 38
            q = z / TALL
            inner = 14 + 170 * (1 - smooth(0.05, 0.95, q)) ** 1.5
            cols = 8
            for j in range(cols):
                y = inner + (WIDE - inner) * (j + 0.5) / cols
                wide = (WIDE - inner) / cols
                ph = 5.4 * (j + 0.5) / cols * math.pi / 2
                x = 28 * math.sin(ph * 2) - 0.0005 * y * y
                slope = 28 * math.cos(ph * 2) * 2 * 5.4 * math.pi / 2 / (WIDE - inner)
                lean = -(inner - 14) * 0.004 * (1 - (j + 0.5) / cols) * e
                w.part = "curtain"
                w.plate(P(x, y * e, z), W.unit(F - S * slope * e), W.unit(UP + S * lean), (wide * math.sqrt(1 + slope * slope) * 0.97, 13, TALL / rows * 0.97), A if (j + 2 * h) % 5 else W.BLUE)
        for j in range(6):                                        # where it lands
            for m in range(2):
                y = 170 + 38 * j
                w.part = "foam"
                hoop(w, P(46 + 26 * m, y * e, -26 - 0.0011 * y * y + 60 - 24 * m), S, UP, 21 - 5 * m, 7, 32, 9, (W.BLUE, A), tilt=0)
        for h in range(3):                                        # tied back
            w.part = "rope"
            w.plate(P(42, (236 + 40 * h) * e, 122 + 5 * h), F, S, (17, 13, 39), C)
        for h in range(12):                                       # the rocks that it hangs between
            z = -70 + 52 * h
            rr = 74 - 9 * math.sin(1.7 * h + e)
            w.part = "cliff"
            hoop(w, P(-22, 452 * e, z), UP, F, rr, 10, 50, 15, (B, B, W.BLUE, B) if h % 2 else (B,), tilt=0.05 * (-1) ** h, off=h % 2)
        w.part = "cliff"
        w.plate(P(-22, 452 * e, 536), UP, F, (112, 14, 112), A)
        w.part = "folk"                                           # with the rope
        person(w, P(112, 398 * e, -92), W.unit(UP * R + S * 398 * e), W.unit(-F * 0.3 + S * 0.9 * e), C, B, (1.7, 2.3), 1.5)
        for h in range(11):
            w.part = "rope"
            w.plate(P(100 - 4 * h, (362 - 1.5 * h) * e, 74 + 44 * h), F, UP, (9, 9, 42), C)
    for j in range(18):                                           # the lake on top, with a frill
        y = 47 * (j - 8.5)
        for i in range(3):
            w.part = "lake"
            w.plate(P(-44 * i - 6, y, TALL - 26 + 6 * i), W.unit(UP + F * (0.35 if i == 0 else 0)), S, (43, 12, 45), A if (i + j) % 4 else W.BLUE)
        w.part = "frill"
        for m in range(2):
            w.plate(P(47, y + 11 * (2 * m - 1), TALL - 54 - 9 * m), F, UP, (20, 11, 52 - 12 * m), C)
    for j in range(9):                                            # and a bridge for the man who does the thunder
        y = 47 * (j - 4) * 2
        w.part = "folk"
        if j % 2 == 0:
            person(w, P(-92, y * 0.8, TALL - 4), UP, F, (B, W.BLUE, C)[j % 3], C if j % 3 != 2 else B, (2.7, 1.5), 0.8)


def stage(w):
    for i in range(6):
        for j in range(-4, 5):
            x, y = -76 - 44 * i, 46 * j
            w.part = "boards"
            w.plate(P(x, y, 32), UP, F, (43, 11, 42), C if (i + j) % 2 else W.BLUE)
    for j in range(-4, 5):
        w.part = "boards"
        w.plate(P(-52, 46 * j, 8), F, UP, (43, 10, 44), B)
        w.part = "light"
        w.plate(P(-40, 46 * j, 40), W.unit(F - UP * 0.4), S, (18, 8, 24), C)
    for j in range(-6, 7):                                        # hills, painted
        for h in range(7 + round(2 * math.sin(1.1 * j))):
            w.part = "scene"
            w.plate(P(-352, 48 * j, 20 + 44 * h), F, UP, (46, 11, 42), (B if h < 3 + math.sin(j) else (A if h < 6 else W.BLUE)))
    for i in range(10):                                           # a sun, on a string
        a = math.tau * i / 10
        w.part = "sun"
        w.plate(P(-318, 90 + 42 * math.cos(a), 306 + 42 * math.sin(a)), F, UP * math.sin(a) + S * math.cos(a), (24, 10, 44), C)
    w.plate(P(-314, 90, 306), F, UP, (42, 10, 42), C)
    for h in range(4):
        w.plate(P(-318, 90, 382 + 40 * h), F, UP, (6, 6, 38), W.BLUE)
    cast = ((-130, -150, A, C, (2.7, 0.6), 1.5), (-150, 0, C, B, (2.4, 2.4), 1.7), (-120, 132, B, W.BLUE, (0.6, 1.4), 1.4), (-236, -72, W.BLUE, A, (0.5, 0.5), 1.3))
    for x, y, a, b, arms, k in cast:
        w.part = "folk"
        person(w, P(x, y, 39), UP, W.unit(F - S * y * 0.002), a, b, arms, k)
    for k, (x, y) in enumerate(((-252, 62), (-200, 172), (-262, -178))):      # trees, one of them not at all well
        lean = 0.62 if k == 1 else 0.0
        u = W.unit(UP + F * lean)
        for h in range(2):
            w.part = "trunk"
            w.plate(P(x, y, 58 + 38 * h) + F * lean * 22 * h, F, u, (24, 20, 38), C)
        for h, r in ((0, 46), (1, 36), (2, 21)):
            w.part = "tree"
            hoop(w, P(x, y, 104) + u * (18 + 34 * h), u, S, r, 9 - 2 * h, 36, 11, (B, B, W.BLUE), tilt=0.5)
        for e in (-1, 1):
            w.part = "face"
            w.plate(P(x, y + 9 * e, 88) + F * (14 + lean * 24), F, u, (8, 7, 11), W.BLUE)


def house(w):
    """two ducks and a fisherman"""
    for i in range(6):
        for j in range(-4, 5):
            t = 0.42 + 0.145 * i
            c, d, f, s = at_(t, 56 * j, 0)
            w.part = "seat"
            w.plate(c + d * 24, W.unit(d - f * 0.1), f, (44, 10, 36), C if j % 2 else B)
            w.plate(c + d * 48 + f * 21, W.unit(f + d * 0.2), d, (44, 10, 46), C if j % 2 else B)
    for t, y in ((0.42, -28), (0.42, 28)):
        c, d, f, s = at_(t + 0.0, y, 34)
        g = -f
        w.part = "duck"
        for k, (x, r) in enumerate(((-18, 13), (0, 20), (18, 15))):
            hoop(w, c + d * 28 + g * x, g, d, r, 7, 17, 8, (A, W.BLUE) if k == 1 else (A,), tilt=0)
        hoop(w, c + d * 58 + g * 22, d, g, 13, 6, 25, 7, (B, B, W.BLUE), tilt=0)
        w.plate(c + d * 60 + g * 42, d, g, (15, 7, 20), C)
    c, d, f, s = at_(0.71, 112, 28)
    w.part = "folk"
    person(w, c, d, -f, B, C, (0.6, 1.7), 1.2)
    for m in range(4):
        w.part = "rod"
        w.plate(c + d * (112 + 22 * m) - f * (28 + 26 * m), s, W.unit(d * 0.7 - f), (7, 7, 33), W.BLUE)
    for e in (-1, 1):                                             # the manager is looking through the crack
        pass
    w.part = "folk"
    person(w, P(20, 20, -4), UP, F, B, B, (0.3, 2.2), 1.15)


def rest(w):
    fall(w)
    stage(w)
    house(w)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        return d @ UP > 0.30 and t > -1.2 and (t < 0 or abs(y) < 330) or 0 < t < 1.5 and abs(y) < 330 or d @ UP > 0.5

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.3)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (C, W.BLUE)[k % 2], (B, C)[k % 2], 1 + k % 2, 1.05, A)
        elif k % 3 == 1:                                          # more rock
            for h, r in ((0, 58), (1, 47), (2, 30)):
                w.part = "cliff"
                hoop(w, c + d * (22 + 44 * h), d, f, r, max(6, round(math.tau * r / 42)), 43, 13, (B, B, W.BLUE), tilt=0.15, off=h % 2)
            w.plate(c + d * 134, d, f, (44, 12, 44), B)
        else:
            for h, r in ((0, 36), (1, 28), (2, 17)):
                w.part = "tree"
                hoop(w, c + d * (44 + 32 * h), d, f, r, 8 - h, 34, 10, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 14, f, d, (12, 12, 28), C)
    spread(w, 160, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        if 0 < t < 0.36 and abs(y) < 480 or t >= 0.36 and 330 < abs(y) < 445:       # the river goes round the outside
            return ("river", A if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (C if d @ UP < 0.3 else B) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int(q * 7) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "shell", "washing", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="drop")
    land.first(w, "face", "duck", "rod", "folk", "rope", "light", "sun", "seat", "trunk", "tree", "frill", "foam", "curtain", "boards", "scene", "lake", "cliff", "window", "door", "house", "roof", "river", "land", "core", "core")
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
    "whole": look(P(930, 260, 480), P(0, 0, 200), 104, UP),
    "front": look(P(560, 0, 170), P(0, 0, 190), 108, UP),
    "behind": look(P(-300, 0, 230), P(200, 0, 110), 112, UP),
    "stage": look(P(-50, -132, 160), P(-250, 60, 110), 110, UP),
    "top": look(P(-330, 360, 760), P(60, 0, 400), 106, UP),
    "seats": look(at_(1.22, -170, 170)[0], P(0, 0, 170), 108, at_(0.7)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Dryingweather", "cytoplasm": ("Puddle", "layers"), "sky": "Vigil"}
FLORA = [
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Salvinia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Matamata", "Mass", 4), ("Mudskipper", "Charge", 4), ("Gerris", "Time", 4), ("Heron", "Space", 4), ("Betta", "Space", 4))]
HIVES = []
