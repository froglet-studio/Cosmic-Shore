"""a railway where the train stays still and the country is pulled past
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stilltrain"
SEED = 4785
NAME = "Next Stop, It Is Coming"
DESCRIPTION = "The train does not go. It is too heavy. It stands there with its steam up and they pull the country past it on a rope. Here comes the church. Here come four fields and a bridge. A hundred and ten men are at the end of it with their feet dug in, and Birmingham is stuck."
ORIGIN = {
    "maker": "a train, which was too heavy to go",
    "today": "a rope, and the country",
    "needs": "Birmingham to let go",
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


def country(w):
    """it is pulled past on a cart, a piece at a time"""
    PIECES = 7
    for m in range(PIECES):
        t0 = -1.02 + 0.40 * m
        for i in range(-2, 3):
            for j in range(-2, 3):
                c, d, f, s = at_(t0 + 0.074 * i, 232 + 47 * j, 44)
                hue = (A, C, B, A, C, A, B)[m]
                w.part = "piece"
                w.plate(c, d, f, (46 * 1.06, 17, 0.074 * (R + 56) * 0.97), hue if (i * 2 + j) % 6 else W.BLUE)
        for i in (-1, 1):
            for e in (-1, 1):
                c, d, f, s = at_(t0 + 0.105 * i, 232 + 98 * e, 20)
                w.part = "wheel"
                hoop(w, c, s, d, 18, 7, 15, 10, (C, W.BLUE), tilt=0)
        for j in range(2):                                        # tied on to the next
            c, d, f, s = at_(t0 + 0.2, 200 + 64 * j, 44)
            w.part = "rope"
            w.plate(c, d, f, (10, 10, 0.05 * R), W.BLUE)
        c, d, f, s = at_(t0, 232, 53)
        if m in (0, 4):                                           # four fields
            for i in range(-2, 3):
                for j in range(-2, 3):
                    if (i + j) % 2 == 0:
                        p, d1, f1, s1 = at_(t0 + 0.07 * i, 232 + 44 * j, 53)
                        w.part = "crop"
                        w.plate(p + d1 * 16, f1, d1, (28, 11, 30), C if m == 0 else B)
        elif m == 1:                                              # the church
            for h in range(5):
                w.part = "church"
                hoop(w, c + d * (22 + 42 * h) + f * 34, d, f, 36, 8, 41, 13, (B, B, W.BLUE), tilt=0)
            for h in range(4):
                hoop(w, c + d * (232 + 38 * h) + f * 34, d, f, 36 - 9 * h, 8 - h, 40, 11, (C, C, W.BLUE), tilt=0.25)
            for i in range(3):
                for e in (-1, 1):
                    for h in range(2):
                        w.plate(c - f * (24 + 36 * i) + s * 34 * e + d * (20 + 38 * h), s, d, (35, 11, 37), B if (i + h) % 2 else W.BLUE)
                    w.plate(c - f * (24 + 36 * i) + s * 20 * e + d * 94, W.unit(d + s * 0.8 * e), f, (50, 11, 35), C)
        elif m in (2, 5):
            for k in range(5):
                a = math.tau * k / 5
                p, d1, f1, s1 = at_(t0 + 0.105 * math.cos(a), 232 + 62 * math.sin(a), 53)
                hs(w, p, d1, W.unit(-s1), (C, W.BLUE, A)[(k + m) % 3], (B, C, B)[(k + m) % 3], 1 + k % 2, 0.80, A)
        elif m == 3:                                              # and a bridge
            for i in range(9):
                a = math.pi * (i + 0.5) / 9
                for j in (-1, 0, 1):
                    w.part = "church"
                    w.plate(c + f * 78 * math.cos(a) + d * 84 * math.sin(a) + s * 38 * j, f * math.cos(a) + d * math.sin(a), W.unit(-f * math.sin(a) + d * math.cos(a)), (37, 14, 30), W.BLUE if (i + j) % 3 == 0 else A)
        else:                                                     # Birmingham, and it is stuck
            for i in range(-2, 3):
                for j in range(-2, 3):
                    p, d1, f1, s1 = at_(t0 + 0.07 * i, 232 + 42 * j, 53)
                    n = 1 + (i * i + 3 * j * j + i) % 4
                    for h in range(n):
                        w.part = "city"
                        w.plate(p + d1 * (21 + 41 * h), f1, d1, (26, 26, 40), (C, W.BLUE, A)[(i + j + h) % 3])


def train(w):
    """with its steam up"""
    for k in range(4):                                            # carriages
        t0 = -0.98 + 0.42 * k
        for i in range(5):
            t = t0 + 0.075 * (i - 2)
            q = 0.075 * (R + 60)
            for e in (-1, 1):
                for h in range(3):
                    c, d, f, s = at_(t, 48 * e, 40 + 36 * h)
                    w.part = "carriage"
                    w.plate(c, s, d, (q * 0.97, 11, 35), W.BLUE if h == 1 and i % 2 else B if h != 1 else C)
            for j in range(3):
                a = math.pi * (j + 0.5) / 3
                c, d, f, s = at_(t, 46 * math.cos(a), 132 + 30 * math.sin(a))
                w.part = "roof2"
                w.plate(c, W.unit(d * math.sin(a) + s * math.cos(a) * 0.8), f, (44, 11, q * 1.08), C if (i + j) % 4 else W.BLUE)
        for i in (-1, 1):
            for e in (-1, 1):
                c, d, f, s = at_(t0 + 0.12 * i, 42 * e, 14)
                w.part = "wheel"
                hoop(w, c, s, d, 18, 7, 13, 10, (B, W.BLUE), tilt=0)
            c, d, f, s = at_(t0 + 0.2 * i, 0, 78)
            w.part = "carriage"
            w.plate(c, f, d, (84, 11, 104), B)
    for i in range(7):                                            # the engine
        c, d, f, s = at_(0.74 + 0.082 * i, 0, 92)
        w.part = "engine"
        hoop(w, c, f, d, 50, 10, 0.082 * (R + 104) * 0.98, 15, (A, A, W.BLUE) if i % 2 else (A,), tilt=0)
    c, d, f, s = at_(0.74 + 0.082 * 6.55, 0, 92)
    for r, n in ((34, 7), (0, 1)):
        for i in range(n):
            o = d * math.cos(math.tau * i / n) + s * math.sin(math.tau * i / n)
            w.part = "engine"
            w.plate(c + o * r * 0.94 + f * 6, f, o, (28, 13, 31) if n > 1 else (34, 15, 34), W.BLUE if n > 1 else C)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(c + f * 19 + s * 20 * e + d * 18, f, d, (18, 9, 24), C)
        for i in range(3):
            c1, d1, f1, s1 = at_(0.80 + 0.17 * i, 56 * e, 28)
            w.part = "wheel"
            hoop(w, c1, s1, d1, 34, 11, 15, 14, (C, C, W.BLUE), tilt=0)
    c, d, f, s = at_(1.16, 0, 146)
    for h in range(3):
        w.part = "engine"
        hoop(w, c + d * (12 + 30 * h), d, f, (17, 17, 26)[h], 7, 29, 9, (A, C) if h == 2 else (A,), tilt=0)
    for k in range(9):                                            # and it goes straight up
        q = c + d * (124 + 30 * k) + f * 9 * math.sin(k)
        w.part = "steam"
        hoop(w, q, d, W.unit(f + s * k), 18 + 5 * k, 5 + k // 2, 26, 10, (W.BLUE,), tilt=0.3 * math.sin(2 * k))
    for h in range(4):
        for e in (-1, 1):
            c, d, f, s = at_(0.63, 46 * e, 34 + 38 * h)
            w.part = "engine"
            w.plate(c, s, d, (64, 11, 37), C if h == 2 else A)
    c, d, f, s = at_(0.63, 0, 192)
    w.plate(c, d, f, (112, 11, 78), A)
    w.part = "folk"
    c, d, f, s = at_(1.36, -96, 0)
    person(w, c, d, W.unit(f + s * 0.4), W.BLUE, B, (2.6, 0.4), 1.5)


def men(w):
    """with their feet dug in"""
    for i in range(52):
        t = 1.80 + 0.045 * i
        c, d, f, s = at_(t, 232 * max(0.0, 1 - 0.35 * (i / 52)), 58 + 5 * math.sin(i))
        w.part = "rope"
        w.plate(c, d, f, (13, 13, 0.045 * (R + 70) * 0.97), W.BLUE if i % 3 else C)
    for k in range(22):
        t = 1.92 + 0.10 * k
        y = 232 * max(0.0, 1 - 0.35 * ((t - 1.8) / 0.045 / 52))
        e = 1 if k % 2 else -1
        c, d, f, s = at_(t, y + 26 * e, 0)
        u = W.unit(d + f * 0.52)
        g = W.unit(-f + d * 0.52)
        w.part = "folk"
        person(w, c, u, g, (C, B, A)[k % 3], (B, A, C)[k % 3], (1.4, 1.4), 1.25)


def rest(w):
    for e in (-1, 1):                                             # its rails
        for i in range(60):
            c, d, f, s = at_(-1.35 + 0.052 * i, 34 * e, -3)
            w.part = "rail"
            w.plate(c, d, f, (9, 9, 0.052 * R * 0.97), C)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -1.45 < t < 1.75 and -130 < y < 380 or (t > 1.7 or t < -2.1) and 60 < y < 330

    def put(k, d, x, z):                                          # what it is standing in, which is nothing much
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            for h in range(4):
                w.part = "post"
                w.plate(c + d * (20 + 39 * h), f, d, (11, 11, 38), C)
            for h in (0, 1):
                w.plate(c + d * (122 + 24 * h), f, np.cross(d, f), (9, 8, 66), W.BLUE)
        else:
            for h in range(3):
                w.part = "tree"
                hoop(w, c + d * (58 + 27 * h), d, f, (24, 33, 21)[h], (6, 8, 6)[h], 27, 12, (A, A, W.BLUE) if k % 3 == 1 else (C, C, W.BLUE), tilt=0.2 * (h - 1))
            w.plate(c + d * 23, f, d, (12, 12, 44), B)
    spread(w, 176, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(y) < 62 and -1.4 < t < 1.8:
            return ("track", W.BLUE, False, 0)
        if abs(y - 232) < 135:
            return ("scrape", B, False, 0)
        return ("land", (A if d @ UP > -0.1 else C) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (B, 0) if abs(lat) < 0.3 else ((C if lat > 0 else A), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    train(w)
    country(w)
    men(w)
    rest(w)
    core(w)
    air.fill(w, "case", "train", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "eye", "folk", "crop", "wheel", "rope", "church", "city", "engine", "steam", "carriage", "roof2", "piece", "post", "rail", "window", "door", "house", "roof", "tree", "track", "scrape", "land", "core", "core")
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
    "whole": look(S * 960 + UP * 720, UP * 380 + S * 80, 106, UP),
    "engine": look(at_(1.72, -110, 170)[0], at_(0.95, 0, 130)[0], 106, at_(1.3)[1]),
    "past": look(at_(-1.30, 110, 210)[0], at_(-0.3, 130, 110)[0], 108, at_(-0.8)[1]),
    "men": look(at_(2.10, 60, 230)[0], at_(2.75, 200, 60)[0], 106, at_(2.4)[1]),
    "church": look(at_(-0.12, 420, 330)[0], at_(-0.6, 180, 170)[0], 106, at_(-0.4)[1]),
    "country": look(at_(0.34, -230, 330)[0], at_(0.5, 220, 90)[0], 106, at_(0.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Telegraph", "cytoplasm": ("Hedgerow", "streams"), "sky": "Colony"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Coneflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Podiceps", "Space", 4), ("Aix", "Mass", 4), ("Paddlefish", "Charge", 4), ("Triops", "Time", 4), ("Argyroneta", "Time", 4))]
HIVES = []
