"""A cellar where storms are kept in jars, with the lids tied on.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thatoneisfromscotland"
SEED = 4607
NAME = "Do Not Shake the One from Scotland"
DESCRIPTION = "They are all labelled. The little ones on the top are only draughts, and the row of blue ones is hail, and there is a gale from 1703 in the corner with a chain round it and a brick on the top. If you hold one up to the light you can see it going round, with a very small ship. One of the lids has not been done up. It is always rather windy at that end and nobody will say who it was. Fly down between the shelves and into the one with the lid off."
ORIGIN = {
    "maker": "a widow with a very steady hand",
    "today": "a cellar, and a hundred and forty jars",
    "needs": "some better string",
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


def rise(d):
    return table(d, 520, 0.7)


LONG = 430
AISLE = 118
SHELF = ((16, 1.0), (170, 0.86), (298, 0.68))                     # how high, and how big the jars are there


def storm(w, c, k, n, hue):
    """what is in it"""
    P = lambda x, y, z: c + (F * x + UP * y + S * z) * k
    w.part = "storm"
    kind = n % 5
    if kind in (0, 3):                                            # one that goes round
        for i in range(16):
            t = i / 16
            q = math.tau * 2.6 * t + n
            r = 5 + 23 * t
            o = F * math.cos(q) + S * math.sin(q)
            w.plate(P(r * math.cos(q), 14 + 66 * t, r * math.sin(q)), W.unit(o - UP * 0.4), np.cross(UP, o), (10 * k, 4 * k, 15 * k), hue if i % 3 else W.BLUE)
        if kind == 3:                                             # with a very small ship
            w.part = "ship"
            for e in (-1, 1):
                w.plate(P(0, 91, 6 * e), W.unit(S * e - UP * 0.5), F, (10 * k, 4 * k, 30 * k), C)
            w.plate(P(0, 106, 0), F, UP, (22 * k, 4 * k, 20 * k), W.BLUE)
    elif kind == 1:                                               # hail
        for i in range(13):
            q = 2.4 * i
            r = 27 * math.sqrt(((i * 0.618) % 1))
            w.plate(P(r * math.cos(q), 12 + 6 * i, r * math.sin(q)), W.unit(F + UP * math.sin(i)), W.unit(S + UP * math.cos(i) * 0.1), (8 * k, 8 * k, 8 * k), W.BLUE if i % 2 else A)
    elif kind == 2:                                               # thunder, and the other thing
        for h in range(2):
            hoop(w, P(0, 72 + 12 * h, 0), UP, F, (25 - 7 * h) * k, 7, 14 * k, 5 * k, (B, W.BLUE), tilt=0.4)
        a = P(3, 64, 0)
        for x, y in ((-12, 46), (4, 42), (-10, 14)):
            b = P(x, y, 0)
            stick(w, a, b, 7 * k, 5 * k, C)
            a = b
    else:                                                         # only a draught
        for i in range(5):
            w.plate(P(5 * math.sin(2 * i), 18 + 15 * i, 0), UP, W.unit(F + S * math.sin(i)), (5 * k, 4 * k, 38 * k), A if i % 2 else W.BLUE)


def jar(w, c, k, n, lid=True):
    w.part = "glass"
    for y, r in ((3, 36), (96, 36), (112, 25)):
        hoop(w, c + UP * y * k, UP, F, r * k, 9, 6 * k, 5 * k, (W.BLUE, A) if n % 2 else (W.BLUE,))
    for j in range(5):
        q = math.tau * (j + 0.3) / 5
        o = F * math.cos(q) + S * math.sin(q)
        w.plate(c + o * 37 * k + UP * 49 * k, o, UP, (5 * k, 4 * k, 82 * k), W.BLUE)
    if lid:
        w.part = "lid"
        w.plate(c + UP * 122 * k, UP, F, (44 * k, 9 * k, 44 * k), (C, B, A)[n % 3])
        hoop(w, c + UP * 113 * k, UP, F, 31 * k, 6, 6 * k, 4 * k, (C,))


def shelves(w):
    n = 0
    for e in (-1, 1):
        for fl, (y, k) in enumerate(SHELF):
            m = (7, 8, 10)[fl]
            for i in range(m):
                x = -LONG + 54 + (2 * LONG - 108) * i / (m - 1)
                n += 1
                if e > 0 and fl == 0 and i == m - 1:
                    continue                                      # 1703 has a corner to itself
                jar(w, G(x, y + 8, e * (AISLE + 52)), k, n)
                storm(w, G(x, y + 8, e * (AISLE + 52)), k, n * 3 + fl, (C, A, B)[(n + fl) % 3])
                w.part = "label"
                w.plate(G(x, y + 46 * k, e * (AISLE + 52 - 45 * k)), S, F, (17 * k, 4, 30 * k), W.BLUE)
            if fl:
                w.part = "shelf"
                for i in range(9):
                    for g in (-1, 1):
                        w.plate(G(-LONG + 48 + 96 * i, y - 9, e * (AISLE + 52 + 23 * g)), UP, F, (43, 11, 93), B if (i + g) % 3 else W.BLUE)
        w.part = "post"
        for i in range(10):
            for h in range(8):
                w.plate(G(-LONG + 96 * i - 0, 26 + 46 * h, e * (AISLE - 4)), F, UP, (10, 10, 44), C if h % 3 else W.BLUE)
        w.part = "brick"                                          # it is a cellar
        for i in range(15):
            for h in range(8):
                w.plate(G(-LONG + 30 + 62 * i - 31 * (h % 2) + 15, 24 + 47 * h, e * (AISLE + 118)), S, F, (43, 13, 58), (B, B, C, B, B)[(i * 2 + h) % 5])


def vault(w):
    w.part = "arch"
    for i in range(10):
        x = -LONG + 96 * i
        for j in range(13):
            a = math.pi * (j + 0.5) / 13
            r = AISLE + 118
            w.plate(G(x, 398 + 105 * math.sin(a), -r * math.cos(a)), F, W.unit(S * r * math.sin(a) + UP * 105 * math.cos(a)), (17, 21, math.pi * (r + 105) / 2 / 13 * 1.02), C if j % 4 else W.BLUE)
    w.part = "brick"
    for i in range(9):
        for j in range(9):
            a = math.pi * (j + 0.5) / 9
            if (i * 5 + j * 3) % 7 == 0:
                continue
            r = AISLE + 118
            w.plate(G(-LONG + 48 + 96 * i, 410 + 105 * math.sin(a), -r * math.cos(a)), W.unit(UP * r * math.sin(a) - S * 105 * math.cos(a)), F, (52, 9, 74), B)


def loose(w):
    """this is the one that was not done up"""
    c = G(LONG - 10, 14, 0)
    jar(w, c, 1.9, 2, False)
    w.part = "lid"
    hoop(w, c - F * 122 + UP * 34 + S * 74, W.unit(F + UP * 0.5), S, 36, 11, 15, 30, (C, W.BLUE), tilt=9)
    w.part = "gale"
    n = 92
    for i in range(n):                                            # and it goes up, and back along the roof
        t = i / n
        q = math.tau * 7.5 * t
        x = -470 * smooth(0.35, 1.0, t)
        y = 40 + 330 * smooth(0, 0.45, t)
        r = 18 + 62 * smooth(0, 0.35, t) + 12 * math.sin(9 * t)
        a = W.unit(UP * (1 - smooth(0.3, 0.5, t)) - F * smooth(0.3, 0.5, t) + F * 1e-3)
        p, v = S, np.cross(a, S)
        o = p * math.cos(q) + v * math.sin(q)
        w.plate(c + F * x + UP * y + o * r, W.unit(o + a * 0.4), np.cross(a, o), (17, 5, 34), (A, W.BLUE, A, C)[i % 4])
    w.part = "paper"                                              # it has got all of the labels
    for i in range(34):
        g = (43758.5 * math.sin(12.99 * i)) % 1
        q = 2.4 * i
        w.plate(G(LONG - 60 - 700 * ((i * 0.618) % 1), 70 + 300 * g, 84 * math.sin(q)), W.unit(UP + F * math.sin(3 * i) + S * math.cos(5 * i)), W.unit(F * math.cos(q) + S * math.sin(q) + UP * 0.3), (17, 4, 24), W.BLUE if i % 3 else A)
    c = G(LONG - 60, 20, AISLE + 46)                              # and the one from 1703
    jar(w, c, 1.35, 5)
    storm(w, c, 1.35, 3, B)
    w.part = "chain"
    for h in range(2):
        for j in range(16):
            q = math.tau * j / 16
            o = F * math.cos(q) + S * math.sin(q)
            w.plate(c + o * 57 + UP * (46 + 46 * h + 7 * math.sin(q)), o if j % 2 else UP, np.cross(UP, o), (13, 7, 20), C)
    w.plate(c + UP * 187, UP, F, (42, 26, 62), C)
    w.part = "keeper"
    person(w, G(-70, 12, 34), UP, F, B, C, (1.0, 2.7), 0.95)
    person(w, G(238, 12, -50), W.unit(UP + F * 0.35), F, A, C, (1.6, 1.4), 0.95)
    w.part = "lantern"
    for i in range(5):
        c = G(-LONG + 96 + 180 * i, 380, 0)
        for h in range(2):
            w.plate(c + UP * (24 + 32 * h), F, UP, (5, 5, 30), W.BLUE)
        hoop(w, c, UP, F, 13, 6, 25, 6, (C,))


def above(w):
    """and up there it is a very nice day"""
    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            home(w, d, f, (B, C, W.BLUE)[k // 3 % 3], (C, A, C)[k // 3 % 3], 1.1, 1 + k % 2, C if k // 3 % 3 != 1 else A)
            return
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 24), (1, 32), (2, 20)):
            hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("floor", (B, W.BLUE, C)[(i + 2 * h) % 3], (i + h) % 3 == 0, 0)
        return ("land", (C, A, W.BLUE, B)[(i // 2 + h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A if int(q * 2) % 2 else C, 0) if abs(math.sin(4 * lat + 1.5 * q)) < 0.25 else (B if int((lat + 2) * 4) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    loose(w)
    shelves(w)
    vault(w)
    above(w)
    core(w)
    land.first(w, "chain", "lantern", "keeper", "ship", "storm", "lid", "label", "paper", "shelf", "glass", "gale", "post", "arch", "brick", "window", "house", "roof", "tree", "floor", "land", "core", "core")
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
    "whole": look(F * 960 + S * 260 + UP * 720, UP * 600, 104, UP),
    "aisle": look(G(-400, 210, -20), G(260, 190, 10), 104, UP),
    "loose": look(G(170, 250, -20), G(430, 130, 10), 106, UP),
    "jars": look(G(-150, 200, 64), G(20, 180, -180), 104, UP),
    "back": look(G(330, 320, 40), G(-300, 200, 0), 106, UP),
    "far": look(-F * 960 - S * 360 + UP * 760, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Lightning", "cytoplasm": ("Candlelit", "clumps"), "sky": "Well"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owlfly", "Mass", 4), ("Colugo", "Time", 4), ("Enhydra", "Space", 4), ("Rhamphorhynchus", "Charge", 4), ("Microraptor", "Time", 4))]
HIVES = []
