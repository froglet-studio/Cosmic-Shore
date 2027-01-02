"""A desert that has never seen rain, being shown a picture of it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "slidesofrain"
SEED = 4744
NAME = "And It Just Comes Down, Does It"
DESCRIPTION = "A desert is being shown some slides of rain. It has put all its dunes in rows and turned the sun down. There is one slide in upside down and nobody has said. At the back a cactus is crying, very carefully, so as not to waste any."
ORIGIN = {
    "maker": "a desert, with its lights turned down",
    "today": "forty two slides, and one is in upside down",
    "needs": "a cactus, at the back, not to waste any",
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
    return R + 12 + 5 * math.sin(6 * (d @ X)) * math.cos(5 * (d @ Z)) * smooth(260, 360, abs(d @ S) * R)


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


SLIDE = ("................", "...aaaa.........", "..aaaaaa..aaa...", ".aaaaaaaaaaaaaa.", ".aaaaaaaaaaaaaaa", "..aaaaaaaaaaaa..",
"..b..b..b..b....", ".b..b..b..b..b..", "...b..b..b..b...", "..b..b.cc.b..b..", ".b..b.cccc..b...", "...b.cccccc...b.", "b....c.cc.c.b...", ".b...cccccc...b.", "bbbbbbbbbbbbbbbb")
HUE = {"a": A, "b": B, "c": C, ".": W.BLUE}


def screen(w):
    """and it just comes down, does it"""
    c, d, f, s = put_(0.62, 0, 0)
    n = -f
    P = 28
    rows, cols = len(SLIDE), len(SLIDE[0])
    for j in range(rows):
        for i in range(cols):
            w.part = "picture"
            ch = SLIDE[j][i]
            w.plate(c + s * P * (i - (cols - 1) / 2) + d * (66 + P * (rows - 1 - j)), n, d, (P * 0.95, 11 if ch == "." else 17, P * 0.95), HUE[ch])
    top = 66 + P * rows
    for i in range(-8, 9):
        for y in (38, top):
            w.part = "border"
            w.plate(c + s * 30 * i + d * y, n, s, (22, 21, 29), C)
    for e in (-1, 1):
        for h in range(rows // 2 + 1):
            w.part = "border"
            w.plate(c + s * (P * cols / 2 + 13) * e + d * (56 + 57 * h), n, d, (22, 21, 55), C)
        for h in range(3):
            w.part = "leg"
            w.plate(c + s * 160 * e + f * (26 + 10 * h) + d * (150 - 54 * h), f, W.unit(d - f * 0.4), (15, 15, 50), W.BLUE)
    for e in (-1, 1):                                             # the ones they have already had
        for k in range(3):
            q, d2, f2, s2 = put_(0.4 + 0.16 * k, (318 + 14 * k) * e, 0)
            g = W.unit(-f2 - s2 * 0.6 * e)
            x = np.cross(d2, g)
            flip = e > 0 and k == 1                               # and nobody has said
            for i in range(6):
                for j in range(6):
                    ch = ("....aa", ".aaaaa", "..b.b.", ".b.cc.", "..cccc", "bbbbbb")[j][i]
                    y = 5 - j if not flip else j
                    w.part = "small"
                    w.plate(q + x * 17 * (i - 2.5) + d2 * (30 + 17 * y), g, d2, (16, 10, 16), HUE[ch])


def dune(w, t, z, wide, tall, hue, look_, k):
    """put in rows, and sitting up"""
    c, d, f, s = put_(t, z)
    m = 7
    for j in range(m):
        u = (j + 0.5) / m * 2 - 1
        h = tall * (1 - u * u) ** 0.7
        p = c + s * wide / 2 * u - f * 30 * u * u
        for i in range(2):                                        # a long side and a steep side
            q = (i + 0.5) / 2
            w.part = "dune"
            w.plate(p - f * tall * 1.15 * (1 - q) + d * h * q, W.unit(d * 1.15 - f), W.unit(f * 1.15 + d * h / tall), (wide / m * 0.95, 12, tall * 0.72), hue if (j + i) % 5 else W.BLUE)
        w.part = "dune"
        w.plate(p + f * 13 + d * h * 0.46, W.unit(f + d * 0.4), W.unit(d - f * 0.4), (wide / m * 0.95, 12, h * 0.98 + 8), hue)
    w.part = "eye"
    for e in (-1, 1):
        w.plate(c + f * 29 + s * 15 * e + d * tall * 0.62, W.unit(f + d * 0.4), d, (14, 9, 17), W.BLUE)
        w.plate(c + f * 36 + s * 15 * e + d * tall * 0.66, W.unit(f + d * 0.4), d, (6, 7, 8), B)


def rows(w):
    k = 0
    for i in range(6):
        t = 0.16 - 0.21 * i
        n = 4 + i % 2
        for j in range(n):
            z = 122 * (j - (n - 1) / 2)
            if abs(z) < 30:                                       # they have left a way down the middle
                continue
            dune(w, t, z, 108, 56 + 11 * (k * 5 % 4) + 4 * i, C if (i + j) % 3 else B, F, k)
            k += 1
    c, d, f, s = put_(-0.44, 0)                                   # the projector
    for x in (-1, 1):
        for y in (-1, 1):
            for h in range(3):
                w.part = "stand"
                w.plate(c + f * 26 * x + s * 24 * y + d * (17 + 36 * h), f, d, (9, 9, 34), W.BLUE)
    w.part = "machine"
    w.plate(c + d * 116, d, f, (62, 11, 70), A)
    for x in (-1, 0, 1):
        for y in (-1, 1):
            w.plate(c + f * 23 * x + s * 25 * y + d * 141, s, d, (22, 12, 36), A)
    w.plate(c + d * 164, d, f, (62, 9, 70), A)
    hoop(w, c + d * 188, d, f, 33, 11, 30, 9, (C, W.BLUE), tilt=0)
    hoop(w, c + f * 48 + d * 142, f, d, 15, 7, 26, 8, (C,), tilt=0)
    e0 = c + f * 76 + d * 142
    p, d2, f2, s2 = put_(0.62, 0, 0)
    for a in (-1, 1):                                             # and the light goes all the way over
        for b in (-1, 1):
            e1 = p + s2 * 214 * a + d2 * (274 + 190 * b) - f2 * 30
            v = W.unit(e1 - e0)
            L = float(np.linalg.norm(e1 - e0))
            for i in range(9):
                w.part = "beam"
                w.plate(e0 + v * L * (i + 0.6) / 9.6, W.unit(np.cross(v, s2) + s2 * 0.01), v, (6 + 1.0 * i, 6, L / 9.6 * 0.7), W.BLUE)
    for k in range(9):
        a = 2.4 * k
        q = (k + 1) / 10
        e1 = p + s2 * 160 * math.cos(a) + d2 * (274 + 140 * math.sin(a)) - f2 * 30
        w.part = "beam"
        w.plate(e0 + (e1 - e0) * q, f2, d2, (7, 7, 7), C)


def others(w):
    c, d, f, s = put_(-1.36, 0)                                   # very carefully
    for h in range(8):
        r = 35 - 1.4 * abs(h - 3)
        w.part = "cactus"
        for j in range(9):
            a = math.tau * j / 9
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(c + d * (18 + 33 * h) + o * r, o, d, (20, 15 + 7 * (j % 2), 32), B if j % 2 else A)
    for i in range(3):
        a = 0.35 + 0.5 * i
        hoop(w, c + d * (268 + 30 * math.sin(a)), d, f, 33 * math.cos(a) + 3, 8, 19, 12, (B, A), tilt=-a * 0.8)
    for e in (-1, 1):
        p = c + s * 42 * e + d * (128 + 18 * e)
        for i in range(7):
            v = W.unit(s * e) if i < 3 else d
            w.part = "limb"
            hoop(w, p, v, f, 18, 7, 26, 11, (B, B, A), tilt=0)
            p = p + (s * e * 25 if i < 2 else (s * e * 14 + d * 19 if i == 2 else d * 26))
        w.part = "eye"
        w.plate(c + f * 47 + s * 17 * e + d * 212, f, d, (18, 10, 21), W.BLUE)
        w.plate(c + f * 54 + s * 17 * e + d * 216, f, d, (8, 8, 9), C)
        for i in range(3):
            w.part = "tear"
            w.plate(c + f * 53 + s * 19 * e + d * (188 - 23 * i), f, d, (9, 9, 14), W.BLUE)
    w.part = "cup"
    hoop(w, c + f * 58 + d * 96, d, f, 27, 9, 24, 8, (C, W.BLUE), tilt=-0.3)
    c, d, f, s = put_(-0.14, -392, 330)                           # and turned the sun down
    for i in range(6):
        a = -1.25 + 2.5 * i / 5
        r = 74 * math.cos(a)
        w.part = "sun"
        hoop(w, c + d * 74 * math.sin(a), d, f, max(16, r), max(6, round(math.tau * r / 34)), 32, 12, (C, W.BLUE) if i % 2 else (C,), tilt=-a * 0.8)
    for i in range(9):
        w.part = "chain"
        w.plate(c - d * (96 + 17 * i), f, d, (8, 8, 12), W.BLUE)
    w.plate(c - d * 254, d, f, (20, 18, 20), B)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -1.6 < t < 1.0 and abs(y) < 420

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        if k % 3 == 0:
            w.part = "rock"
            for i in range(3):
                a = 2.1 * i + k
                o = f * math.cos(a) + s * math.sin(a)
                w.plate(c + o * 15 + d * 13, W.unit(o + d * 0.9), f, (27, 17, 31), (B, C, W.BLUE)[(i + k) % 3])
        elif k % 3 == 1:
            w.part = "limb"
            for h in range(3):
                hoop(w, c + d * (14 + 25 * h), d, f, 14, 7, 24, 9, (A, B), tilt=0)
            for e in (-1, 1):
                w.plate(c + s * 27 * e + d * (44 + 8 * e), d, s, (14, 14, 24), A)
                w.plate(c + s * 37 * e + d * (62 + 8 * e), s, d, (14, 14, 26), A)
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 3 % 3], (A, B, A)[k // 3 % 3], 1, 0.95, A)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if -1.3 < t < 0.5 and abs(z) < 27:
            return ("aisle", A, False, 0)
        if -1.5 < t < 0.9:
            return ("sand", B if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("sand", (A if d @ UP < -0.55 else C) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(9 * q) > 0.55 and lat < 0.3 else ((W.BLUE if lat > 0.45 else C), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    screen(w)
    rows(w)
    others(w)
    rest(w)
    core(w)
    air.fill(w, "drop", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="lamp")
    land.first(w, "eye", "tear", "cup", "beam", "chain", "small", "machine", "stand", "picture", "border", "leg", "limb", "cactus", "sun", "dune", "rock", "window", "door", "house", "roof", "tree", "aisle", "sand", "land", "core", "core")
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
    "whole": look(F * -760 + UP * 900 + S * 300, UP * 500, 104, UP),
    "screen": look(at_(-0.2, -40, 330)[0], at_(0.62, 0, 250)[0], 106, at_(0.2)[1]),
    "rows": look(at_(0.42, 60, 250)[0], at_(-0.4, 0, 70)[0], 108, at_(0.0)[1]),
    "beam": look(at_(-0.75, 60, 230)[0], at_(0.3, 0, 210)[0], 108, at_(-0.2)[1]),
    "cactus": look(at_(-0.86, 90, 260)[0], at_(-1.36, 0, 160)[0], 106, at_(-1.1)[1]),
    "sun": look(at_(0.2, -190, 300)[0], at_(-0.14, -392, 290)[0], 104, at_(0.0, -300)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Whosturnisit", "cytoplasm": ("Cinders", "layers"), "sky": "Coal"}
FLORA = [
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chlamyphorus", "Time", 4), ("Litocranius", "Mass", 4), ("Ostrich", "Space", 2), ("Oryx", "Charge", 2), ("Upupa", "Space", 4))]
HIVES = []
