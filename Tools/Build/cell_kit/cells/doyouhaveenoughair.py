"""Eight people shut in a glass house for two years, with a sea, a desert and a jungle.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "doyouhaveenoughair"
SEED = 4553
NAME = "Who Has Eaten the Bananas"
DESCRIPTION = "A great glass house in a desert, shut and sealed, with a small sea and its own beach, a rain forest, a marsh, a dry desert and a farm all under one roof, two enormous lungs to breathe with, and eight very thin people. Fly from room to room."
ORIGIN = {
    "maker": "somebody with a great deal of money and a book about Mars",
    "today": "two years, with the door shut",
    "needs": "a banana, please",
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
    return table(d, 500, 0.95) + (0 if d @ UP > 0.6 else 18 * math.sin(7 * (d @ X)) * math.cos(4 * (d @ Z) + 1))


def strut(w, p, q, hue=None):
    stick(w, p, q, 7, 7, W.BLUE if hue is None else hue)


def pyramid(w):
    """the jungle has the tall one"""
    c = G(-250, 4, 0)
    w.part = "frame"
    lev = [(152, 0), (152, 74), (112, 74), (112, 148), (70, 148), (70, 218), (28, 218), (28, 262)]
    for j, (b, y) in enumerate(lev):
        for g in range(4):
            u = (F, S, -F, -S)[g]
            v = (S, -F, -S, F)[g]
            m = 6 if b > 100 else 4 if b > 60 else 2
            for i in range(m):
                z0, z1 = -b + 2 * b * i / m, -b + 2 * b * (i + 1) / m
                strut(w, c + u * b + v * z0 + UP * y, c + u * b + v * z1 + UP * y, C if j % 2 else W.BLUE)
            if j % 2 == 0:
                y1 = lev[j + 1][1]
                for i in range(m + 1):
                    z0 = -b + 2 * b * i / m
                    if i < m or True:
                        strut(w, c + u * b + v * z0 * 0.985 + UP * (y + 4), c + u * b + v * z0 * 0.985 + UP * (y1 - 4), C)
                    if i < m and not (j == 0 and g == 0 and i in (2, 3)):
                        z1 = -b + 2 * b * (i + 0.5) / m
                        strut(w, c + u * b + v * (z0 + 5) + UP * (y + 6), c + u * b + v * z1 + UP * (y1 - 7))
                        strut(w, c + u * b + v * z1 + UP * (y1 - 7), c + u * b + v * (z0 + 2 * b / m - 5) + UP * (y + 6))


def jungle(w):
    c = G(-250, 4, 0)
    for i in range(19):
        a = 2.4 * i
        r = 26 * math.sqrt(i) + 8
        p = c + F * r * math.cos(a) + S * r * math.sin(a)
        high = (190 if r < 60 else 118 if r < 100 else 52) * (0.85 + 0.15 * math.sin(3 * i))
        w.part = "trunk"
        for h in range(3):
            w.plate(p + UP * high * (h + 0.5) / 3, F, UP, (10, 10, high / 3 * 0.95), W.BLUE)
        w.part = "leaf"
        for k in range(6):
            b = math.tau * k / 6 + i
            v = F * math.cos(b) + S * math.sin(b)
            w.plate(p + UP * (high + 7) + v * 15, W.unit(UP + v * 0.4), W.unit(v - UP * 0.4), (13, 5, 29), A if i % 3 else B)
    w.part = "fall"
    for h in range(5):
        w.plate(c + F * 96 + S * 40 + UP * (12 + 22 * h), F, UP, (19, 6, 21), A if h % 2 else W.BLUE)


def vault(w):
    """and the sea, the marsh and the desert share the long one"""
    w.part = "frame"
    for i in range(16):
        x = -84 + 29 * i
        n = 9
        for k in range(n):
            a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
            p = G(x, 4 + 128 * math.sin(a0), 122 * math.cos(a0))
            q = G(x, 4 + 128 * math.sin(a1), 122 * math.cos(a1))
            stick(w, p, q, 8, 8, C if i % 2 else W.BLUE, 0.94)
            if i < 15 and k > 0:
                strut(w, p + F * 5, p + F * 24, W.BLUE if (i + k) % 2 else C)
    w.part = "water"
    for i in range(6):
        for j in range(7):
            x = -66 + 24 * i
            if i == 5 and j < 3:
                continue
            w.plate(G(x, 15 + 3 * math.sin(i + 1.3 * j), 28 * (j - 3)), W.unit(UP + F * 0.2 * math.sin(2 * i + j)), S, (22, 6, 26), A)
    w.part = "beach"
    for j in range(7):
        for i in range(2):
            w.plate(G(82 + 24 * i, 16 + 5 * i, 28 * (j - 3)), W.unit(UP - F * 0.2), S, (23, 7, 27), C if (i + j) % 3 else W.BLUE)
    w.part = "reed"
    for i in range(44):
        x = 132 + 70 * ((i * 0.618) % 1)
        z = -92 + 184 * ((i * 0.381) % 1)
        w.plate(G(x, 26 + 8 * math.sin(i), z), F, W.unit(UP + S * 0.2 * math.sin(3 * i)), (5, 5, 44), (B, A)[i % 3 == 0])
    w.part = "cactus"
    for i in range(13):
        x = 226 + 104 * ((i * 0.618) % 1)
        z = -84 + 168 * ((i * 0.381 + 0.1) % 1)
        h = 44 + 24 * ((i * 0.27) % 1)
        w.plate(G(x, 5 + h / 2, z), F, UP, (12, 12, h), B)
        if i % 2:
            for e in (-1, 1):
                w.plate(G(x, 22 + 6 * e, z + 11 * e), UP, S, (8, 8, 12), B)
                w.plate(G(x, 33 + 6 * e, z + 17 * e), F, UP, (8, 8, 20), B)


def lungs(w):
    """when it is hot the air has to go somewhere, so the floor of these goes up and down"""
    for e in (-1, 1):
        c = G(40 + 60 * e, 4, 272 * e)
        for j in range(5):
            t = (j + 0.35) / 5 * math.pi / 2
            r, y = 92 * math.cos(t), 78 * math.sin(t)
            n = max(5, int(math.tau * r / 38))
            w.part = "lung"
            for i in range(n):
                a = math.tau * (i + 0.5 * (j % 2)) / n
                v = F * math.cos(a) + S * math.sin(a)
                if j < 2 and v @ S * -e > 0.86:
                    continue
                w.plate(c + v * r + UP * (y + 6), W.unit(v * math.cos(t) + UP * math.sin(t)), np.cross(UP, v), (26, 6, math.tau * r / n * 0.92), B if (i + j) % 3 else W.BLUE)
        w.part = "skin"
        hoop(w, c + UP * 22, UP, F, 46, 9, 50, 7, (C,), tilt=2.6)
        w.part = "tunnel"
        for i in range(4):
            z = (134 + 15 * i) * e
            for k in range(4):
                a = math.pi * (k + 0.5) / 4
                w.plate(G(40 + 60 * e + 17 * math.cos(a), 6 + 25 * math.sin(a), z), F * math.cos(a) + UP * math.sin(a), S, (17, 6, 14), W.BLUE)


def people(w):
    c = G(392, 4, 0)                                              # where they live, and the kitchen, which is empty
    w.part = "pane"
    for h in range(3):
        for k in range(5):
            w.plate(c + F * 40 + UP * (24 + 40 * h) + S * 37 * (k - 2), F, S, (22, 6, 25), A)
    w.part = "home"
    for h in range(3):
        for e in (-1, 1):
            w.plate(c + F * 31 * e + UP * (24 + 40 * h), F, S, (37, 10, 196), B if h % 2 else W.BLUE)
            w.plate(c + S * 100 * e + UP * (24 + 40 * h), S, F, (37, 10, 50), B)
    w.plate(c + UP * 128, UP, S, (78, 9, 214), C)
    w.part = "man"
    for i, (x, y, z, f) in enumerate(((104, 25, 40, -F), (90, 19, -46, -F), (-250, 8, 118, S), (180, 8, 60, F), (282, 8, -20, S), (-128, 8, -26, -F), (30, 24, -10, S), (262, 8, 52, F))):
        person(w, G(x, y, z), UP, f, C, C, (0.6, 2.2) if i % 2 else (0.4, 0.4), 0.52)
    w.part = "crowd"
    for i in range(54):                                           # a coach comes at eleven
        e = 1 if i % 2 else -1
        x = -170 + 15.5 * (i // 2)
        z = (176 + 24 * (i % 3)) * e
        if 60 < abs(x - 40 - 60 * e) + 0 or True:
            if abs(x - 40 - 60 * e) < 42 or (x < -90 and abs(z) < 172):
                continue
            person(w, G(x, 5, z), UP, W.unit(-S * e + F * 0.3 * math.sin(i)), (A, B, W.BLUE)[i % 3], (B, C, A)[i % 3], (2.5, 0.3) if i % 5 == 0 else (1.6, 1.6) if i % 3 == 0 else (0.4, 0.4), 0.55 if i % 4 else 0.38)
    w.part = "coach"
    for i in range(4):
        w.plate(G(-20 + 34 * i, 30, -400), UP, F, (38, 36, 32), A if i % 3 else W.BLUE)
    for i in range(3):
        for e in (-1, 1):
            hoop(w, G(-12 + 58 * i, 14, -400 + 21 * e), S, UP, 9, 5, 7, 6, (W.BLUE,))


def desert(w):
    def clear(d, x, z):
        return d @ UP > 0.58

    def put(k, d, x, z):
        c = d * rise(d)
        f = turned(d, UP)
        s = np.cross(d, f)
        if k % 3 == 0:
            w.part = "stone"
            for i in range(3):
                w.plate(c + d * 14 + (f * math.cos(2.1 * i) + s * math.sin(2.1 * i)) * 22, W.unit(d + f * 0.5 * math.sin(i + k)), f, (32, 24, 38), (C, W.BLUE, C)[i])
            return
        w.part = "saguaro"
        g = 1.0 + 0.5 * ((k * 0.37) % 1)
        for h in range(3):
            w.plate(c + d * (18 + 36 * h) * g, f, d, (19 * g, 19 * g, 34 * g), B if h % 2 == 0 or k % 2 else A)
        for e, y in ((-1, 44), (1, 58)):
            w.plate(c + (d * y + s * 21 * e) * g, d, s, (13 * g, 13 * g, 20 * g), B)
            w.plate(c + (d * (y + 25) + s * 33 * e) * g, f, d, (13 * g, 13 * g, 40 * g), B)
    spread(w, 200, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.66:
            return ("floor", W.BLUE if (i + h) % 3 else C, (i + h) % 4 == 0, 0)
        return ("dust", (C if d @ S > -0.2 else A) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(3 * q + 1) * math.cos(2 * lat) > 0.55 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    people(w)
    pyramid(w)
    vault(w)
    jungle(w)
    lungs(w)
    desert(w)
    core(w)
    air.fill(w, "leaf", "river", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="fish")
    land.first(w, "hat", "pane", "man", "crowd", "coach", "cactus", "reed", "leaf", "trunk", "fall", "water", "beach", "frame", "skin", "tunnel", "lung", "home", "saguaro", "stone", "floor", "dust", "core", "core")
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
    "whole": look(F * 700 + S * 520 + UP * 1080, UP * 520, 104, UP),
    "jungle": look(G(-20, 210, 190), G(-250, 110, 0), 96, UP),
    "sea": look(G(196, 64, 0), G(-80, 50, 0), 108, UP),
    "desert": look(G(130, 80, 40), G(360, 30, -20), 108, UP),
    "lung": look(G(100, 34, 212), G(100, 62, 340), 112, UP),
    "far": look(-F * 640 - S * 620 + UP * 900, UP * 500, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Shehasletitgrow", "cytoplasm": ("Hedgerow", "layers"), "sky": "Threehumps"}
FLORA = [
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Saguaro", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Eunice", "Time", 4), ("Guitarfish", "Mass", 4), ("Tridacna", "Charge", 4), ("Porpita", "Space", 4), ("Cucumaria", "Time", 4))]
HIVES = []
