"""a zebra crossing where a river waits for people to cross
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "riverwaits"
SEED = 4765
NAME = "It Has to Give Way to Prams"
DESCRIPTION = "There is a crossing where the road goes over the river. The river has to stop. It is standing there as high as a house with its hands in its pockets, and behind it there is another one hooting. A lady is taking her time with a pram and a very old dog."
ORIGIN = {
    "maker": "a river, and it had been going so nicely",
    "today": "a crossing, and a lady with a pram",
    "needs": "everybody to be over, and the dog",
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


HALF = 132


def high(t):
    """how high it stands, so far behind the crossing"""
    q = -0.17 - t
    return 40 + 262 * math.exp(-(max(0.0, q) / 0.42) ** 1.3) + 9 * math.sin(11 * t)


def water(w, t0, t1, top, hue, n, wide=HALF):
    dt = (t0 - t1) / n
    for i in range(n):
        t = t0 - dt * (i + 0.5)
        for j in range(9):
            a = math.pi * (j + 0.5) / 9
            z = wide * math.cos(a) * (0.86 + 0.14 * math.sin(a))
            y = top(t) * math.sin(a) ** 0.42
            c, d, f, s = at_(t, z, y)
            sl = (top(t + 0.01) - top(t - 0.01)) / 0.02 / (R + y)
            w.part = "river"
            K = (R + y) / R
            edge = j in (0, 8)
            w.plate(c - (d * 0 if not edge else d * y * 0.42), W.unit(d * math.sin(a) ** 0.6 + s * math.cos(a) * (1.0 if not edge else 3.0) - f * sl * math.sin(a)), W.unit(f + d * sl * math.sin(a)), ((46 * K if not edge else y * 0.92), 14, dt * (R + y) * 0.97), hue if (i * 2 + j) % 5 else W.BLUE)


def face(w, t, top, hue, dark, k):
    c, d, f, s = at_(t, 0, 0)
    for j in range(-2, 3):                                        # the front of it
        n = 8 if abs(j) < 2 else 7
        for h in range(n):
            y = (h + 0.5) / 8 * top
            K = (R + y) / R
            w.part = "front"
            bulge = 26 * math.sin(math.pi * (h + 0.5) / 8) * (1 - 0.18 * j * j) + (22 if h > 5 else 0)
            w.plate(at_(t, 49 * j, y)[0] + f * bulge, W.unit(f + s * 0.16 * j + d * 0.3 * (h / 8 - 0.4)), d, (48 * K, 15, top / 8 * 0.96), hue if (j + h) % 4 else W.BLUE)
    q = c + d * top * 0.70 + f * 40
    for e in (-1, 1):
        w.part = "eye"
        w.plate(q + s * 36 * e + d * 10, f, d, (33, 14, 40), W.BLUE)
        w.plate(q + s * 36 * e + f * 11 + d * (13 if k == 0 else 3) + s * 6 * (k == 0), f, d, (13, 9, 15), dark)
        w.plate(q + s * 38 * e + d * 46, f, W.unit(s * e + d * (0.1 if k == 0 else 0.7)), (11, 15, 42), dark)
    for i in range(-2, 3):
        w.part = "eye"
        w.plate(q + s * 15 * i - d * (34 + (0.5 * i if k == 0 else -3 * i * i + 8)), f, W.unit(s), (10, 16, 15), dark)
    for i in range(9):                                            # its hair, which is foam
        w.part = "foam"
        w.plate(at_(t - 0.01, 28 * (i - 4), top + 16 - 1.6 * (i - 4) ** 2 + 6 * (i % 2))[0] + f * 22, W.unit(f + d), s, (30, 26, 25), W.BLUE)


def stopped(w):
    face(w, -0.15, 300, A, B, 0)
    water(w, -0.19, -1.72, high, A, 24)
    for e in (-1, 1):                                             # hands in its pockets
        c, d, f, s = at_(-0.13, 146 * e, 0)
        p = [c + d * 206 - f * 14, c + d * 130 + s * 46 * e + f * 6, c + d * 84 - s * 12 * e + f * 42]
        for a, b in ((p[0], p[1]), (p[1], p[2])):
            v = W.unit(b - a)
            L = float(np.linalg.norm(b - a))
            n = max(2, round(L / 32))
            for i in range(n):
                w.part = "arm"
                hoop(w, a + v * L * (i + 0.5) / n, v, f, 25, 8, L / n * 0.95, 13, (A, W.BLUE), tilt=0)
        w.part = "pocket"
        w.plate(c + d * 52 - s * 52 * e + f * 37, f, d, (56, 13, 54), B)
    face(w, -1.86, 236, C, B, 1)                                  # and another one, hooting
    water(w, -1.90, -2.85, lambda t: 40 + 196 * math.exp(-(max(0.0, -1.88 - t) / 0.5) ** 1.3), C, 15)
    c, d, f, s = at_(-1.80, 118, 190)
    for i in range(4):
        w.part = "horn"
        hoop(w, c + f * (12 + 21 * i), f, d, 9 + 8 * i, 6 + i, 20, 9, (B, W.BLUE), tilt=0.35)


def crossing(w):
    for i in range(-7, 8):                                        # black and white
        for j in range(-1, 2):
            c, d, f, s = at_(0.045 + 0.062 * j, 41 * i, 9)
            w.part = "stripe"
            w.plate(c, d, f, (39, 14, 0.062 * R * 0.98), W.BLUE if i % 2 else B)
    for e in (-1, 1):                                             # with a light on a stick
        c, d, f, s = at_(0.17, 226 * e, 0)
        for h in range(6):
            w.part = "pole"
            w.plate(c + d * (18 + 34 * h), f, d, (15, 15, 33), W.BLUE if h % 2 else B)
        for i in range(4):
            a = -0.9 + 0.6 * i
            w.part = "beacon"
            hoop(w, c + d * (242 + 32 * math.sin(a)), d, f, 33 * math.cos(a), 8, 20, 11, (C,), tilt=-a * 0.8)
    c, d, f, s = at_(0.04, 26, 16)                                # taking her time
    w.part = "folk"
    person(w, c, d, s, C, B, (1.0, 1.0), 1.15)
    p = at_(0.04, 100, 16)[0]
    for i in range(3):
        for e in (-1, 1):
            w.part = "pram"
            w.plate(p + s * 27 * (i - 1) + f * 22 * e + d * 50, W.unit(f * e - d * 0.3), s, (30, 9, 26), C)
        w.plate(p + s * 27 * (i - 1) + d * 36, d, s, (34, 9, 26), C)
    for i in range(3):
        a = 0.3 + 0.6 * i
        w.plate(p + s * (18 + 24 * math.cos(a)) + d * (62 + 32 * math.sin(a)), W.unit(s * math.cos(a) + d * math.sin(a)), f, (24, 8, 52), B)
    for i in (-1, 1):
        for e in (-1, 1):
            w.part = "wheel"
            hoop(w, p + s * 24 * i + f * 25 * e + d * 17, f, d, 13, 6, 8, 8, (W.BLUE,), tilt=0)
    q = at_(0.05, -66, 16)[0]                                     # a very old dog
    w.part = "dog"
    for i in range(3):
        w.plate(q + s * 18 * i + d * (25 - 2 * i), d, s, (22, 22, 17), C)
    w.plate(q + s * 58 + d * 26, d, s, (20, 19, 22), C)
    w.plate(q + s * 74 + d * 21, d, s, (13, 12, 13), B)
    w.plate(q - s * 16 + d * 26, d, W.unit(-s - d * 0.6), (6, 6, 20), C)
    for i in (0, 1):
        for e in (-1, 1):
            w.plate(q + s * (2 + 34 * i) + f * 8 * e + d * 7, s, d, (7, 7, 14), C)
    for k in range(6):                                            # and everybody else, waiting to see
        c, d, f, s = at_(0.10 - 0.05 * (k % 3), (292 + 40 * (k % 3)) * (-1) ** k, 2)
        w.part = "folk"
        person(w, c, d, W.unit(-s * (-1) ** k), (A, B, C)[k % 3], (C, A, B)[k % 3], (0.4, 0.4), 1.0)


def empty(w):
    """what is there when it is not"""
    for k in range(17):
        c, d, f, s = at_(0.30 + 0.105 * k, 88 * math.sin(2.3 * k), 2)
        if k % 4 == 0:
            u = W.unit(d + s * 0.5 * (-1) ** (k // 4))            # boats, on their sides
            x = np.cross(u, f)
            for i in range(5):
                b = 30 * (1 - abs(i - 2) ** 2 / 6.0) + 5
                for e in (-1, 1):
                    w.part = "boat"
                    w.plate(c + f * 30 * (i - 2) + x * b * e + u * 27, W.unit(x * e - u * 0.4), f, (38, 10, 29), (C, B)[k // 4 % 2] if i % 2 else W.BLUE)
            w.plate(c + u * 88, f, u, (9, 9, 92), C)
        elif k % 4 == 2:
            for i in (-1, 0, 1):                                  # fish, looking at their watches
                w.part = "fish"
                w.plate(c + s * 26 * i + d * (22 + 4 * (i == 0)), s, d, (13, 13, 32), (A, C, A)[i + 1])
                w.plate(c + s * 26 * i + d * 44, s, d, (22, 7, 12), (A, C, A)[i + 1])
        else:
            w.part = "pebble"
            for i in range(3):
                w.plate(c + (f * math.cos(2.1 * i) + s * math.sin(2.1 * i)) * 22 + d * 8, W.unit(d + f * 0.2 * i), s, (22, 15, 27), W.BLUE if i else B)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return abs(y) < 205 or -0.35 < t < 0.45 and abs(y) < 420

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 2 % 3], (B, C, C)[k // 2 % 3], 1 + k % 3, 0.95, A)
        else:
            for h in range(3):
                w.part = "tree"
                hoop(w, c + d * (62 + 27 * h), d, f, (25, 34, 22)[h], (6, 8, 6)[h], 27, 12, ((B, C)[k // 2 % 2], (B, C)[k // 2 % 2], W.BLUE), tilt=0.2 * (h - 1))
            w.plate(c + d * 24, f, d, (12, 12, 46), W.BLUE)
    spread(w, 185, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(t - 0.045) < 0.095:
            return ("road", B if (i + h) % 4 else W.BLUE, False, 0) if abs(y) > 300 else None
        if abs(y) < 138:
            return ("bed", W.BLUE if (i + 2 * h) % 3 else B, False, 0) if t > 0.1 or t < -2.8 else None
        return ("land", ((B if d @ S > 0 else C) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE if int(6 * (q + 7)) % 2 else B, 0) if abs(lat) < 0.5 else ((A if lat > 0 else C), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    crossing(w)
    stopped(w)
    empty(w)
    rest(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="boat")
    land.first(w, "eye", "horn", "wheel", "dog", "pram", "pebble", "fish", "foam", "boat", "folk", "pocket", "beacon", "pole", "arm", "stripe", "front", "river", "window", "door", "house", "roof", "tree", "road", "bed", "land", "core", "core")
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
    "whole": look(F * 880 + UP * 860 + S * 380, UP * 460, 106, UP),
    "face": look(at_(0.62, -30, 210)[0], at_(-0.08, 0, 170)[0], 106, at_(0.3)[1]),
    "crossing": look(at_(0.40, -170, 250)[0], at_(0.0, 40, 90)[0], 106, at_(0.1, -100)[1]),
    "bed": look(at_(1.95, 10, 150)[0], at_(1.0, 0, 50)[0], 106, at_(1.5)[1]),
    "behind": look(at_(-1.28, -60, 330)[0], at_(-1.85, 0, 150)[0], 104, at_(-1.5)[1]),
    "top": look(at_(-0.95, 40, 390)[0], at_(0.0, 0, 130)[0], 106, at_(-0.5)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Ripples", "cytoplasm": ("Pond", "streams"), "sky": "Itwasntverysteep"}
FLORA = [
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Podiceps", "Charge", 4), ("Apalone", "Mass", 4), ("Betta", "Time", 4), ("Symphysodon", "Space", 4), ("Argyroneta", "Mass", 4))]
HIVES = []
