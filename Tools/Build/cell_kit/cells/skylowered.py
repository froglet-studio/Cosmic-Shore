"""They have let the sky down so that somebody short can reach it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "skylowered"
SEED = 4708
NAME = "Which One Did You Want"
DESCRIPTION = "It winds down on six handles, and it squeaks. It has come as far as the lamp posts. An old lady in a coat has wanted to touch one since she was four. She has brought gloves. All the big ones have been moved to the back so as not to frighten her. The birds are walking. Somebody holds the moon still with a broom. She has got her hand up, and nobody in the street is saying a word. Fly in low between the lamp posts under the stars, past the men on the handles, and up through the gap beside her hand."
ORIGIN = {
    "maker": "six men, and she had asked very nicely",
    "today": "a street with lamp posts, and all of the sky",
    "needs": "her to choose one",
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


GAP = 0.17                                                        # beside her hand


def rise(d):
    return R + 10 + 6 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z) + 1)


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def roof_(d):
    """it has come as far as the lamp posts"""
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 196 + 34 * math.cos(3 * (d @ F)) + 190 * smooth(0.62, 1.3, a) ** 1.3


def star(w, c, n, u, r, hue, part, arms=5):
    s = np.cross(n, u)
    w.part = part
    w.plate(c, n, u, (r * 0.62, 11, r * 0.62), hue)
    for i in range(arms):
        a = math.tau * i / arms
        v = u * math.cos(a) + s * math.sin(a)
        w.plate(c + v * r * 0.72, n, v, (r * 0.36, 8, r * 0.62), hue)


def sky(w):
    rows = 15
    k = 0
    for i in range(1, rows):
        a = 0.09 * i + 0.04
        n = max(6, round(math.tau * R * 1.4 * math.sin(a) / 62))
        for j in range(n):
            q = math.tau * (j + 0.5 * (i % 2)) / n
            d = W.unit(UP * math.cos(a) + (F * math.cos(q) + S * math.sin(q)) * math.sin(a))
            g = W.unit(UP + F * 0.2 + S * 0.03)
            if math.acos(max(-1, min(1, d @ g))) < GAP:
                continue
            r = roof_(d)
            e = 0.03
            t = turned(d, F * math.cos(q) + S * math.sin(q))
            d2 = W.unit(d + t * e)
            v = W.unit(d2 * roof_(d2) - d * r)
            w.part = "sky"
            w.plate(d * r, W.unit(np.cross(v, np.cross(d, t))), v, (math.tau * r * math.sin(a) / n * 0.96, 9, 0.09 * r * 0.95), B if (i * 2 + j) % 6 else W.BLUE)
            k += 1
            if k % 4 == 0 and i < 13:                             # all the big ones have been moved to the back
                star(w, d * (r - 21), -d, turned(d, UP + F * 0.3 * math.sin(k)), 12 + 2.1 * i, C if k % 3 else W.BLUE, "star")
    g = W.unit(UP + F * 0.2 + S * 0.03)                           # the edge of where it opens
    w.part = "hem"
    f = turned(g, F)
    s = np.cross(g, f)
    for i in range(20):
        a = math.tau * i / 20
        o = f * math.cos(a) + s * math.sin(a)
        d = W.unit(g * math.cos(GAP) + o * math.sin(GAP))
        w.plate(d * roof_(d), W.unit(o + d * 0.2), W.unit(np.cross(d, o)), (17, 14, 34), A)


def her(w):
    """she has wanted to since she was four"""
    c, d, f, s = put_(-0.02, -30)
    w.part = "lady"
    for h in range(4):
        hoop(w, c + d * (14 + 24 * h), d, f, 33 - 5 * h, 9, 25, 9, (C,) if h != 1 else (C, W.BLUE), tilt=0.12)
    w.plate(c + d * 112, d, f, (24, 27, 24), W.BLUE)
    w.plate(c + d * 129, d, f, (39, 7, 39), A)
    w.plate(c + d * 138, d, f, (23, 12, 23), A)
    w.part = "glove"
    v = W.unit(d + f * 0.42)
    for i in range(3):
        w.plate(c + s * 27 + d * 78 + v * (13 + 23 * i), s, v, (13, 13, 22), C if i < 2 else A)
    m = c + s * 27 + d * 78 + v * 112
    star(w, m, -v, s, 21, C, "chosen")
    c, d, f, s = put_(0.02, -96)
    w.part = "bag"
    for i in range(2):
        w.plate(c + d * 16 + f * 19 * (i - 0.5), d, f, (24, 28, 18), B)


def winders(w):
    """it squeaks"""
    for k in range(6):
        t = (-0.72, 0.0, 0.72)[k % 3]
        z = (-1) ** (k // 3) * (178 if k % 3 != 1 else 236)
        c, d, f, s = put_(t, z)
        top = roof_(d) - rise(d)
        n = int(top / 40)
        w.part = "mast"
        for i in range(n):
            hoop(w, c + d * top * (i + 0.5) / n, d, f, 18, 6, top / n * 0.94, 8, (W.BLUE, A) if i % 2 else (A,), tilt=0)
        e = -1 if z > 0 else 1
        w.part = "handle"
        m = c + d * 62 + s * 30 * e
        for i in range(3):
            w.plate(m + f * 17 * (i - 1), s, f, (13, 10, 16), C)
        w.plate(m - f * 28 + s * 13 * e, d, s, (10, 10, 24), C)
        w.part = "man"
        q, d, f, s = put_(t - 0.115, z + 48 * e)
        person(w, q, d, f, (W.BLUE, B, C)[k % 3], (C, C, A)[k % 3], (1.3, 1.5), 1.0)
    c, d, f, s = put_(0.9, 24)                                    # with a broom
    w.part = "man"
    person(w, c, d, -f, B, C, (2.5, 2.5), 1.05)
    w.part = "broom"
    v = W.unit(d + f * 0.12)
    for i in range(4):
        w.plate(c + f * -30 + d * 80 + v * (14 + 27 * i), s, v, (7, 7, 25), C)
    w.plate(c - f * 30 + d * 80 + v * 124, v, s, (18, 16, 46), C)
    m = d * (roof_(d) - 34) + f * 54
    w.part = "moon"
    for la in (-1.0, -0.35, 0.35, 1.0):
        n = max(5, round(math.tau * 66 * math.cos(la) / 32))
        for j in range(n):
            a = math.tau * j / n
            o = (f * math.cos(a) + s * math.sin(a)) * math.cos(la) + d * math.sin(la)
            if o @ d < 0.72:
                w.plate(m - d * 50 + o * 66, o, turned(o, d), (math.tau * 66 * math.cos(la) / n * 0.93, 11, 41), C if (j + int(la * 9)) % 5 else W.BLUE)


def street(w):
    n = 0
    for i in range(14):
        t = -1.12 + 0.172 * i
        for e in (-1, 1):
            n += 1
            c, d, f, s = put_(t, 312 * e)
            hs(w, c + d * 2, d, -s * e, (A, W.BLUE, B, A)[n % 4], (C, A, C, W.BLUE)[n % 4], 1 + n % 3 // 2, 1.0)
            if i % 2 == 0:
                c, d, f, s = put_(t, 108 * e)
                w.part = "lamp"
                for h in range(4):
                    w.plate(c + d * (15 + 29 * h), f, d, (8, 8, 27), W.BLUE)
                w.plate(c + d * 131, f, d, (21, 21, 24), C)
    for k in range(22):                                           # and nobody is saying a word
        c, d, f, s = put_(-0.62 + 0.058 * k, (150 + 13 * (k % 3)) * (-1) ** k)
        w.part = "folk"
        person(w, c, d, turned(d, put_(0, -30)[0] - c), (A, C, W.BLUE, B)[k % 4], (C, B, A, W.BLUE)[k % 4], (0.4, 0.4), 0.82 + 0.2 * ((k * 0.618) % 1))
    for k in range(13):                                           # the birds are walking
        c, d, f, s = put_(0.28 + 0.066 * k, 34 * math.sin(2.4 * k))
        w.part = "bird"
        w.plate(c + d * 17, W.unit(d + f * 0.3), f, (13, 13, 25), A)
        w.plate(c + d * 28 + f * 13, f, d, (10, 10, 11), W.BLUE)
        for e in (-1, 1):
            w.plate(c + d * 5 + s * 4 * e, f, d, (3, 3, 10), C)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return abs(z) < 385 and -1.3 < t < 1.4

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (A, W.BLUE, B)[k // 2 % 3], (C, A, A)[k // 2 % 3], 1 + k % 3 // 2, 0.95)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE) if k % 4 else (C, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z) < 245 and abs(t) < 1.4:
            return ("road", W.BLUE if (i + h) % 5 else A, False, 0)
        return ("land", (A, C, W.BLUE, A)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if (int(q * 7 + 40) * 5 + int(lat * 7 + 20) * 3) % 13 < 2 else (B, 0) if lat > -0.4 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    her(w)
    winders(w)
    sky(w)
    street(w)
    rest(w)
    core(w)
    air.fill(w, "star", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "chosen", "glove", "lady", "bag", "star", "moon", "hem", "broom", "handle", "man", "mast", "bird", "folk", "lamp", "window", "door", "sky", "house", "roof", "tree", "road", "land", "core", "core")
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
    "whole": look(S * 900 + UP * 620 + F * 300, UP * 420, 104, UP),
    "under": look(at_(-0.66, 0, 110)[0], at_(0.0, -20, 130)[0], 108, at_(-0.3)[1]),
    "hand": look(at_(0.34, 40, 100)[0], at_(0.0, -30, 130)[0], 106, at_(0.2)[1]),
    "up": look(at_(-0.16, 30, 60)[0], at_(0.2, 14, 260)[0], 108, at_(-0.1)[2]),
    "moon": look(at_(0.5, -40, 100)[0], at_(0.96, 24, 140)[0], 106, at_(0.7)[1]),
    "gap": look(at_(0.5, 60, 520)[0], at_(0.14, 0, 100)[0], 104, at_(0.3)[2]),
}
PARTS = {"nucleus": "Peel", "membrane": "CityLights", "cytoplasm": ("Midnight", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Charge", 4), ("StarMole", "Space", 4), ("SeaAngel", "Time", 4), ("Whale", "Mass", 2), ("VampireSquid", "Charge", 4))]
HIVES = []
