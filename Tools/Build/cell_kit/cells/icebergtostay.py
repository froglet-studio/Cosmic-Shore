"""an iceberg that has come to stay and is melting on the furniture
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "icebergtostay"
SEED = 4780
NAME = "Do Not Sit It by the Fire"
DESCRIPTION = "An iceberg has come to stay for the week. They have given it the good chair. It said that it was not a bit warm and it is up to its ankles already. There are forty buckets. The penguin has gone up to lie in the bath. Only the top of it takes tea, and the rest is in the cellar."
ORIGIN = {
    "maker": "an iceberg, on its holidays",
    "today": "the good chair, and forty buckets",
    "needs": "nobody to put a log on",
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


FLOOR = 226


def rise(d):
    return R + 12


def P(x, y, z):
    return UP * (R + 14 + z) + F * x + S * y


def berg(w):
    """only the top of it takes tea"""
    n = 7
    for i, (z, r) in enumerate(((22, 132), (62, 178), (102, 196), (142, 184), (182, 150))):
        w.part = "berg"
        for j in range(12):
            a = math.tau * (j + 0.5 * (i % 2)) / 12
            o = F * math.cos(a) + S * math.sin(a)
            rr = r * (1 + 0.10 * math.sin(3 * a + i))
            nn = W.unit(o + UP * (0.45 * (i - 2) + 0.25 * math.sin(5 * a + 2 * i)))
            w.plate(P(-90, 0, z) + o * rr, nn, W.unit(np.cross(nn, np.cross(UP, o))), (math.tau * rr / 12 * 0.94, 17, 46), A if (i * 2 + j) % 5 else W.BLUE)
    for i, (z, r) in enumerate(((18, 88), (58, 96), (98, 88), (138, 74), (178, 56), (216, 36), (250, 15))):
        w.part = "berg"
        m = max(4, 9 - i)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            o = F * math.cos(a) + S * math.sin(a)
            nn = W.unit(o + UP * (0.18 + 0.12 * i + 0.16 * math.sin(4 * a + i)))
            w.plate(P(-90, 0, FLOOR + 74 + z) + o * r, nn, W.unit(np.cross(nn, np.cross(UP, o))), (math.tau * r / m * 0.96, 16, 43), A if (i * 2 + j) % 6 else W.BLUE)
    for e in (-1, 1):
        c = P(-90, 0, FLOOR + 74)
        w.part = "eye"
        w.plate(c + F * 95 + S * 27 * e + UP * 134, W.unit(F + UP * 0.3), UP, (29, 12, 33), W.BLUE)
        w.plate(c + F * 104 + S * 26 * e + UP * 129, W.unit(F + UP * 0.3), UP, (13, 11, 15), B)
    w.plate(c + F * 104 + UP * 97, F, S, (9, 12, 36), B)
    for k in range(9):                                            # not a bit warm
        w.part = "drip"
        a = 0.9 * k - 0.6
        w.plate(P(-90, 0, FLOOR + 130 + 17 * k) + (F * math.cos(a) + S * math.sin(a)) * (112 - 5 * k), F, UP, (9, 9, 19), W.BLUE)
    for e in (-1, 1):                                             # a cup and a saucer
        v = W.unit(F * 0.8 + S * 0.35 * e - UP * 0.1)
        for i in range(3):
            w.part = "arm"
            w.plate(P(-24, 86 * e, FLOOR + 158) + v * (16 + 34 * i), W.unit(np.cross(v, S)), v, (25 - 3 * i, 23 - 3 * i, 32), A)
    q = P(66, 126, FLOOR + 152)
    w.part = "cup"
    hoop(w, q + UP * 20, UP, F, 26, 9, 32, 9, (C, W.BLUE), tilt=-0.2)
    hoop(w, q, UP, F, 34, 10, 20, 7, (C,), tilt=1.3)


def chair(w):
    """the good one"""
    c = P(-90, 0, FLOOR)
    for i in range(-2, 3):
        for h in range(5):
            w.part = "chair"
            w.plate(c - F * 128 + S * 49 * i + UP * (28 + 48 * h + (10 if abs(i) < 2 and h == 4 else 0)), F, UP, (47, 34, 46), C if (i + h) % 4 else W.BLUE)
        for m in range(4):
            w.plate(c + F * (-82 + 48 * m) + S * 49 * i + UP * 42, UP, F, (47, 38, 46), C if (i + m) % 3 else W.BLUE)
    for e in (-1, 1):
        for m in range(4):
            for h in range(3):
                w.plate(c + F * (-82 + 48 * m) + S * 146 * e + UP * (28 + 44 * h), S, UP, (46, 38, 42), C if (m + h) % 4 else W.BLUE)


def house(w):
    N = 14
    for i in range(-6, 6):                                        # the floor, with a hole that they had to make
        for j in range(-7, 8):
            x, y = 46 * (i + 0.5), 46 * j
            if math.hypot(x + 90, y) < 60:
                continue
            w.part = "floor"
            w.plate(P(x, y, FLOOR - 8), UP, F, (44, 14, 44), (B if (i + j) % 2 else W.BLUE) if math.hypot((x - 90) / 130, y / 210) < 1 else (C if (i * 3 + j) % 4 else W.BLUE))
    for j in range(-7, 8):                                        # the back wall
        for h in range(14):
            z = 24 + 46 * h
            up = h >= 5
            if h > 9 and abs(j) > 6:
                continue
            if up and abs(abs(j) - 4) < 1.5 and h in (7, 8):
                continue
            w.part = "wall"
            w.plate(P(-292, 46 * j, z), F, UP, (45, 13, 45), (B if up else W.BLUE if (j + h) % 2 else B) if (j * 3 + h) % 6 else W.BLUE)
    for e in (-1, 1):                                             # and the sides
        for i in range(-6, 6):
            for h in range(12):
                z = 24 + 46 * h
                up = h >= 5
                if e > 0 and 2 <= i <= 4 and up and h < 9:
                    continue
                if h * 0.8 > 11 - max(0, i):
                    continue
                w.part = "wall"
                w.plate(P(46 * (i + 0.5), 346 * e, z), S, UP, (45, 13, 45), (B if up else W.BLUE if (i + h) % 2 else B) if (i * 3 + h) % 6 else W.BLUE)
    for i in (-1, 1):                                             # the fire, and it has been told
        for h in range(4):
            w.part = "hearth"
            w.plate(P(60 + 66 * i, -318, FLOOR + 24 + 44 * h), S, UP, (42, 34, 42), W.BLUE if (h + i) % 2 else C)
    for i in range(-2, 3):
        w.part = "hearth"
        w.plate(P(60 + 42 * i, -314, FLOOR + 198), UP, F, (62, 17, 40), C)
    for i in range(7):
        w.part = "flame"
        w.plate(P(60 + 14 * (i - 3), -312, FLOOR + 28 + 11 * (i % 3)), S, W.unit(UP + F * 0.15 * (i - 3)), (12, 10, 44 + 13 * (i % 2)), C if i % 2 else A)
    for k in range(40):                                           # buckets
        a = 2.39996 * k
        r = 34 * math.sqrt(k + 6)
        x, y = 36 + r * math.cos(a) * 0.8, r * math.sin(a) * 1.05
        if x < -110 or x > 250 or abs(y) > 310 or x < 122 and abs(y) < 176 or y < -262 and abs(x - 60) < 110:
            continue
        c = P(x, y, FLOOR)
        w.part = "bucket"
        hoop(w, c + UP * 16, UP, F, 14, 6, 29, 7, ((A, W.BLUE), (C, W.BLUE), (B, W.BLUE))[k % 3], tilt=-0.2)
        w.plate(c + UP * 24, UP, F, (17, 5, 17), A)
    q = P(-226, 190, FLOOR + 322)                                 # the penguin, in the bath, upstairs
    for i in range(-2, 3):
        for e in (-1, 1):
            w.part = "bath"
            w.plate(q + S * 41 * i + F * 42 * e + UP * 26, W.unit(F * e - UP * 0.3), S, (46, 11, 40), W.BLUE if i % 2 else A)
        w.plate(q + S * 41 * i, UP, S, (74, 11, 40), A)
    for e in (-1, 1):
        w.plate(q + S * 108 * e + UP * 26, W.unit(S * e - UP * 0.3), F, (46, 11, 70), A)
    for i in range(-3, 4):
        w.part = "floor"
        for m in range(2):
            w.plate(P(-260 + 46 * m, 190 + 46 * i * 0.98, FLOOR + 302), UP, F, (44, 12, 44), C)
    w.part = "penguin"
    hoop(w, q + S * 46 + UP * 44, UP, F, 24, 8, 54, 11, (B, B, W.BLUE), tilt=0.2)
    hoop(w, q + S * 46 + UP * 88, UP, F, 17, 7, 27, 10, (B,), tilt=0.3)
    w.plate(q + S * 46 + UP * 86 + F * 24, UP, F, (9, 8, 23), C)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(q + S * (46 + 8 * e) + UP * 94 + F * 19, F, UP, (7, 8, 8), W.BLUE)
    for x, y, g, hue in ((170, -120, -F, A), (196, 60, -F, C)):   # the family
        w.part = "folk"
        person(w, P(x, y, FLOOR), UP, W.unit(g + S * 0.2), hue, B, (0.7, 1.4), 1.35)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.70

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (B, W.BLUE, C)[k // 2 % 3], (C, C, A)[k // 2 % 3], 1 + k % 3, 0.95, A)
        else:
            for h in range(3):
                w.part = "tree"
                hoop(w, c + d * (58 + 27 * h), d, f, (24, 33, 21)[h], (6, 8, 6)[h], 27, 12, (A, A, W.BLUE), tilt=0.2 * (h - 1))
            w.plate(c + d * 23, f, d, (12, 12, 44), C)
    spread(w, 184, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.72:
            return ("puddle", A if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", ((C if d @ UP < -0.3 else B) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(math.sin(3 * q + lat)) < 0.4 else ((A if lat > 0 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    berg(w)
    chair(w)
    house(w)
    rest(w)
    core(w)
    air.fill(w, "chair", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "eye", "drip", "cup", "arm", "berg", "chair", "flame", "folk", "penguin", "bath", "bucket", "hearth", "floor", "wall", "window", "door", "house", "roof", "tree", "puddle", "land", "core", "core")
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
    "whole": look(F * 960 + UP * 830 + S * 260, UP * 680, 106, UP),
    "room": look(P(430, -120, FLOOR + 230), P(-60, 20, FLOOR + 130), 108, UP),
    "cellar": look(P(330, 90, 130), P(-90, 0, 110), 108, UP),
    "deep": look(P(40, -290, 120), P(-120, 40, 110), 112, UP),
    "bath": look(P(90, 120, FLOOR + 440), P(-226, 190, FLOOR + 370), 106, UP),
    "fire": look(P(150, 210, FLOOR + 190), P(30, -240, FLOOR + 90), 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Crazing", "cytoplasm": ("Kitchen", "streams"), "sky": "Leadlight"}
FLORA = [
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Saiga", "Mass", 4), ("Smilodon", "Time", 2), ("Waxwing", "Space", 3), ("Megaloceros", "Charge", 2), ("MuskOx", "Mass", 2))]
HIVES = []
