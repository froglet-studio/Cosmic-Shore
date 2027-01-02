"""Elephants going over a wide fast river on big rafts covered with earth and grass, so that they think they are still on the land.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theyneverlookedround"
SEED = 4468
NAME = "Nobody Tell Them That It Is a Boat"
DESCRIPTION = "The elephants will not go on a boat. They have been asked. So the men have made rafts as big as a yard, and put earth all over them, and grass, and a bush, and joined them to the bank, and walked two cows on first as if there was nothing in it. The elephants came on behind the cows. Then somebody cut the rope. They have got as far as the middle now. One of them has just looked over the edge. Some of the others are going across along the bottom with only the end of the nose sticking out, and are quite happy."
ORIGIN = {
    "maker": "some men who had already tried asking",
    "today": "logs, a yard of earth, some grass and two cows",
    "needs": "a great many elephants who will not go on a boat",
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


WIDE = 330.0                                                      # half the river


def rise(d):
    z = abs(math.asin(max(-1.0, min(1.0, d @ S)))) * (R + 40)
    return R + 8 + 34 * smooth(WIDE - 40, WIDE + 60, z)


def spotr(t, z, h=0.0):
    """down the river by an angle, and across it"""
    q = z / (R + 40)
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    f = W.unit(f - d * (f @ d))
    return d * (rise(d) + 4 + h), d, f, np.cross(d, f)


def elephant(w, c, d, f, k, hue, curl=0.25, only=False):
    s = np.cross(d, f)
    w.part = "elephant"
    if not only:
        for m in range(4):
            hoop(w, c + (d * 78 + f * (-44 + 27 * m)) * k, f, d, (26, 35, 36, 29)[m] * k, 9, 26 * k, 7 * k, (hue,))
        for x in (-38, 30):
            for e in (-1, 1):
                for h in range(2):
                    w.plate(c + (f * x + s * 17 * e + d * (13 + 25 * h)) * k, f, d, (18 * k, 18 * k, 24 * k), hue)
    o = c + (d * (98 if not only else 14) + f * 66) * k
    w.plate(o, W.unit(d + f * 0.2), f, (40 * k, 42 * k, 38 * k), hue)
    for e in (-1, 1):
        w.part = "ear"
        for m in range(3):
            w.plate(o + (s * (31 + 13 * m) * e - f * 6 * m + d * (4 - 6 * m)) * k, W.unit(f + s * e * 0.4), d, (13 * k, 5 * k, (48 - 8 * m) * k), hue)
        w.part = "tusk"
        stick(w, o + (s * 13 * e + f * 20 - d * 16) * k, o + (s * 17 * e + f * 54 - d * 14) * k, 6 * k, 6 * k, W.BLUE)
    w.part = "trunk"
    p, a = o + (f * 24 - d * 6) * k, -0.7 if not only else 0.5
    for m in range(7):
        v = f * math.cos(a) + d * math.sin(a)
        w.plate(p + v * 9 * k, np.cross(s, v), v, ((15 - 1.3 * m) * k, (15 - 1.3 * m) * k, 17 * k), hue)
        p = p + v * 17 * k
        a += curl
    return p


def raft(w, t, z, n, turn):
    c, d, f, s = spotr(t, z, 6)
    f, s = W.unit(f * math.cos(turn) + s * math.sin(turn)), W.unit(s * math.cos(turn) - f * math.sin(turn))
    w.part = "log"
    for m in range(6):
        w.plate(c + f * 27 * (m - 2.5), d, s, (24, 16, 330), C if m % 2 else W.BLUE)
    w.part = "turf"                                               # it is only a bit more of the bank
    for i in range(3):
        for j in range(5):
            w.plate(c + d * 14.5 + f * 54 * (i - 1) + s * 58 * (j - 2), W.unit(d + f * 0.06 * math.sin(3 * i + j)), s, (51, 11, 55), B)
    w.part = "tuft"
    for m in range(16):
        q = 2.4 * m
        p = c + d * 28 + f * 70 * math.cos(q) + s * 138 * math.sin(q)
        for g in (-1, 0, 1):
            w.plate(p + s * 6 * g, f, W.unit(d + s * 0.45 * g), (5, 4, 25), B)
    for m, (x, y, face, hue) in enumerate(((-34, -92, 0.3, W.BLUE), (30, 16, -0.4, C), (-40, 104, 0.2, W.BLUE))[:n]):
        v = W.unit(-s * math.cos(face) + f * math.sin(face))
        elephant(w, c + d * 20 + f * x + s * y, d, v, 1.0, hue, 0.28 if m else 0.42)
        person(w, c + d * (20 + 112) + f * x + s * y + v * 10, d, v, A, B, (1.2, 2.5) if m else (2.6, 1.2), 0.62)
    w.part = "bush"
    p = c + d * 20 + f * 62 - s * 60
    for m in range(3):
        hoop(w, p + d * (10 + 17 * m), d, f, (18, 24, 14)[m], 7, 18, 8, (B,), tilt=(-0.2, 0.1, 0.7)[m])


def cows(w):
    """they did as they were told"""
    c, d, f, s = spotr(0.10, -92, 26)
    for g, hue in ((-1, C), (1, W.BLUE)):
        p = c + f * 40 * g
        v = -s
        w.part = "cow"
        for m in range(3):
            hoop(w, p + d * 40 + v * (-22 + 22 * m), v, d, (16, 18, 15)[m], 7, 21, 6, (hue,))
        for x in (-22, 22):
            for e in (-1, 1):
                w.plate(p + v * x + f * 10 * e + d * 13, v, d, (8, 8, 26), hue)
        w.plate(p + d * 58 + v * 42, v, d, (18, 26, 17), hue)
        for e in (-1, 1):
            w.plate(p + d * 71 + v * 38 + f * 12 * e, v, W.unit(f * e + d * 0.8), (5, 5, 17), C if hue != C else W.BLUE)


def boats(w):
    """and a great deal of rowing"""
    for k, (t, z, g) in enumerate(((-0.02, -196, 0.1), (0.30, -210, -0.1), (0.60, -186, 0.2), (-0.36, -120, 0.0), (-0.58, -210, 0.1), (0.92, -150, 0.2))):
        c, d, f, s = spotr(t, z, 3)
        v = W.unit(-s + f * g)
        x = np.cross(d, v)
        w.part = "boat"
        for m in range(6):
            e = (m + 0.5) / 6 * 2 - 1
            wide = 40 * (1 - e * e) ** 0.5 + 5
            for h in (-1, 1):
                w.plate(c + v * 74 * e + x * wide * 0.5 * h + d * 11, W.unit(x * h + d * 0.4), W.unit(v - x * h * e * 0.35), (23, 7, 24), C if k % 2 else A)
        for m in range(4):
            p = c + v * (-42 + 27 * m) + d * 2
            person(w, p, d, -v, (B, W.BLUE)[m % 2], C if m % 2 else B, (1.4, 1.4), 0.6)
            w.part = "oar"
            for h in (-1, 1):
                stick(w, p + d * 24 + x * 16 * h - v * 12, p + x * 84 * h - v * (28 if (m + k) % 2 else 6) + d * 4, 5, 5, W.BLUE)
        w.part = "tow"
        a, b = c - v * 70 + d * 16, spotr(t, z + 62, 12)[0]
        stick(w, a, b, 5, 5, C)


def swimmers(w):
    """along the bottom, quite happy"""
    for k, (t, z) in enumerate(((0.46, 40), (0.52, 190), (-0.50, 60), (-0.62, 210), (0.84, 80), (-0.86, -40), (1.05, -60), (0.72, 240), (-1.0, 150))):
        c, d, f, s = spotr(t, z, 2)
        elephant(w, c, d, W.unit(-s + f * 0.3 * math.sin(k)), 0.95, W.BLUE if k % 2 else C, 0.30, only=True)
        w.part = "ripple"
        for m in range(7):
            a = 2 * math.pi * m / 7
            v = f * math.cos(a) + s * math.sin(a)
            w.plate(c + d * 7 + v * 84, W.unit(d + v * 0.3), np.cross(d, v), (15, 6, 50), W.BLUE)


def banks(w):
    n = 0
    for k, (t, z) in enumerate(((-0.16, 452), (0.12, 470), (0.40, 446), (0.70, 470), (-0.46, 474), (-0.76, 446))):
        c, d, f, s = spotr(t, z)
        elephant(w, c, d, W.unit(-s + f * 0.4 * math.sin(2 * k)), 1.0, (C, W.BLUE)[k % 2], 0.24)
    w.part = "jetty"                                              # which was cut, just now
    for m in range(4):
        c, d, f, s = spotr(0.10, 400 - 27 * m, 10)
        w.plate(c, d, f, (24, 14, 190), B if m % 2 else W.BLUE)
    w.part = "tent"
    for g, count in ((-1, 26), (1, 20)):
        for k in range(count):
            t = -1.5 + 3.0 * (k + 0.5) / count
            c, d, f, s = spotr(t, (430 + 84 * (k % 3)) * g + (150 if g > 0 else 0))
            if g > 0 and k % 3 == 0:
                continue
            w.part = "tent"
            for e in (-1, 1):
                for m in range(2):
                    w.plate(c + d * (15 + 27 * m) + f * (31 - 20 * m) * e, W.unit(f * e + d * 0.7), s, (32, 6, 70), (A, C, W.BLUE)[k % 3])
            if k % 4 == 0:
                w.part = "banner"
                w.plate(c + d * 62 + f * 40, f, d, (5, 5, 120), W.BLUE)
                w.plate(c + d * 104 + f * 40 + s * 22, f, s, (30, 4, 40), C)
    for k in range(46):
        g = 1 if k % 2 else -1
        t = -0.9 + 1.8 * ((k * 17) % 46) / 46
        c, d, f, s = spotr(t, (392 + 13 * (k % 4)) * g)
        if g > 0 and abs(t - 0.1) < 0.24:
            continue
        n += 1
        person(w, c, d, -s * g, (A, C, B)[n % 3], (C, W.BLUE)[n % 2], ((0.4, 2.6), (2.6, 2.6), (0.5, 0.5))[n % 3], 0.75)
        if n % 3 == 2:
            w.part = "spear"
            w.plate(c + d * 60 + f * 22 - s * 8 * g, s, d, (4, 4, 112), W.BLUE)


def rafts(w):
    raft(w, 0.10, 44, 0, 0.0)
    raft(w, -0.32, 60, 3, 0.10)
    raft(w, 0.50, -16, 3, -0.16)
    raft(w, 0.94, 84, 2, 0.22)


def water(w):
    def clear(d, x, z):
        return abs(z) * (R + 40) / R < WIDE + 170 or d @ UP > 0.86

    def put(k, d, x, z):
        w.part = "tree"
        c = d * rise(d)
        f = turned(d, F)
        w.plate(c + d * 24, f, d, (12, 12, 48), W.BLUE)
        for m in range(4):
            hoop(w, c + d * (56 + 17 * m), d, f, (23, 30, 27, 14)[m], 7, 18, 9, (C if k % 4 == 0 else B,), tilt=(-0.3, 0, 0.3, 0.7)[m])
    spread(w, 120, clear, put)

    def paint(d, i, h):
        z = abs(math.asin(max(-1.0, min(1.0, d @ S)))) * (R + 40)
        if z < WIDE:
            return ("river", A if (i * 3 + h) % 8 else W.BLUE, (i + h) % 5 == 0, 5 + 5 * math.sin(11 * (d @ F) + 7 * (d @ S)))
        return ("land", (B if d @ S > 0 else C) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(5 * q + 3 * lat) > 0 else (A, 0))


def build(w):
    cows(w)
    rafts(w)
    boats(w)
    swimmers(w)
    banks(w)
    water(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    cows(w)
    rafts(w)
    boats(w)
    swimmers(w)
    banks(w)
    water(w)
    core(w)
    air.fill(w, "tree", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "tusk", "ear", "trunk", "spear", "oar", "tow", "hat", "arm", "man", "cow", "elephant", "tuft", "bush", "turf", "log", "ripple", "boat", "banner", "tent", "jetty", "tree", "river", "land", "core", "core")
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
    "whole": look(-S * 820 + F * 300 + UP * 1000, UP * 420, 104, UP),
    "raft": look(spotr(0.02, -90, 190)[0], spotr(0.46, 0, 80)[0], 104, spotr(0.2, 0, 0)[1]),
    "cows": look(spotr(0.32, -170, 130)[0], spotr(0.05, -20, 50)[0], 104, spotr(0.2, 0, 0)[1]),
    "bank": look(spotr(-0.12, 330, 150)[0], spotr(0.10, -100, 40)[0], 104, spotr(0.1, 200, 0)[1]),
    "down": look(spotr(-0.95, 20, 170)[0], spotr(-0.2, 20, 60)[0], 104, spotr(-0.7, 0, 0)[1]),
    "far": look(-S * 200 - F * 700 + UP * 980, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Palacebyelephant", "cytoplasm": ("Pond", "streams"), "sky": "Gondolas"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Charge", 4), ("Ichneumon", "Time", 4), ("Dynastes", "Mass", 4), ("Badger", "Space", 4), ("Helix", "Time", 4))]
HIVES = []
