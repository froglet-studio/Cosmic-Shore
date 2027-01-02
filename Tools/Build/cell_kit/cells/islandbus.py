"""The islands are waiting for a bus.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "islandbus"
SEED = 4709
NAME = "It Said Ten Past"
DESCRIPTION = "There are nine of them stood at a post in the middle of the sea. One has got all its palm trees in a bag. The big one with a volcano is not supposed to smoke. A reef is sitting down. A very flat one keeps being mistaken for the kerb. There is a timetable, and it is in tides. They have been passed by two whales with the lights off. When it does come there are three together. The first is full of sand. Fly along the queue from the back, round the post, and out to where the whales went by."
ORIGIN = {
    "maker": "nine islands, who got here early",
    "today": "a post in the middle of the sea",
    "needs": "the one after this",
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
    return R + 12 + 6 * math.sin(7 * (d @ X) + 2 * (d @ Z))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def mound(w, c, u, f, r, h, hue, part, sq=1.0):
    n = max(2, round(h / 24))
    for i in range(n):
        q = i / n
        k = r * math.sqrt(1 - q * q * 0.9)
        w.part = part
        hoop(w, c + u * (h * (i + 0.5) / n), u, f, k, max(6, round(math.tau * k / 31)), h / n * 1.05, 11, (hue, hue, W.BLUE) if i % 2 else (hue,), tilt=0.2 + 0.7 * q)
    w.plate(c + u * h, u, f, (r * 0.62, 11, r * 0.62), hue)


def palm(w, c, u, f, k, bend=0.4):
    s = np.cross(u, f)
    p = c
    for i in range(4):
        v = W.unit(u + f * bend * i / 3)
        w.part = "trunk"
        w.plate(p + v * 11 * k, s, v, (8 * k, 8 * k, 21 * k), C)
        p = p + v * 22 * k
    w.part = "leaf"
    for i in range(6):
        a = math.tau * i / 6
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(p + o * 17 * k + u * 3 * k, W.unit(u + o * 0.35), W.unit(o - u * 0.35), (12 * k, 6 * k, 31 * k), A)


def legs(w, c, d, f, k, h, hue):
    s = np.cross(d, f)
    w.part = "leg"
    for e in (-1, 1):
        for i in range(2):
            w.plate(c + s * 24 * k * e + d * h * (i + 0.5) / 2, f, d, (19 * k, 19 * k, h / 2 * 0.95), hue)
        w.plate(c + s * 24 * k * e + f * 9 * k + d * 5, d, f, (23 * k, 11, 36 * k), W.BLUE)


def queue(w):
    """it said ten past"""
    for k in range(9):
        t = 0.74 - 0.232 * k
        z = 26 * math.sin(2.3 * k)
        c, d, f, s = put_(t, z)
        f = W.unit(f + s * 0.25 * math.sin(3 * k))
        hue = (C, B, C, A, B, C, B, C, B)[k]
        if k == 2:                                                # not supposed to smoke
            legs(w, c, d, f, 1.3, 52, hue)
            for i in range(8):
                r = 78 - 7.4 * i
                w.part = "volcano"
                hoop(w, c + d * (64 + 25 * i), d, f, r, max(7, round(math.tau * r / 31)), 26, 12, (B, B, W.BLUE) if i % 2 else (B,), tilt=0.34)
            w.part = "smoke"
            for i in range(5):
                hoop(w, c + d * (276 + 23 * i) + s * 9 * i * i * 0.6, W.unit(d + s * 0.3), f, 16 + 5 * i, 7, 15, 9, (W.BLUE,), tilt=0)
            top, r = 150, 52
        elif k == 5:                                              # a reef, sitting down
            w.part = "reef"
            for i in range(26):
                a = 2.39996 * i
                q = math.sqrt((i + 0.5) / 26) * 66
                h = 21 + 22 * ((i * 0.618) % 1)
                w.plate(c + (f * math.cos(a) + s * math.sin(a)) * q + d * h * 0.5, f, W.unit(d + (f * math.cos(a) + s * math.sin(a)) * 0.4), (13, 13, h), (C, B, W.BLUE)[i % 3])
            top, r = 28, 40
        elif k == 6:                                              # mistaken for the kerb
            w.part = "flat"
            for i in range(3):
                hoop(w, c + d * 9, d, f, 26 + 27 * i, 9 + 6 * i, 12, 25, (B, W.BLUE), tilt=0)
            top, r = 12, 50
        else:
            legs(w, c, d, f, 1.0, 46, hue)
            mound(w, c + d * 46, d, f, 58, 62, C, "sand")
            w.part = "sand"
            for g in range(8):
                a = math.tau * g / 8
                o = f * math.cos(a) + s * math.sin(a)
                w.plate(c + d * 44 + o * 38, d, o, (36, 11, 36), C)
            top, r = 74, 57
            if k == 7:                                            # all its palm trees in a bag
                b = c - s * 104
                w.part = "bag"
                for h in range(3):
                    hoop(w, b + d * (15 + 26 * h), d, f, 33 - 3 * h, 8, 26, 9, (A, W.BLUE) if h == 1 else (A,), tilt=0.06)
                for i in range(3):
                    palm(w, b + d * 70 + s * 14 * (i - 1), W.unit(d + s * 0.5 * (i - 1)), f, 0.8, 0.2)
            else:
                palm(w, c + d * 108 - f * 9, d, W.unit(s * (-1) ** k + f * 0.4), 1.15)
        w.part = "eye"
        for e in (-1, 1):
            w.plate(c + d * (top + 6) + f * (r + 7) + s * 15 * e, f, d, (13, 9, 17), W.BLUE if k != 2 else C)
        if k in (0, 3, 4, 8):                                     # looking at its watch
            w.part = "arm"
            for i in range(3):
                v = W.unit(f + d * 0.3)
                w.plate(c + d * 82 + s * 64 + v * (12 + 24 * i), s, v, (14, 14, 23), hue)


def stop(w):
    c, d, f, s = put_(0.95, 0)
    w.part = "post"
    for i in range(10):
        hoop(w, c + d * (15 + 27 * i), d, f, 12, 6, 26, 8, (W.BLUE, C) if i % 2 else (C,), tilt=0)
    w.part = "sign"
    m = c + d * 330
    for x, y in ((-1, 1), (0, 1), (1, 1), (-1, 0), (0, 0), (1, 0), (-1, -1), (0, -1), (1, -1)):
        w.plate(m + s * 41 * x + d * 41 * y, f, d, (39, 14, 39), A if y == 0 else C)
    w.part = "table"                                              # it is in tides
    for h in range(4):
        w.plate(c + d * (72 + 27 * h) - f * 22, f, s, (25, 9, 62), W.BLUE)
        for i in range(3):
            w.plate(c + d * (72 + 27 * h + 5 * math.sin(2 * i + h)) - f * 29 + s * 18 * (i - 1), f, W.unit(s + d * 0.5 * math.cos(2 * i + h)), (6, 5, 16), A)
    w.part = "bench"
    for i in range(5):
        c, d, f, s = put_(0.62 - 0.11 * i, 128)
        w.plate(c + d * 34, d, f, (38, 10, 46), C)
        w.plate(c + d * 16 + f * 12, f, d, (11, 11, 28), W.BLUE)


def whale(w, c, d, f, k, hue, name, seats):
    """with the lights off"""
    s = np.cross(d, f)
    for i in range(12):
        q = i / 11
        r = k * (18 + 58 * math.sin(math.pi * min(1, 0.16 + q * 0.92)) ** 0.75)
        x = k * (190 - 340 * q)
        m = max(8, round(math.tau * r / 34))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            o = d * math.sin(a) + s * math.cos(a)
            w.part = "belly" if math.sin(a) < -0.4 else name
            w.plate(c + f * x + o * r + d * 74 * k * q ** 3, W.unit(o + f * 0.3 * (0.4 - q)), f, (math.tau * r / m * 0.94, 11, 31 * k), W.BLUE if math.sin(a) < -0.4 or (seats and 0 < math.sin(a) < 0.45 and i % 2) else hue)
    w.part = "fluke"
    for e in (-1, 1):
        for i in range(2):
            v = W.unit(s * e - f * 0.5)
            w.plate(c - f * 176 * k + d * 86 * k + v * (18 + 36 * i) * k, d, v, (34 * k * (1 - 0.3 * i), 11, 35 * k), hue)
        w.plate(c + f * 60 * k - d * 34 * k + s * 88 * k * e, W.unit(d + s * 0.3 * e), W.unit(s * e - f * 0.6), (31 * k, 10, 62 * k), hue)
        w.part = "eye"
        w.plate(c + f * 158 * k + s * 53 * k * e - d * 5, s, f, (13, 9, 17), C)
        w.part = "fluke"


def buses(w):
    for k in range(2):                                            # they have been passed
        c, d, f, s = put_(1.62 + 0.62 * k, -120 + 90 * k, 74)
        whale(w, c, d, f, 0.95, A, "whale", False)
    for k in range(3):                                            # there are three together
        c, d, f, s = put_(-1.72 - 0.66 * k, 60 - 40 * k, 86)
        whale(w, c, d, f, 1.0, (C, B, A)[k], "bus", True)
        w.part = "lamp"
        for e in (-1, 1):
            w.plate(c + f * 207 + s * 14 * e, f, d, (16, 10, 16), W.BLUE)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return abs(z) < 215 or abs(z) < 260 and abs(t) > 1.3

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        if k % 5 == 0:                                            # some that live here
            mound(w, c, d, f, 40, 34, C, "sand")
            palm(w, c + d * 36, d, f, 0.95)
        elif k % 5 == 1:
            w.part = "sail"
            for i in range(3):
                w.plate(c + d * (40 + 27 * i), s, d, (52 - 16 * i, 7, 26), B)
            for e in (-1, 1):
                w.plate(c + d * 12 + s * 9 * e, W.unit(s * e - d * 0.4), f, (18, 7, 68), C)
        else:
            w.part = "wave"
            for i in range(4):
                a = 0.5 * i
                w.plate(c + f * (22 * i - 33) + d * (9 + 19 * math.sin(a)), W.unit(d * math.cos(a) - f * math.sin(a)), s, (24, 8, 62), A if i < 3 else W.BLUE)
    spread(w, 230, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if 95 < z < 160 and -1.3 < t < 1.1:
            return ("kerb", W.BLUE, False, 0)
        q = math.sin(5 * t + z / 90)
        return ("sea", (A if q > 0.1 else (B if q > -0.8 else C)) if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if lat > 0.45 + 0.2 * math.sin(3 * q) else (A if int((lat + 2) * 9 + math.sin(4 * q)) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    queue(w)
    stop(w)
    buses(w)
    rest(w)
    core(w)
    air.fill(w, "palm", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="islet")
    land.first(w, "eye", "arm", "lamp", "sign", "table", "post", "bench", "bag", "leaf", "trunk", "smoke", "volcano", "reef", "flat", "leg", "sand", "fluke", "belly", "bus", "whale", "sail", "wave", "kerb", "sea", "core", "core")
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
    "whole": look(S * 860 + UP * 760 + F * 200, UP * 300, 104, UP),
    "queue": look(at_(0.98, 90, 190)[0], at_(0.1, 0, 90)[0], 106, at_(0.6)[1]),
    "back": look(at_(-1.32, 30, 170)[0], at_(-0.3, 0, 110)[0], 106, at_(-0.8)[1]),
    "post": look(at_(0.5, -150, 130)[0], at_(0.97, 0, 210)[0], 104, at_(0.8)[1]),
    "whales": look(at_(1.18, 100, 210)[0], at_(1.9, -80, 70)[0], 106, at_(1.5)[1]),
    "three": look(at_(-1.24, -190, 210)[0], at_(-1.95, 40, 80)[0], 106, at_(-1.6)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Ripples", "cytoplasm": ("Tideline", "streams"), "sky": "Trench"}
FLORA = [
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Heterocentrotus", "Time", 4), ("BlanketOctopus", "Charge", 4), ("Zalophus", "Space", 2), ("Chiton", "Mass", 4), ("Puffer", "Time", 4))]
HIVES = []
