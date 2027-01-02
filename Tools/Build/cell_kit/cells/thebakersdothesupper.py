"""A play in a market place, on carts as tall as houses, with a monster's mouth for a door.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thebakersdothesupper"
SEED = 4453
NAME = "The Fishmongers Have Got the Whale"
DESCRIPTION = "Once a year every trade in the town does one piece of the same very long story, and each of them has built a stage on wheels to do it on. The shipbuilders have got the flood, and the fishmongers have got the whale. The carts go from square to square and you stand still and wait for the next bit. The last cart is a great big mouth with teeth and smoke coming out of it, and it opens and shuts. A man at the back is pulling on a rope. Everybody's favourite is the devil, who has fireworks in his hat."
ORIGIN = {
    "maker": "every trade in the town, and they do not agree",
    "today": "timber, painted cloth and one very large mouth",
    "needs": "a dry day in June",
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
    return table(d, 470, 1.0)


def way(q):
    return F * math.cos(q) + S * math.sin(q)


def cart(w, q, r, hue, trim, play):
    """a stage on wheels. f is where the crowd is"""
    v = way(q)
    f, s = -v, np.cross(UP, -v)
    c = G(0, 0, 0) + v * r
    w.part = "wheel"
    for x in (-62, 62):
        for z in (-46, 46):
            p = c + s * x + f * z + UP * 25
            hoop(w, p, f, UP, 23, 10, 9, 6, (C if trim != C else A,))
            for m in range(3):
                e = UP * math.cos(math.pi * m / 3) + s * math.sin(math.pi * m / 3)
                w.plate(p + f * 3 * (m - 1), f, e, (6, 3, 36), W.BLUE)
    w.part = "cloth"                                              # where they change, and argue
    for i in range(6):
        w.plate(c + f * 57 + s * 29 * (i - 2.5) + UP * 62, f, UP, (26, 5, 44), hue if i % 2 else trim)
        w.plate(c - f * 57 + s * 29 * (i - 2.5) + UP * 62, f, UP, (26, 5, 44), hue if i % 2 else trim)
    w.part = "stage"
    for i in range(4):
        w.plate(c + s * 44 * (i - 1.5) + UP * 90, UP, f, (42, 8, 118), W.BLUE)
    w.part = "post"
    for x in (-84, 84):
        for z in (-52, 52):
            stick(w, c + s * x + f * z + UP * 96, c + s * x + f * z + UP * 214, 8, 8, trim)
    w.part = "back"
    for i in range(5):
        w.plate(c - f * 52 + s * 33 * (i - 2) + UP * 152, f, UP, (31, 5, 108), hue)
    w.part = "top"
    for g in (-1, 1):
        for i in range(4):
            w.plate(c + s * 46 * (i - 1.5) + f * 32 * g + UP * 230, W.unit(UP + f * 0.55 * g), s, (74, 6, 44), trim if i % 2 else hue)
    for i in range(9):
        w.plate(c + f * 66 + s * 20.5 * (i - 4) + UP * 204, f, UP, (15, 4, 20), hue if i % 2 else C)
    for x in (-84, 84):
        stick(w, c + s * x + UP * 240, c + s * x + UP * 300, 5, 5, trim)
        w.plate(c + s * (x + 19) + UP * 288, f, s, (22, 4, 32), hue)
    play(w, c + UP * 95, f, s)


def flood(w, c, f, s):                                            # the shipbuilders. it really floats
    w.part = "prop"
    for e in (-1, 1):
        for m in range(4):
            w.plate(c + s * (-39 + 26 * m) + f * 17 * e + UP * 24, W.unit(f * e - UP * 0.4), W.unit(s + UP * (0.25 if m == 3 else -0.25 if m == 0 else 0)), (26, 5, 25), C)
    w.plate(c + UP * 46, UP, s, (24, 24, 44), B)
    for m in range(5):
        w.plate(c + f * 40 + s * 30 * (m - 2) + UP * 10, W.unit(UP + f * 0.6), s, (18, 5, 28), A)
    for m in range(2):                                            # two of something with a long neck
        p = c + s * (-26 + 50 * m) + UP * 62
        stick(w, p, p + UP * 34 + s * 6, 6, 6, W.BLUE)
        w.plate(p + UP * 38 + s * 13, UP, s, (7, 7, 15), W.BLUE)
    person(w, c + f * 32 - s * 58, UP, f, W.BLUE, B, (2.4, 2.0), 0.72)


def fishy(w, c, f, s):                                            # the fishmongers
    w.part = "prop"
    for m in range(6):
        hoop(w, c + UP * 38 + s * (34 - 19 * m), s, UP, (24, 31, 31, 26, 17, 9)[m], 9, 18, 5, (A, A, A, W.BLUE))
    for e in (-1, 1):
        w.plate(c + UP * 52 - s * 76 + f * 13 * e, UP, W.unit(-s + f * e), (17, 5, 28), A)
    person(w, c + s * 62 + f * 6 + UP * 2, UP, W.unit(s + f), C, W.BLUE, (2.6, 2.6), 0.66)


def supper(w, c, f, s):                                           # and the bakers
    w.part = "prop"
    w.plate(c + f * 18 + UP * 32, UP, s, (30, 7, 138), W.BLUE)
    for x in (-60, 0, 60):
        w.plate(c + f * 18 + s * x + UP * 14, s, UP, (24, 5, 28), W.BLUE)
    for m in range(9):
        w.plate(c + f * 18 + s * 15 * (m - 4) + UP * 41, UP, f, (11, 10, 19), C)
    for m in range(6):
        person(w, c - f * 14 + s * 25 * (m - 2.5), UP, f, (B, A, W.BLUE)[m % 3], (C, W.BLUE, B)[m % 3], ((1.4, 1.4), (0.8, 2.5))[m == 4], 0.66)


def kings(w, c, f, s):                                            # the goldsmiths, of course
    w.part = "prop"
    for m in range(8):
        e = UP * math.cos(math.tau * m / 8) + s * math.sin(math.tau * m / 8)
        w.plate(c + UP * 92 + e * 17 - f * 30, f, e, (8, 4, 22), C)
    for m in range(3):
        person(w, c + s * 44 * (m - 1) + f * (24 - 14 * (m % 2)), UP, W.unit(f + s * 0.4), (C, A, B)[m], C, (1.5, 1.5), 0.74)
        w.part = "prop"
        w.plate(c + s * 44 * (m - 1) + f * (50 - 14 * (m % 2)) + UP * 50, UP, f, (13, 13, 13), (B, C, A)[m])
        for j in range(3):
            v = s * math.cos(2.1 * j) + f * math.sin(2.1 * j)
            w.plate(c + s * 44 * (m - 1) + f * (24 - 14 * (m % 2)) + UP * 80 + v * 7, v, UP, (7, 3, 10), C)


def carts(w):
    for q, hue, trim, play in ((1.15, A, C, flood), (1.95, C, B, fishy), (-1.15, W.BLUE, B, supper), (-1.95, B, C, kings)):
        cart(w, q, 300, hue, trim, play)


def mouth(w):
    """it opens and shuts"""
    o = G(300, 128, 0)
    f = -F
    w.part = "tooth"
    for m in range(11):
        q = math.pi * (m + 0.5) / 11
        e = S * math.cos(q) + UP * math.sin(q)
        for j in range(2):
            w.plate(o + e * (97 - 19 * j) + UP * 16 + f * 12, f, -e, (21 - 10 * j, 11, 21), W.BLUE)
        e = S * math.cos(q) - UP * math.sin(q) * 0.72
        for j in range(2):
            w.plate(o + e * (98 - 18 * j) - UP * 6 + f * 26, f, -e, (20 - 10 * j, 11, 20), W.BLUE)
    w.part = "fire_"
    for k in range(34):
        a = 2.4 * k
        r = 62 * math.sqrt((k % 17 + 0.5) / 17)
        p = o + S * r * math.cos(a) + UP * (r * math.sin(a) * 0.8 - 8) + F * (60 + 34 * (k // 17))
        w.plate(p, W.unit(f + S * 0.3 * math.sin(a)), W.unit(UP + S * 0.4 * math.cos(3 * k)), (15, 7, 34), C)
    w.part = "lip"
    for j in range(3):                                            # upper jaw, and round to the back
        m = 13
        for k in range(m):
            q = math.pi * (k + 0.5) / m
            e = S * math.cos(q) + UP * math.sin(q)
            r = (120, 136, 128)[j]
            w.plate(o + e * r + UP * 16 + F * (-6 + 44 * j), W.unit(e + f * (0.5, 0, -0.3)[j]), np.cross(e, F), (45, 13, math.pi * r / m * 0.93), B)
            e = S * math.cos(q) - UP * math.sin(q) * 0.72
            if j < 2:
                w.plate(o + e * (120 + 10 * j) - UP * 6 + F * (-18 + 44 * j), W.unit(e + f * 0.4 * (1 - j)), W.unit(np.cross(e, F)), (44, 13, math.pi * 120 / m * 0.86), B)
    w.part = "eye"
    for g in (-1, 1):
        p = o + UP * 176 + S * 62 * g + F * 10
        hoop(w, p + f * 6, W.unit(f + UP * 0.1), UP, 34, 12, 13, 10, (C,))
        w.plate(p + f * 4, f, UP, (40, 10, 40), W.BLUE)
        w.plate(p + f * 13 - UP * 5 - S * 7 * g, f, UP, (15, 9, 24), B)
        w.part = "brow"
        for m in range(3):
            w.plate(p + UP * (43 - 8 * m) + S * g * (26 - 27 * m), W.unit(UP + S * g * -0.3), S, (30, 13, 27), A)
        w.part = "horn"
        for m in range(5):
            a = o + UP * (206 + 30 * m) + S * g * (108 + 20 * math.sin(0.8 * m)) + F * (26 - 8 * m)
            hoop(w, a, W.unit(UP + S * g * 0.4 * math.cos(0.8 * m)), F, 19 - 3.4 * m, 7, 31, 6, (A,), tilt=0.1)
        w.part = "eye"
        hoop(w, o + UP * 122 + S * 25 * g + f * 16, f, UP, 12, 8, 8, 6, (A,))
    w.part = "smoke"
    for k in range(22):
        a = 2.4 * k
        t = k / 22
        w.plate(o + f * (40 + 170 * t) + UP * (40 + 330 * t ** 1.2) + (S * math.cos(a) + F * math.sin(a)) * (20 + 50 * t), W.unit(UP + S * math.cos(a)), way(a), (22 + 15 * t, 9, 26 + 15 * t), W.BLUE)
    person(w, G(222, 4, 0), UP, f, C, B, (2.7, 2.7), 1.15)            # everybody's favourite
    w.part = "horn"
    for g in (-1, 1):
        stick(w, G(222, 132, 9 * g), G(222, 158, 20 * g), 6, 6, C)
    person(w, G(424, 2, 30), UP, f, A, W.BLUE, (2.6, 2.6), 0.9)       # pulling on a rope
    w.part = "rope"
    stick(w, G(414, 92, 24), G(372, 220, 10), 5, 5, C)


def crowd(w):
    n = 0
    for k in range(76):
        q, r = 2.39996 * k, 25 * math.sqrt(k + 0.6)
        if r > 205 or (abs(math.sin(q) * r) < 40 and math.cos(q) * r > 90):
            continue
        n += 1
        a = (1.15, 1.95, -1.15, -1.95, 0.0)[n % 5]
        c = G(r * math.cos(q) - 26, 1, r * math.sin(q))
        person(w, c, UP, W.unit(way(a) * 300 - way(q) * r), (W.BLUE, A, B, C)[n % 4], (C, B, A)[n % 3], ((0.4, 0.4), (0.4, 1.7), (2.7, 0.4))[n % 3], 0.64)


def town(w):
    w.part = "square"
    for i in range(20):
        for k in range(20):
            x, z = 47 * (i - 9.5), 47 * (k - 9.5)
            if math.hypot(x, z) < 452:
                w.plate(G(x, -4, z), UP, F, (44, 7, 44), A if (i + k) % 3 else W.BLUE)
    for k in range(17):
        q = math.tau * (k + 0.5) / 17
        if math.cos(q) > 0.8:
            continue
        v = way(q)
        hue, trim = ((C, B), (W.BLUE, A), (B, C))[k % 3]
        c = G(0, 0, 0) + v * 424
        t = np.cross(UP, v)
        n = 3 + k % 2
        for h in range(n):
            for e in (-1, 1):
                w.part = "wall"
                w.plate(c + t * 34 * e + UP * (30 + 58 * h) - v * 4 * h, v, UP, (64, 9, 55), hue)
                w.part = "beam"
                w.plate(c + t * 34 * e + UP * (30 + 58 * h) - v * (13 + 4 * h) + t * 19 * e, v, UP, (7, 6, 50), trim)
                w.part = "window"
                w.plate(c + t * 28 * e + UP * (36 + 58 * h) - v * (13 + 4 * h), v, UP, (19, 5, 26), C if hue != C else A)
        w.part = "gable"
        for e in (-1, 1):
            w.plate(c + t * 33 * e + UP * (58 * n + 30) + v * 6, W.unit(UP + t * e * 1.0), v, (88, 8, 56), trim)

    def clear(d, x, z):
        return d @ UP > 0.38

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, C, B)[k % 3], (B, A, C)[k % 3], 1.1, 1 + k % 3, C)
    spread(w, 110, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.42:
            return ("land", W.BLUE, False, 0)
        return ("land", A if d @ F > 0 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    mouth(w)
    carts(w)
    crowd(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    mouth(w)
    carts(w)
    crowd(w)
    town(w)
    core(w)
    air.fill(w, "crown", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="wheel")
    land.first(w, "tooth", "eye", "fire_", "rope", "hat", "arm", "man", "prop", "horn", "brow", "lip", "smoke", "post", "cloth", "wheel", "back", "top", "stage", "beam", "window", "gable", "wall", "house", "roof", "square", "land", "core", "core")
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
    "whole": look(-F * 760 + S * 460 + UP * 1060, UP * 660, 104, UP),
    "mouth": look(G(-20, 170, 30), G(300, 170, 0), 104, UP),
    "in": look(G(330, 128, 0), G(-100, 130, 0), 112, UP),
    "carts": look(G(-60, 210, 70), G(130, 130, 290), 104, UP),
    "supper": look(G(20, 210, -90), G(130, 140, -290), 104, UP),
    "far": look(-F * 660 - S * 760 + UP * 860, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Mindthepiano", "cytoplasm": ("Upstairswindows", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "MushroomCoral", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SlipperLobster", "Charge", 4), ("Murex", "Mass", 4), ("Physalia", "Time", 4), ("MantisShrimp", "Space", 4), ("Cowfish", "Space", 4))]
HIVES = []
