"""A warehouse where new islands are kept on shelves until somebody has a sea to put them in.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "doyouwantitwithagoat"
SEED = 4594
NAME = "Do You Want It with a Goat"
DESCRIPTION = "They are sorted by size. The ones with a volcano are at the bottom, because of the weight, and the desert islands with one tree are up at the top, and there is a whole bay of rocks that nobody has asked for since the spring. You can have it with a lighthouse or without. They have to be watered, and if you leave two of them together too long they grow a bridge. A man is bringing one down on a fork-lift with the birds still going round it. Fly down the long aisle between the shelves."
ORIGIN = {
    "maker": "a firm with a very long ladder",
    "today": "islands, in nine sizes",
    "needs": "somebody with a sea",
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
    return table(d, 520, 0.8)


HALF = 440                                                        # how long it is, each way
FLOORS = (14, 158, 302)


def isle(w, c, k, n):
    """one of them, and it has got its label on"""
    P = lambda x, y, z: c + (F * x + UP * y + S * z) * k
    w.part = "isle"
    hoop(w, P(0, 9, 0), UP, F, 41 * k, 10, 17 * k, 24 * k, (C, W.BLUE, C), tilt=1.1)
    w.plate(P(0, 15, 0), UP, F, (50 * k, 10 * k, 50 * k), A)
    kind = n % 6
    w.part = "stock"
    if kind == 0:                                                 # one tree
        for h in range(3):
            w.plate(P(4 * h, 30 + 19 * h, 0), F, W.unit(UP + F * 0.2), (7 * k, 7 * k, 20 * k), C)
        for j in range(5):
            a = math.tau * j / 5
            v = F * math.cos(a) + S * math.sin(a)
            w.plate(P(14, 80, 0) + v * 17 * k, W.unit(UP + v * 0.4), v, (10 * k, 4 * k, 30 * k), A)
    elif kind == 1:                                               # with a volcano
        for h in range(4):
            hoop(w, P(0, 28 + 17 * h, 0), UP, F, (34 - 7 * h) * k, 9 - h, 18 * k, 7 * k, (B, B, C) if h > 1 else (B, W.BLUE, B), tilt=0.4, off=0.5 * (h % 2))
        for h in range(2):
            hoop(w, P(4 * h, 98 + 15 * h, 0), UP, F, (10 + 6 * h) * k, 6, 13 * k, 6 * k, (W.BLUE,), tilt=0.3)
    elif kind == 2:                                               # with a lighthouse
        for h in range(4):
            hoop(w, P(0, 29 + 17 * h, 0), UP, F, (13 - 1.5 * h) * k, 7, 16 * k, 6 * k, (C,) if h % 2 else (W.BLUE,))
        hoop(w, P(0, 95, 0), UP, F, 7 * k, 6, 10 * k, 5 * k, (A,))
        hoop(w, P(0, 104, 0), UP, F, 7 * k, 6, 13 * k, 5 * k, (B,), tilt=1.4)
    elif kind == 3:                                               # rocks, that nobody has asked for
        for j in range(4):
            a = 1.6 * j
            for h in range(2 + j % 2):
                hoop(w, P(20 * math.cos(a), 26 + 17 * h, 20 * math.sin(a)), UP, F, (13 - 3 * h) * k, 6, 17 * k, 7 * k, (B, W.BLUE), tilt=0.25)
    elif kind == 4:                                               # with a goat, and a house
        for e in (-1, 1):
            w.plate(P(-12 + 13 * e, 34, 4), F, S, (26 * k, 6 * k, 34 * k), W.BLUE)
            w.plate(P(-12 + 10 * e, 56, 4), W.unit(UP + F * e * 0.8), S, (27 * k, 6 * k, 42 * k), C)
        w.plate(P(29, 36, -5), UP, F, (9 * k, 10 * k, 20 * k), W.BLUE)
        w.plate(P(42, 45, -5), F, UP, (7 * k, 9 * k, 12 * k), W.BLUE)
        for x in (22, 36):
            w.plate(P(x, 25, -5), F, UP, (7 * k, 4 * k, 11 * k), W.BLUE)
    else:                                                         # with hills
        for x, z, r in ((-13, 5, 22), (17, -9, 17)):
            for h in range(3):
                hoop(w, P(x, 25 + 13 * h, z), UP, F, r * k * (1, 0.8, 0.45)[h], 8, 14 * k, 6 * k, (A, A, W.BLUE), tilt=0.3 + 0.4 * h)


def shelves(w):
    n = 0
    for e in (-1, 1):
        for row, z in enumerate((168, 360)):
            for fl, y in enumerate(FLOORS):
                if row and fl == 2:
                    continue
                for i in range(7):
                    x = -HALF + 66 + 134 * i * 0.94
                    w.part = "shelf"
                    if fl:
                        for g in (-1, 1):
                            w.plate(G(x, y, e * z + 29 * g), UP, F, (54, 11, 122), W.BLUE if (i + fl) % 2 else B)
                    n += 1
                    if (n * 7) % 23 == 0:                         # somebody has had this one
                        continue
                    big = (1.32, 1.12, 0.94)[fl]
                    kind = (1, 3, 1, 5)[n % 4] if fl == 0 else (2, 4, 5, 3, 4)[n % 5] if fl == 1 else (0, 0, 2, 0, 4)[n % 5]
                    isle(w, G(x, y + 9, e * z), big, kind)
                    w.part = "label"
                    w.plate(G(x, y + (3 if fl else 14), e * (z - 63)), S, F, (17, 5, 44), C)
            w.part = "upright"
            for i in range(8):
                x = -HALF + 126 * i + 3
                for h in range(9 if row == 0 else 5):
                    for g in (-1, 1):
                        w.plate(G(x, 26 + 47 * h, e * z + 56 * g), F, UP, (11, 11, 45), B if h % 3 else C)


def roof(w):
    w.part = "truss"
    for i in range(8):
        x = -HALF + 126 * i
        for e in (-1, 1):
            for k in range(6):
                a = math.pi / 2 * (k + 0.5) / 6
                p = G(x, 330 + 150 * math.cos(a), e * 450 * math.sin(a))
                v = W.unit(S * e * 450 * math.cos(a) - UP * 150 * math.sin(a))
                w.plate(p, F, v, (14, 13, 118 * (1 - 0.35 * a / 1.57)), C if k % 2 else W.BLUE)
    w.part = "light"                                              # it lets the day in down the middle
    for i in range(14):
        x = -HALF + 32 + 63 * i
        for e in (-1, 1):
            w.plate(G(x, 474, e * 72), W.unit(UP + S * e * 0.15), F, (50, 5, 57), A)
    w.part = "sheet"
    for i in range(7):
        for e in (-1, 1):
            for a in (0.62, 0.95, 1.25):
                p = G(-HALF + 63 + 126 * i, 344 + 150 * math.cos(a), e * 458 * math.sin(a))
                w.plate(p, W.unit(UP * math.sin(a) ** 0.2 * 450 * math.cos(a) + S * e * 150 * math.sin(a)), F, (104, 8, 116), A if (i + int(a * 3)) % 3 else W.BLUE)


def forklift(w):
    c = G(96, 12, 0)
    w.part = "truck"
    for e in (-1, 1):
        w.plate(c + UP * 37 + S * 29 * e - F * 14, S, F, (36, 10, 88), C)
        for x in (-44, 24):
            hoop(w, c + F * x + S * 38 * e + UP * 16, S, UP, 13, 8, 13, 7, (B, W.BLUE))
    w.plate(c + UP * 42 - F * 58, F, S, (46, 14, 60), C)
    w.plate(c + UP * 29 - F * 10, UP, F, (46, 9, 72), W.BLUE)
    for x in (-44, 16):
        for e in (-1, 1):
            w.plate(c + F * x + S * 27 * e + UP * 82, F, UP, (6, 6, 52), B)
    w.plate(c + UP * 112 - F * 14, UP, F, (62, 7, 70), C)
    w.part = "driver"
    person(w, c + UP * 22 - F * 18, UP, F, A, C, (1.3, 1.3), 0.72)
    w.part = "mast"
    for e in (-1, 1):
        for h in range(6):
            w.plate(c + F * 42 + S * 20 * e + UP * (24 + 40 * h), S, UP, (10, 10, 38), W.BLUE if h % 2 else B)
        w.plate(c + F * 92 + S * 20 * e + UP * 192, UP, F, (13, 7, 86), C)
    isle(w, c + F * 98 + UP * 200, 1.3, 0)
    w.part = "bird"                                               # with the birds still going round it
    for i in range(12):
        q = math.tau * i / 12
        o = F * math.cos(q) + S * math.sin(q)
        t = np.cross(UP, o)
        p = c + F * 98 + UP * (296 + 16 * math.sin(3 * q)) + o * 76
        for e in (-1, 1):
            w.plate(p + o * 9 * e, W.unit(UP - o * e * 0.5), W.unit(o * e - t * 0.4), (8, 4, 20), W.BLUE if i % 2 else A)


def staff(w):
    w.part = "ladder"                                             # and they have to be watered
    for x, e in ((-250, 1), (250, -1)):
        a, b = G(x, 14, e * 58), G(x, 330, e * 98)
        for g in (-1, 1):
            for h in range(7):
                stick(w, a + F * 15 * g + (b - a) * h / 7, a + F * 15 * g + (b - a) * (h + 1) / 7, 7, 7, C)
        for h in range(12):
            w.plate(a + (b - a) * (h + 0.5) / 12, UP, F, (6, 6, 24), W.BLUE)
        w.part = "keeper"
        p = a + (b - a) * 0.62
        person(w, p - S * e * 17, UP, S * e, A, C, (1.9, 1.2), 0.75)
        w.part = "ladder"
    w.part = "keeper"
    for i, (x, z, q) in enumerate(((-130, -40, 0.2), (-100, 26, 3.3), (330, 30, 3.0), (370, -26, 3.2), (-350, -30, 0.3))):
        person(w, G(x, 14, z), UP, F * math.cos(q) + S * math.sin(q), (B, C, A)[i % 3], (C, A, B)[i % 3], (0.5, 1.7), 0.9)
    w.part = "bridge"                                             # two of these were left together too long
    for i in range(7):
        t = (i + 0.5) / 7
        w.plate(G(-HALF + 66 + 126 * (2 + t), FLOORS[1] + 40 + 34 * math.sin(math.pi * t), -168), W.unit(UP - F * 0.8 * math.cos(math.pi * t)), F, (22, 8, 20), C if i % 2 else W.BLUE)


def yard(w):
    def clear(d, x, z):
        return d @ UP > 0.58

    def put(k, d, x, z):                                          # and the ones that have gone out
        c = d * (rise(d) - 3)
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        r = 40 + 14 * math.sin(3 * k)
        w.part = "isle"
        hoop(w, c + d * 12, d, f, r, 11, 27, 14, (C, C, W.BLUE), tilt=0.9)
        w.plate(c + d * 20, d, f, (r * 1.1, 11, r * 1.1), A)
        w.part = "palm"
        for h in range(4):
            w.plate(c + d * (36 + 22 * h) + f * 4 * h, s, d, (8, 8, 21), C)
        for j in range(6):
            a = math.tau * j / 6
            v = f * math.cos(a) + s * math.sin(a)
            w.plate(c + d * 118 + f * 16 + v * 22, W.unit(d + v * 0.4), v, (12, 5, 38), A)
    spread(w, 110, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.66:
            return ("floor", C if (i + h) % 5 == 0 else (W.BLUE if (i + h) % 2 else B), (i + h) % 3 == 0, 0)
        return ("sea", (B, W.BLUE, A)[(i // 2 + h) % 3], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(3 * q + 1) * math.cos(4 * lat) > 0.55 else (B if int((lat + 2) * 6) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    forklift(w)
    staff(w)
    shelves(w)
    roof(w)
    yard(w)
    core(w)
    land.first(w, "label", "bird", "keeper", "driver", "bridge", "stock", "isle", "ladder", "mast", "truck", "shelf", "upright", "light", "truss", "sheet", "palm", "floor", "sea", "core", "core")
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
    "aisle": look(G(-425, 190, 20), G(200, 170, 0), 104, UP),
    "truck": look(G(330, 210, -60), G(110, 180, 0), 106, UP),
    "shelf": look(G(-190, 236, 40), G(60, 200, -170), 106, UP),
    "up": look(G(-60, 60, -60), G(140, 420, 60), 108, UP),
    "far": look(-F * 700 - S * 760 + UP * 820, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Lampions", "cytoplasm": ("Tideline", "clumps"), "sky": "Abyss"}
FLORA = [
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bladderwrack", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Murex", "Space", 4), ("Zanclus", "Time", 4), ("Chiton", "Charge", 4), ("Thunnus", "Mass", 4), ("Uca", "Time", 4))]
HIVES = []
