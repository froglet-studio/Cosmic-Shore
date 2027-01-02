"""A north pole that has come loose, being put straight with ropes and a very large spanner.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisabitheavyonthenorth"
SEED = 4612
NAME = "It Was Bent When We Got Here"
DESCRIPTION = "You would not notice at home, but it wobbles, and then August goes on for ever. So a ship goes up every spring. It is red and white all the way down, whatever anybody tells you. There are forty people on the ropes, and one on a ladder with a level who keeps saying left a bit, and the bears sit along the edge and look at him. They put in a new bolt last year. It is much better but it does squeak. Fly round it, all the way up, to the knob on the top."
ORIGIN = {
    "maker": "a man with a level",
    "today": "one pole, one bolt, four ropes",
    "needs": "some oil",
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
    return table(d, 330, 1.0) + 7 * math.sin(11 * (d @ X)) * math.sin(9 * (d @ Z)) * smooth(0.9, 0.7, d @ UP)


AX = W.unit(UP + F * 0.17 + S * 0.05)                             # left a bit
P0 = G(0, 0, 0)
AF = W.unit(F - AX * (F @ AX))
AS = np.cross(AX, AF)
LONG, FAT = 520, 50


def pole(w):
    w.part = "pole"
    for h in range(18):
        for j in range(9):
            q = math.tau * (j + 0.5 * (h % 2)) / 9
            o = AF * math.cos(q) + AS * math.sin(q)
            red = math.sin(q - 0.75 * h) > -0.05
            w.plate(P0 + AX * (46 + 29 * h) + o * FAT, o, AX, (35, 11, 27.5), C if red else W.BLUE)
    w.part = "knob"
    c = P0 + AX * (LONG + 66)
    for h in (-2, -1, 0, 1, 2):
        r = 62 * math.cos(0.55 * h)
        hoop(w, c + AX * 62 * math.sin(0.55 * h), AX, AF, r, max(5, int(math.tau * r / 32)), 32, 12, (C, C, W.BLUE) if h % 2 else (C,), tilt=0.55 * h)
    w.part = "bolt"                                               # they put in a new one last year
    for h in range(2):
        hoop(w, P0 + AX * (12 + 26 * h), AX, AF, 82, 6, 25, 18, (B, B, W.BLUE))
    for j in range(8):
        q = math.tau * j / 8
        o = F * math.cos(q) + S * math.sin(q)
        w.plate(G(0, 9, 0) + o * 122, UP, o, (34, 13, 40), W.BLUE if j % 2 else B)
        hoop(w, G(0, 24, 0) + o * 128, UP, o, 10, 6, 14, 6, (C,))


def spanner(w):
    w.part = "spanner"
    v = W.unit(S + F * 0.25)
    v = W.unit(v - AX * (v @ AX))
    q = np.cross(AX, v)
    c = P0 + AX * 26
    for e in (-1, 1):
        for i in range(3):
            w.plate(c + v * (-18 + 44 * i) + q * 100 * e, q, v, (30, 26, 42), A)
        w.plate(c + v * 122 + q * 62 * e, W.unit(v + q * e), W.unit(q * e - v), (30, 26, 62), A)
    for i in range(8):
        w.plate(c + v * (152 + 37 * i), AX, v, (54 - 2 * i, 24, 36), A if i % 4 else W.BLUE)
    hoop(w, c + v * 462, AX, v, 26, 8, 24, 13, (A,))
    w.part = "puller"
    for i in range(7):
        x = 190 + 40 * i
        p = c + v * x - q * 48
        d = W.unit(p)
        person(w, d * (rise(d) + 4), W.unit(d + q * 0.45), q, (C, B, C)[i % 3], (A, C, B)[i % 3], (1.5, 1.5), 0.95)


def ropes(w):
    n = 0
    for k in range(4):                                            # forty people
        a = math.tau * k / 4 + 0.5
        o = F * math.cos(a) + S * math.sin(a)
        top = P0 + AX * 392 + W.unit(o - AX * (o @ AX)) * (FAT + 9)
        foot = G(0, 62, 0) + o * 214
        w.part = "rope"
        for i in range(9):
            y = 6 if k % 2 else 16
            p, r = top + (foot - top) * i / 9, top + (foot - top) * (i + 1) / 9
            stick(w, p - UP * y * math.sin(math.pi * i / 9), r - UP * y * math.sin(math.pi * (i + 1) / 9), 9, 9, W.BLUE if i % 3 else C)
        last = foot
        for i in range(8):
            p = G(0, 0, 0) + o * (244 + 37 * i)
            d = W.unit(p)
            c = d * (rise(d) + 3)
            t = np.cross(d, W.unit(o - d * (o @ d)))
            n += 1
            w.part = "rope"
            nxt = c + d * 58
            stick(w, last, nxt, 9, 9, W.BLUE if i % 3 else C)
            last = nxt
            w.part = "puller"
            person(w, c + t * 17 * (1 if i % 2 else -1), W.unit(d + o * 0.42), -o, (C, B, A)[n % 3], (B, C, C)[n % 3], (1.5, 1.5), 0.96)
    w.part = "rope"
    hoop(w, P0 + AX * 392, AX, AF, FAT + 12, 11, 17, 9, (B, W.BLUE))
    w.part = "ladder"                                             # keeps on saying left a bit
    a, b = G(-150, 4, -60), P0 + AX * 300 - AF * 62 - AS * 14
    for g in (-1, 1):
        for i in range(8):
            stick(w, a + (b - a) * i / 8 + S * 15 * g, a + (b - a) * (i + 1) / 8 + S * 15 * g, 7, 7, B)
    for i in range(13):
        w.plate(a + (b - a) * (i + 0.5) / 13, UP, S, (6, 6, 24), W.BLUE)
    w.part = "leveller"
    v = W.unit(b - a)
    person(w, a + v * 232 - F * 17, UP, W.unit(F + S * 0.1), A, C, (1.9, 2.6), 0.95)
    w.part = "level"
    c = G(-112, 354, -64)
    for i in range(3):
        w.plate(c + S * (31 * i - 31), UP, S, (15, 15, 30), C if i != 1 else A)


def bear(w, c, d, f, k, hue):
    s = np.cross(d, f)
    for h in range(4):
        hoop(w, c + d * (18 + 25 * h) * k, d, f, (37, 36, 30, 21)[h] * k, 8, 24 * k, 11, (hue, hue, hue), tilt=0.15 * h, off=0.5 * (h % 2))
    hoop(w, c + (d * 114 + f * 8) * k, d, f, 18 * k, 7, 25 * k, 10, (hue,))
    w.plate(c + (d * 131 + f * 7) * k, d, f, (24 * k, 9 * k, 26 * k), hue)
    w.plate(c + (d * 109 + f * 34) * k, d, f, (15 * k, 13 * k, 20 * k), hue)
    w.plate(c + (d * 111 + f * 47) * k, f, d, (9 * k, 6 * k, 7 * k), C)
    for e in (-1, 1):
        w.plate(c + (d * 138 + s * 15 * e) * k, f, d, (9 * k, 7 * k, 12 * k), hue)
        w.plate(c + (d * 12 + f * 47 + s * 21 * e) * k, d, f, (17 * k, 17 * k, 34 * k), hue)
        w.plate(c + (d * 63 + f * 31 + s * 29 * e) * k, f, W.unit(d - f * 0.5), (13 * k, 13 * k, 42 * k), hue)


def north(w):
    w.part = "bear"                                               # along the edge, looking at him
    for i in range(9):
        a = math.tau * (i + 0.2) / 9 + 0.25
        o = F * math.cos(a) + S * math.sin(a)
        d = W.unit(UP * 0.66 + o * 0.75)
        bear(w, d * (rise(d) - 3), d, turned(d, UP), (1.0, 0.7, 1.15)[i % 3], W.BLUE if i % 3 else A)
    w.part = "ship"                                               # it goes up every spring
    p, d, f, s = at_(-1.75, 40, 0)
    c = d * (rise(d) + 6)
    for h in range(3):
        for i in range(9):
            x = -132 + 33 * i
            half = (34 + 10 * h) * (1 - max(0, (x + 10) / 152) ** 2.2)
            for e in (-1, 1):
                w.plate(c + f * x * (1 + 0.05 * h) + s * e * half + d * (14 + 30 * h), W.unit(s * e - d * 0.3), f, (30, 10, 34), C if h < 2 else W.BLUE)
    for i in range(7):
        w.plate(c + f * (33 * i - 122) + d * 84, d, f, (60, 8, 32), B)
    for h in range(3):
        for a, b in ((f, s), (s, f)):
            for e in (-1, 1):
                w.plate(c - f * 56 + d * (105 + 34 * h) + a * (31 - 5 * h) * e, a, b, (31, 9, 54 - 9 * h), W.BLUE if h % 2 else C)
    for h in range(3):
        hoop(w, c - f * 4 + d * (104 + 32 * h), d, f, 19, 7, 31, 8, (C, C) if h < 2 else (B,))
    for h in range(4):
        w.plate(c + f * 78 + d * (106 + 44 * h), f, d, (9, 9, 42), W.BLUE)
    w.part = "berg"
    def clear(dd, x, z):
        return dd @ UP > 0.42 or dd @ d > 0.88

    def put(k, dd, x, z):
        g = turned(dd, UP + F * math.sin(k))
        b = dd * (rise(dd) - 6)
        w.part = "berg"
        n = 2 + k % 3
        for h in range(n):
            hoop(w, b + dd * (17 + 33 * h) + g * 7 * h, dd, g, (46 - 13 * h) * (0.8 + 0.2 * (k % 2)), (8, 6, 5, 4)[h], 37, 12, (W.BLUE, A, W.BLUE) if h % 2 else (A, W.BLUE), tilt=0.35, off=0.2 * k)
    spread(w, 110, clear, put)

    def paint(dd, i, h):
        q = math.atan2(dd @ S, dd @ F)
        if dd @ UP > -0.2 and abs(math.sin(6 * q)) < 0.13 / max(0.3, math.sqrt(max(0.0, 1 - (dd @ UP) ** 2))):
            return ("line", C, False, 0)                          # they do all come here in the end
        if dd @ UP > 0.55:
            return ("ice", (A, W.BLUE, A, B)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
        return ("sea", (B, C, B, W.BLUE)[(i // 2 + h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat) < 0.14 or abs(math.sin(3 * q)) < 0.18 else (B if int((lat + 2) * 3) % 2 else A, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    pole(w)
    spanner(w)
    ropes(w)
    north(w)
    core(w)
    air.fill(w, "sledge", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="flake")
    land.first(w, "leveller", "level", "puller", "rope", "ladder", "knob", "bolt", "spanner", "pole", "bear", "ship", "berg", "line", "ice", "sea", "core", "core")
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
    "whole": look(-F * 640 + S * 760 + UP * 960, UP * 660, 104, UP),
    "up": look(G(-190, 60, 130), P0 + AX * 480, 106, UP),
    "spanner": look(G(150, 190, 400), G(0, 40, 90), 104, UP),
    "rope": look(G(330, 150, 250), G(20, 250, 0), 106, UP),
    "ship": look(at_(-1.2, -170, 190)[0], at_(-1.75, 40, 90)[0], 104, at_(-1.5)[1]),
    "far": look(F * 820 - S * 560 + UP * 860, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Pawprints", "cytoplasm": ("Snowflake", "even"), "sky": "Hornsforeverything"}
FLORA = [
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Puffer", "Space", 4), ("Parthenope", "Time", 4), ("Flounder", "Mass", 4), ("Chiton", "Charge", 4), ("Cyanea", "Charge", 4))]
HIVES = []
