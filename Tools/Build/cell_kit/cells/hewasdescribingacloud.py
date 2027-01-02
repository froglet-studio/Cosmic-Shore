"""The head of a poet, as big as a house, lying on its side in the long grass of a park, with children in one ear.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hewasdescribingacloud"
SEED = 4480
NAME = "He Was in the Middle of Describing a Cloud"
DESCRIPTION = "Nobody knows where the rest of him went. The head has been lying in the park since before the park, on one ear, looking at the sky with an expression as if the next word were just about to come. Children go in at the top ear and come out at the mouth, and it is considered lucky. The gardeners mow round him and trim his eyebrows in June. There is a bench by his nose for people who want to be quiet with somebody. Every so often a cloud goes over that is exactly right, and everybody in the park looks at him to see."
ORIGIN = {
    "maker": "a sculptor who did the head first",
    "today": "a very large stone, a chisel and a verse and a half",
    "needs": "children, and a cloud from time to time",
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


# he lies on his back in the grass, a bit turned to one side. U is the way that his face looks, V is the way to the top of his head
U = W.unit(UP * 0.88 + S * 0.46)
V = W.unit(F - U * (F @ U))
Q = np.cross(V, U)
HC = G(20, 150, -10)
RW, RD, RH = 150.0, 170.0, 215.0                                  # across, front to back, chin to crown


def skin(lat, q):
    """a place on the head. q = 0 is the middle of the face"""
    z = math.sin(lat)
    p = max(0.05, 1 - abs(z) ** 2.4) ** 0.5
    if z < 0:
        p *= 1 - 0.16 * abs(z)
    return HC + V * RH * z + U * RD * p * math.cos(q) + Q * RW * p * math.sin(q)


def face(w):
    ROWS, COLS = 15, 26
    for i in range(ROWS):
        lat = (-0.5 + (i + 0.5) / ROWS) * math.pi * 0.95
        z = math.sin(lat)
        for j in range(COLS):
            q = math.tau * (j + 0.5 * (i % 2)) / COLS
            if q > math.pi:
                q -= math.tau
            c = skin(lat, q)
            if c @ UP < R + 2:
                continue
            a, b = skin(lat, q - math.pi / COLS), skin(lat, q + math.pi / COLS)
            e, g = skin(lat - 0.45 * math.pi * 0.95 / ROWS, q), skin(lat + 0.45 * math.pi * 0.95 / ROWS, q)
            t, v = W.unit(b - a), W.unit(g - e)
            n = W.unit(np.cross(t, v))
            if n @ (c - HC) < 0:
                n = -n
            hair = z > 0.52 - 0.10 * math.cos(3 * q) or abs(q) > 1.95 and z > -0.35
            if abs(q) < 0.62 and -0.60 < z < -0.40:
                continue                                          # they come out here
            if abs(abs(q) - 1.62) < 0.2 and abs(z - 0.02) < 0.16:
                continue                                          # and they go in here
            w.part = "hair" if hair else "skin"
            grow = 13 if hair else 0
            w.plate(c + n * grow, n, v, (float(np.linalg.norm(b - a)) * 0.95, 20 if hair else 11, float(np.linalg.norm(g - e)) * 0.94), (B if (i + j) % 5 else W.BLUE) if hair else (C if (i * 3 + j) % 9 else W.BLUE))
    w.part = "feature"
    for h in range(6):                                            # the nose
        z = 0.20 - 0.088 * h
        r = RD * (max(0.05, 1 - abs(z) ** 2.4) ** 0.5)
        w.plate(HC + V * RH * z + U * (r + 7 + 7.0 * h), W.unit(U + V * 0.35), V, (24 + 5.5 * h, 25 + 7 * h, 18), C)
    for g in (-1, 1):
        w.plate(HC + V * RH * -0.29 + U * (RD * 0.98 + 22) + Q * 32 * g, W.unit(U + Q * g * 0.6), V, (22, 28, 24), C)
        for h in range(4):                                        # and the eyebrows, which they do in june
            q = (0.18 + 0.15 * h) * g
            c = skin(0.42 + 0.05 * math.sin(math.pi * h / 3), q)
            n = W.unit(U * math.cos(q) + Q * math.sin(q))
            w.plate(c + n * 20, n, W.unit(np.cross(V, n)), (22, 27, 25), B)
        c = skin(0.18, 0.40 * g)                                  # he is looking at the sky
        n = W.unit(U * math.cos(0.40 * g) + Q * math.sin(0.40 * g))
        s = W.unit(np.cross(V, n))
        w.plate(c + n * 13, n, s, (28, 9, 62), W.BLUE)
        w.plate(c + n * 20, n, s, (24, 9, 24), A)
        for h in (-1, 1):
            w.plate(c + n * 19 + V * 21 * h, W.unit(n + V * h * 0.4), s, (11, 15, 70), C)
    for h in (-1, 1):                                             # the next word is just about to come
        for m in range(5):
            q = 0.24 * (m - 2)
            c = skin(math.asin(-0.50 + 0.135 * h), q)
            n = W.unit(U * math.cos(q) + Q * math.sin(q))
            w.plate(c + n * 13, n, W.unit(np.cross(V, n)), (22, 26, 34), B)
    for m in range(9):                                            # the beard of him
        for i in range(3):
            q = 0.23 * (m - 4)
            z = -0.80 - 0.10 * i
            c = skin(math.asin(max(-0.98, z)), q)
            n = W.unit(U * math.cos(q) + Q * math.sin(q) - V * 0.9)
            w.plate(c + n * (22 + 6 * i), n, W.unit(V - n * (V @ n)), (30, 24, 36), B)
    w.part = "ear"
    for g in (-1, 1):
        c = skin(0.02, 1.62 * g)
        n = W.unit(Q * g)
        hoop(w, c + n * 13, n, V, 36, 11, 21, 12, (C,), flat=0.74)


def children(w):
    n = 0
    for g in (-1,):
        for m in range(5):                                        # in at the ear
            c = skin(0.02, 1.62 * g) + Q * g * (20 + 27 * m) - V * 4
            h = c @ UP
            if h < R + 12:
                continue
            w.part = "ladder"
            for e in (-1, 1):
                stick(w, c + V * 13 * e, c + V * 13 * e - UP * 0 + Q * g * 24, 5, 5, W.BLUE)
    for m, (z, q) in enumerate(((-0.34, 0.0), (-0.08, 0.34), (0.44, -0.1), (0.47, 0.42), (0.90, 0.2), (0.86, -0.9), (0.45, -0.62), (-0.62, 0.62))):
        c = skin(math.asin(z), q)                                 # they are sitting all over him
        n = W.unit(U * math.cos(q) + Q * math.sin(q))
        person(w, c + UP * 22 + n * 24, UP, W.unit(n - UP * (n @ UP) + F * 0.01), A, (W.BLUE, B)[m % 2], ((2.6, 2.6), (0.5, 2.4), (0.4, 0.4))[m % 3], 0.52)
    c = skin(math.asin(-0.50), 0.0)                               # and out at the mouth
    for m in range(3):
        n += 1
        person(w, c + U * (24 + 38 * m) - V * 10 * m, UP, W.unit(S - V * 0.4), A, C, (2.6, 2.6), 0.50)
    for m in range(26):
        q = 2.39996 * m
        x, z = 330 * math.cos(q) * (0.72 + 0.28 * (m % 3) / 2), 330 * math.sin(q) * (0.72 + 0.28 * (m % 3) / 2)
        if abs(x) < 250 and abs(z) < 200:
            continue
        person(w, G(x, 3, z), UP, W.unit(-G(x, 0, z) + UP * (G(x, 0, z) @ UP) + F), (A, W.BLUE, B)[m % 3], (C, B, A)[m % 3], ((0.4, 0.4), (0.4, 2.7), (0.9, 0.9))[m % 3], 0.85)


def park(w):
    w.part = "bench"
    for x, z, a in ((150, 236, 0.2), (-120, 262, -0.2), (60, -300, 3.0), (330, 40, 1.5)):
        c = G(x, 0, z)
        f = -W.unit(F * math.sin(a) + S * math.cos(a))
        s = np.cross(UP, f)
        for m in range(3):
            w.plate(c + UP * 24 + f * 9 * (m - 1), UP, s, (8, 4, 80), W.BLUE)
            w.plate(c + UP * (35 + 11 * m) - f * 17, f, s, (9, 4, 80), W.BLUE)
        for g in (-1, 1):
            w.plate(c + UP * 12 + s * 32 * g, s, UP, (24, 6, 22), B)
    w.part = "mower"                                              # they mow round him
    c = G(230, 0, -230)
    hoop(w, c + UP * 17, S, UP, 17, 9, 38, 7, (C, W.BLUE))
    stick(w, c + UP * 18 - F * 20, c + UP * 52 - F * 62, 6, 6, W.BLUE)
    person(w, c - F * 82 + UP * 2, UP, F, B, W.BLUE, (1.2, 1.2), 0.95)
    w.part = "tree"
    for k in range(13):
        a = math.tau * k / 13 + 0.12 * (k % 2)
        c = G(418 * math.cos(a), 0, 418 * math.sin(a))
        for m in range(3):
            w.plate(c + UP * (24 + 42 * m), F, UP, (22 - 3 * m, 22 - 3 * m, 40), C)
        for m in range(5):
            hoop(w, c + UP * (128 + 34 * m), UP, F, (48, 66, 68, 54, 30)[m], (8, 10, 10, 8, 6)[m], 36, 12, (A, A, A, W.BLUE), tilt=(-0.4, -0.15, 0.15, 0.4, 0.8)[m], off=0.5 * (m % 2))


def cloud(w):
    """that one is exactly right"""
    w.part = "cloud"
    c = UP * 1015 + S * 210 - F * 40
    v = F
    for x, y, r in ((-150, 0, 42), (-78, 12, 62), (12, 26, 78), (100, 8, 60), (166, -4, 38)):
        o = c + v * x + UP * y
        n = max(3, int(2 * r / 24))
        for m in range(n):
            t = ((m + 0.5) / n * 2 - 1) * r * 0.9
            rr = math.sqrt(max(16.0, r * r - t * t))
            hoop(w, o + UP * t, UP, F, rr, max(6, int(rr / 5.2)), 2 * r * 0.9 / n * 0.95, 9, (W.BLUE, W.BLUE, A), tilt=t / r * 0.9, off=0.5 * (m % 2))


def city(w):
    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, C, W.BLUE)[k % 3], (B, C, B)[k % 3], 1.2, 1 + k % 2, A)
    spread(w, 124, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            x, z = (d @ F) * R / max(0.2, d @ UP), (d @ S) * R / max(0.2, d @ UP)
            if abs(math.hypot(x, z) - 345) < 22:
                return ("path", C if (i + h) % 3 else W.BLUE, False, 0)
            return ("grass", A if (i + h) % 4 else W.BLUE, (i + h) % 3 == 0, 0)
        return ("land", (B if d @ F > 0 else A) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(4 * lat + 2 * q) > -0.4 else (A, 0))


def build(w):
    face(w)
    children(w)
    park(w)
    cloud(w)
    city(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    face(w)
    children(w)
    park(w)
    cloud(w)
    city(w)
    core(w)
    air.fill(w, "cloud", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="book")
    land.first(w, "ear", "feature", "hat", "arm", "man", "ladder", "bench", "mower", "skin", "hair", "cloud", "tree", "window", "house", "roof", "path", "grass", "land", "core", "core")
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
    "whole": look(S * 760 + F * 300 + UP * 1080, UP * 640, 104, UP),
    "face": look(HC + U * 330 + S * 90 - V * 60, HC, 104, V),
    "nose": look(G(-150, 250, 330), HC + UP * 20, 104, UP),
    "in": look(HC - V * 30 + U * 60, HC + V * 120 + U * 20, 112, U),
    "path": look(G(340, 80, 190), HC, 104, UP),
    "far": look(-F * 800 + S * 420 + UP * 900, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Script", "cytoplasm": ("Meadow", "streams"), "sky": "Nurserywindow"}
FLORA = [
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hops", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Charge", 4), ("Quetzalcoatlus", "Mass", 2), ("Archaeopteryx", "Space", 4), ("StagBeetle", "Time", 4), ("Rhamphorhynchus", "Mass", 4))]
HIVES = []
