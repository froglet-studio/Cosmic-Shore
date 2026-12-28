"""A ring of stone people holding hands on the bottom of the sea.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "holdinghandsdownthere"
SEED = 4552
NAME = "They Were Quite Smooth When They Went In"
DESCRIPTION = "Statues of ordinary people sunk on purpose in warm clear water so that something would grow on them, twenty eight of them in a ring facing outwards, one at a desk, one on a sofa in front of a television, and by now most of them have corals for hair. Fly round the ring."
ORIGIN = {
    "maker": "people who sat very still in plaster for an afternoon",
    "today": "warm sea, and about five years",
    "needs": "somebody to come down and count them",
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
    return table(d, 330, 0.8) + (0 if d @ UP > 0.72 else 14 * math.sin(6 * (d @ X) + 1) * math.cos(7 * (d @ Z)))


def coral(w, p, u, f, k, hue, kind):
    """what grows on you if you stand still"""
    s = np.cross(u, f)
    if kind == 0:                                                 # a fan
        for i in range(5):
            a = -0.9 + 0.45 * i
            v = u * math.cos(a) + s * math.sin(a)
            w.plate(p + v * 17 * k, f, v, (8 * k, 5 * k, 30 * k), hue)
    elif kind == 1:                                               # tubes
        for i in range(4):
            a = math.tau * i / 4 + 0.4
            v = f * math.cos(a) + s * math.sin(a)
            w.plate(p + v * 8 * k + u * (13 + 4 * (i % 2)) * k, v, W.unit(u + v * 0.35), (8 * k, 8 * k, (24 + 8 * (i % 2)) * k), hue if i % 2 else W.BLUE)
    else:                                                         # a table
        w.plate(p + u * 9 * k, f, u, (9 * k, 9 * k, 16 * k), W.BLUE)
        for i in range(5):
            a = math.tau * i / 5
            v = f * math.cos(a) + s * math.sin(a)
            w.plate(p + u * 19 * k + v * 14 * k, u, v, (15 * k, 5 * k, 20 * k), hue)


def ring(w):
    n = 28
    r = 236
    for i in range(n):
        a = math.tau * i / n
        o = F * math.cos(a) + S * math.sin(a)
        t = -F * math.sin(a) + S * math.cos(a)
        k = (1.28, 1.42, 1.34, 1.2)[i % 4]
        c = G(0, 6, 0) + o * r
        w.part = "man"
        person(w, c, UP, o, (C, C, B, C)[i % 4], (C, B)[i % 2], (0.35, 0.35), k)
        w.part = "hands"
        q = G(0, 6, 0) + (F * math.cos(a + math.pi / n) + S * math.sin(a + math.pi / n)) * r * 1.006
        for e in (-1, 1):
            m = c + t * 26 * k * e + UP * 62
            stick(w, m, q + UP * 48 if e > 0 else G(0, 54, 0) + (F * math.cos(a - math.pi / n) + S * math.sin(a - math.pi / n)) * r * 1.006, 9, 9, C)
        w.part = "coral"
        coral(w, c + UP * 100 * k, UP, o, 1.25, (A, B, A)[i % 3], i % 3)
        if i % 3 == 1:
            coral(w, c + UP * 62 * k + o * 13 * k, W.unit(o + UP * 0.5), UP, 0.8, (B, A)[i % 2], (i + 1) % 3)
        w.part = "plinth"
        w.plate(c + UP * 1, UP, o, (46, 9, 60), W.BLUE)


def alone(w):
    c = G(-20, 6, -40)                                            # him at his desk, he has not noticed
    w.part = "desk"
    w.plate(c + UP * 46, UP, S, (62, 8, 106), B)
    for e in (-1, 1):
        w.plate(c + UP * 22 + S * 42 * e, S, F, (40, 9, 50), W.BLUE)
    w.plate(c + UP * 57 + F * 4, UP, S, (20, 13, 30), A)
    w.plate(c + UP * 72 - F * 5, F, UP, (20, 4, 18), W.BLUE)
    w.part = "man"
    person(w, c - F * 52, UP, F, C, C, (1.2, 1.2), 1.05)
    w.part = "coral"
    coral(w, c - F * 52 + UP * 105, UP, F, 1.0, A, 1)
    c = G(60, 6, 92)                                              # and them, on the sofa, with nothing on
    w.part = "sofa"
    w.plate(c + UP * 22, UP, F, (44, 26, 112), B)
    w.plate(c + UP * 48 + S * 26, S, F, (46, 12, 116), B)
    for e in (-1, 1):
        w.plate(c + UP * 36 + F * 62 * e, F, S, (40, 11, 48), C)
    w.part = "man"
    for e in (-1, 1):
        person(w, c + UP * 32 + F * 25 * e, UP, -S, (C, W.BLUE)[e > 0], C, (0.8, 0.8), 0.86)
    w.part = "set"
    q = c - S * 104
    w.plate(q + UP * 36, S, F, (46, 26, 58), B)
    w.plate(q + UP * 36 + S * 17, S, F, (32, 6, 42), A)
    for e in (-1, 1):
        stick(w, q + UP * 60, q + UP * 92 + F * 24 * e, 5, 5, W.BLUE)
    c = G(-112, 6, 88)                                            # and one on a bicycle
    w.part = "wheel"
    for e in (-1, 1):
        hoop(w, c + F * 34 * e + UP * 26, S, UP, 23, 9, 7, 5, (A, W.BLUE))
    stick(w, c - F * 30 + UP * 30, c + UP * 56, 6, 6, B)
    stick(w, c + UP * 56, c + F * 30 + UP * 58, 6, 6, B)
    stick(w, c + F * 30 + UP * 62, c + F * 34 + UP * 30, 6, 6, B)
    w.part = "man"
    person(w, c + UP * 58 - F * 6, UP, F, C, C, (1.1, 1.1), 0.8)


def swimmers(w):
    w.part = "diver"
    for i in range(7):
        a = math.tau * i / 7 + 0.3
        h = 210 + 34 * math.sin(2.2 * i)
        r = 150 + 70 * (i % 2)
        p = G(r * math.cos(a), h, r * math.sin(a))
        v = W.unit(-F * math.sin(a) + S * math.cos(a) - UP * 0.35)
        u = W.unit(UP - v * (UP @ v))
        w.plate(p, u, v, (21, 15, 46), B)
        w.plate(p + v * 32, u, v, (15, 14, 15), W.BLUE)
        w.plate(p + u * 15 - v * 2, u, v, (15, 14, 40), A)
        for e in (-1, 1):
            s = np.cross(u, v) * e
            w.plate(p - v * 40 + s * 7, u, v, (8, 7, 34), W.BLUE)
            w.plate(p - v * 68 + s * 8 + u * (6 * e), u, v, (13, 4, 24), A)
        for j in range(5):
            q = p + v * 36 + UP * (26 + 27 * j) + F * 7 * math.sin(2 * j + i)
            hoop(w, q, UP, F, 5 + 1.6 * j, 5, 7, 5, (W.BLUE, A), tilt=0.5)
    w.part = "fish"
    for i in range(260):                                          # they go round it all day
        a = math.tau * i / 65 + 0.03 * math.sin(3 * i)
        r = 372 + 20 * math.sin(2.7 * i) - 34 * (i // 65)
        h = 196 + 36 * (i // 65) + 17 * math.sin(1.9 * i)
        p = G(r * math.cos(a), h, r * math.sin(a))
        v = -F * math.sin(a) + S * math.cos(a)
        o = F * math.cos(a) + S * math.sin(a)
        w.plate(p, o, v, (12, 5, 24), (C, A, A)[i % 3])
        w.plate(p - v * 17, o, W.unit(v + UP * 0.2), (15, 4, 8), W.BLUE)
    w.part = "turtle"
    p = G(-60, 330, 150)
    v = W.unit(F + S * 0.4)
    s = np.cross(UP, v)
    for r, n, y in ((14, 5, 24), (36, 10, 14), (54, 14, 0)):
        hoop(w, p + UP * y, UP, v, r, n, 22, 8, (C, B, C, W.BLUE), tilt=1.6 if r < 50 else 0.8, flat=0.86)
    w.plate(p + v * 76, UP, v, (24, 20, 32), A)
    for e in (-1, 1):
        w.plate(p + v * 30 + s * 88 * e, W.unit(UP - s * 0.4 * e), W.unit(s * e - v * 0.4), (28, 7, 78), A)
        w.plate(p - v * 50 + s * 48 * e, UP, W.unit(s * e - v), (20, 7, 36), A)


def top(w):
    w.part = "sea"
    for i in range(3):                                            # that is the outside, up there
        for j in range(14 + 6 * i):
            a = math.tau * (j + 0.5 * i) / (14 + 6 * i)
            r = 120 + 74 * i
            o = F * math.cos(a) + S * math.sin(a)
            w.plate(G(0, 490 + 9 * math.sin(2 * a + i), 0) + o * r, W.unit(UP + o * 0.16 * math.sin(5 * a)), o, (34, 5, 58), A if (i + j) % 3 else W.BLUE)
    w.part = "boat"
    c = G(20, 500, 10)
    for i in range(6):
        x = -62 + 25 * i
        b = 27 * math.sin(math.pi * (i + 0.9) / 7.2)
        for e in (-1, 1):
            w.plate(c + F * x + S * b * e * 0.7, W.unit(S * e - UP * 0.8), F, (30, 7, 24), B)
        w.plate(c + F * x - UP * 13, UP, F, (13, 9, 24), C)
    w.part = "line"
    stick(w, c + F * 70, G(150, 300, -30), 4, 4, W.BLUE)
    stick(w, G(150, 298, -30), G(168, 12, -44), 4, 4, W.BLUE)


def reef(w):
    def clear(d, x, z):
        return d @ UP > 0.79

    def put(k, d, x, z):
        c = d * rise(d)
        f = turned(d, UP + F * math.sin(k))
        hue = (B, A, C, B)[k % 4]
        w.part = "reef"
        if k % 4 == 1:
            for h in range(3):
                r = (34, 30, 15)[h]
                hoop(w, c + d * (12 + 19 * h), d, f, r, (8, 8, 5)[h], 21, 8, (hue, hue, W.BLUE), tilt=(0.1, 0.6, 1.7)[h])
        elif k % 4 == 3:
            for i in range(6):
                a = math.tau * i / 6
                s = np.cross(d, f)
                v = W.unit(d + (f * math.cos(a) + s * math.sin(a)) * 0.6)
                stick(w, c + v * 8, c + v * 66, 12, 12, hue)
                stick(w, c + v * 66, c + v * 88 + d * 14, 8, 8, W.BLUE)
        else:
            coral(w, c, d, f, 2.5 + 0.7 * (k % 3), hue, k % 3)
    spread(w, 230, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.72:
            return ("sand", W.BLUE if (i + h) % 4 else B, (i + h) % 5 == 0, 0)
        return ("bed", (B if d @ F > 0 else A) if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(math.sin(5 * lat + math.sin(3 * q))) < 0.25 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ring(w)
    alone(w)
    swimmers(w)
    top(w)
    reef(w)
    core(w)
    air.fill(w, "shell", "shoal", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="anchor")
    land.first(w, "hat", "hands", "coral", "man", "desk", "set", "wheel", "sofa", "fish", "diver", "turtle", "line", "boat", "plinth", "reef", "sea", "sand", "bed", "core", "core")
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
    "whole": look(F * 560 + S * 360 + UP * 900, UP * 560, 104, UP),
    "ring": look(G(390, 130, -190), G(90, 80, 30), 96, UP),
    "inside": look(G(-150, 120, -120), G(90, 50, 70), 108, UP),
    "down": look(G(30, 440, -60), G(10, 0, 20), 104, F),
    "up": look(G(200, 40, 10), G(10, 330, 60), 108, UP),
    "far": look(-F * 700 - S * 460 + UP * 760, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Sunkencity", "cytoplasm": ("Reef", "streams"), "sky": "Trench"}
FLORA = [
    {"species": "PowderPuff", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Frond", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tern", "Charge", 4), ("SandDollar", "Space", 4), ("BoxJelly", "Mass", 4), ("Thunnus", "Time", 4), ("Kestrel", "Charge", 2))]
HIVES = []
