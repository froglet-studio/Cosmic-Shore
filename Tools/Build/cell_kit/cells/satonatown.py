"""a hill that sat down on a town by accident
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "satonatown"
SEED = 4781
NAME = "I Did Not See You There"
DESCRIPTION = "A hill came along in the night with sore feet and sat down on a town. It did not see it there. There are chimneys sticking out on both sides, and a steeple that made it jump. Everybody has come up through the attic. It has gone red and it does not know if it would be worse to get up."
ORIGIN = {
    "maker": "a hill, with sore feet",
    "today": "a town, which it did not see",
    "needs": "to say something, but what",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)


def P(x, y, z):
    return UP * (R + 14 + z) + F * x + S * y


def body(z):
    """how wide the hill is there: x and y"""
    q = z / 330
    return 214 * (1 - q ** 2.3) ** 0.55 + 6


def hill(w):
    m = 9
    for h in range(m):
        z = 40 + 34 * h
        r = body(z)
        w.part = "hill"
        n = max(8, round(math.tau * r / 48))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o = F * math.cos(a) + S * math.sin(a)
            v = W.unit(UP * 34 + o * (body(min(326, z + 17)) - body(z - 17)))
            nn = W.unit(o - v * (o @ v))
            nn = nn if nn @ (o + UP) > 0 else -nn
            red = 3 <= h <= 6 and F @ o > 0.75
            w.plate(P(0, 0, z) + o * r, nn, v, (math.tau * r / n * 0.95, 15, float(np.linalg.norm(UP * 34 + o * (body(min(326, z + 17)) - body(z - 17)))) * 0.96), W.BLUE if (i * 2 + h) % 6 == 0 else (C if red else A))
    for e in (-1, 1):                                             # it has gone red
        w.part = "eye"
        w.plate(P(212, 46 * e, 238), W.unit(F + UP * 0.35), UP, (43, 13, 50), W.BLUE)
        w.plate(P(222, 34 * e, 226), W.unit(F + UP * 0.35), UP, (18, 12, 22), B)
        w.plate(P(200, 52 * e, 284), W.unit(F + UP * 0.35), W.unit(S * e - UP * 0.4), (13, 15, 54), B)
        orb(w, P(192, 104 * e, 182), UP, W.unit(F + S * 0.5 * e), 34, ((C,),), "cheek", 4, 30)
        v = W.unit(S * e * 0.55 - UP * 0.72 + F * 0.42)           # hands on the ground, not sure
        for k in range(4):
            w.part = "arm"
            hoop(w, P(30, 206 * e, 208) + v * (12 + 43 * k), v, F, 29 - 2 * k, 7, 41, 12, (A, A, W.BLUE), tilt=0)
        w.part = "foot"
        for k in range(4):
            w.plate(P(30, 206 * e, 208) + v * 196 + F * 14 * (k - 1.5) - UP * 5, UP, W.unit(S * e + F * 0.3 * (k - 1.5)), (12, 14, 40), A)
        for k in range(5):                                        # its legs, straight out in front
            c, d, f, s = at_(0.44 + 0.092 * k, 78 * e, 40)
            w.part = "leg"
            hoop(w, c, f, d, 44 - 3 * k, 9, 0.092 * (R + 52) * 0.96, 13, (A, A, W.BLUE), tilt=0)
        c, d, f, s = at_(0.95, 78 * e, 0)                         # and its sore feet
        for h in range(3):
            w.part = "foot"
            w.plate(c + d * (24 + 38 * h), f, d, (62 - 6 * h, 34, 37), C if h < 2 else A)
        for k in range(4):
            w.plate(c + d * 138 + s * 17 * (k - 1.5) * 0.9, f, d, (13, 26, 24), C)
        for k in range(3):
            w.part = "ouch"
            v = W.unit(d + s * 0.7 * (k - 1))
            w.plate(c + d * 158 + v * 26, f, v, (8, 8, 26), W.BLUE)
    for i in range(-2, 3):
        w.part = "eye"
        w.plate(P(222, 14 * i, 158 + 5 * (i % 2)), F, S, (11, 13, 14), B)
    for k in range(22):                                           # trees, for hair
        a = 2.39996 * k
        r = 27 * math.sqrt(k + 0.5)
        z = 330 * max(0, 1 - ((r - 6) / 214) ** 1.8) ** 0.43 + 6
        c = P(r * math.cos(a), r * math.sin(a), z)
        for h, rr in ((0, 17), (1, 10)):
            w.part = "tree"
            hoop(w, c + UP * (22 + 20 * h), UP, F, rr, 6 - h, 22, 8, (B, B, W.BLUE), tilt=0.5)


def town(w):
    """there are chimneys sticking out on both sides"""
    n = 23
    for i in range(n):
        a = math.tau * i / n
        o = F * math.cos(a) + S * math.sin(a)
        if F @ o > 0.88:
            continue
        r = 232 + 16 * (i % 3)
        d = W.unit(P(0, 0, 0) + o * r)
        f = W.unit(o - d * (o @ d))
        s = np.cross(d, f)
        u = W.unit(d + f * (0.42 + 0.14 * (i % 3)) + s * 0.2 * math.sin(2.1 * i))
        g = W.unit(f - u * (f @ u))
        c = d * (R + 12)
        hue = (C, B, W.BLUE)[i % 3]
        w.part = "squash"
        for h in range(2):
            w.plate(c + u * (22 + 40 * h) + g * 28, g, u, (56, 12, 39), hue)
        for e in (-1, 1):
            w.plate(c + u * 42 + np.cross(u, g) * 30 * e, np.cross(u, g), u, (52, 11, 78), hue)
        w.part = "tile"
        w.plate(c + u * 96 + g * 16, W.unit(u + g * 0.8), np.cross(u, g), (52, 11, 74), B if hue != B else C)
        w.part = "pane"
        for e in (-1, 1):
            w.plate(c + u * 52 + g * 36 + np.cross(u, g) * 13 * e, g, u, (14, 9, 20), A)
        w.part = "chimney"
        w.plate(c + u * 134 + g * 6 + np.cross(u, g) * 14, g, u, (16, 16, 40), C if hue != C else B)
        for k in range(3):
            w.part = "smoke"
            w.plate(c + u * (170 + 26 * k) + np.cross(u, g) * (14 + 9 * k), g, W.unit(u + g * 0.4 * k), (15 + 4 * k, 9, 17 + 3 * k), W.BLUE)
        if i % 2 == 0:
            w.part = "folk"
            person(w, d * (R + 12) + f * 78, d, W.unit(-f), (A, C, W.BLUE)[i // 2 % 3], B, (0.6, 0.7) if i % 4 else (2.5, 2.4), 1.15)
    u = W.unit(UP - F * 0.42)                                     # a steeple, that made it jump
    c = P(-196, 0, 60)
    for h in range(4):
        w.part = "steeple"
        hoop(w, c + u * (22 + 42 * h), u, S, 34, 8, 41, 13, (C, C, W.BLUE), tilt=0)
    for h in range(5):
        w.part = "steeple"
        hoop(w, c + u * (196 + 38 * h), u, S, 36 - 8 * h, 8 - h, 40, 11, (B, B, W.BLUE), tilt=0.22)
    w.plate(c + u * 404, S, u, (9, 9, 44), C)
    w.plate(c + u * 408, S, np.cross(u, S), (9, 9, 30), C)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return d @ UP > 0.74 or 0 < t < 1.1 and abs(y) < 170

    def put(k, d, x, z):                                          # the part of it that was lucky
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 5:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k % 3], (B, C, C)[k % 3], 1 + k % 3, 1.0, A)
        else:
            for h, r in ((0, 28), (1, 21), (2, 13)):
                w.part = "tree"
                hoop(w, c + d * (34 + 26 * h), d, f, r, 7 - h, 28, 9, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
    spread(w, 176, clear, put)

    def paint(d, i, h):
        if abs(math.sin(5 * (d @ F) + 1.2)) < 0.17 or abs(math.sin(5 * (d @ S))) < 0.13:
            return ("road", W.BLUE, False, 0)
        return ("land", (B if d @ UP > -0.1 else C) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if lat > 0.2 * math.sin(4 * q) else (B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hill(w)
    town(w)
    rest(w)
    core(w)
    air.fill(w, "house", "trail", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="cloud")
    land.first(w, "eye", "ouch", "pane", "smoke", "chimney", "folk", "cheek", "tile", "squash", "steeple", "foot", "arm", "leg", "hill", "window", "door", "house", "roof", "tree", "road", "land", "core", "core")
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
    "whole": look(F * 920 + UP * 820 + S * 320, UP * 580, 106, UP),
    "face": look(P(560, 60, 190), P(60, 0, 190), 104, UP),
    "side": look(P(250, 420, 170), P(0, 170, 110), 106, UP),
    "steeple": look(P(-500, 210, 330), P(-120, 0, 260), 106, UP),
    "feet": look(at_(1.52, 30, 220)[0], at_(0.55, 0, 190)[0], 106, at_(1.0)[1]),
    "chimneys": look(P(-60, -470, 230), P(-20, -150, 130), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Tussock", "cytoplasm": ("Hedgerow", "even"), "sky": "Nursery"}
FLORA = [
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Stegosaur", "Mass", 2), ("Ammon", "Time", 3), ("Rupicola", "Space", 4), ("Hedgehog", "Charge", 3))]
HIVES = []
