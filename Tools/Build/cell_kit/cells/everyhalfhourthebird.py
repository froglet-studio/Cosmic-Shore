"""A clock eight hundred years old in the shape of an elephant, with a man, a bird, two dragons and a scribe on it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everyhalfhourthebird"
SEED = 4375
NAME = "Every Half an Hour the Bird Goes First"
DESCRIPTION = "There is a bowl with a hole in it floating in a tank inside the elephant, and it takes half an hour to sink. When it does, the bird sings, a ball drops into the dragon, the dragon bows and drops it in a vase, and the man hits the elephant on the head. Then it starts again. The elephant is used to it."
ORIGIN = {
    "maker": "an engineer with a sense of humour",
    "today": "one elephant, a tank of water and a bowl with a hole in it",
    "needs": "half an hour",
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


def rise(d):
    return table(d, 330, 0.92)


def animal(w):
    """it stands along S, with its head at the front"""
    w.part = "leg"
    for g in (-1, 1):
        for e in (-1, 1):
            for h in range(3):
                hoop(w, G(54 * g, 26 + 39 * h, 84 * e - 8), UP, F, 33 + 2 * h, 8, 38, 9, (C,), off=0.5 * (h % 2))
            w.part = "toe"
            for m in range(3):
                q = math.pi / 2 + 0.6 * (m - 1)
                w.plate(G(54 * g + 40 * math.cos(q), 11, 84 * e - 8 + 40 * math.sin(q)), W.unit(F * math.cos(q) + S * math.sin(q)), UP, (18, 5, 16), W.BLUE)
            w.part = "leg"
    w.part = "body"
    for j, (z, r) in enumerate(((-134, 74), (-102, 89), (-66, 96), (-30, 97), (6, 96), (42, 94), (78, 88), (110, 76))):
        hoop(w, G(0, 196, z), S, UP, r, 15, 34, 9, (C,), off=0.5 * (j % 2), flat=0.94, tilt=(-0.45, -0.2, 0, 0, 0, 0, 0.2, 0.4)[j])
    w.part = "head"
    for j, (z, r) in enumerate(((136, 58), (166, 62), (194, 52), (214, 34))):
        hoop(w, G(0, 238, z), S, UP, r, 11, 30, 8, (C,), off=0.5 * (j % 2), tilt=(-0.1, 0, 0.5, 1.0)[j])
    w.part = "eye"
    for g in (-1, 1):
        w.plate(G(50 * g, 254, 196), W.unit(F * g + S * 0.5), UP, (21, 8, 21), W.BLUE)
        w.plate(G(56 * g, 254, 199), W.unit(F * g + S * 0.5), UP, (10, 8, 10), A)
    w.part = "ear"
    for g in (-1, 1):
        for m in range(4):
            v = W.unit(F * g * 0.8 - S * 0.5)
            w.plate(G(66 * g, 274 - 33 * m, 152) + v * (34 - 5 * abs(m - 1)), W.unit(np.cross(v, UP)), v, (31, 7, (74, 88, 76, 46)[m]), C)
    w.part = "tusk"
    for g in (-1, 1):
        p = G(30 * g, 206, 214)
        t = -0.5
        for m in range(4):
            v = S * math.cos(t) + UP * math.sin(t) + F * 0.12 * g
            w.plate(p + v * 14, F, v, (12 - 2 * m, 12 - 2 * m, 28), W.BLUE)
            p, t = p + v * 28, t + 0.38
    w.part = "trunk"
    p, t = G(0, 214, 226), -0.75
    for m in range(9):
        v = S * math.cos(t) + UP * math.sin(t)
        r = 21 - 1.6 * m
        w.plate(p + v * 14, W.unit(np.cross(F, v)), v, (2 * r, 2 * r, 27), C)
        p = p + v * 28
        t += -0.28 if m < 3 else 0.36
    w.part = "rug"
    for g in (-1, 1):
        for j in range(5):
            for m in range(3):
                q = 0.32 + 0.33 * m
                w.plate(G(110 * math.sin(q) * g, 196 + 104 * math.cos(q), -66 + 34 * j), W.unit(F * g * math.sin(q) + UP * math.cos(q)), S, (33, 5, 32), (B, A)[(j + m) % 2])


def inside(w):
    # this is all that is happening
    w.part = "bowl"
    hoop(w, G(0, 176, -34), UP, F, 30, 9, 26, 5, (A,), tilt=-0.7)
    w.plate(G(0, 163, -34), UP, F, (36, 5, 36), A)
    w.part = "tank"
    for i in range(-1, 2):
        for j in range(-2, 3):
            if abs(i) < 1 and j == 0:
                continue
            w.plate(G(44 * i, 152, -34 + 42 * j), UP, F, (41, 6, 42), A if (i + j) % 2 else W.BLUE)
    w.part = "string"
    stick(w, G(0, 190, -34), G(0, 290, -34), 3, 3, W.BLUE)


def castle(w):
    y = 304
    w.part = "deck"
    w.plate(G(0, y, -4), UP, F, (150, 8, 168), W.BLUE)
    w.part = "post"
    for a in (-1, 1):
        for b in (-1, 1):
            for m in range(4):
                w.plate(G(66 * a, y + 21 + 34 * m, -4 + 74 * b), F, UP, (15, 15, 33), B if m % 2 else W.BLUE)
    w.part = "lintel"
    for g in (-1, 1):
        w.plate(G(66 * g, y + 148, -4), F, S, (16, 16, 172), B)
        w.plate(G(0, y + 148, -4 + 78 * g), S, F, (16, 16, 114), B)
    w.part = "dome"
    for h in range(4):
        q = 0.2 + 0.34 * h
        hoop(w, G(0, y + 162 + 74 * math.sin(q), -4), UP, F, 74 * math.cos(q), 12, 27, 7, (B, B, C), tilt=1.3 * math.sin(q), off=0.5 * (h % 2))
    b = Bigger(w, G(0, y + 238, -4), 1.0)
    c = G(0, y + 240, -4)
    w.part = "bird"                                               # him first
    w.plate(c + UP * 30, W.unit(UP - S * 0.5), W.unit(S + UP * 0.5), (26, 26, 48), A)
    w.plate(c + UP * 54 + S * 21, S, UP, (19, 19, 19), A)
    w.plate(c + UP * 54 + S * 38, UP, S, (8, 7, 17), C)
    for g in (-1, 1):
        v = W.unit(F * g + UP * 0.8)
        w.plate(c + UP * 32 + v * 34, W.unit(np.cross(v, S)), v, (32, 4, 48), A)
    w.plate(c + UP * 14 - S * 28, W.unit(UP - S * 0.4), S, (20, 4, 34), A)
    # the one who writes it all down
    p = Bigger(w, G(0, y + 6, -26), 1.15)
    person(p, G(0, y + 6, -26), UP, S, A, C, (1.5, 0.9), 1.0)
    w.part = "pen"
    stick(w, G(24, y + 60, 6), G(40, y + 10, 34), 5, 5, W.BLUE)
    # the one with the hammer
    c = G(0, 298, 136)
    person(w, c, W.unit(UP - S * 0.1), S, B, A, (2.4, 0.9), 1.0)
    w.part = "hammer"
    w.plate(c + UP * 100 + S * 10 + F * 22, F, S, (13, 13, 42), W.BLUE)


def dragons(w):
    y = 304
    w.part = "axle"
    w.plate(G(0, y + 66, 82), S, F, (12, 12, 118), W.BLUE)
    for g in (-1, 1):
        n = 13
        P = lambda t: G(g * (32 + 82 * t), y + 66 + 58 * math.sin(4.0 * t) * (1 - 0.3 * t) - 122 * t * t, 86 + 26 * math.sin(3 * t))
        for j in range(n):
            t = j / n
            p, v = P(t), W.unit(P(t + 0.03) - P(t - 0.03))
            o = W.unit(np.cross(v, S))
            w.part = "dragon"
            r = 10 + 7 * math.sin(math.pi * t)
            w.plate(p, o, v, (2 * r, 1.7 * r, 14), A if j % 3 else C)
            if j % 2:
                w.part = "fin"
                w.plate(p + o * g * (r + 6), S, o, (11, 3, 15), C)
        p, v = P(1.0), W.unit(P(1.0) - P(0.95))
        w.part = "jaw"
        w.plate(p + v * 10 + F * 8 * g, W.unit(F * g + S * 0.2), v, (20, 9, 34), A)
        w.plate(p + v * 10 - F * 10 * g, W.unit(F * g - v * 0.5), v, (18, 7, 28), A)
        w.part = "drop"                                           # there it goes
        w.plate(p + v * 40, F, UP, (13, 13, 13), C)
        w.part = "vase"
        for h, r in enumerate((13, 23, 25, 16, 20)):
            hoop(w, G(116 * g, 12 + 21 * h, 122), UP, F, r, 8, 20, 5, (B, W.BLUE) if h in (1, 2) else (B,), tilt=(0, -0.3, 0.25, 0.4, -0.4)[h])


def people(w):
    for k in range(26):                                           # everybody has come at five to
        q = math.tau * k / 26
        r = 286 + 14 * (k % 3)
        o = F * math.cos(q) + S * math.sin(q)
        person(w, G(r * math.cos(q), 6, r * math.sin(q)), UP, -o, (A, B, W.BLUE)[k % 3], (C, W.BLUE, B)[(k // 2) % 3], (2.7 if k % 4 == 0 else 0.4, 0.5), 0.7)

    def clear(d, x, z):
        return d @ UP > math.cos(0.84)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.02)
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        if k % 3 == 0:                                            # a pool, with a jug in it
            w.part = "pool"
            w.plate(c + d * 5, d, f, (76, 6, 76), W.BLUE)
            w.part = "vase"
            for h, r in enumerate((10, 19, 21, 12, 17)):
                hoop(w, c + d * (18 + 19 * h), d, f, r, 7, 18, 5, (C,), tilt=(0, -0.3, 0.25, 0.4, -0.4)[h])
            return
        if k % 3 == 1:
            home(w, d, f, (W.BLUE, C)[k % 2], B, 0.95, 1 + k % 2, A)
            return
        w.part = "palm"
        for h in range(4):
            w.plate(c + d * (14 + 27 * h) + f * 1.7 * h * h, f, d, (12, 12, 26), C)
        w.part = "leaf"
        p = c + d * 112 + f * 20
        for m in range(7):
            q = math.tau * m / 7 + k
            v = W.unit(f * math.cos(q) + s * math.sin(q) + d * 0.25)
            w.plate(p + v * 27, W.unit(np.cross(v, np.cross(d, v))), v, (14, 4, 46), A)
            v2 = W.unit(v - d * 0.95)
            w.plate(p + v * 52 + v2 * 17, W.unit(np.cross(v2, np.cross(d, v))), v2, (11, 4, 34), A)
    spread(w, 128, clear, put)


def court(w):
    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        a = math.atan2(d @ S, d @ F)
        if t < 0.56:
            star = 0.30 + 0.13 * math.cos(8 * a)
            return ("floor", B if t < star else (W.BLUE if (i + h) % 3 else A), False, 0)
        return ("land", (A if d @ S > -0.1 else C if d @ F > 0 else B) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    dragons(w)
    castle(w)
    animal(w)
    inside(w)
    people(w)
    court(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dragons(w)
    castle(w)
    animal(w)
    inside(w)
    people(w)
    court(w)
    core(w)
    air.fill(w, "tree", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="clock")
    land.first(w, "hat", "head", "arm", "man", "pen", "hammer", "drop", "jaw", "fin", "dragon", "axle", "eye", "tusk", "toe", "trunk", "ear", "head", "leg", "rug", "bowl", "string", "tank", "bird", "dome", "lintel", "post", "deck", "body", "vase", "pool", "palm", "leaf", "window", "house", "roof", "floor", "land", "core", "core")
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
    "whole": look(F * 760 + S * 860 + UP * 880, UP * 660, 104, UP),
    "front": look(G(150, 250, 440), G(0, 260, 120), 104, UP),
    "dragon": look(G(-190, 390, 250), G(0, 360, 60), 104, UP),
    "inside": look(G(0, 214, -190), G(0, 190, 60), 104, UP),
    "under": look(G(-150, 60, -230), G(20, 190, 30), 104, UP),
    "far": look(-F * 860 - S * 640 + UP * 640, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Runningout", "cytoplasm": ("Helix", "layers"), "sky": "Notseenyou"}
FLORA = [
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "DevilsFingers", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Parasaurolophus", "Mass", 2), ("Corythosaurus", "Time", 2), ("Cacatua", "Space", 4), ("Theraphosa", "Charge", 4), ("Chauliodus", "Space", 4))]
HIVES = []
