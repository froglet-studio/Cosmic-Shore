"""The town where the statues go on the one night they are let down.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "statuesnightoff"
SEED = 4693
NAME = "I Have Been Pointing Since 1804"
DESCRIPTION = "They all have a bath first. The generals want to walk and the horses want to lie down. A lion has let its mouth shut. Everybody shows each other where the pigeons were. There is a woman who holds a lamp and she has been changing arms all evening. The thinker has finished. The one with no arms gets fed and is very funny about it. Four of them only came as heads. At five they have to be back and to remember which leg. In the morning a man will say that he could have sworn it was looking the other way. Fly down the street between them, over the long bath, and round the empty blocks with only names on."
ORIGIN = {
    "maker": "the mayor, he signs for them",
    "today": "all the statues, and one bath",
    "needs": "them to remember which leg",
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
    return R + 10


def figure(w, c, u, f, hue, hat, arms, k, lean=0.0, walk=0.0, armless=False):
    """he has not sat down since he was put up"""
    s = np.cross(u, f)
    v = W.unit(u + f * lean)
    w.part = "statue"
    for e in (-1, 1):
        g = W.unit(u - f * walk * e)
        w.plate(c + (s * 9 * e) * k + g * 15 * k - g * 0 + f * walk * e * 27 * k, f, W.unit(g + f * 0.0), (14 * k, 17 * k, 29 * k), hue)
        w.plate(c + (s * 9 * e) * k + u * 42 * k + f * walk * e * 9 * k, f, g, (15 * k, 18 * k, 23 * k), hue)
    w.plate(c + u * 64 * k + v * 0, f, v, (37 * k, 23 * k, 19 * k), hue)
    w.plate(c + u * 53 * k + v * 32 * k, f, v, (41 * k, 25 * k, 19 * k), hue)
    w.plate(c + u * 53 * k + v * 54 * k, f, v, (20 * k, 21 * k, 21 * k), hue)
    w.part = "hat_"
    w.plate(c + u * 53 * k + v * 68 * k, v, s, (17 * k, 7 * k, 34 * k), hat)
    if armless:
        return
    w.part = "statue"
    for e, a in ((-1, arms[0]), (1, arms[1])):
        o = W.unit(-u * math.cos(a) + f * math.sin(a) + s * e * 0.25)
        w.plate(c + u * 53 * k + v * 34 * k + s * 27 * e * k + o * 15 * k, s, o, (10 * k, 11 * k, 32 * k), hue)


def horse(w, c, u, f, k, hue, down=False):
    s = np.cross(u, f)
    y = 21 if down else 58
    w.part = "statue"
    for i in range(3):
        w.plate(c + (u * y + f * (27 * i - 27)) * k, f, u, (33 * k, 25 * k, 34 * k), hue)
    w.plate(c + (u * (y + 24) + f * 47) * k, W.unit(f - u * 0.7), W.unit(u + f * 0.7), (17 * k, 21 * k, 40 * k), hue)
    w.plate(c + (u * (y + 40) + f * 71) * k, u, W.unit(f - u * 0.6), (15 * k, 16 * k, 34 * k), hue)
    w.plate(c + (u * (y + 2) - f * 49) * k, f, W.unit(u + f * 0.4), (9 * k, 9 * k, 38 * k), hue)
    if not down:
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + (u * 20 + f * (29 * a + 5 * b) + s * 11 * b) * k, f, u, (10 * k, 10 * k, 40 * k), hue)
    else:
        for a in (-1, 1):
            w.plate(c + (u * 6 + f * 27 * a + s * 26) * k, u, s, (11 * k, 10 * k, 26 * k), hue)


def walkers(w):
    acts = 0
    for k in range(21):
        t = -1.75 + 0.135 * k
        if 0.42 < t < 1.12:
            continue
        z = (-46, 34, 0, 52, -20)[k % 5]
        p, d, f, s = at_(t, z, -2)
        way = f if k % 3 else -f
        hue = (W.BLUE, A, W.BLUE, C)[k % 4]
        if k in (4, 11):                                          # the horses want to lie down
            horse(w, p, d, W.unit(s + f * 0.3), 1.35, hue, True)
            continue
        if k == 7:                                                # it has let its mouth shut
            w.part = "statue"
            for i in range(3):
                w.plate(p + d * 40 + f * (34 * i - 34), f, d, (42, 32, 42), C)
            hoop(w, p + d * 66 + f * 58, f, d, 31, 9, 30, 17, (B, C), tilt=0.3)
            w.plate(p + d * 64 + f * 72, f, d, (33, 24, 33), C)
            for a in (-1, 1):
                for b in (-1, 1):
                    w.plate(p + d * 11 + f * 34 * a + s * 15 * b, f, d, (12, 14, 19), C)
            continue
        figure(w, p, d, way, hue, (C, B, C, B)[k % 4], ((0.5, -0.4), (2.9, 0.2), (0.3, 1.6), (-0.4, 0.6))[k % 4], 1.55, 0.05, 0.36)
    p, d, f, s = at_(-0.34, 118, 0)                               # the thinker has finished
    figure(w, p, d, -s, C, B, (2.7, 2.7), 1.6)
    p, d, f, s = at_(-0.02, -120, 0)                              # the one with no arms gets fed
    figure(w, p, d, s, W.BLUE, W.BLUE, (0, 0), 1.6, armless=True)
    figure(w, at_(0.13, -112)[0], d, W.unit(-f), A, C, (0.3, 1.7), 1.5)
    p, d, f, s = at_(1.3, 60, 0)                                  # and she has been changing arms all evening
    figure(w, p, d, -f, A, A, (0.3, 3.0), 2.6)
    w.part = "torch"
    q = p + d * 322 + s * 68
    w.plate(q - d * 26, f, d, (13, 13, 40), C)
    for h, r in ((0, 20), (1, 14)):
        hoop(w, q + d * (8 + 22 * h), d, f, r, 6, 22, 7, (C,), tilt=0.3 - 0.7 * h)


def heads(w):
    """four of them only came as heads"""
    w.part = "table_"
    p, d, f, s = at_(0.28, 88, 0)
    for e in (-1, 1):
        w.plate(p + d * 21 + f * 56 * e, f, d, (44, 11, 40), B)
        w.plate(p + d * 45 + f * 38 * e, d, f, (52, 8, 72), B)
    w.part = "statue"
    for i in range(4):
        c = p + d * 50 + f * (39 * i - 58)
        w.plate(c + d * 13, f, d, (24, 26, 24), W.BLUE if i % 2 else A)
        w.plate(c + d * 33, s, d, (22, 24, 15), W.BLUE if i % 2 else A)


def bath(w):
    """they all have one first"""
    w.part = "tub"
    n = 12
    for i in range(n):
        t = 0.45 + 0.052 * i
        for e in (-1, 1):
            p, d, f, s = at_(t, 74 * e, 0)
            for h in range(2):
                w.plate(p + d * (20 + 36 * h) + s * e * 7 * h, W.unit(s * e - d * 0.2), f, (34, 11, 0.052 * R * 0.94), W.BLUE if (i + h) % 4 else B)
        w.part = "suds"
        for j in range(4):
            p, d, f, s = at_(t, 32 * (j - 1.5), 46 + 5 * math.sin(2 * i + j))
            if (i % 3 == 1) and j in (1, 2):
                continue
            w.plate(p, W.unit(d + f * 0.2 * math.sin(i * j)), f, (29, 9, 23), A if (i + j) % 3 else W.BLUE)
        if i % 3 == 1:
            p, d, f, s = at_(t, 0, 26)
            v = -f if i % 2 else f
            w.part = "statue"
            w.plate(p + d * 34, v, d, (56, 32, 42), (W.BLUE, C)[i % 2])
            w.plate(p + d * 71, v, d, (29, 30, 29), (W.BLUE, C)[i % 2])
            w.part = "hat_"
            w.plate(p + d * 90, d, s, (26, 8, 46), B)
        w.part = "tub"
    for t in (0.42, 1.06):
        p, d, f, s = at_(t, 0, 0)
        for j in range(-1, 2):
            for h in range(2):
                w.plate(p + d * (20 + 36 * h) + s * 47 * j, f, s, (34, 11, 44), W.BLUE if h else B)
    p, d, f, s = at_(0.4, 0, 0)
    w.part = "tap"
    for e in (-1, 1):
        for h in range(3):
            w.plate(p + d * (16 + 32 * h) + s * 22 * e, f, d, (12, 12, 30), C)
        w.plate(p + d * 104 + s * 22 * e + f * 16, d, f, (12, 12, 44), C)
        w.plate(p + d * 90 + s * 22 * e + f * 38, f, d, (12, 12, 17), C)


def blocks(w):
    """with only names on"""
    for k in range(26):
        t = -1.8 + 0.139 * k
        for e in (-1, 1):
            if (k + (e > 0)) % 2:
                continue
            p, d, f, s = at_(t, 168 * e, 0)
            w.part = "block"
            w.plate(p + d * 9, d, f, (78, 17, 78), W.BLUE)
            for g in (-1, 1):
                w.plate(p + d * 49 + f * 25 * g, f, d, (54, 15, 58), C if k % 3 else B)
            w.plate(p + d * 86, d, f, (68, 13, 68), W.BLUE)
            w.part = "name"
            for i in range(4):
                w.plate(p - s * e * 34 + d * 52 + f * (9 * i - 13), s, d, (6, 6, 14), A)


def rest(w):
    for k in range(27):
        t = -1.85 + 0.139 * k
        for e in (-1, 1):
            p, d, f, s = at_(t, 292 * e, 0)
            hs(w, p, d, -s * e, (B, C, B, A)[(k + e) % 4], (C, B, W.BLUE)[k % 3], 2 + (k * 2 + e) % 3, 1.02, C if k % 4 else W.BLUE)

    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return abs(z) < 350 and -2.0 < t < 2.0

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        w.part = "tree"
        for h, r in ((0, 24), (1, 30), (2, 17)):
            hoop(w, c + d * (36 + 21 * h), d, f, r, 8, 23, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
        w.plate(c + d * 13, f, d, (10, 10, 26), C)
    spread(w, 90, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z) < 108:
            return ("street", B if (i + 2 * h) % 5 else W.BLUE, False, 0)
        if abs(z) < 230:
            return ("pave", W.BLUE if (i + h) % 2 else C, (i + h) % 6 == 0, 0)
        return ("land", (A, B, A, W.BLUE)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if lat > 0.9 or lat < -0.9 else ((C if int(q * 12 / math.pi) % 2 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    walkers(w)
    heads(w)
    bath(w)
    blocks(w)
    rest(w)
    core(w)
    air.fill(w, "trumpet", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "torch", "hat_", "statue", "name", "tap", "suds", "table_", "tub", "block", "window", "door", "house", "roof", "tree", "street", "pave", "land", "core", "core")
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
    "whole": look(S * 860 + UP * 760, UP * 320, 104, UP),
    "street": look(at_(-1.25, 0, 150)[0], at_(-0.4, 0, 70)[0], 106, at_(-0.8)[1]),
    "bath": look(at_(0.28, -20, 190)[0], at_(0.8, 0, 50)[0], 106, at_(0.5)[1]),
    "lamp": look(at_(0.86, -40, 160)[0], at_(1.3, 50, 210)[0], 106, at_(1.1)[1]),
    "low": look(at_(-0.62, 10, 60)[0], at_(0.0, 0, 90)[0], 106, at_(-0.3)[1]),
    "blocks": look(at_(-1.0, 105, 120)[0], at_(-0.3, 175, 70)[0], 106, at_(-0.6)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Zellige", "cytoplasm": ("Midnight", "even"), "sky": "Hewasageneral"}
FLORA = [
    {"species": "BleedingHeart", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Egret", "Charge", 4), ("Argyroneta", "Mass", 4), ("Mudskipper", "Space", 4), ("Shoebill", "Time", 4), ("Otter", "Mass", 2))]
HIVES = []
