"""A lion made of cloth with two people inside it, jumping along the tops of tall iron poles.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "fourfeettwopeople"
SEED = 4463
NAME = "The Back Legs Cannot See Anything"
DESCRIPTION = "The front legs can see out through the mouth. The back legs can see the front legs' trousers. The poles are as tall as a house, the tops are the size of a dinner plate, and there is nothing in between them, and the lion goes from one to the next as if it was thinking about something else. It scratches its ear. It blinks. On the last pole there is a lettuce hanging on a string, with some money in it, and the lion is going to eat the lettuce and spit it out over everybody. The drums stop when it jumps."
ORIGIN = {
    "maker": "two brothers who are not speaking",
    "today": "cloth, bamboo, fur and forty iron poles",
    "needs": "dinner, if it goes well",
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
    return table(d, 450, 1.0)


POLES = [(-300, -60, 70), (-238, 26, 100), (-160, -40, 132), (-78, 34, 164), (10, -26, 200), (108, 16, 240), (222, 16, 286), (322, 16, 330)]


def poles(w):
    for m, (x, z, h) in enumerate(POLES):
        for g in (-1, 1):
            w.part = "top"
            c = G(x, h, z + 27 * g)
            w.plate(c, UP, F, (38, 8, 38), C)
            w.part = "pole"
            n = max(1, int(h / 62))
            for i in range(n):
                w.plate(G(x, (h - 6) * (i + 0.5) / n, z + 27 * g), F, UP, (13, 13, (h - 6) / n * 0.96), A)
        w.plate(G(x, h * 0.55, z), F, S, (8, 8, 38), W.BLUE)
        w.plate(G(x, 6, z), UP, S, (54, 9, 116), W.BLUE)


def lion(w, c, f, u, k, fur, cloth, fold=0.0, crouch=1.0):
    """two people. the one behind is holding the one in front by the belt"""
    s = np.cross(u, f)

    def q(x, y, z=0.0):
        return c + (f * x + u * y + s * z) * k
    # the head is as big as a wardrobe
    h = q(92, 34)
    w.part = "eye"
    for g in (-1, 1):
        hoop(w, h + (f * 37 + u * 21 + s * 19 * g) * k, f, u, 9 * k, 7, 9 * k, 6 * k, (W.BLUE,))
        w.plate(h + (f * 40 + u * 21 + s * 19 * g) * k, f, u, (9 * k, 6 * k, 9 * k), B if fur != B else A)
        w.part = "brow"
        for m in range(3):
            w.plate(h + (f * 36 + u * (37 - 3 * abs(m - 1)) + s * (9 + 10 * m) * g) * k, f, s, (8 * k, 9 * k, 9 * k), cloth)
        w.part = "ear"
        w.plate(h + (u * 44 + s * 36 * g - f * 4) * k, f, W.unit(u + s * g * 0.6), (18 * k, 7 * k, 28 * k), fur)
        w.part = "eye"
    w.part = "horn"
    stick(w, h + u * 42 * k + f * 14 * k, h + u * 68 * k + f * 20 * k, 9 * k, 9 * k, W.BLUE)
    w.part = "jaw"
    w.plate(h + (f * 38 + u * 3) * k, W.unit(u + f * 0.3), s, (22 * k, 9 * k, 62 * k), fur)
    w.plate(h + (f * 50 + u * 10) * k, u, s, (12 * k, 10 * k, 20 * k), C if fur != C else B)
    w.plate(h + (f * 32 - u * 26) * k, W.unit(u - f * 0.45), s, (36 * k, 8 * k, 56 * k), fur)
    for m in range(5):
        w.plate(h + (f * 47 - u * 5 + s * 11 * (m - 2)) * k, f, u, (8 * k, 4 * k, 8 * k), W.BLUE)
    w.plate(h + (f * 33 - u * 15) * k, W.unit(u - f * 0.3), f, (24 * k, 5 * k, 30 * k), cloth)
    for m in range(4):
        w.plate(h + (f * 30 - u * (43 + 10 * m)) * k, f, u, (30 * k - 5 * k * m, 6 * k, 9 * k), W.BLUE)
    w.part = "mane"
    for m, (x, r) in enumerate(((16, 40), (-2, 46), (-19, 43))):
        hoop(w, h + (f * x + u * 4) * k, f, u, r * k, 12, 15 * k, 9 * k, (fur, cloth) if m == 1 else (fur,), tilt=-0.35)
    # and then the back, which is a sheet
    w.part = "cloth"
    path = [(62, 24), (40, 21), (18, 20), (-4, 21), (-26, 23), (-48, 24), (-70, 21), (-90, 11)]
    for m, (x, y) in enumerate(path):
        y += fold * math.sin(math.pi * m / 7)
        for j in range(7):
            a = -0.25 + (math.pi + 0.5) * (j + 0.5) / 7
            n = W.unit(s * math.cos(a) + u * math.sin(a))
            r = 27 if m < 7 else 21
            w.plate(q(x, y) + n * r * k, n, f, (14 * k, 5 * k, 20 * k), (cloth if j == 3 else fur) if m % 2 else (W.BLUE if j in (2, 4) else cloth))
        w.part = "fringe"
        for g in (-1, 1):
            w.plate(q(x, y - 18, 31 * g), s, u, (20 * k, 4 * k, 15 * k), W.BLUE)
        w.part = "cloth"
    w.part = "tail"
    for m in range(4):
        w.plate(q(-104 - 8 * m, 22 + 13 * m + fold * 0, 0), s, W.unit(u - f * 0.5), ((9, 9, 14, 20)[m] * k, 8 * k, 15 * k), fur if m < 2 else W.BLUE)
    w.part = "leg"
    for x, bend in ((58, 1), (-62, -1)):
        for g in (-1, 1):
            for m in range(4):
                y = -16 * crouch * m - 12
                w.plate(q(x + bend * (6 * math.sin(m * 1.0)), y, 17 * g), s, u, ((25, 24, 22, 17)[m] * k, 17 * k, 15 * k * crouch), fur if m % 2 else W.BLUE)
            w.plate(q(x + 6, -16 * crouch * 4 - 8, 17 * g), u, f, (15 * k, 8 * k, 28 * k), cloth)


def show(w):
    u = W.unit(UP - F * 0.42)                                     # from the sixth to the seventh, without thinking
    f = W.unit(F - u * (F @ u))
    lion(w, G(158, 402, 16), f, u, 1.35, C, B, 7.0, 0.8)


def other(w):
    """that one is waiting for its turn, and pretending not to look"""
    f = W.unit(-F + S * 0.4)
    lion(w, G(-60, 82, 250), f, UP, 1.0, B, A, -3.0, 1.0)


def dinner(w):
    w.part = "salad"                                              # there is money in it
    c = G(372, 452, 16)
    for m in range(3):
        for j in range(7):
            a = 2 * math.pi * (j + 0.5 * (m % 2)) / 7
            v = F * math.cos(a) + S * math.sin(a)
            w.plate(c + v * (10 + 8 * m) + UP * (7 * (1 - m)), W.unit(v + UP * (0.9 - 0.7 * m)), W.unit(UP - v * 0.6), (15 + 3 * m, 4, 24), A)
    w.part = "money"
    w.plate(c - UP * 36, F, UP, (18, 4, 30), C)
    w.part = "gallows"
    for m in range(8):
        w.plate(G(430, 34 + 67 * m, 16), F, UP, (14, 14, 64), W.BLUE)
    stick(w, G(424, 545, 16), G(362, 545, 16), 10, 10, W.BLUE)
    stick(w, G(372, 538, 16), G(372, 478, 16), 4, 4, C)
    for m in range(2):
        stick(w, G(430, 0 + 4, 16 + 90 * (2 * m - 1)), G(430, 150, 16 + 12 * (2 * m - 1)), 10, 10, W.BLUE)


def band(w):
    """it stops when he jumps"""
    c = G(-120, 2, -250)
    w.part = "drum"
    for h in range(3):
        hoop(w, c + UP * (30 + 28 * h), UP, F, 52 + (5 if h == 1 else 0), 12, 27, 9, (B,) if h != 1 else (C,))
    for m in range(8):
        a = 2 * math.pi * m / 8
        w.plate(c + UP * 104 + (F * math.cos(a) + S * math.sin(a)) * 32, UP, F * -math.sin(a) + S * math.cos(a), (31, 6, 24), W.BLUE)
    w.plate(c + UP * 104, UP, F, (36, 6, 36), C)
    person(w, c - S * 92, UP, S, A, C, (2.5, 2.0), 0.95)
    for m in range(5):
        p = c + F * (96 + 52 * m) - S * 14
        person(w, p, UP, S, (A, C, A, B, C)[m], W.BLUE, (1.4, 1.4), 0.8)
        w.part = "cymbal"
        for g in (-1, 1):
            hoop(w, p + S * 34 + UP * 52 + F * 12 * g, F, UP, 13, 8, 12, 4, (C,), tilt=0.2 * g)


def crowd(w):
    n = 0
    for k in range(90):
        a = 2.39996 * k
        r = 316 + 118 * ((k * 5) % 9) / 9
        x, z = r * math.cos(a), r * math.sin(a)
        if abs(z - 16) < 118 or (z < -170 and -200 < x < 190):
            continue
        n += 1
        person(w, G(x, 2, z), UP, W.unit(G(120, 0, 0) - G(x, 0, z)), (A, B, W.BLUE, C)[n % 4], (W.BLUE, C, B)[n % 3], ((0.4, 0.4), (2.6, 2.6), (0.4, 2.5), (1.2, 1.2))[n % 4], 0.68)
    w.part = "lantern"
    for g in (-1, 1):
        for m in range(11):
            x = -400 + 80 * m
            y = 170 - 44 * math.sin(math.pi * ((m % 5) / 5))
            z = math.sqrt(max(0, 440 ** 2 - x * x)) * g if abs(x) < 436 else 0
            c = G(x * 0.97, y, z)
            hoop(w, c, UP, F, 13, 6, 20, 5, (C,))
            w.plate(c + UP * 16, UP, F, (15, 5, 15), W.BLUE)


def gate(w):
    """the lion has got to go home through this"""
    w.part = "gate"
    for z in (-116, -42, 42, 116):
        for h in range(3):
            w.plate(G(-416, 34 + 66 * h - (0), z), F, UP, (24, 24, 63), B)
    for m, (y, wide) in enumerate(((210, 290), (262, 150))):
        w.part = "eaves"
        for j in range(6):
            x = wide * ((j + 0.5) / 6 - 0.5)
            up = 0.0011 * x * x
            for g in (-1, 1):
                w.plate(G(-416 + 22 * g, y + up, x), W.unit(UP + F * 0.55 * g), S, (46, 8, wide / 6 * 0.95), C)
        w.part = "gate"
        w.plate(G(-416, y - 20, 0), F, S, (24, 16, wide * 0.8), A)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.60

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (B, W.BLUE, B, W.BLUE)[k % 4], (C, B, C, C)[k % 4], 1.2, 1 + k % 3, A if k % 3 else C)
    spread(w, 124, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.70:
            return ("square", B if (i // 2 + h) % 2 else W.BLUE, False, 0)
        return ("land", A if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(9 * lat) > -0.3 else (A, 0))


def build(w):
    show(w)
    dinner(w)
    poles(w)
    other(w)
    band(w)
    gate(w)
    crowd(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    show(w)
    dinner(w)
    poles(w)
    other(w)
    band(w)
    gate(w)
    crowd(w)
    town(w)
    core(w)
    air.fill(w, "lantern", "flags", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bell")
    land.first(w, "eye", "brow", "horn", "ear", "jaw", "mane", "money", "salad", "fringe", "tail", "leg", "cloth", "top", "pole", "gallows", "hat", "arm", "man", "cymbal", "drum", "lantern", "eaves", "gate", "window", "house", "roof", "square", "land", "core", "core")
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
    "whole": look(-F * 300 - S * 960 + UP * 1040, UP * 640, 104, UP),
    "jump": look(G(350, 440, -190), G(190, 420, 20), 104, UP),
    "up": look(G(230, 60, 150), G(170, 420, 20), 108, F),
    "along": look(G(-385, 150, -70), G(200, 330, 16), 104, UP),
    "lettuce": look(G(470, 560, 130), G(230, 420, 10), 104, UP),
    "far": look(F * 700 + S * 860 + UP * 840, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Zoogarden", "cytoplasm": ("Parade", "clumps"), "sky": "Seamstress"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macaw", "Time", 3), ("ViolinBeetle", "Mass", 4), ("Zebra", "Space", 2), ("Quetzal", "Charge", 4), ("Lampris", "Mass", 4))]
HIVES = []
