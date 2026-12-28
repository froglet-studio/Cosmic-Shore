"""the seaside has been brought indoors for the winter
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "seasideindoors"
SEED = 4771
NAME = "It Is in the Way of the Piano"
DESCRIPTION = "They have brought the seaside in for the winter. It is in the front room, because it would not go up the stairs. The pier goes out through the hall. There is sand in the sofa, and the tide comes in at tea time as far as the rug, and everybody lifts up their feet."
ORIGIN = {
    "maker": "a family, who could not bear to leave it out",
    "today": "the seaside, and a front room",
    "needs": "everybody to lift up their feet",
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


LONG, HALF, HIGH_ = 1.18, 330, 400


def rise(d):
    return R + 12


def walls(w):
    n = 25
    for e in (-1, 1):
        for i in range(n):
            t = -LONG + 2 * LONG * (i + 0.5) / n
            for h in range(9):
                z = 22 + 45 * h
                if e > 0 and i % 6 in (2, 3) and 3 <= h <= 6:     # windows, and it is dark out
                    continue
                c, d, f, s = at_(t, HALF * e, z)
                w.part = "wall"
                w.plate(c, s, d, (2 * LONG / n * (R + 12 + z) * 0.96, 13, 43), (W.BLUE if h == 7 else B) if (i + h) % 5 else W.BLUE)
    for j in range(-7, 8):                                        # one end, with the hall door in it
        for h in range(9):
            if abs(j) < 3 and h < 6:
                continue
            c, d, f, s = at_(-LONG, 46 * j, 22 + 45 * h)
            w.part = "wall"
            w.plate(c, f, d, (44.5 * (R + 34 + 45 * h) / R, 13, 43), B if (j + h) % 5 else W.BLUE)
    for h in range(6):
        for e in (-1, 1):
            c, d, f, s = at_(-LONG + 0.02, 124 * e, 22 + 45 * h)
            w.part = "frame"
            w.plate(c, s, d, (34, 17, 43), C)
    for j in range(-2, 3):
        c, d, f, s = at_(-LONG + 0.02, 48 * j, 282)
        w.part = "frame"
        w.plate(c, d, s, (34, 15, 46), C)
    for i in range(3):                                            # the light, and gulls round it
        c, d, f, s = at_(0.08, 0, 392 - 24 * i)
        w.part = "lamp"
        hoop(w, c, d, f, (22, 45, 66)[i], (6, 10, 14)[i], 28, 11, (C, C, W.BLUE), tilt=0.7)
    for k in range(9):
        a = math.tau * k / 9
        c, d, f, s = at_(0.08 + 0.24 * math.cos(a), 128 * math.sin(a), 300 + 26 * math.sin(2 * a))
        g = W.unit(-f * math.sin(a) + s * math.cos(a))
        x = np.cross(d, g)
        w.part = "gull"
        w.plate(c, d, g, (12, 11, 34), W.BLUE)
        for e in (-1, 1):
            w.plate(c + x * 24 * e + d * 7, W.unit(d - x * 0.5 * e), x, (15, 6, 36), W.BLUE if k % 2 else A)


def furniture(w):
    c, d, f, s = at_(0.62, -196, 0)                               # the sofa, with everybody on it
    g = s
    x = np.cross(d, g)
    for i in range(6):
        q = 62 * (i - 2.5)
        w.part = "sofa"
        w.plate(c + x * q + d * 34, d, g, (60, 30, 88), C)
        for h in range(2):
            w.plate(c + x * q - g * 50 + d * (62 + 46 * h), g, d, (60, 24, 44), C if h else W.BLUE)
    for e in (-1, 1):
        w.plate(c + x * 200 * e + d * 52, x, g, (72, 24, 98), C)
    for i in range(5):                                            # their feet are up
        p = c + x * (68 * (i - 2)) + d * 51
        hue = (A, B, W.BLUE, A, B)[i]
        w.part = "folk"
        for h in range(2):
            w.plate(p + d * (15 + 25 * h) - g * 22, g, d, (34 - 5 * h, 21, 24), hue)
        w.plate(p + d * 68 - g * 22, d, g, (22, 23, 23), W.BLUE if hue != W.BLUE else B)
        for e in (-1, 1):
            w.plate(p + d * 12 + g * 18 + x * 9 * e, W.unit(d + g * 0.1), W.unit(g + d * 0.35), (12, 12, 52), B if hue != B else A)
            w.plate(p + d * 28 + g * 46 + x * 9 * e, g, d, (13, 10, 22), hue)
    c, d, f, s = at_(0.05, 268, 0)                                # the piano
    g = -s
    x = np.cross(d, g)
    for i in range(5):
        for h in range(4):
            w.part = "piano"
            w.plate(c + x * 40 * (i - 2) + d * (22 + 41 * h), g, d, (39, 34, 40), A if (i + h) % 4 else W.BLUE)
        w.plate(c + x * 40 * (i - 2) + d * 82 + g * 38, d, g, (39, 11, 40), A)
    for i in range(20):
        w.part = "key"
        w.plate(c + x * (9.6 * (i - 9.5)) + d * 91 + g * 40, d, g, (8, 7, 32), W.BLUE if i % 3 else B)
    c, d, f, s = at_(-0.62, 292, 0)                               # the fire
    g = -s
    x = np.cross(d, g)
    for h in range(4):
        for i in range(-3, 4):
            if abs(i) < 2 and h < 3:
                continue
            w.part = "piano"
            w.plate(c + x * 40 * i + d * (22 + 42 * h), g, d, (39, 30, 41), C if (i + h) % 3 else W.BLUE)
    for i in range(7):
        w.part = "key"
        w.plate(c + x * 15 * (i - 3) + d * (24 + 9 * (i % 3)) + g * 10, g, W.unit(d + x * 0.2 * (i - 3)), (12, 9, 40 + 12 * (i % 2)), C if i % 2 else B)
    for i in range(3):
        w.part = "gull"
        w.plate(c + x * 70 * (i - 1) + d * 202, g, d, (34, 13, 44), (A, W.BLUE, B)[i])


def seaside(w):
    n = 13                                                        # the pier goes out through the hall
    for i in range(n):
        t = 0.30 - 0.135 * i
        for j in range(3):
            c, d, f, s = at_(t, 36 * (j - 1), 76)
            w.part = "pier"
            w.plate(c, d, f, (35, 11, 0.135 * (R + 88) * 0.94), W.BLUE if (i + j) % 3 else C)
        for e in (-1, 1):
            c, d, f, s = at_(t, 50 * e, 0)
            w.part = "leg"
            w.plate(c + d * 34, f, d, (10, 10, 64), C)
            w.plate(c + d * 106, s, f, (7, 7, 0.135 * (R + 100) * 0.9), A)
            w.plate(c + d * 94, f, d, (7, 7, 22), A)
    c, d, f, s = at_(-1.38, 0, 82)                                # with a thing on the end
    for h, r in ((0, 54), (1, 54), (2, 40), (3, 20)):
        w.part = "dome"
        hoop(w, c + d * (22 + 38 * h), d, f, r, (10, 10, 8, 6)[h], 38, 12, ((A, W.BLUE), (A,), (C,), (C,))[h], tilt=(0, 0, 0.6, 0.8)[h])
    for k, (t, y) in enumerate(((0.44, 130), (0.26, 178), (0.62, 40), (0.86, 110), (0.92, 230), (0.34, -80))):    # deck chairs
        c, d, f, s = at_(t, y, 0)
        g = W.unit(-f)
        for i in range(4):
            q = i / 3
            w.part = "deckchair"
            w.plate(c + g * (24 - 52 * q) + d * (18 + 46 * q * q + 4), W.unit(d + g * (0.1 + 0.9 * q)), W.unit(-g + d * (0.2 + 1.3 * q)), (36, 7, 22), (C, B, C, B)[i] if k % 2 else (A, W.BLUE, A, W.BLUE)[i])
        if k % 2 == 0:
            w.part = "brolly"
            hoop(w, c + s * 40 + d * 118, d, f, 34, 8, 40, 9, ((C, W.BLUE), (B, W.BLUE), (A, C))[k // 2], tilt=0.7)
            w.part = "leg"
            w.plate(c + s * 40 + d * 58, f, d, (6, 6, 112), W.BLUE)
    for k, (t, y) in enumerate(((0.74, 180), (0.50, 228))):       # castles
        c, d, f, s = at_(t, y, 0)
        for i in range(4):
            a = math.tau * (i + 0.5) / 4
            q = c + (f * math.cos(a) + s * math.sin(a)) * 27
            for h in range(2):
                w.part = "castle"
                hoop(w, q + d * (12 + 20 * h), d, f, 12, 6, 20, 7, (C, C, W.BLUE), tilt=0)
        w.part = "castle"
        w.plate(c + d * 56, f, d, (4, 4, 44), W.BLUE)
        w.plate(c + d * 72 + s * 11, f, s, (13, 5, 18), B)
    for k in range(3):                                            # the donkeys
        c, d, f, s = at_(0.02 - 0.17 * k, -150 - 30 * (k % 2), 0)
        g = W.unit(-f)
        w.part = "donkey"
        hoop(w, c + d * 47, g, d, 17, 7, 60, 10, (B, B, W.BLUE), tilt=0)
        w.plate(c + d * 73 + g * 37, W.unit(g - d * 0.5), W.unit(d + g * 0.5), (17, 17, 40), B)
        w.plate(c + d * 92 + g * 57, W.unit(d - g * 0.3), W.unit(g - d * 0.4), (15, 17, 32), B)
        for e in (-1, 1):
            w.plate(c + d * 114 + g * 42 + s * 7 * e, g, W.unit(d + s * 0.3 * e), (7, 6, 28), W.BLUE)
            for i in (-1, 1):
                w.plate(c + d * 16 + g * 20 * i + s * 9 * e, g, d, (8, 8, 32), B)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -1.6 < t < 1.28 and abs(y) < 400

    def put(k, d, x, z):                                          # where it is the winter
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k // 2 % 3], (A, C, C)[k // 2 % 3], 1 + k % 3, 0.95, C)
        else:
            for h, r in ((0, 29), (1, 21), (2, 13)):
                w.part = "tree"
                hoop(w, c + d * (35 + 27 * h), d, f, r, 7 - h, 29, 9, (A, A, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if -1.75 < t < LONG and abs(y) < (HALF if t > -LONG else 190):
            shore = 0.16 + 0.05 * math.sin(y / 60)
            if t < shore - 0.07:
                return ("sea", A if (i + h) % 4 else W.BLUE, False, 0)
            if t < shore:
                return ("foam", W.BLUE, False, 0)
            if abs(t - 0.92) < 0.2 and abs(y) < 150:
                return ("rug", B if (i + h) % 2 else W.BLUE, False, 0)
            return ("sand", C if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", ((B if d @ UP < -0.2 else W.BLUE) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 62, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(4 * q)) > 0.5 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    furniture(w)
    seaside(w)
    walls(w)
    rest(w)
    core(w)
    air.fill(w, "crab", "flags", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "key", "folk", "leg", "castle", "gull", "donkey", "deckchair", "brolly", "pier", "lamp", "dome", "piano", "sofa", "frame", "wall", "window", "door", "house", "roof", "tree", "foam", "rug", "sand", "sea", "land", "core", "core")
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
    "whole": look(F * 760 + UP * 1010 + S * 120, UP * 380, 106, UP),
    "room": look(at_(1.10, 60, 300)[0], at_(-0.3, 0, 80)[0], 108, at_(0.5)[1]),
    "sofa": look(at_(0.40, 170, 210)[0], at_(0.64, -190, 60)[0], 108, at_(0.6)[1]),
    "pier": look(at_(-0.10, -70, 240)[0], at_(-1.2, 0, 110)[0], 108, at_(-0.5)[1]),
    "piano": look(at_(0.30, -130, 200)[0], at_(-0.05, 268, 100)[0], 108, at_(0.1)[1]),
    "hall": look(at_(-1.72, 60, 200)[0], at_(-0.7, 0, 130)[0], 108, at_(-1.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Lace", "cytoplasm": ("Seafront", "layers"), "sky": "Hearth"}
FLORA = [
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Penguin", "Time", 5), ("Skua", "Space", 4), ("Remora", "Charge", 4), ("SandDollar", "Mass", 4), ("Cyanea", "Mass", 4))]
HIVES = []
