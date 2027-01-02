"""The lines of longitude are strings, and once a year a man comes to tune them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "tuninglongitude"
SEED = 4683
NAME = "Could We Have Greenwich Again, Please"
DESCRIPTION = "He has a bag and a fork. There are three hundred and sixty and he starts at the top where they are all pegged down. Greenwich is the one he goes by. You must not walk on them. When he does the low ones the fish turn round. Somebody has been drying shirts on ninety west. One snapped in the night over Siberia and has made a curl, with a village in it. A boy with a very big drumstick is told to touch nothing. At the end he runs his hand right round the world and everybody comes out to hear if it is true. Fly up between two strings to the pegs, round the man with his ear down, and through the curl."
ORIGIN = {
    "maker": "a man with a bag, once a year",
    "today": "all the strings, and a fork",
    "needs": "everybody to be quiet for a minute",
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


N, BAD = 24, 5                                                    # the ones you can see from here, and the one that went


def rise(d):
    return R + 10 + 9 * math.sin(5 * (d @ X)) * math.cos(6 * (d @ Z))


def about(a, t):
    return UP * math.cos(t) + (F * math.cos(a) + S * math.sin(a)) * math.sin(t)


def high(t):
    """off the ground in the middle, and down to it at the pegs"""
    return R + 34 + 92 * math.sin(math.pi * min(1, max(0, (t - 0.3) / 2.45))) ** 0.7


def strings(w):
    for k in range(N):
        a = math.tau * k / N
        if k == BAD:
            continue
        thick = 6 + 9 * (k / N)
        n = 34
        pluck = 13 if k in (0, 1) else 0                          # that is Greenwich, still going
        for i in range(n):
            t0, t1 = 0.3 + 2.45 * i / n, 0.3 + 2.45 * (i + 1) / n
            g = lambda t: about(a + pluck / R * math.sin(7 * math.pi * (t - 0.3) / 2.45) / max(0.3, math.sin(t)), t) * high(t)
            p, q = g(t0), g(t1)
            v = q - p
            w.part = "string"
            w.plate((p + q) / 2, turned(W.unit(v), about(a, (t0 + t1) / 2)), W.unit(v), (thick, thick, float(np.linalg.norm(v)) * 0.93), C if k % 3 == 0 else (W.BLUE if k % 3 == 1 else A))


def pegs(w):
    """he starts at the top"""
    for k in range(N):
        a = math.tau * k / N
        d = about(a, 0.29 + 0.07 * (k % 2))
        c = d * (rise(d) + 4)
        o = W.unit(F * math.cos(a) + S * math.sin(a))
        w.part = "peg"
        for h in range(2):
            w.plate(c + d * (14 + 27 * h), o, d, (17, 17, 25), W.BLUE if h else B)
        w.plate(c + d * 60, o, np.cross(d, o), (22, 9, 34), B if k % 3 else C)
    w.part = "rose"
    for i in range(3):
        hoop(w, UP * (rise(UP) + 9 + 9 * i), UP, F, 74 - 24 * i, 14 - 3 * i, 22, 8, (C, W.BLUE), tilt=9)
    for t in (2.86,):
        for k in range(12):
            a = math.tau * k / 12
            d = about(a, t)
            w.part = "peg"
            w.plate(d * (rise(d) + 18), d, np.cross(d, F * math.cos(a) + S * math.sin(a)), (22, 30, 58), B if k % 2 else C)


def man(w):
    """could we have it again, please"""
    d = about(0.13, 0.52)
    c = d * (rise(d) + 4)
    f = turned(d, -UP)
    f = turned(d, S)
    s = np.cross(d, f)
    k = 2.3
    w.part = "tuner"
    w.plate(c + d * 16 * k, f, s, (20 * k, 22 * k, 40 * k), B)      # he is kneeling, with his ear down
    v = W.unit(f + d * 0.25)
    for i in range(3):
        w.plate(c + d * 34 * k + v * (10 + 22 * i) * k, W.unit(d - f * 0.25), v, (36 * k, 22 * k, 20 * k), B if i else W.BLUE)
    w.plate(c + d * 40 * k + v * 74 * k, d, s, (22 * k, 22 * k, 20 * k), W.BLUE)
    w.plate(c + d * 53 * k + v * 74 * k, d, s, (26 * k, 6 * k, 26 * k), C)
    for e in (-1, 1):
        w.plate(c + d * 26 * k + v * 52 * k + s * 24 * e * k, s, W.unit(f - d * 0.9), (10 * k, 10 * k, 36 * k), B)
    w.part = "fork"
    q = c + d * 84 * k + v * 10 * k + s * 40 * k
    for h in range(3):
        w.plate(q + d * 21 * h, f, d, (9, 9, 20), C)
    for e in (-1, 1):
        w.plate(q + d * 58 + s * 9 * e, f, W.unit(d + s * e * 0.6), (9, 9, 22), C)
        for h in range(3):
            w.plate(q + d * (82 + 24 * h) + s * 17 * e, f, d, (9, 9, 23), C)
    w.part = "bag"
    d = about(-0.36, 0.62)
    c = d * (rise(d) + 4)
    f = turned(d, UP)
    s = np.cross(d, f)
    for e in (-1, 1):
        for i in range(3):
            w.plate(c + f * 26 * e + s * (34 * i - 34) + d * 32, W.unit(f * e + d * 0.25), s, (56, 11, 31), C)
        w.plate(c + s * 54 * e + d * 30, s, f, (50, 11, 42), C)
    hoop(w, c + d * 76, f, d, 24, 8, 9, 9, (W.BLUE,), tilt=0)


def snapped(w):
    """in the night, over Siberia, with a village in it"""
    a = math.tau * BAD / N
    o = F * math.cos(a) + S * math.sin(a)
    side = -F * math.sin(a) + S * math.cos(a)
    d = about(a, 1.25)
    c = d * (R + 262)
    v = turned(d, -UP)
    g = lambda q: c + (v * math.cos(9.5 * q) + d * math.sin(9.5 * q)) * (188 - 128 * q) + side * (120 * q - 60)
    n = 40
    for i in range(n):
        p, q = g(i / n), g((i + 1) / n)
        m = q - p
        w.part = "curl"
        w.plate((p + q) / 2, W.unit((p + q) / 2 - c + side * 0.01), W.unit(m), (17, 13, float(np.linalg.norm(m)) * 0.92), C if i % 4 else W.BLUE)
    for i in range(9):                                            # what is left of it
        t0 = 0.32 + 0.075 * i
        p, q = about(a, t0) * (R + 34 + 9 * i), about(a, t0 + 0.075) * (R + 43 + 9 * i)
        m = q - p
        w.part = "string"
        w.plate((p + q) / 2, turned(W.unit(m), UP + F * 0.1), W.unit(m), (11, 11, float(np.linalg.norm(m)) * 0.9), C)
    for k in range(9):
        q = about(a + 0.16 * (k % 3 - 1), 1.1 + 0.15 * (k // 3))
        hs(w, q * (rise(q) + 3), q, turned(q, side if k % 2 else -side), (A, W.BLUE, B)[k % 3], (B, C, C)[k % 3], 1 + k % 2, 0.72)


def boy(w):
    """and he is to touch nothing"""
    a = 3.4
    d = about(a, 0.86)
    f = turned(d, UP)
    w.part = "tuner"
    c = d * (rise(d) + 4)
    person(w, c, d, f, A, B, (0.4, 2.6), 1.9)
    s = np.cross(d, f)
    v = W.unit(d + s * 0.45 + f * 0.2)
    w.part = "stick_"
    for i in range(5):
        w.plate(c + s * 64 + d * 190 + v * (32 * i), f, v, (11, 11, 30), W.BLUE)
    for h, r in ((0, 24), (1, 32), (2, 22)):
        hoop(w, c + s * 64 + d * 190 + v * (166 + 20 * h), v, f, r, 8, 21, 12, (C,), tilt=(h - 1) * 0.6)
    w.part = "shirt"                                              # on ninety west
    a = math.tau * 18 / N
    for i in range(12):
        t = 0.95 + 0.085 * i
        d = about(a, t)
        g = turned(d, UP)
        s = np.cross(d, g)
        c = d * (high(t) - 28)
        h_ = (B, C, W.BLUE, A)[i % 4]
        w.plate(c, s, d, (30, 5, 36), h_)
        for e in (-1, 1):
            w.plate(c + d * 8 + g * 25 * e, s, W.unit(g * e - d * 0.6), (12, 5, 15), h_)


def rest(w):
    for k in range(70):
        a = math.tau * ((k * 7) % N + 0.5) / N
        t = 0.95 + 1.6 * ((k * 0.618) % 1.0)
        d = about(a, t)
        if (abs(a - math.tau * BAD / N) < 0.42 and t < 1.6) or (abs(a - 3.4) < 0.3 and t < 1.2):
            continue
        c = d * rise(d)
        f = turned(d, UP)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k // 3 % 3], (C, B, C)[k // 3 % 3], 1, 0.72)
        elif k % 3 == 1:                                          # everybody has come out
            w.part = "folk"
            person(w, c + d * 3, d, f, (A, C, B)[k // 3 % 3], (C, W.BLUE, A)[k // 3 % 3], (1.8, 1.8) if k % 2 else (0.4, 0.4), 0.85)
        else:
            w.part = "tree"
            for h, r in ((0, 24), (1, 17), (2, 10)):
                hoop(w, c + d * (30 + 22 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=0.6)
            w.plate(c + d * 11, f, d, (9, 9, 20), C)

    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if t < 0.24:
            return None
        a = math.atan2(d @ S, d @ F)
        if t < 0.5 or t > 2.75:
            return ("wood", C if (i // 3 + h) % 3 else W.BLUE, False, 0)
        sea = math.sin(2 * a + 1.0) + math.cos(3 * t + a) < -0.1
        if sea:
            return ("sea", A if (i + 3 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (B, C, W.BLUE, B)[(i // 2 + h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C if int(q * 12 / math.pi) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    man(w)
    snapped(w)
    boy(w)
    pegs(w)
    strings(w)
    rest(w)
    core(w)
    air.fill(w, "trumpet", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "fork", "stick_", "shirt", "bag", "tuner", "curl", "peg", "rose", "string", "folk", "window", "door", "house", "roof", "tree", "wood", "sea", "land", "core", "core")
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
    "whole": look(UP * 760 + F * 620 + S * 420, UP * 120, 104, UP),
    "between": look(about(math.tau * 20.5 / N, 1.5) * (R + 88), about(math.tau * 20.5 / N, 0.7) * (R + 95), 108, about(math.tau * 20.5 / N, 1.1)),
    "man": look(about(-0.5, 0.95) * 690, about(0.13, 0.5) * 560, 106, about(0, 0.6)),
    "pegs": look(about(2.6, 0.62) * 760, about(-0.4, 0.3) * 520, 106, UP),
    "curl": look(about(math.tau * BAD / N - 0.62, 1.3) * 760, about(math.tau * BAD / N, 1.22) * 700, 104, about(math.tau * BAD / N, 1.2)),
    "shirts": look(about(math.tau * 18 / N + 0.1, 0.72) * (R + 116), about(math.tau * 18 / N, 1.7) * (R + 80), 106, about(math.tau * 18 / N, 1.2)),
}
PARTS = {"nucleus": "Peel", "membrane": "Score", "cytoplasm": ("Birdsong", "even"), "sky": "Fifteenlove"}
FLORA = [
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Muguet", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Mass", 4), ("VampireSquid", "Space", 4), ("Firefish", "Charge", 4), ("Duskbat", "Time", 4), ("Opabinia", "Time", 4))]
HIVES = []
