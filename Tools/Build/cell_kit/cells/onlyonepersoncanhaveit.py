"""A fog that has set hard, being cut up into blocks and taken away on barrows.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlyonepersoncanhaveit"
SEED = 4626
NAME = "Mrs. Pike Is Still in There Somewhere"
DESCRIPTION = "It came down on Thursday and by Friday you could stand on it. So they are cutting it out, with saws, in blocks, and there are streets in it now, with corners. You find things. They have had a bus, and a dog with one foot up, and most of a wedding. The blocks go down to the river and they float off looking like nothing much. She was only posting a letter. If you put your ear on it you can hear her asking somebody the time. Fly along the streets that they have cut, and up through the hole where the church was."
ORIGIN = {
    "maker": "it came down on Thursday",
    "today": "a great many saws",
    "needs": "somebody to tell the bus",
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
    return table(d, 460, 1.1)


SZ = 58                                                           # they cut it up into these
NX, NY, NZ = 13, 7, 11


def place(i, k, j):
    return G((i - 6) * SZ, SZ * (k + 0.5) + 4, (j - 5) * SZ)


def full(i, k, j):
    """whether there is any of it there"""
    if not (0 <= i < NX and 0 <= j < NZ and 0 <= k < NY):
        return False
    x, z = (i - 6) / 6.6, (j - 5) / 5.6
    top = 7.2 * (1 - (x * x + z * z) * 0.62) + 0.7 * math.sin(2.3 * i + 1.7 * j)
    if k + 0.5 > top:
        return False
    if j == 5 and (k < 3 or i in (2, 3, 9)) or i == 6 and (k < 3) or i == 10 and j > 5 and k < 5:
        return False                                              # there are streets in it now
    if 5 <= i <= 7 and 4 <= j <= 6:
        return False                                              # that is where the church was
    if i < 3 and j < 4 and k > 0 or i == 0 and j < 6 or i > 10 and j < 3 and k > 1:
        return False                                              # and they have had all of this
    return (i * 7 + j * 3 + k * 5) % 23 != 0


def fog(w):
    w.part = "fog"
    for i in range(NX):
        for j in range(NZ):
            for k in range(NY):
                if not full(i, k, j):
                    continue
                c = place(i, k, j)
                for (a, b, g), n, v in (((1, 0, 0), F, UP), ((-1, 0, 0), -F, UP), ((0, 0, 1), S, UP), ((0, 0, -1), -S, UP), ((0, 1, 0), UP, F), ((0, -1, 0), -UP, F)):
                    if full(i + a, k + b, j + g) or b == -1 and k == 0:
                        continue
                    hue = W.BLUE if (i + 2 * j + 3 * k) % 4 == 0 else (A if b >= 0 else B)
                    w.plate(c + n * (SZ / 2 - 6), n, v, (SZ - 12, 8, SZ - 12), hue)


def found(w):
    """you find things"""
    w.part = "bus"                                                # half of it is still in there
    c = G(-SZ * 2.4, 6, SZ * 0.05)
    for x in range(4):
        for e in (-1, 1):
            w.plate(c + F * (34 * x - 51) + S * 22 * e + UP * 22, S, F, (28, 7, 32), C)
            w.plate(c + F * (34 * x - 51) + S * 22 * e + UP * 72, S, F, (24, 7, 32), C)
            w.plate(c + F * (34 * x - 51) + S * 22 * e + UP * 47, S, F, (19, 5, 25), W.BLUE)
            w.plate(c + F * (34 * x - 51) + S * 22 * e + UP * 95, S, F, (17, 5, 25), W.BLUE)
        w.plate(c + F * (34 * x - 51) + UP * 110, UP, F, (48, 7, 32), C)
    for y in (28, 78):
        w.plate(c + F * 70 + UP * y, F, S, (40, 7, 42), C if y > 40 else B)
    for x in (-36, 36):
        for e in (-1, 1):
            hoop(w, c + F * x + S * 27 * e + UP * 9, S, UP, 10, 8, 9, 5, (B,))
    w.part = "dog"                                                # with one foot up
    c = G(SZ * 2.3, 6, 8)
    w.plate(c + UP * 34, UP, F, (17, 19, 44), C)
    w.plate(c + UP * 52 + F * 27, UP, F, (15, 17, 23), C)
    w.plate(c + UP * 48 - F * 28, S, W.unit(UP - F * 0.5), (6, 6, 23), C)
    for x, z in ((-15, -7), (15, -7), (15, 7)):
        w.plate(c + F * x + S * z + UP * 12, F, UP, (6, 6, 24), W.BLUE)
    w.plate(c - F * 15 + S * 19 + UP * 28, UP, S, (6, 6, 20), W.BLUE)
    w.part = "wedding"                                            # most of one
    for i, (x, z, hue, hat) in enumerate(((0, 1.2, W.BLUE, W.BLUE), (0.0, 1.9, B, C), (-0.25, 2.8, C, A), (0.25, 3.5, A, C), (-0.2, 4.2, B, C))):
        person(w, G(SZ * (0 + x), 5, SZ * z), UP, W.unit(-S + F * 0.3 * (-1) ** i), hue, hat, (0.6, 2.4) if i % 2 else (1.4, 1.0), 0.88)
    w.part = "posting"                                            # and there is Mrs. Pike
    person(w, G(SZ * 4, 5, SZ * 2.1), UP, S, A, C, (1.6, 0.4), 0.95)
    c = G(SZ * 4, 0, SZ * 3)
    for h in range(3):
        hoop(w, c + UP * (18 + 27 * h), UP, F, 20, 8, 26, 8, (C,))
    hoop(w, c + UP * 88, UP, F, 17, 7, 11, 8, (B,), tilt=0.8)


def cutters(w):
    n = 0
    w.part = "cutter"
    for i, (x, z, g) in enumerate(((-6.6, -2.2, F), (-6.2, 0.6, F), (-3.6, -4.2, F), (-4.6, -1.2, S), (5.5, -4.0, -F), (7.5, -2.0, -F), (7.4, 2.2, -F), (3.1, -0.2, -F), (-1.6, 0.1, F), (0.1, -3.4, S), (4.0, 0.2, F), (0.2, 5.9, -S), (-3.0, 5.9, -S))):
        n += 1
        c = G(SZ * x, 5, SZ * z)
        person(w, c, W.unit(UP + g * 0.2), g, (C, B, C)[n % 3], (B, C, W.BLUE)[n % 3], (1.6, 1.9), 0.9)
        if i % 2 == 0:
            w.part = "saw"
            q = np.cross(UP, g)
            w.plate(c + g * 52 + UP * 62 + q * 8, q, W.unit(g - UP * 0.2), (19, 4, 50), W.BLUE)
            w.plate(c + g * 24 + UP * 68 + q * 8, q, UP, (12, 7, 22), C)
            w.part = "cutter"
    for i in range(9):                                            # the blocks go down to the river
        a = 0.62 + 0.105 * i
        p, d, f, s = at_(-a, -90 - 14 * i, 0)
        c = d * (rise(d) + 3)
        w.part = "barrow"
        g = -f
        hoop(w, c + g * 54 + d * 13, s, d, 13, 8, 11, 7, (C,))
        w.plate(c + g * 32 + d * 24, W.unit(d - g * 0.15), g, (42, 8, 46), C if i % 2 else B)
        for e in (-1, 1):
            w.plate(c + g * 2 + s * 17 * e + d * 38, s, W.unit(g - d * 0.2), (6, 6, 34), W.BLUE)
        w.part = "load"
        for n_, v in ((d, g), (s, d), (-s, d), (g, d), (-g, d)):
            w.plate(c + g * 34 + d * 56 + n_ * 21, n_, v, (38, 7, 38), A if n_ is d else W.BLUE)
        w.part = "cutter"
        person(w, c - g * 24, W.unit(d + g * 0.15), g, (A, C, B)[i % 3], (C, B, C)[i % 3], (1.2, 1.2), 0.85)


def outside(w):
    w.part = "load"                                               # and they float off looking like nothing much
    for i in range(12):
        p, d, f, s = at_(-1.75 - 0.05 * math.sin(3 * i), -420 + 76 * i, 0)
        c = d * (rise(d) + 14 + 5 * (i % 3))
        g = W.unit(f * math.cos(i) + s * math.sin(i))
        k = 1 - 0.05 * i
        for n_, v in ((d, g), (np.cross(d, g), d), (-np.cross(d, g), d), (g, d), (-g, d)):
            w.plate(c + n_ * 23 * k, W.unit(n_), v, (40 * k, 7, 40 * k), W.BLUE if i % 2 else A)

    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return d @ UP > 0.6 or -2.05 < t < -1.45 and abs(d @ S) < 0.93 or -1.5 < t < -0.5 and -300 < z < -40

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        if k % 2:
            home(w, d, f, (B, C, W.BLUE, B)[k // 2 % 4], (C, B, C, C)[k // 2 % 4], 1.1, 1 + k % 3 % 2, C if k // 2 % 4 != 1 else A)
            return
        c = d * rise(d)
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 24), (1, 32), (2, 20)):
            hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (B, B, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 160, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        if -1.98 < t < -1.52 and abs(d @ S) < 0.93:
            return ("river", A if (i + h) % 3 else W.BLUE, False, 0)
        if d @ UP > 0.7:
            return ("road", (B, W.BLUE, C)[(i + 2 * h) % 3], False, 0)
        return ("land", (C, W.BLUE, B, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((W.BLUE if (int((lat + 2) * 4) + int(q * 3)) % 2 else A) if lat > -0.3 else (C if int(q * 4) % 2 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    found(w)
    cutters(w)
    fog(w)
    outside(w)
    core(w)
    air.fill(w, "cloud", "road", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="parcel")
    land.first(w, "dog", "posting", "wedding", "bus", "saw", "cutter", "load", "barrow", "fog", "window", "door", "house", "roof", "tree", "river", "road", "land", "core", "core")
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
    "whole": look(-F * 820 + S * 560 + UP * 900, UP * 620, 104, UP),
    "street": look(G(-300, 90, 8), G(60, 80, 0), 108, UP),
    "church": look(G(10, 40, -14), G(0, 470, 0), 106, F),
    "wedding": look(G(6, 120, -90), G(0, 70, 200), 108, UP),
    "above": look(G(-330, 430, -300), G(40, 210, 40), 104, UP),
    "far": look(F * 860 - S * 520 + UP * 900, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "CityLights", "cytoplasm": ("Drop", "layers"), "sky": "Firstprizeagain"}
FLORA = [
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Starling", "Time", 5), ("Earwig", "Space", 4), ("Merops", "Mass", 4), ("Yi", "Charge", 4), ("Corgi", "Time", 4))]
HIVES = []
