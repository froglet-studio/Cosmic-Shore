"""A thunderstorm that is only small and has got lost, being taken home by a policeman.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "aboutasbigasahand"
SEED = 4629
NAME = "It Will Not Say Where It Lives"
DESCRIPTION = "It is about as big as a kitchen. He found it outside the bakery, going round and round, and it had rained on some buns. It comes along if you talk to it. There is a string. Everybody comes out on the step to look, and it goes a bit dark, and does one very little flash, and they all say ah. It has done a hail on the doctor. Its mother is behind the hill, and she is the size of Wales, and she has not noticed yet. Fly down the street behind them, then over the hill to see her."
ORIGIN = {
    "maker": "a policeman, and a bit of string",
    "today": "one very small storm",
    "needs": "its mother to look round",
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
    t = math.atan2(d @ F, d @ UP)
    z = d @ S
    return R + 10 + 130 * math.exp(-((t - 1.35) / 0.34) ** 2) * smooth(0.95, 0.3, abs(z))


def bend(t):
    return 26 * math.sin(2.2 * t)


def puff(w, c, u, f, g, hues, k):
    s = np.cross(u, f)
    for a, b, r in ((0, 0, 1.0), (0.95, 0.25, 0.7), (-0.9, -0.3, 0.74), (0.2, -0.75, 0.6)):
        q = c + (f * a + s * b) * g
        for h in (-1, 0, 1):
            rr = g * r * (1 if h == 0 else 0.68)
            hoop(w, q + u * 0.58 * g * r * h, u, f, rr, max(6, int(math.tau * rr / 34)), 0.6 * g * r, 8 + g * 0.03, hues if h > -1 else (B, B, W.BLUE), tilt=0.72 * h, off=0.3 * k)


T0 = -0.12                                                        # as far as they have got


def storm(w):
    p, d, f, s = at_(T0, bend(T0), 0)
    c = d * (rise(d) + 3)
    w.part = "police"
    person(w, c, d, f, B, B, (0.5, 1.7), 1.35)
    for h in range(2):                                            # so that you know who he is
        hoop(w, c + d * (145 + 13 * h), d, f, 14 - 4 * h, 7, 14, 6, (B, C), tilt=0.4)
    g = c - f * 118 + d * 128
    hand = c + d * 72 - f * 26 + s * 17
    w.part = "string"
    for i in range(5):
        a, b = i / 5, (i + 1) / 5
        stick(w, hand + (g + f * 34 - hand) * a - d * 17 * math.sin(math.pi * a), hand + (g + f * 34 - hand) * b - d * 17 * math.sin(math.pi * b), 4, 4, C)
    w.part = "storm"
    puff(w, g, d, f, 33, (B, W.BLUE, B), 1)
    w.part = "bolt"                                               # one very little flash
    a = g - d * 24
    for x, y in ((-12, 20), (5, 26), (-10, 50)):
        b = g - d * (24 + y) + f * x
        stick(w, a, b, 6, 5, C)
        a = b
    w.part = "rain"
    for i in range(16):
        q = 2.4 * i
        r = 40 * math.sqrt((i + 0.5) / 16)
        w.plate(g - d * (38 + 60 * ((i * 0.618) % 1)) + (f * math.cos(q) + s * math.sin(q)) * r, f, d, (4, 4, 15), A if i % 3 else W.BLUE)
    w.part = "puddle"                                             # you can see which way they came
    for i in range(9):
        p, d, f, s = at_(T0 - 0.34 - 0.13 * i, bend(T0 - 0.34 - 0.13 * i) + 9 * math.sin(3 * i), 0)
        hoop(w, d * (rise(d) + 9), d, f, 17 - i, 7, 14, 5, (A, W.BLUE), tilt=9)


def street(w):
    n = 0
    for i in range(13):
        t = -1.42 + 0.19 * i
        for e in (-1, 1):
            p, d, f, s = at_(t, bend(t) + 142 * e, 0)
            c = d * (rise(d) + 2)
            n += 1
            hue, tile = (B, W.BLUE, C, A)[n % 4], (C, B, B, C)[n % 4]
            fl = 1 + (n * 5) % 3
            u = W.unit(d)
            g = -s * e
            shop = i == 4 and e > 0
            hs(w, c, u, g, hue if not shop else W.BLUE, tile, 2 if shop else fl, 0.98)
            w.part = "step"
            w.plate(c + g * 54 + d * 5, d, f, (20, 9, 42), W.BLUE)
            if shop:                                              # and it had rained on some buns
                for j in range(5):
                    w.plate(c + g * 62 + f * (17 * j - 34) + d * 60, W.unit(d + g * 0.6), g, (16, 5, 40), C if j % 2 else W.BLUE)
                w.part = "bun"
                for j in range(6):
                    hoop(w, c + g * 72 + f * (15 * j - 38) + d * 36, d, g, 5, 5, 9, 5, (C,), tilt=0.5)
                w.part = "step"
                w.plate(c + g * 72 + d * 26, d, f, (28, 7, 96), B)
            elif (n * 7) % 4:                                     # everybody comes out to look
                w.part = "looker"
                look_ = W.unit(at_(T0 - 0.2, bend(T0))[0] - c)
                look_ = W.unit(look_ - d * (look_ @ d))
                person(w, c + g * 76 + f * 13 * (-1) ** n, d, W.unit(look_ + g * 0.6), (A, C, B)[n % 3], (C, W.BLUE, A)[n % 3], (0.5, 2.4) if n % 2 else (1.0, 1.0), 0.86)
                if n % 3 == 0:
                    person(w, c + g * 84 - f * 24, d, W.unit(look_ + g * 0.6), (C, A)[n % 2], B, (2.2, 2.2), 0.55)
        if i % 3 == 1:
            w.part = "light"
            p, d, f, s = at_(t + 0.09, bend(t) + 78, 0)
            c = d * rise(d)
            for h in range(4):
                w.plate(c + d * (20 + 36 * h), f, d, (7, 7, 34), W.BLUE if h % 2 else C)
            hoop(w, c + d * 162, d, f, 11, 6, 22, 6, (C,), tilt=0.2)
    w.part = "doctor"                                             # it has done a hail on him
    p, d, f, s = at_(-0.62, bend(-0.62) + 20, 0)
    c = d * rise(d)
    person(w, c + d * 3, d, f, W.BLUE, B, (2.6, 2.6), 0.95)
    w.part = "hail"
    for i in range(20):
        q = 2.4 * i
        w.plate(c + d * (8 + (0 if i % 2 else 120)) + (f * math.cos(q) + s * math.sin(q)) * (22 + 3 * i), d, f, (8, 8, 8), W.BLUE if i % 3 else A)


def mother(w):
    """she has not noticed yet"""
    d = at_(2.25, 0)[1]
    f = at_(2.25, 0)[2]
    s = np.cross(d, f)
    c = d * 850
    w.part = "mother"
    puff(w, c, d, f, 176, (B, B, W.BLUE), 2)
    w.part = "bolt"
    for x0, z0 in ((-120, 60), (70, -90), (150, 70)):
        a = c - d * 110 + f * x0 + s * z0
        for x, y in ((-34, 60), (18, 74), (-28, 140), (6, 158), (-14, 230)):
            b = c - d * (110 + y) + f * (x0 + x) + s * z0
            stick(w, a, b, 19, 11, C)
            a = b
    w.part = "rain"
    for i in range(110):
        q = 2.4 * i
        r = 270 * math.sqrt((i + 0.5) / 110)
        w.plate(c - d * (130 + 190 * ((i * 0.618) % 1)) + (f * math.cos(q) + s * math.sin(q)) * r, f, W.unit(d + f * 0.15), (7, 6, 40), A if i % 3 else W.BLUE)


def rest(w):
    m = at_(2.25)[1]

    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return -1.65 < t < 1.0 and abs(z - bend(t)) < 205 or d @ m > 0.86

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        if k % 4 == 0:
            home(w, d, f, (W.BLUE, C, B)[k // 4 % 3], (C, B, C)[k // 4 % 3], 1.0, 1 + k % 3 % 2, C if k // 4 % 3 != 1 else A)
            return
        c = d * rise(d)
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 24), (1, 32), (2, 20)):
            hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        z = math.asin(max(-1.0, min(1.0, d @ S))) * R
        if -1.7 < t < 1.05 and abs(z - bend(t)) < 74:
            return ("road", W.BLUE if (i + h) % 3 else B, False, 0)
        return ("land", (A, C, A, W.BLUE, B)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(2 * q) * 0.5 - lat * 0.6 + 0.25 * (int(lat * 4 + 9) % 2)) < 0.12 else (B if int((lat + 2) * 4) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    storm(w)
    street(w)
    mother(w)
    rest(w)
    core(w)
    air.fill(w, "drop", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="lamp")
    land.first(w, "police", "string", "bolt", "storm", "bun", "looker", "doctor", "hail", "rain", "step", "light", "puddle", "window", "door", "house", "roof", "mother", "tree", "road", "land", "core", "core")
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
    "whole": look(S * 1000 + UP * 620 + F * 380, UP * 240 + F * 160, 104, UP),
    "street": look(at_(-1.0, bend(-1), 130)[0], at_(-0.1, 0, 110)[0], 106, at_(-0.55)[1]),
    "small": look(at_(0.2, 60, 130)[0], at_(T0 - 0.16, bend(T0), 110)[0], 104, at_(0)[1]),
    "mother": look(at_(1.2, 133, 199)[0], at_(2.25, 0, 330)[0], 108, at_(1.8)[1]),
    "under": look(at_(2.75, 60, 90)[0], at_(2.2, 0, 280)[0], 108, at_(2.5)[1]),
    "far": look(F * 900 - UP * 700 - S * 330, F * 300 - UP * 200, 104, -UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Telegraph", "cytoplasm": ("Puddle", "streams"), "sky": "Hewentthatway"}
FLORA = [
    {"species": "PampasGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecobius", "Time", 4), ("Manis", "Charge", 4), ("Tarsier", "Space", 4), ("Colugo", "Mass", 4), ("Nyctosaurus", "Charge", 4))]
HIVES = []
