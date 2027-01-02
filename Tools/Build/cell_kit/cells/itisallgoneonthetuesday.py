"""A whole city made of snow, with a palace in it as big as the real one, for seven days.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisallgoneonthetuesday"
SEED = 4566
NAME = "It Has to Be Gone by Wednesday Lunchtime"
DESCRIPTION = "A square in a cold city in February, where the army has brought in thirty thousand lorries of snow and people have cut it into a palace, a lion, a train, a temple and a slide, all full size, lit up blue at night, and next week somebody comes with a digger. Fly in at the palace door and out through the slide."
ORIGIN = {
    "maker": "the army, some builders, and every school in the city",
    "today": "thirty thousand lorries of snow",
    "needs": "it to stay at minus six",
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
    return table(d, 490, 0.95)


def palace(w):
    c = -170
    w.part = "snow"
    for e in (-1, 1):                                             # two wings and a middle, and you can walk in
        for i in range(8):
            for h in range(5):
                z = (44 + 28 * i) * e
                w.plate(G(c, 18 + 29 * h, z), F, S, (28, 11, 27), W.BLUE if (i + h) % 2 else A)
                if h < 4 and i > 1:
                    w.plate(G(c - 130, 18 + 29 * h, z), -F, S, (28, 11, 27), A if (i + h) % 3 else W.BLUE)
            w.part = "window"
            if i % 2:
                for h in (0, 2):
                    w.plate(G(c + 9, 26 + 34 * h, (44 + 28 * i) * e), F, UP, (13, 5, 34), C)
            w.part = "snow"
        for j in range(5):
            for h in range(4):
                w.plate(G(c - 16 - 26 * j, 18 + 29 * h, 254 * e), S, F, (28, 11, 25), A if (j + h) % 2 else W.BLUE)
                w.plate(G(c - 16 - 26 * j, 18 + 29 * h, 34 * e), S, F, (28, 9, 25), W.BLUE if (j + h) % 2 else A)
        for i in range(9):
            for j in range(4):
                w.plate(G(c - 18 - 32 * j, 168 + 15 * (1.5 - abs(j - 1.5)), (44 + 26 * i) * e), W.unit(UP + F * 0.42 * (1 if j < 2 else -1)), S, (32, 8, 25), W.BLUE)
        w.part = "turret"
        for h in range(7):
            hoop(w, G(c + 4, 18 + 28 * h, 254 * e), UP, F, 29, 8, 27, 9, (A, W.BLUE), off=0.5 * (h % 2))
        for h in range(4):
            hoop(w, G(c + 4, 212 + 17 * h, 254 * e), UP, F, (33, 34, 21, 7)[h], (8, 8, 6, 4)[h], 19, 8, (C, C, W.BLUE, C), tilt=(-0.4, 0.35, 1.0, 1.4)[h])
    w.part = "dome"                                               # over the middle
    for h in range(6):
        hoop(w, G(c - 66, 158 + 24 * h, 0), UP, F, (60, 63, 59, 47, 28, 9)[h], (14, 14, 13, 11, 8, 4)[h], 25, 9, (B, B, W.BLUE), tilt=(-0.1, 0.1, 0.4, 0.8, 1.2, 1.5)[h], off=0.5 * (h % 2))
    w.plate(G(c - 66, 318, 0), F, UP, (9, 9, 46), C)
    for e in (-1, 1):
        w.plate(G(c + 20, 66, 34 * e), F, UP, (17, 17, 126), A)
    w.plate(G(c + 20, 138, 0), UP, S, (24, 14, 100), W.BLUE)
    for j in range(4):
        w.plate(G(c + 34 + 15 * j, 27 - 7 * j, 0), UP, S, (15, 8, 92), W.BLUE if j % 2 else A)


def lion(w):
    """he has got his paw on a ball, and a pigeon on his head"""
    c = G(160, 4, -250)
    f = W.unit(S + F * -0.3)
    s = np.cross(UP, f)
    w.part = "lion"

    def L(x, y, z=0.0):
        return c + f * x + UP * y + s * z
    for i in range(6):
        t = i / 5
        hoop(w, L(-52 + 62 * t, 42 + 62 * t), W.unit(f * 0.72 + UP * 0.7), UP, 44 - 9 * t, 10, 21, 9, (B, B, W.BLUE, B))
    for e in (-1, 1):
        for h in range(3):
            w.plate(L(48 + 3 * h, 15 + 27 * h, 26 * e), f, UP, (23, 22, 26), B if h % 2 == 0 else W.BLUE)
        w.plate(L(62, 9, 26 * e), UP, f, (25, 16, 32), B)
        w.plate(L(-46, 20, 42 * e), s, f, (36, 18, 62), B)
    w.part = "mane"
    for r, n, x in ((52, 13, 34), (40, 10, 48)):
        hoop(w, L(x, 146), f, UP, r, n, 25, 10, (C, W.BLUE) if r > 45 else (C,), tilt=-0.5)
    w.part = "face"
    hoop(w, L(56, 144), f, UP, 17, 7, 24, 14, (B,), tilt=0.9)
    w.plate(L(74, 136), f, UP, (22, 14, 16), W.BLUE)
    for e in (-1, 1):
        w.plate(L(68, 158, 12 * e), f, UP, (8, 6, 8), A)


def train(w):
    c = G(210, 4, 230)
    v = W.unit(-F * 0.9 - S * 0.25)
    s = np.cross(UP, v)

    def L(x, y, z=0.0):
        return c + v * x + UP * y + s * z
    w.part = "train"
    for i in range(6):
        hoop(w, L(-6 + 24 * i, 64), v, UP, 33, 10, 22, 9, (B, B, B, W.BLUE) if i % 2 else (B,))
    w.plate(L(132, 64), v, UP, (42, 9, 42), C)
    for h in range(3):
        for e in (-1, 1):
            w.plate(L(-54, 44 + 30 * h, 42 * e), s, v, (28, 9, 54), B if h != 1 else A)
    w.plate(L(-54, 134), UP, s, (72, 9, 100), W.BLUE)
    hoop(w, L(108, 112), UP, v, 14, 7, 30, 9, (C, W.BLUE))
    hoop(w, L(48, 105), UP, v, 14, 7, 15, 9, (A,))
    for x in (0, 44, 88):
        for e in (-1, 1):
            hoop(w, L(x, 23, 37 * e), s, UP, 19, 9, 10, 8, (C, W.BLUE))
    w.part = "steam"
    for i in range(6):
        hoop(w, L(100 - 16 * i, 148 + 21 * i, 6 * math.sin(i)), UP, v, 15 + 5 * i, 7, 20, 10, (W.BLUE, A), tilt=0.5)


def slide(w):
    """it is quicker than you think, and there is a queue"""
    w.part = "slide"
    m = 26
    P_ = []
    for i in range(m + 1):
        t = i / m
        P_.append(G(-30 + 250 * t, 14 + 176 * (1 - t) ** 1.5, 60 - 190 * t + 42 * math.sin(math.pi * t)))
    for i in range(m):
        a, b = P_[i], P_[i + 1]
        v = W.unit(b - a)
        s = W.unit(np.cross(UP, v))
        n = np.cross(v, s)
        L = np.linalg.norm(b - a) * 0.97
        w.plate((a + b) / 2, n, v, (38, 7, L), A)
        for e in (-1, 1):
            w.plate((a + b) / 2 + s * 24 * e + n * 9, W.unit(s * e - n * 0.4), v, (22, 7, L), W.BLUE if i % 3 else C)
        if i % 4 == 2:
            w.part = "man"
            person(w, (a + b) / 2 + n * 3 - UP * 8, n, v, (C, B)[i % 8 == 2], (B, C)[i % 8 == 2], (2.7, 2.7), 0.52)
            w.part = "slide"
        if i % 4 == 0 and (a @ UP) - BASE > 40:
            y = (a @ UP) - BASE - 14
            for e in (-1, 1):
                w.plate(a - UP * (y / 2 + 14) + s * 17 * e, v, UP, (13, 13, y), W.BLUE)
    for i in range(13):
        w.plate(G(-42 - 4 * i, 184 - 14 * i, 66 + 8 * i), UP, F, (32, 7, 13), W.BLUE if i % 2 else A)


def people(w):
    w.part = "lamp"
    for i in range(18):
        a = math.tau * i / 18
        q = G(430 * math.cos(a), 5, 430 * math.sin(a))
        w.plate(q + UP * 50, F, UP, (6, 6, 92), W.BLUE)
        w.plate(q + UP * 104, UP, F, (17, 15, 17), C)
    n = 0
    for i in range(150):
        a, r = 2.39996 * i, 34 * math.sqrt(i + 1)
        x, z = r * math.cos(a), r * math.sin(a)
        if x < -110 and abs(z) < 290 or math.hypot(x - 160, z + 250) < 92 or (x > 60 and 150 < z < 320) or r > 420 or (-60 < x < 250 and -170 < z < 110 and abs((x + 30) / 250 * 190 - 60 + z) < 70):
            continue
        n += 1
        w.part = "man"
        person(w, G(x, 5, z), UP, W.unit(F * (-170 - x) + S * (math.sin(i) * 200 - z)), (C, B, A)[n % 3], (B, W.BLUE, C)[n % 3], (0.4, 0.4) if n % 4 else (2.6, 0.4), 0.72 if n % 3 else 0.48)
    w.part = "digger"                                             # he is only looking at it, for now
    c = G(360, 5, 40)
    w.plate(c + UP * 30, UP, F, (46, 26, 60), C)
    w.plate(c + UP * 56 + F * 8, UP, F, (30, 26, 28), A)
    for e in (-1, 1):
        w.plate(c + UP * 11 + S * 22 * e, S, F, (20, 13, 70), W.BLUE)
    stick(w, c + UP * 44 - F * 24, c + UP * 104 - F * 72, 11, 11, C)
    stick(w, c + UP * 104 - F * 72, c + UP * 58 - F * 108, 9, 9, C)
    w.plate(c + UP * 44 - F * 112, W.unit(F + UP * 0.4), S, (26, 8, 34), W.BLUE)


def city(w):
    def clear(d, x, z):
        return d @ UP > 0.58

    def put(k, d, x, z):
        f = turned(d, UP)
        if k % 5 == 0:                                            # and here is some more
            c = d * (rise(d) + 14)
            w.part = "lorry"
            w.plate(c + d * 18 - f * 12, d, f, (40, 22, 62), (C, B)[k % 2])
            w.plate(c + d * 40 - f * 12, d, f, (36, 18, 54), W.BLUE)
            w.plate(c + d * 24 + f * 36, d, f, (36, 34, 26), (C, B)[k % 2])
            return
        home(w, d, f, (B, C, W.BLUE)[k % 3], W.BLUE if k % 3 != 2 else A, 1.3, 1 + k % 3, C if k % 3 != 1 else A)
    spread(w, 126, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.66:
            return ("square", W.BLUE if (i + h) % 3 else A, (i + h) % 4 == 0, 0)
        return ("streets", (B if d @ F > 0 else C) if (i + h) % 3 == 0 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(math.sin(3 * q)) < 0.13 or abs(math.sin(3 * q + 6 * abs(lat))) < 0.12 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    slide(w)
    lion(w)
    train(w)
    palace(w)
    people(w)
    city(w)
    core(w)
    air.fill(w, "snowman", "steps", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="crown")
    land.first(w, "hat", "man", "face", "mane", "window", "lamp", "digger", "steam", "slide", "lion", "train", "dome", "turret", "snow", "lorry", "house", "roof", "square", "streets", "core", "core")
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
    "whole": look(F * 760 + S * 300 + UP * 960, UP * 560, 104, UP),
    "palace": look(G(250, 130, 60), G(-170, 140, 0), 104, UP),
    "lion": look(G(120, 90, -90), G(168, 100, -260), 100, UP),
    "slide": look(G(-66, 240, 84), G(190, 30, -110), 104, UP),
    "inside": look(G(-155, 70, -2), G(-120, 90, 0), 110, UP),
    "far": look(-F * 640 - S * 620 + UP * 960, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Crazing", "cytoplasm": ("Snowflake", "even"), "sky": "Backwards"}
FLORA = [
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mammuthus", "Space", 2), ("Smilodon", "Charge", 2), ("Siskin", "Time", 4), ("Goose", "Mass", 3), ("Elasmotherium", "Space", 2))]
HIVES = []
