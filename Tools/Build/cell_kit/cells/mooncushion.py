"""A hill with a bad back being walked on by a small town.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mooncushion"
SEED = 4734
NAME = "Left a Bit, Oh, That Is It"
DESCRIPTION = "A hill has got a bad back, and it is lying on its front while a small town walks up and down on it. They have all taken their shoes off. The church is doing the difficult bit between the shoulders. The hill has its face in the lake and is making a noise."
ORIGIN = {
    "maker": "a hill, that bent down to pick something up",
    "today": "a small town, with its shoes off",
    "needs": "the church, for the difficult bit",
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
    return R + 12 + 6 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z)) * smooth(230, 330, abs(d @ S) * R)


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def girth(t):
    """across, and up, at each place along it"""
    a = 118 + 62 * smooth(-0.1, 0.36, t) + 40 * smooth(-0.05, -0.38, t)
    b = 116 + 32 * smooth(0.0, 0.34, t) + 34 * smooth(-0.12, -0.42, t)
    k = smooth(0.72, 0.5, t) * smooth(-0.76, -0.56, t)
    return a * (0.45 + 0.55 * k), b * (0.35 + 0.65 * k)


def back(t, z):
    a, b = girth(t)
    q = min(1.0, abs(z) / a)
    y = b * math.sqrt(max(0.0, 1 - q * q))
    return y - 13 * math.exp(-(z / 20) ** 2) * smooth(-0.5, -0.3, t) + 15 * math.exp(-((abs(z) - 78) / 36) ** 2 - ((t - 0.4) / 0.13) ** 2)


def hill(w):
    """lying on its front"""
    n = 31
    for i in range(n):
        t = -0.74 + 1.46 * (i + 0.5) / n
        a, b = girth(t)
        m = 2 * round(math.pi * math.sqrt((a * a + b * b) / 2) / 84) + 1
        for j in range(m):
            q = -1.0 + 2.0 * (j + 0.5) / m
            z = a * math.sin(q * math.pi / 2) * 0.995
            c, d, f, s = put_(t, z, 0)
            y = back(t, z)
            p = c + d * y
            y1, y2 = put_(t, z + 6, back(t, z + 6))[0], put_(t, z - 6, back(t, z - 6))[0]
            x = W.unit(y1 - y2)
            g = W.unit(put_(t + 0.02, z, back(t + 0.02, z))[0] - put_(t - 0.02, z, back(t - 0.02, z))[0])
            o = np.cross(g, x)
            o = o if o @ d > -0.1 else -o
            w.part = "hill"
            w.plate(p, o, g, (math.pi * math.sqrt((a * a + b * b) / 2) / m * 1.02, 14, 1.46 / n * (R + 100) * 1.02), W.BLUE if (i * 3 + j * 5) % 13 == 0 else C)
    for e in (-1, 1):                                             # legs
        for i in range(12):
            t = -0.72 - 0.068 * i
            c, d, f, s = put_(t, (74 + 2 * i) * e, 40 - 1.4 * i)
            w.part = "limb"
            r = 62 - 2.6 * i
            hoop(w, c, f, d, r, max(7, round(math.tau * r / 38)), 0.068 * R * 1.0, 13, (C, C, C, W.BLUE), tilt=0)
        c, d, f, s = put_(-1.6, 98 * e, 26)
        w.plate(c, -f, d, (54, 22, 72), C)
        for i in range(5):
            w.part = "toe"
            w.plate(c - f * 14 + s * 11 * (i - 2) - d * 29, -f, d, (10, 15, 17), W.BLUE)
        for i in range(11):                                       # arms, and one is hanging on to a wood
            q = i / 10
            t = 0.52 - 0.5 * q
            c, d, f, s = put_(t, e * (194 + 74 * math.sin(math.pi * q * 0.8)), 34)
            c2, _, _, _ = put_(t - 0.02, e * (194 + 74 * math.sin(math.pi * (q + 0.04) * 0.8)), 34)
            w.part = "limb"
            hoop(w, c, W.unit(c2 - c), d, 37 - 1.2 * i, 8, 27, 12, (C, C, W.BLUE), tilt=0)
    c, d, f, s = put_(0.9, 0, 46)                                 # its face in the lake
    v = W.unit(d - f * 0.15)
    for i in range(6):
        a = -0.75 + 2.0 * i / 5
        r = 92 * math.cos(a)
        w.part = "head"
        hoop(w, c + v * 78 * math.sin(a), v, f, max(20, r), max(6, round(math.tau * r / 36)), 34, 13, (C, C, C, W.BLUE), tilt=-a * 0.8)
    for i in range(26):                                           # it has a wood on top
        a, r = 2.4 * i, 15 * math.sqrt(i)
        q = r / 95
        p = c + v * 84 * math.sqrt(max(0.05, 1 - q * q)) + (f * math.cos(a) + s * math.sin(a)) * r
        o = W.unit(p - c)
        w.part = "hair"
        w.plate(p + o * 14, turned(o, f), o, (15, 15, 34), B if i % 4 else W.BLUE)
    for e in (-1, 1):
        w.part = "ear"
        w.plate(c + s * 97 * e + v * 6, s, W.unit(f + v * 0.3), (34, 18, 28), W.BLUE)
    for i in range(9):                                            # and is making a noise
        for g in (-1, 1):
            p, d2, f2, s2 = put_(1.12 + 0.028 * i, g * (34 + 11 * i), 14 + 9 * abs(math.sin(1.7 * i)))
            w.part = "bubble"
            w.plate(p, d2, W.unit(f2 + s2 * math.sin(i)), (17, 15, 17), W.BLUE if i % 2 else A)


def town(w):
    """walks up and down on it"""
    for k in range(34):
        t = -0.56 + 1.1 * ((k * 0.618) % 1)
        a, b = girth(t)
        z = a * 0.62 * math.sin(2.4 * k)
        if abs(t - 0.4) < 0.17 and abs(z) < 66:
            continue
        c, d, f, s = put_(t, z, back(t, z) + 8)
        e = 1 if z > 0 else -1
        w.part = "folk"
        person(w, c, d, f * e, (A, B, W.BLUE)[k % 3], (W.BLUE, A, B)[k % 3], ((0.5, 1.4), (1.4, 0.5), (1.5, 1.5))[k % 3], 0.62)
    c, d, f, s = put_(0.4, 0, back(0.4, 0) + 6)                   # between the shoulders
    v = W.unit(d + s * 0.13)
    for e in (-1, 1):                                             # on its toes
        for h in range(2):
            w.part = "leg"
            w.plate(c + s * 22 * e + v * (12 + 21 * h), f, v, (10, 10, 20), B)
        w.plate(c + s * 22 * e + f * 9 + d * 4, d, f, (13, 7, 24), W.BLUE)
    for i in range(3):
        for h in range(2):
            for e in (-1, 1):
                w.part = "church"
                w.plate(c + f * 34 * (i - 1) - f * 20 + s * 33 * e + v * (62 + 33 * h), s, v, (33, 12, 32), B)
        for e in (-1, 1):
            w.plate(c + f * 34 * (i - 1) - f * 20 + s * 19 * e + v * 127, W.unit(v + s * 0.9 * e), W.unit(s * e - v * 0.9), (33, 11, 54), W.BLUE)
    for h in range(4):
        for g, o in ((f, s), (s, f)):
            for e in (-1, 1):
                w.plate(c + f * 50 + g * 21 * e + v * (62 + 36 * h), g, v, (40 if g is f else 30, 11, 34), B)
    for h in range(3):
        w.plate(c + f * 50 + v * (212 + 27 * h), f, v, (32 - 11 * h, 32 - 11 * h, 27), A)
    for k in range(30):                                           # they have all taken their shoes off
        p, d, f, s = put_(-0.3 + 0.075 * (k % 10), 318 + 27 * (k // 10))
        w.part = "shoe"
        for e in (-1, 1):
            w.plate(p + f * 8 * e + d * 5, d, s, (11, 9, 23), (A, B, W.BLUE)[k % 3])


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -1.8 < t < 1.0 and abs(y) < 300 or -0.45 < t < 0.5 and 290 < y < 410 or 0.7 < t < 1.55 and abs(y) < 290

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3:                                                 # nobody is in
            hs(w, c + d * 3, d, f, (B, W.BLUE, B)[k % 3], (A, B, C)[k % 3], 1 + (k * 5 % 4) // 2, 0.97, A)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (B, B, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 200, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if math.hypot((t - 1.1) / 0.42, z / 250) < 1 or 1.4 < t < 3.0 and abs(z) < 60 + 90 * (t - 1.4):
            return ("lake", A if (i + h) % 5 else W.BLUE, False, 0)
        if t < -1.7 or t > 2.6:
            return ("land", A if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (B if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat) < 0.45 else ((B if lat > 0 else A), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hill(w)
    town(w)
    rest(w)
    core(w)
    air.fill(w, "pillow", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="house")
    land.first(w, "bubble", "toe", "ear", "hair", "shoe", "leg", "folk", "church", "head", "limb", "hill", "window", "door", "house", "roof", "tree", "lake", "land", "core", "core")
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
    "whole": look(S * 700 + UP * 900 + F * 260, UP * 480, 104, UP),
    "along": look(at_(-0.95, 40, 330)[0], at_(0.35, 0, 170)[0], 106, at_(-0.3)[1]),
    "church": look(at_(0.05, -90, 270)[0], at_(0.42, 0, 210)[0], 106, at_(0.2)[1]),
    "head": look(at_(1.45, 190, 170)[0], at_(0.85, 0, 70)[0], 106, at_(1.1)[1]),
    "shoes": look(at_(-0.45, 430, 110)[0], at_(0.05, 270, 40)[0], 104, at_(-0.2, 300)[1]),
    "feet": look(at_(-2.1, -90, 190)[0], at_(-1.3, 0, 70)[0], 104, at_(-1.7)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Pawprints", "cytoplasm": ("Meadow", "clumps"), "sky": "Itsnottheweight"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fuchsia", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Space", 4), ("Tyrannosaurus", "Mass", 2), ("Protoceratops", "Time", 2), ("Ankylosaur", "Charge", 2), ("Rupicola", "Mass", 4))]
HIVES = []
