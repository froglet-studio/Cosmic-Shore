"""A garden belonging to a bishop with a sense of humour, where the water comes out of the chairs.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "donotsitthere"
SEED = 4403
NAME = "Everybody Sits Down and Then He Turns the Tap"
DESCRIPTION = "There is a stone table, laid for ten, and a groove down the middle with the wine in it to keep it cold. The Bishop sits at the end. His is the only seat without a hole in it. There is a crown held up on a jet of water, and a stag that gets you as you leave, and a little town with two hundred people in it who have all been working since 1750, by water, and none of them has ever sat down either."
ORIGIN = {
    "maker": "a bishop who was bored of dinner",
    "today": "one tap",
    "needs": "a warm afternoon and ten people who had not been before",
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
    return table(d, 370, 1.0)


def jet(w, p, v, far, high, r=5, n=7, hue=W.BLUE):
    """water. it goes up and it comes down again"""
    w.part = "water"
    last = p
    for i in range(n):
        t = (i + 1) / n
        q = p + v * far * t + UP * 4 * high * t * (1 - t)
        u = q - last
        w.plate((q + last) / 2, W.unit(np.cross(u, np.cross(UP, v) + F * 0.01)) if far else F, W.unit(u), (r + i * 0.6, r + i * 0.6, np.linalg.norm(u) * 0.93), hue if i % 3 else A)
        last = q


def dinner(w):
    w.part = "table"
    for k in range(6):
        for g in (-1, 1):
            w.plate(G(52 * (k - 2.5), 62, 24 * g), UP, F, (38, 10, 50), C if k % 2 else W.BLUE)
        w.plate(G(52 * (k - 2.5), 58, 0), UP, F, (8, 6, 50), A)       # this is where the wine goes
    for k in (-2, 0, 2):
        w.plate(G(52 * k, 28, 0), F, UP, (62, 14, 56), W.BLUE)
    w.part = "bottle"
    for k in range(9):
        w.plate(G(30 * (k - 4), 77, 17 * (-1) ** k), F, UP, (8, 8, 20), (B, A, C)[k % 3])
    n = 0
    for g in (-1, 1):
        for k in range(5):
            x, z = 56 * (k - 2), 92 * g
            w.part = "stool"
            w.plate(G(x, 15, z), F, UP, (24, 24, 27), C)
            w.plate(G(x, 32, z), UP, F, (32, 7, 32), W.BLUE)
            n += 1
            if n in (4, 9):                                       # those two have gone in to change
                jet(w, G(x, 36, z), S * g * 0.2, 22, 118, 7, 7)
                continue
            person(w, G(x, 54, z + 5 * g), UP, -S * g, (B, C, A)[n % 3], (C, W.BLUE)[n % 2], (2.7, 2.7), 0.8)
            for m in (-1, 1):
                jet(w, G(x + 15 * m, 33, z + 11 * g), W.unit(F * m + S * g * 0.6), 52, 74 + 12 * (n % 3), 4, 6)
    c = G(-212, 0, 0)                                             # and this is the only dry one
    w.part = "throne"
    w.plate(c + UP * 22, UP, F, (56, 40, 46), B)
    w.plate(c + UP * 88 - F * 27, F, UP, (62, 9, 140), B)
    w.part = "mitre"
    for g in (-1, 1):
        w.plate(c + UP * 148 + F * (9 + 7 * g), W.unit(F * g + UP * 0.25), UP, (27, 5, 38), C if g > 0 else W.BLUE)
    person(w, c + UP * 40 + F * 9, UP, F, B, C, (1.8, 0.5), 1.02)
    w.part = "tap"
    hoop(w, c + UP * 92 + F * 53 - S * 22, UP, F, 11, 7, 6, 5, (A,))
    stick(w, c + UP * 4 + F * 53 - S * 22, c + UP * 88 + F * 53 - S * 22, 7, 7, C)


def crown(w):
    c = G(262, 0, 0)
    w.part = "basin"
    for h in range(2):
        hoop(w, c + UP * (9 + 14 * h), UP, F, 58 + 8 * h, 14, 14, 11, (C, W.BLUE), tilt=-0.3)
    w.part = "water"                                              # nobody is holding it
    for h in range(8):
        hoop(w, c + UP * (32 + 25 * h), UP, F, 9 + 0.6 * h, 5, 24, 5, (W.BLUE, A), off=0.4 * h)
    w.part = "crown"
    hoop(w, c + UP * 242, UP, F, 36, 12, 17, 9, (C, B))
    for k in range(6):
        q = math.tau * k / 6
        v = F * math.cos(q) + S * math.sin(q)
        w.plate(c + UP * 268 + v * 33, v, UP, (13, 6, 32), C)
        w.plate(c + UP * 290 + v * 33, v, UP, (9, 9, 9), A)
    for k in range(10):
        q = math.tau * k / 10
        jet(w, c + UP * 232 + (F * math.cos(q) + S * math.sin(q)) * 12, F * math.cos(q) + S * math.sin(q), 74, 40, 4, 5)


def stag(w):
    # and this one is by the gate
    c = G(0, 0, -262)
    K = 1.7
    P = lambda a, y, b=0.0: c + (F * a + UP * y + S * b) * K
    w.part = "stag"
    for h in range(4):
        hoop(w, P(-30 + 21 * h, 72 + 2 * h), F, UP, 27 + 3 * (h in (1, 2)), 9, 34, 8, (B, B, C), off=0.5 * (h % 2))
    for a in (-28, 32):
        for g in (-1, 1):
            stick(w, P(a, 62, 9 * g), P(a + 5 * g, 4, 10 * g), 12, 12, B)
    for h in range(3):
        w.plate(P(42 + 7 * h, 92 + 14 * h), W.unit(F + UP * -0.5), W.unit(UP + F * 0.5), (28 - 3 * h, 26 - 3 * h, 25), B)
    w.plate(P(70, 134), W.unit(UP + F * 0.2), F, (22, 21, 45), B)
    w.part = "horn"
    for g in (-1, 1):
        p = P(60, 142, 6 * g)
        for h in range(4):
            v = W.unit(UP * (1.1 - 0.1 * h) + S * g * (0.9 - 0.25 * h) - F * 0.25)
            q = p + v * 37
            stick(w, p, q, 7, 7, C)
            jet(w, q, W.unit(S * g + F * (0.7 - 0.4 * h)), 88, 34, 4, 5)
            w.part = "horn"
            p = q
    jet(w, P(84, 132), F, 130, 26, 7, 6)
    for k in range(3):                                            # they were leaving
        person(w, G(150 + 32 * k, 5, -258 + 24 * (k - 1)), UP, F, (A, C, B)[k], (C, W.BLUE)[k % 2], (2.6, 2.8), 0.8)


def little_town(w):
    """two hundred people, and none of them has ever sat down"""
    c0 = G(0, 0, 286)
    w.part = "case"
    for k in range(5):
        w.plate(c0 + F * 62 * (k - 2) + UP * 14, UP, F, (118, 24, 60), C if k % 2 else W.BLUE)
    for g in (-1, 1):
        for h in range(5):
            w.plate(c0 + F * 164 * g + UP * (42 + 38 * h), F, S, (36, 14, 108), B if h % 2 else W.BLUE)
    for k in range(9):
        q = math.pi * (k + 0.5) / 9
        w.plate(c0 + UP * 214 + F * 158 * math.cos(q) + UP * 74 * math.sin(q), W.unit(F * math.cos(q) + UP * 2 * math.sin(q)), S, (108, 9, 50), B if k % 2 else C)
    n = 0
    for h in range(4):
        w.part = "shelf"
        z = 20 * h - 24
        for k in range(5):
            w.plate(c0 + F * 58 * (k - 2) + UP * (38 + 44 * h) + S * z, UP, F, (28, 5, 55), W.BLUE if (k + h) % 2 else A)
        for k in range(8):
            n += 1
            o = c0 + F * 38 * (k - 3.5) + UP * (41 + 44 * h) + S * (z - 4)
            if n % 4 == 0:
                w.part = "wheel"
                hoop(w, o + UP * 18, S, UP, 14, 9, 6, 5, (C, A))
                continue
            person(w, o, UP, -S if n % 3 else F, (A, B, C)[n % 3], (C, W.BLUE)[n % 2], ((1.5, 1.5), (2.4, 0.4), (0.6, 1.9))[n % 3], 0.34)
    w.part = "wheel"
    hoop(w, c0 + F * 196 + UP * 74, F, UP, 58, 16, 22, 8, (C, W.BLUE))
    for k in range(4):
        q = math.pi * k / 4
        w.plate(c0 + F * 196 + UP * 74, F, UP * math.cos(q) + S * math.sin(q), (7, 7, 108), B)


def garden(w):
    for k in range(20):                                           # they come out of the path as well
        q = math.tau * (k + 0.5) / 20
        v = F * math.cos(q) + S * math.sin(q)
        if abs(v @ S) > 0.86 or v @ F > 0.93:
            continue
        g = np.cross(UP, v) * (1 if k % 2 else -1)
        w.part = "bush"
        c = G(0, 0, 0) + v * 356
        for h in range(3):
            hoop(w, c + UP * (22 + 32 * h), UP, v, 27 - 8 * h, 8, 31, 7, (A, A, W.BLUE) if h == 1 else (A,), tilt=0.25)
        w.plate(c + UP * 122, UP, v, (15, 15, 15), C)
        jet(w, G(0, 6, 0) + v * 312, W.unit(g - v * 0.4), 92, 104, 5, 7)

    def clear(d, x, z):
        return d @ UP > 0.50

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        if k % 4 == 3:
            home(w, d, f, (W.BLUE, C)[k % 2], B, 0.95, 1 + k % 2, A)
            return
        w.part = "tree"
        for h in range(3):
            hoop(w, c + d * (48 + 24 * h), d, f, (22, 31, 19)[h], 8, 25, 7, (A,) if k % 3 else (B,), tilt=(-0.4, 0.1, 0.8)[h], off=0.5 * (h % 2))
        w.part = "trunk"
        stick(w, c, c + d * 40, 10, 10, C)
    spread(w, 140, clear, put)


def lawn(w):
    def paint(d, i, h):
        if d @ UP > 0.50:
            return ("land", B if (i + h) % 4 else W.BLUE, False, 0)
        if d @ F > 0:
            return ("land", C, (i + h) % 2 == 0, 0)
        return ("land", A if d @ S > 0 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    dinner(w)
    crown(w)
    stag(w)
    little_town(w)
    garden(w)
    lawn(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dinner(w)
    crown(w)
    stag(w)
    little_town(w)
    garden(w)
    lawn(w)
    core(w)
    air.fill(w, "drop", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "hat", "arm", "man", "mitre", "tap", "bottle", "horn", "crown", "water", "table", "stool", "throne", "stag", "shelf", "wheel", "case", "basin", "bush", "trunk", "tree", "window", "roof", "house", "land", "core", "core")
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
    "whole": look(F * 760 + S * 760 + UP * 1040, UP * 560, 104, UP),
    "dinner": look(G(178, 150, 130), G(-60, 60, 0), 104, UP),
    "table": look(G(186, 116, 0), G(-212, 90, 0), 104, UP),
    "stag": look(G(170, 90, -150), G(20, 130, -262), 104, UP),
    "town": look(G(-60, 160, 130), G(10, 130, 290), 104, UP),
    "far": look(-F * 860 - S * 700 + UP * 760, UP * 440, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Onlyashower", "cytoplasm": ("Drop", "even"), "sky": "Hehasgotone"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "GlacierMouse", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Skua", "Time", 4), ("Seal", "Mass", 2), ("Solaster", "Charge", 4), ("Badger", "Space", 4), ("Hammerhead", "Space", 2))]
HIVES = []
