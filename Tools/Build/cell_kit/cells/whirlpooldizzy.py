"""A whirlpool that has made itself dizzy and is having a lie down.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "whirlpooldizzy"
SEED = 4727
NAME = "It Is the Room, Not Me"
DESCRIPTION = "A whirlpool has gone round once too often and has had to lie down on the beach with a flannel on it. The boats that were in it are still going round, on the sand. Somebody is holding up a finger for it to look at. The next one along is warming up."
ORIGIN = {
    "maker": "a whirlpool, that went round once too often",
    "today": "a beach, with room to lie down",
    "needs": "somebody to hold up a finger",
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
    return R + 12 + 7 * math.sin(6 * (d @ X)) * math.cos(5 * (d @ Z))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def funnel(w, spot, n, turn, mouth, part, hue=A):
    """rows of plates that go round as they go down"""
    for i in range(n):
        q = i / (n - 1)
        c, v, ref = spot(q)
        r = mouth * (0.13 + 0.87 * (1 - q) ** 1.55)
        x = np.cross(v, ref)
        m = max(7, round(math.tau * r / 42))
        for j in range(m):
            a = math.tau * j / m + turn * q
            o = ref * math.cos(a) + x * math.sin(a)
            g = W.unit(np.cross(v, o) + v * 0.22)
            k = int((a - turn * q) / math.tau * 6 + 3.2 * q * 2) % 6
            w.part = part
            w.plate(c + o * r, W.unit(o - v * 0.7 * (1 - q)), g, (30 + 12 * (1 - q), 12, math.tau * r / m * 0.95), W.BLUE if k == 0 else (B if k == 3 else hue))


LONG = 0.62


def lying(q):
    """it has had to have a lie down"""
    t = 0.52 - 2 * LONG * q
    y = 26 + 178 * (1 - q) ** 1.35
    c, d, f, s = put_(t, 26 * math.sin(3 * q), y)
    return c, W.unit(-f - d * 0.25 * (1 - q)), d


def it(w):
    funnel(w, lying, 19, 5.2, 186, "water")
    c, v, d = lying(0.0)
    s = np.cross(d, v)
    m = c + d * 186
    for e in (-1, 1):                                             # going round in both eyes
        p = m + s * 62 * e - v * 32 + d * 22
        w.part = "eye"
        for i in range(17):
            a = 0.66 * i
            r = 7 + 1.9 * i
            w.plate(p + (d * math.sin(a) + s * math.cos(a) * e) * r, -v, W.unit(d * math.cos(a) - s * math.sin(a) * e), (9, 10, max(9, 0.6 * r)), C if i % 5 else W.BLUE)
        w.part = "ball"
        w.plate(p + v * 14, -v, d, (74, 10, 74), W.BLUE)
    w.part = "flannel"                                            # with a flannel on it
    c, v, d = lying(0.17)
    s = np.cross(d, v)
    for i in range(7):
        for j in range(4):
            a = 0.29 * (i - 3)
            o = d * math.cos(a) + s * math.sin(a)
            w.plate(c + o * 165 - v * 34 * (j - 1.5), W.unit(o - v * 0.4), W.unit(np.cross(v, o)), (32, 11, 47), C if (i + j) % 2 else W.BLUE)
    for i in range(5):
        a = 0.29 * 3.4
        o = d * math.cos(a) + s * math.sin(a)
        w.part = "drip"
        w.plate(c + o * 172 - d * (22 + 24 * i) + s * 8, s, d, (10, 9, 19), A)


def boats(w):
    """still going round, on the sand"""
    for k in range(9):
        a = math.tau * k / 9
        c, d, f, s = put_(0.02 + 0.74 * math.cos(a), 318 * math.sin(a), 0)
        g = W.unit(-f * math.sin(a) * 0.74 * R + s * 318 * math.cos(a))
        x = np.cross(d, g)
        v = W.unit(d + x * 0.32)
        x = np.cross(v, g)
        hue = (B, C, W.BLUE)[k % 3]
        for i in range(4):
            wide = (30, 44, 42, 30)[i]
            w.part = "hull"
            for e in (-1, 1):
                w.plate(c + v * 24 + g * (30 * i - 45) + x * wide * 0.45 * e, W.unit(x * e + v * -0.5), g, (32, 10, 29), hue)
            w.plate(c + v * 13 + g * (30 * i - 45), v, g, (wide * 0.5, 9, 29), W.BLUE)
        w.part = "mast"
        for h in range(4):
            w.plate(c + v * (32 + 27 * h), g, v, (8, 8, 25), W.BLUE)
        w.part = "sail"
        for h in range(3):
            for e in ((-1,) if k % 2 else (-1, 1)):
                w.plate(c + v * (58 + 26 * h) + g * (9 + (22 - 6 * h) ) * e, x, v, (38 - 11 * h, 7, 24), C if hue != C else B)
        for i in range(5):                                        # and there is a mark where they have been
            b = a - 0.11 * i - 0.2
            p, d2, f2, s2 = put_(0.02 + 0.74 * math.cos(b), 318 * math.sin(b), 5)
            w.part = "track"
            w.plate(p, d2, W.unit(-f2 * math.sin(b) * 0.74 * R + s2 * 318 * math.cos(b)), (17, 8, 29), B)


def finger(w):
    c, d, f, s = put_(1.08, 0)                                    # for it to look at
    g = -f
    s = np.cross(d, g)
    for e in (-1, 1):
        for h in range(4):
            w.part = "leg"
            w.plate(c + s * 32 * e + d * (24 + 40 * h), g, d, (40, 36, 38), B)
        w.part = "shoe"
        w.plate(c + s * 32 * e + d * 10 + g * 22, d, g, (42, 18, 58), W.BLUE)
    for h in range(4):
        for i in range(3):
            w.part = "coat"
            w.plate(c + s * 38 * (i - 1) + d * (186 + 36 * h) + g * 5 * (i == 1), g, d, (36, 46, 34), W.BLUE if (i + h) % 5 else C)
    for i in range(4):
        a = -1.0 + 2 * i / 3
        w.part = "head"
        hoop(w, c + d * (372 + 40 * math.sin(a)), d, g, 47 * math.cos(a) + 3, 9, 28, 11, (C,), tilt=-a * 0.8)
    w.part = "eye"
    for e in (-1, 1):
        w.plate(c + d * 378 + g * 53 + s * 19 * e, g, d, (13, 9, 15), W.BLUE)
    for i in range(6):
        w.part = "arm"
        w.plate(c + s * 78 + d * (298 + 4 * i) + g * (10 + 31 * i), s, g, (33, 27, 29), W.BLUE)
        w.plate(c - s * 78 + d * (302 - 30 * i) + g * 6, s, d, (27, 27, 28), W.BLUE)
    p = c + s * 78 + d * 322 + g * 206
    w.part = "hand"
    w.plate(p, g, d, (42, 24, 42), C)
    for i in range(4):
        w.plate(p + d * (36 + 25 * i), g, d, (20, 20, 23), C)
    for i in range(3):
        w.plate(p + g * 21 + s * 14 * (i - 1) - d * 3, g, d, (12, 14, 31), C if i % 2 else W.BLUE)


def rest(w):
    def up(q):                                                    # the next one along is warming up
        c, d, f, s = put_(-2.2, 0, 300 - 285 * q)
        return c + f * 26 * math.sin(4 * q), W.unit(-d), f
    funnel(w, up, 11, 4.0, 138, "next")

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -1.25 < t < 1.4 and abs(y) < 410 or abs(t + 2.2) < 0.45 and abs(y) < 170

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        t = math.atan2(d @ F, d @ UP)
        if t < -1.2 or t > 2.6:
            w.part = "wave"
            for i in range(3):
                w.plate(c + f * (22 * i - 22) + d * (8 + 17 * (i == 1)), W.unit(d + f * 0.5 * (i - 1)), S, (24, 8, 58), A if i else W.BLUE)
        elif k % 2:
            hs(w, c + d * 3, d, f, (B, W.BLUE, C)[k // 2 % 3], (C, B, B)[k // 2 % 3], 1 + k % 3 // 2, 0.95, A)
        else:
            w.part = "umbrella"
            for h in range(3):
                w.plate(c + d * (15 + 29 * h), f, d, (7, 7, 27), W.BLUE)
            hoop(w, c + d * 92, d, f, 30, 9, 9, 33, ((C, B)[k // 2 % 2], W.BLUE), tilt=0.35)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if t < -1.2 + 0.05 * math.sin(z / 50) or t > 2.6:
            return ("sea", A if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("sand", (C if t < 1.35 else B) if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, W.BLUE, B, A)[int((q + 3 * lat + 40) * 4 / math.tau * 1.5) % 4], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    it(w)
    boats(w)
    finger(w)
    rest(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="leaf")
    land.first(w, "eye", "ball", "flannel", "drip", "hand", "arm", "mast", "sail", "hull", "track", "shoe", "head", "coat", "leg", "water", "next", "wave", "umbrella", "window", "door", "house", "roof", "tree", "sea", "sand", "land", "core", "core")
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
    "whole": look(F * 800 + UP * 820 + S * 380, UP * 480, 104, UP),
    "mouth": look(at_(0.95, -110, 330)[0], at_(0.3, 0, 200)[0], 106, at_(0.7)[1]),
    "in": look(at_(0.56, -20, 215)[0], at_(-0.3, 10, 80)[0], 112, at_(0.3)[1]),
    "round": look(at_(-0.72, -390, 190)[0], at_(0.0, -60, 120)[0], 106, at_(-0.3)[1]),
    "finger": look(at_(0.3, 150, 380)[0], at_(1.05, 0, 300)[0], 106, at_(0.7)[1]),
    "next": look(at_(-1.5, 170, 250)[0], at_(-2.2, 0, 150)[0], 106, at_(-1.9)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Swirl", "cytoplasm": ("Seafront", "streams"), "sky": "Frost"}
FLORA = [
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpiderCrab", "Time", 4), ("Chelmon", "Space", 4), ("Flounder", "Mass", 4), ("CoconutCrab", "Charge", 4), ("Thunnus", "Time", 4))]
HIVES = []
