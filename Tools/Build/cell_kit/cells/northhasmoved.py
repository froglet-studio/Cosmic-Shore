"""North is moving house, and all of its things are out on the snow.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "northhasmoved"
SEED = 4687
NAME = "Mind the Pole, It Is Coming Down the Stairs"
DESCRIPTION = "It moves a little every year and this time it has decided to do it properly. The pole is in two bits and goes on the roof of the van. The compasses have all come out to see where it is going. There are the lights to take down and they have been up so long that nobody can find the end. A bear is sitting in the armchair and will not get off. They have found eleven explorers behind the wardrobe. It is only going along to Canada. South has sent a card. Somebody has to stay until the geese have been told. Fly down the lane between the furniture, up over the van, and round the hole where the pole was."
ORIGIN = {
    "maker": "itself, it has been thinking about it",
    "today": "one pole, in two bits, and a van",
    "needs": "somebody to stay until the geese have been told",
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
    return R + 12 + 12 * math.sin(4 * (d @ X)) * math.cos(5 * (d @ Z)) - 40 * smooth(0.985, 0.997, d @ UP)


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def hole(w):
    """it was here for ever such a long time"""
    for h in range(3):
        w.part = "rim"
        hoop(w, UP * (R + 6 + 14 * h), UP, F, 62 + 9 * h, 14, 15, 13, (A, W.BLUE), tilt=0.5)
    for k in range(9):                                            # and everybody has come to have a look
        a = math.tau * k / 9 + 0.35
        if math.cos(a) > 0.8:
            continue
        d = W.unit(UP + (F * math.cos(a) + S * math.sin(a)) * 0.27)
        w.part = "explorer"
        person(w, d * (rise(d) + 3), W.unit(d - (F * math.cos(a) + S * math.sin(a)) * 0.2), turned(d, UP), (C, B, A)[k % 3], (W.BLUE, C, B)[k % 3], (0.4, 0.4), 1.0)


def pole(w, c, v, u, n, k0):
    for i in range(n):
        w.part = "pole"
        hoop(w, c + v * (27 * i), v, u, 19, 8, 25, 9, (C,) if (i + k0) % 2 else (W.BLUE,), tilt=0)


def van(w):
    t0 = 1.42
    p, d, f, s = put_(t0, 0)
    w.part = "van"
    for i in range(6):
        for h in range(3):
            for e in (-1, 1):
                w.plate(p + f * (47 * i - 117) + s * 74 * e + d * (54 + 46 * h), s, f, (43, 10, 44), B if (i + h) % 5 else W.BLUE)
        for j in (-1, 0, 1):
            w.plate(p + f * (47 * i - 117) + s * 48 * j + d * 32, d, f, (45, 9, 44), W.BLUE)
            w.plate(p + f * (47 * i - 117) + s * 48 * j + d * 178, d, f, (45, 9, 44), B if (i + j) % 4 else W.BLUE)
    for j in (-1, 0, 1):
        for h in range(3):
            w.plate(p + f * 148 + s * 48 * j + d * (54 + 46 * h), f, s, (43, 10, 45), C if h < 2 else A)
    w.part = "ramp"
    for i in range(3):
        v = W.unit(-f - d * 0.32)
        w.plate(p - f * 146 + d * 28 + v * (20 + 36 * i), W.unit(d - f * 0.32), v, (110, 7, 33), C if i % 2 else W.BLUE)
    w.part = "wheel"
    for i in (-84, 84):
        for e in (-1, 1):
            hoop(w, p + f * i + s * 84 * e + d * 24, s, f, 26, 9, 18, 17, (A,), tilt=0)
    pole(w, p + d * 206 - f * 130 - s * 30, f, d, 11, 0)          # in two bits, on the roof
    pole(w, p + d * 206 - f * 150 + s * 30, f, d, 10, 1)
    w.part = "knob"
    for h in (-1, 0, 1):
        hoop(w, p + d * 206 + f * (186 + 20 * h) - s * 30, f, d, 32 - 9 * abs(h), 8, 19, 9, (C,), tilt=0.6 * h)


def lane(w):
    """mind the wardrobe"""
    q, d, f, s = put_(0.5, -118)                                  # the armchair, and who is in it
    n = W.unit(s - f * 0.3)
    m = np.cross(d, n)
    w.part = "chair"
    w.plate(q + d * 26, d, n, (92, 30, 78), C)
    w.plate(q + d * 78 - n * 44, W.unit(n + d * 0.2), d, (92, 20, 96), C)
    for e in (-1, 1):
        w.plate(q + d * 46 + m * 56 * e, m, n, (62, 18, 80), C)
    w.part = "bear"
    for h, r in ((0, 36), (1, 41), (2, 33)):
        hoop(w, q + d * (62 + 32 * h) + n * 6, d, n, r, 9, 31, 12, (W.BLUE,), tilt=0.3 * (h - 1))
    w.plate(q + d * 160 + n * 12, n, d, (46, 42, 40), W.BLUE)
    w.plate(q + d * 152 + n * 44, n, d, (22, 24, 20), W.BLUE)
    w.plate(q + d * 158 + n * 58, n, d, (11, 6, 9), C)
    for e in (-1, 1):
        w.plate(q + d * 188 + m * 18 * e, n, d, (14, 10, 14), W.BLUE)
        w.plate(q + d * 88 + n * 42 + m * 36 * e, m, W.unit(n - d * 0.3), (18, 18, 42), W.BLUE)
    q, d, f, s = put_(0.56, 150)                                  # eleven explorers, behind this
    n = -s
    w.part = "wardrobe"
    for g in (-1, 1):
        for h in range(4):
            w.plate(q + f * 33 * g + d * (30 + 48 * h) + n * 30, n, d, (62, 9, 45), B)
            w.plate(q + f * 68 * g + d * (30 + 48 * h), f, d, (52, 9, 45), B)
        w.plate(q + f * 9 * g + d * 100 + n * 38, n, d, (6, 7, 20), C)
        w.plate(q + f * 33 * g + d * 208, d, f, (74, 11, 64), C)
    w.part = "explorer"
    for k in range(11):
        c, d2, f2, s2 = put_(0.44 + 0.055 * (k % 6), 196 + 40 * (k // 6))
        person(w, c + d2 * 3, d2, f2 if k % 2 else -s2, (C, A, W.BLUE)[k % 3], (A, W.BLUE, C)[k % 3], (0.5, 1.4), 0.8)
    q, d, f, s = put_(0.84, -132)                                 # and the bed, and it is still made
    w.part = "bed"
    for i in range(3):
        for j in range(2):
            w.plate(q + s * (46 * i - 46) + f * (44 * j - 22) + d * 34, d, s, (41, 20, 43), (A, C)[(i + j) % 2])
    for e in (-1, 1):
        w.plate(q + s * 76 * e + d * (54 if e < 0 else 40), s, f, (84 if e < 0 else 56, 10, 92), W.BLUE)
    w.plate(q - s * 52 + d * 50, d, f, (30, 11, 66), W.BLUE)
    q, d, f, s = put_(0.9, 122)                                   # a stove, for what good it did
    w.part = "stove"
    hoop(w, q + d * 42, d, f, 34, 9, 66, 9, (B, B, W.BLUE), tilt=0)
    w.plate(q + d * 80, d, f, (72, 8, 72), C)
    for h in range(4):
        w.plate(q + d * (102 + 37 * h), f, d, (17, 17, 34), W.BLUE)
    w.part = "crate"
    for k in range(26):
        t, z = 0.36 + 0.034 * k, (-1) ** k * (78 + 11 * (k % 4))
        if (k % 2 and 0.36 < t < 0.68) or (k % 2 == 0 and (t < 0.68 or t > 0.78)):
            z = z * 0.9 + 0 if t > 1.0 else z
            if t < 1.0:
                continue
        c, d, f, s = put_(t, z)
        for h in range(1 + k % 3):
            w.plate(c + d * (20 + 35 * h), d, W.unit(f + s * 0.3 * math.sin(k + h)), (36, 32, 36), (C, B, A)[(k + h) % 3])


def lights(w):
    """nobody can find the end"""
    for r in range(3):
        n = 30
        for i in range(n):
            q0, q1 = i / n, (i + 1) / n
            g = lambda q: at_(-0.35 - 1.5 * q, (150 - 150 * r) + 52 * math.sin(7 * q + r), 190 + 90 * math.sin(math.pi * q) - 170 * smooth(0.8, 1.0, q))
            a, b = g(q0)[0], g(q1)[0]
            v = b - a
            d = g(q0)[1]
            L = float(np.linalg.norm(v))
            v = W.unit(v)
            w.part = "light"
            for h in range(3):
                w.plate((a + b) / 2 + d * 42 * h, W.unit(np.cross(v, d)), d, (L * 0.86, 6, 39), (A, A, B)[h] if r != 1 else (A, W.BLUE, C)[h])
    w.part = "explorer"
    for k in range(10):
        c, d, f, s = put_(-1.92 - 0.05 * (k % 3), 170 - 38 * k)
        person(w, c + d * 3, d, f, (C, B, W.BLUE)[k % 3], (B, C, A)[k % 3], (2.6, 2.6), 1.1)


def compasses(w):
    """they have all come out to see where it is going"""
    van_ = at_(1.42, 0, 60)[0]
    for k in range(40):
        t, z = 0.95 + 0.105 * (k % 14), (-1) ** k * (215 + 52 * (k // 14) + 9 * math.sin(k))
        c, d, f, s = put_(t, z)
        n = W.unit(d + turned(d, van_ - c) * 0.55)
        w.part = "compass"
        hoop(w, c + d * 34, n, f, 27, 9, 17, 9, (C,), tilt=0)
        w.plate(c + d * 30, n, turned(n, f), (39, 6, 39), W.BLUE)
        w.part = "needle"
        v = turned(n, van_ - c)
        w.plate(c + d * 34 + n * 9 + v * 11, n, v, (8, 5, 20), C)
        w.plate(c + d * 34 + n * 9 - v * 11, n, v, (8, 5, 20), A)


def geese(w):
    w.part = "goose"
    for k in range(17):
        j = (k + 1) // 2 * (1 if k % 2 else -1)
        p, d, f, s = at_(2.35 + 0.062 * abs(j), 34 * j, 200)
        f = -f                                                    # the other way, nobody has told them
        w.plate(p, d, f, (15, 14, 38), W.BLUE)
        w.plate(p + f * 30 + d * 5, d, f, (7, 7, 24), B)
        for e in (-1, 1):
            w.plate(p + s * 23 * e + d * 7 * (-1) ** k, W.unit(d + s * e * 0.4 * (-1) ** k), s, (17, 5, 32), W.BLUE if k % 2 else A)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return (abs(z) < 250 and -0.3 < t < 1.75) or (abs(z) < 340 and 0.85 < t < 2.4) or d @ UP > 0.86 or (abs(z) < 230 and -2.1 < t < -1.8)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if d @ UP > 0.1:
            w.part = "ice"
            for h in range(3):
                hoop(w, c + d * (14 + 26 * h), d, f, 38 - 12 * h, 6, 28, 12, (A, W.BLUE) if k % 2 else (W.BLUE,), tilt=0.5)
        elif k % 3 == 0:
            hs(w, c + d * 3, d, f, (B, W.BLUE, B)[k // 3 % 3], (C, B, C)[k // 3 % 3], 1, 0.95)
        else:
            w.part = "tree"
            for h, r in ((0, 26), (1, 20), (2, 12)):
                hoop(w, c + d * (32 + 24 * h), d, f, r, 7, 27, 8, (B, B, W.BLUE), tilt=0.6)
            w.plate(c + d * 12, f, d, (10, 10, 22), C)
    spread(w, 140, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if d @ UP > 0.9925:
            return None
        if abs(z) < 38 and 0 < t < 1.3 or abs(abs(z) - 40) < 9 and 1.5 < t < 3:
            return ("track", B, False, 0)
        if d @ UP > 0.05:
            return ("snow", W.BLUE if (i // 2 + h) % 3 else A, (i + h) % 3 == 0, 0)
        return ("land", (C, B, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat) < 0.16 else ((A if lat > 0 else B) if int(q * 8 / math.pi) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hole(w)
    van(w)
    lane(w)
    compasses(w)
    geese(w)
    lights(w)
    rest(w)
    core(w)
    air.fill(w, "sledge", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="tent")
    land.first(w, "needle", "knob", "explorer", "goose", "compass", "bear", "chair", "wardrobe", "stove", "bed", "crate", "pole", "ramp", "wheel", "van", "rim", "light", "window", "door", "house", "roof", "ice", "tree", "track", "snow", "land", "core", "core")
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
    "whole": look(UP * 900 + F * 560 + S * 260, UP * 260 + F * 200, 104, UP),
    "lane": look(at_(0.22, 0, 96)[0], at_(1.0, 0, 50)[0], 106, at_(0.6)[1]),
    "van": look(at_(0.98, -40, 190)[0], at_(1.45, 0, 130)[0], 104, at_(1.2)[1]),
    "hole": look(at_(-0.42, 60, 180)[0], at_(0.12, 0, 0)[0], 106, UP),
    "lights": look(at_(-0.42, 75, 250)[0], at_(-1.2, 75, 290)[0], 108, at_(-0.8)[1]),
    "compasses": look(at_(2.1, 160, 150)[0], at_(1.4, 180, 50)[0], 106, at_(1.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Itisthatway", "cytoplasm": ("Pinewood", "even"), "sky": "Hornsforeverything"}
FLORA = [
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("YetiCrab", "Mass", 4), ("Greyhound", "Space", 4), ("Megaloceros", "Charge", 2), ("Corgi", "Time", 4), ("Dachshund", "Time", 4))]
HIVES = []
