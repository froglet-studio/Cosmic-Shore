"""A town where the end of the world is practised every Thursday, with a cardboard comet on a rope.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisonlyarehearsal"
SEED = 4635
NAME = "From the Top, and This Time Run"
DESCRIPTION = "The comet is as big as the church and it is made of boxes. Eleven men let it down, and they have to have a rest half way. Everybody runs about, and a lady with a horn tells them it was not frightened enough. The mayor has a line to say and cannot remember it. Afterwards there is tea. There is a second light behind it tonight, a small one, and nobody has asked who is holding that. Fly down the rope, round the comet, and along the street with everyone running the other way."
ORIGIN = {
    "maker": "the committee",
    "today": "one end of the world, made of boxes",
    "needs": "eleven people who can hold a rope",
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
    return R + 9 + 4 * math.sin(8 * (d @ X)) * math.cos(8 * (d @ Z))


CT, CH = 0.18, 330                                                # where it has got to


def comet(w):
    c, d, f, s = at_(CT, 0, CH)
    a = W.unit(f * 0.8 - d * 0.6)                                 # which way it is coming
    b = W.unit(d - a * (d @ a))
    r = 98
    w.part = "comet"
    for i in range(9):
        lat = -1.35 + 2.7 * (i + 0.5) / 9
        m = max(4, int(math.tau * math.cos(lat) * r / 42))
        for j in range(m):
            q = math.tau * (j + 0.5 * (i % 2)) / m
            n = a * math.sin(lat) + (b * math.cos(q) + s * math.sin(q)) * math.cos(lat)
            if (i * 3 + j) % 13 == 5:
                continue                                          # you can see it is empty
            w.plate(c + n * (r + 7 * ((i + j) % 2)), n, turned(n, a), (39, 11, 39), (C, C, W.BLUE, C, B)[(i * 2 + j) % 5])
    w.part = "tape"
    for i in range(7):
        q = math.tau * i / 7
        n = W.unit(b * math.cos(q) + s * math.sin(q) + a * 0.3 * math.sin(3 * q))
        w.plate(c + n * (r + 19), n, turned(n, s), (9, 5, 34), A)
    w.part = "tail"                                               # paper, and some curtains
    for i in range(11):
        q = 2.4 * i
        rr = 74 * math.sqrt((i + 0.5) / 11)
        o = b * math.cos(q) + s * math.sin(q)
        for h in range(5 + i % 3):
            x = r + 20 + 38 * h
            p = c - a * x + o * (rr * (1 - 0.07 * h)) + b * 11 * math.sin(0.9 * h + i)
            w.plate(p, turned(a, o), W.unit(a - b * 0.29 * math.cos(0.9 * h + i)), (21 - 1.5 * h, 6, 37), (A, C, W.BLUE)[i % 3] if h % 2 == 0 or i % 3 else W.BLUE)
    return c, d, f, s


def rig(w):
    c, d, f, s = at_(CT, 0, CH)
    w.part = "tower"                                              # the church, with a plank on it
    p, d2, f2, s2 = at_(-0.52, 0, 0)
    g = d2 * rise(d2)
    top = g + d2 * 500
    for h in range(9):
        k = 50 - 1.5 * h
        for a, v in ((f2, s2), (s2, f2), (-f2, s2), (-s2, f2)):
            for e in (-1, 1):
                if h == 0 and abs(a @ f2) > 0.5:
                    continue
                w.plate(g + d2 * (27 + 52 * h) + a * k + v * e * k * 0.5, a, d2, (k * 0.93, 10, 50), (B, W.BLUE)[(h + (e > 0)) % 2] if h != 7 else C)
    for h in range(4):
        hoop(w, g + d2 * (488 + 28 * h), d2, f2, 46 - 12 * h, 8, 32, 9, (C, C, B), tilt=0.42)
    w.part = "rope"
    a = g + d2 * 470 + f2 * 56
    b = c + d * 104
    for i in range(9):
        w.plate(a + (b - a) * (i + 0.5) / 9 - d * 26 * math.sin(math.pi * (i + 0.5) / 9), W.unit(d + f * 0.3), b - a, (9, 9, float(np.linalg.norm(b - a)) / 9 * 0.9), W.BLUE)
    w.part = "puller"
    for i in range(11):                                           # and they have to have a rest half way
        t = -0.72 - 0.085 * i
        p, d3, f3, s3 = at_(t, 27 * (-1) ** i, 0)
        q = d3 * (rise(d3) + 4)
        person(w, q, W.unit(d3 - f3 * 0.35), f3, (A, B, C)[i % 3], (C, A, B)[i % 3], (1.5, 1.5), 0.95)
    w.part = "rope"
    for i in range(10):
        a, b = at_(-0.6 - 0.1 * i, 0, 62)[0], at_(-0.7 - 0.1 * i, 0, 62)[0]
        w.plate((a + b) / 2, W.unit(a), b - a, (8, 8, 43), W.BLUE)


def cast(w):
    n = 0
    for i in range(30):                                           # this time run
        t = 0.0 + 0.052 * i
        z = 62 * math.sin(2.4 * i)
        p, d, f, s = at_(t, z, 0)
        n += 1
        w.part = "runner"
        person(w, d * (rise(d) + 4) + d * (7 if i % 3 == 0 else 0), W.unit(d + f * 0.22), W.unit(f + s * 0.4 * math.sin(i)), (A, B, C, W.BLUE)[i % 4], (C, A, B)[i % 3], (2.6, 2.6) if i % 2 else (2.9, 0.6), 0.9 if i % 5 else 0.55)
    p, d, f, s = at_(0.55, 98, 0)                                 # it was not frightened enough
    c = d * rise(d)
    w.part = "steps"
    for h in range(3):
        for e in (-1, 1):
            w.plate(c + d * (18 + 32 * h) + s * e * (30 - 8 * h), W.unit(s * e + d * 0.25), d, (26, 6, 32), C if h % 2 else W.BLUE)
    w.plate(c + d * 112, d, f, (32, 7, 32), C)
    w.part = "horn"
    g = W.unit(-f - s * 0.5)
    person(w, c + d * 117, d, g, B, C, (1.6, 1.4), 1.0)
    for h in range(3):
        hoop(w, c + d * 197 + g * (32 + 17 * h), g, d, 7 + 7 * h, 6, 17, 5, (C, C, W.BLUE), tilt=-0.35)
    p, d, f, s = at_(1.62, 0, 0)                                  # the mayor's line, and he had it a minute ago
    c = d * rise(d)
    w.part = "stage"
    for i in range(4):
        for j in range(3):
            w.plate(c + d * 22 + s * (44 * i - 66) + f * (44 * j - 44), d, f, (42, 9, 42), (B, W.BLUE)[(i + j) % 2])
    for i in range(7):
        for h in range(4):
            if h == 3 or i in (0, 6):
                w.plate(c + s * (34 * i - 102) + f * 74 + d * (40 + 44 * h), f, d, (32, 8, 42), C if (i + h) % 2 else B)
    w.part = "horn"
    person(w, c + d * 28, d, -f, W.BLUE, C, (2.9, 0.9), 1.2)
    p, d, f, s = at_(2.02, -30, 0)                                # and afterwards there is tea
    c = d * rise(d)
    w.part = "tea"
    for i in range(5):
        w.plate(c + d * 42 + s * (38 * i - 76), d, s, (46, 8, 36), W.BLUE)
        w.plate(c + d * 20 + s * (38 * i - 76) + f * 18, f, d, (32, 6, 36), A)
        hoop(w, c + d * 56 + s * (38 * i - 76), d, f, 7, 5, 12, 5, (C, B))
    person(w, c + d * 4 + f * 46, d, -f, B, C, (0.7, 1.9), 0.95)


def second(w):
    """nobody has asked who is holding that"""
    d = W.unit(at_(1.02)[1] * 0.93 + S * 0.35)
    a = W.unit(-d * 0.7 + S * 0.5 - F * 0.4)
    c = d * 1010
    w.part = "second"
    for lat in (-0.9, 0.0, 0.9):
        r = 27 * math.cos(lat)
        hoop(w, c + a * 27 * math.sin(lat), a, d, r, max(5, int(math.tau * r / 26)), 26, 9, (C,), tilt=lat)
    for i in range(6):
        for j in range(3 if i < 4 else 2):
            q = math.tau * j / 3 + i
            o = turned(a, d) * math.cos(q) + np.cross(a, turned(a, d)) * math.sin(q)
            w.plate(c - a * (46 + 31 * i) + o * (13 + 3 * i), o, a, (12, 6, 29), C if j else W.BLUE)


def town(w):
    n = 0
    for i in range(17):
        t = -1.5 + 0.195 * i
        for e in (-1, 1):
            z = 152 * e
            p, d, f, s = at_(t, z, 0)
            if e > 0 and abs(t - 0.55) < 0.06 or abs(t + 0.52) < 0.05:
                continue
            n += 1
            hs(w, d * (rise(d) + 2), d, -s * e, (B, W.BLUE, A, C)[n % 4], (C, B, B, B)[n % 4], 1 + (n * 5) % 3, 0.98)

    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return -1.75 < t < 2.3 and abs(z) < 215

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        if k % 3 == 0:
            home(w, d, f, (W.BLUE, B, A)[k // 3 % 3], (B, C, C)[k // 3 % 3], 1.0, 1 + k % 2, C)
            return
        c = d * rise(d)
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 24), (1, 31), (2, 19)):
            hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        z = math.asin(max(-1.0, min(1.0, d @ S))) * R
        t = math.atan2(d @ F, d @ UP)
        if abs(z) < 88 and -1.8 < t < 2.3:
            return ("road", W.BLUE if (i + h) % 3 else A, False, 0)
        return ("land", (B, A, C, W.BLUE, A)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(q * 4) * 0.5 + 0.2) > 0.55 and lat > -0.3 else (B if int((lat + 2) * 5) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    cast(w)
    comet(w)
    rig(w)
    second(w)
    town(w)
    core(w)
    air.fill(w, "bell", "flags", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "runner", "horn", "puller", "steps", "stage", "tea", "tape", "comet", "tail", "second", "rope", "tower", "window", "door", "house", "roof", "tree", "road", "land", "core", "core")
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
    "whole": look(S * 900 + UP * 780 - F * 160, UP * 520, 104, UP),
    "rope": look(at_(-0.42, 60, 500)[0], at_(0.2, 0, 300)[0], 104, at_(-0.1)[1]),
    "street": look(at_(1.3, 20, 135)[0], at_(0.35, 0, 200)[0], 106, at_(0.8)[1]),
    "comet": look(at_(0.72, -50, 250)[0], at_(CT, 0, CH)[0], 104, at_(0.4)[1]),
    "pullers": look(at_(-1.75, -40, 110)[0], at_(-0.7, 0, 150)[0], 106, at_(-1.2)[1]),
    "tail": look(at_(-0.1, 130, 560)[0], at_(0.5, 0, 160)[0], 106, at_(0.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Bunting", "cytoplasm": ("Star", "streams"), "sky": "Vigil"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Caligo", "Space", 4), ("Bathypterois", "Charge", 4), ("Tomopteris", "Mass", 4), ("Wisp", "Time", 4), ("Actias", "Time", 4))]
HIVES = []
