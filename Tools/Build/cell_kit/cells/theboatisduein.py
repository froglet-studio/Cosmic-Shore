"""A small island with fifteen people living on it and a hundred and twenty cats, who are all on the quay, because the boat is due in.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theboatisduein"
SEED = 4386
NAME = "They Know What Time the Boat Is"
DESCRIPTION = "They were brought here to look after the silk, because of the mice. The silk has gone, and most of the people went with it, and the cats said that they would stay. Nobody rings a bell. At ten to four they all come down off the roofs and sit in rows, looking at the sea."
ORIGIN = {
    "maker": "some mice, a hundred years ago",
    "today": "a hundred and twenty cats and fifteen people",
    "needs": "ten to four",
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


def shore(a):
    """how far the island goes, that way, as an angle from the top"""
    return 0.98 + 0.13 * math.sin(3 * a + 0.6) + 0.07 * math.sin(5 * a)


def out(d):
    return math.acos(max(-1.0, min(1.0, d @ UP))) - shore(math.atan2(d @ S, d @ F))


def rise(d):
    k = out(d)
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    if k > 0:
        return R + 4
    flat_ = table(d, 250, 0.70)
    hill = 60 * math.exp(-((d @ F + 0.42) / 0.20) ** 2 - ((d @ S + 0.1) / 0.45) ** 2)
    return max(R + 20, flat_) + hill


def cat(w, c, u, f, K, k, how):
    """sitting, or walking with its tail up"""
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    hue, other = ((C, W.BLUE), (W.BLUE, C), (B, W.BLUE), (C, B), (W.BLUE, B))[k % 5]
    P = lambda a, y, b=0.0: c + (f * a + u * y + s * b) * K
    w.part = "cat"
    if how == 0:
        w.plate(P(-3, 17), W.unit(f + u * 0.35), W.unit(u - f * 0.35), (20 * K, 17 * K, 31 * K), hue)
        w.plate(P(-9, 9), u, f, (27 * K, 17 * K, 24 * K), other)
        h = P(6, 41)
        w.part = "paw"
        for g in (-1, 1):
            w.plate(P(8, 11, 5 * g), f, u, (6 * K, 6 * K, 21 * K), hue)
        w.part = "tail"
        w.plate(P(-16, 4, 13), u, W.unit(f * 0.6 + s * 0.5), (6 * K, 6 * K, 28 * K), hue)
    else:
        for m in (-1, 1):
            w.plate(P(9 * m, 21), u, f, (15 * K, 16 * K, 17.5 * K), hue if m > 0 else other)
        w.part = "paw"
        for m in (-1, 1):
            for g in (-1, 1):
                w.plate(P(13 * m + 3 * g, 8, 5 * g), f, u, (5.5 * K, 5.5 * K, 15 * K), hue)
        h = P(25, 33)
        w.part = "tail"
        w.plate(P(-20, 38), f, W.unit(u - f * 0.15), (5.5 * K, 5.5 * K, 31 * K), hue)
        w.plate(P(-19, 56), W.unit(u + f), W.unit(f - u * 0.6), (5.5 * K, 5.5 * K, 12 * K), other)
    w.part = "face"
    w.plate(h, f, s, (19 * K, 17 * K, 22 * K), hue)
    w.plate(h + (f * 9 - u * 5) * K, f, s, (8 * K, 5 * K, 11 * K), other)
    w.part = "ear"
    for g in (-1, 1):
        w.plate(h + (u * 13 + s * 7 * g) * K, f, W.unit(u + s * 0.3 * g), (9 * K, 4.5 * K, 11 * K), hue)


def huge(w):
    # she was here first
    c = G(0, 6, 0)
    f = S
    P = lambda a, y, b=0.0: c + S * a + UP * y + F * b
    w.part = "body"
    for h, (y, a, r) in enumerate(((22, -28, 84), (58, -22, 82), (94, -13, 74), (130, -2, 63), (164, 8, 50), (194, 16, 39))):
        hoop(w, P(a, y), UP, S, r, 15, 34, 9, (C, C, W.BLUE) if h % 2 else (C,), off=0.5 * (h % 2), tilt=(0, 0.1, 0.25, 0.3, 0.3, 0.2)[h])
    w.part = "leg"
    for g in (-1, 1):
        for h in range(4):
            hoop(w, P(58 - 3 * h, 22 + 31 * h, 27 * g), UP, S, 18, 8, 30, 7, (C, W.BLUE) if h == 2 else (C,), off=0.5 * (h % 2))
        w.part = "paw"
        w.plate(P(74, 13, 27 * g), UP, S, (38, 24, 42), W.BLUE)
        w.part = "leg"
    w.part = "head"
    for a, r in ((-4, 42), (22, 53), (49, 50), (71, 34)):
        hoop(w, P(a, 254), S, UP, r, 13, 29, 9, (C, C, W.BLUE) if a == 22 else (C,), tilt=(-0.5, -0.1, 0.4, 1.0)[(a > 0) + (a > 30) + (a > 60)], flat=1.12)
    w.part = "whisker"
    for g in (-1, 1):
        for m in range(3):
            v = W.unit(F * g + UP * 0.22 * (m - 1) + S * 0.15)
            w.plate(P(82, 236) + v * 62, W.unit(np.cross(v, S)), v, (3.5, 3.5, 74), W.BLUE)
    w.part = "eye"
    for g in (-1, 1):
        w.plate(P(79, 268, 21 * g), S, W.unit(F * g + UP * 0.3), (21, 7, 27), W.BLUE)
        w.plate(P(84, 268, 21 * g), S, UP, (8, 6, 23), A)
    w.part = "nose"
    w.plate(P(90, 248), S, F, (10, 9, 16), B)
    for g in (-1, 1):
        w.plate(P(87, 235, 8 * g), S, W.unit(F * g - UP * 0.5), (5, 7, 19), B)
    w.part = "ears"
    for g in (-1, 1):
        for m in range(3):
            w.plate(P(18, 306 + 17 * m, (33 + 4 * m) * g), S, F, (16, 10, 42 - 13 * m), C if m < 2 else B)
    w.part = "tails"
    for m in range(13):
        q = -2.5 + 0.21 * m
        w.plate(P(-28 + 118 * math.cos(q) * 0.96, 17, 118 * math.sin(q + 0.0) * -1), UP, W.unit(S * math.sin(q) + F * math.cos(q)), (28, 26, 27), W.BLUE if m % 4 == 3 else C)


def cats(w):
    n = 0
    for h in range(5):                                            # sitting in rows, and looking at the sea
        for i in range(13 + 2 * h):
            a = math.pi / 2 + (i - 6 - h) * 0.105
            t = 0.80 - 0.105 * h
            if h == 4 and abs(i - 10) < 2:
                continue
            d = W.unit(UP * math.cos(t) + (F * math.cos(a) + S * math.sin(a)) * math.sin(t))
            n += 1
            cat(w, d * (rise(d) + 9), d, W.unit(S + F * 0.1 * math.sin(3 * n)), 0.86, n, 0)
    for k in range(30):                                           # and coming
        a = 2.6 + 4.2 * k / 30
        t = 0.60 + 0.24 * math.sin(2.3 * k)
        d = W.unit(UP * math.cos(t) + (F * math.cos(a) + S * math.sin(a)) * math.sin(t))
        n += 1
        cat(w, d * (rise(d) + 9), d, turned(d, S), 0.95, n, 1)


def village(w):
    def clear(d, x, z):
        return out(d) > -0.10 or d @ UP > math.cos(0.42) or d @ S > 0.22

    def put(k, d, x, z):
        f = turned(d, S)
        home(w, d, f, (W.BLUE, B, A)[k % 3], (B, W.BLUE, B)[k % 3], 0.9, 1 + k % 2, C)
        cat(w, d * (rise(d) + 116 + 45 * (k % 2)), d, S, 0.80, 3 * k + 1, 0)
        if k % 2:
            person(w, d * (rise(d) + 5) + f * 62, d, f, A, C, (0.4, 1.4), 0.66)
    spread(w, 178, clear, put)


def boat(w):
    d = W.unit(UP * math.cos(1.42) + S * math.sin(1.42))
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (R + 24)
    P = lambda a, y, b=0.0: c + f * a + d * y + s * b
    w.part = "hull"
    for i in range(5):
        a = 42 * (i - 2)
        r = 42 * (1 - max(0, a / 118) ** 2)
        for g in (-1, 1):
            w.plate(P(a, 12, r * g), W.unit(s * g - d * 0.4 - f * 0.3 * (i > 3)), f, (46, 7, 43), B if i % 2 else W.BLUE)
    w.plate(P(-104, 14), f, s, (44, 7, 78), B)
    w.part = "deck"
    w.plate(P(-8, 22), d, f, (68, 6, 176), C)
    w.part = "cabin"
    for g in (-1, 1):
        w.plate(P(-48, 60, 26 * g), s, f, (68, 5, 62), W.BLUE)
        w.plate(P(-48 + 30 * g, 60), f, s, (68, 5, 50), W.BLUE)
    w.plate(P(-48, 98), d, f, (66, 6, 78), B)
    w.part = "funnel"
    hoop(w, P(-58, 124), d, f, 11, 7, 44, 5, (C,))
    person(w, P(34, 26), d, f, C, W.BLUE, (2.7, 2.7), 0.95)       # he has got a bucket
    w.part = "fish"
    for m in range(5):
        w.plate(P(56 + 7 * math.cos(2 * m), 124 + 6 * m, 9 * math.sin(2 * m)), s, W.unit(d + f * math.sin(3 * m)), (9, 4, 24), A)
    w.part = "wake"
    for m in range(6):
        for g in (-1, 1):
            e = W.unit(P(-140 - 44 * m, 0, g * (34 + 23 * m)))
            w.plate(e * (R + 16), W.unit(e + s * g * 0.3), W.unit(f - s * g * 0.45), (13, 6, 46), W.BLUE)
    for k in range(2, 7):                                          # and the quay
        for g in (-1, 1):
            e, _, _ = axes(24 * g, 360 + 33 * k)
            w.part = "plank"
            w.plate(e * (R + 32), e, F, (31, 7, 46), C)
        if k % 2:
            w.part = "post"
            for g in (-1, 1):
                e, _, _ = axes(57 * g, 360 + 33 * k)
                w.plate(e * (R + 28), F, e, (11, 11, 62), B)


def gulls(w):
    w.part = "gull"
    for k in range(20):
        d = W.unit(UP * math.cos(1.05 + 0.3 * math.sin(k)) + (S * math.cos(0.33 * (k - 10)) + F * math.sin(0.33 * (k - 10))) * math.sin(1.05 + 0.3 * math.sin(k)))
        c = d * (R + 190 + 60 * math.sin(2.2 * k))
        f = turned(d, F * math.cos(k) + S * math.sin(k))
        s = np.cross(d, f)
        w.plate(c, d, f, (8, 8, 28), W.BLUE)
        for g in (-1, 1):
            v = W.unit(s * g + d * 0.45)
            w.plate(c + v * 23, W.unit(np.cross(v, f)), v, (12, 3, 38), W.BLUE if k % 3 else A)


def sea(w):
    def paint(d, i, h):
        k = out(d)
        if k > 0 and d @ S > 0.25 and abs(d @ F) < 0.42:          # the sun is on this bit
            return ("water", C, (i + h) % 4 == 0 and d @ S < 0.6, 0)
        if d @ UP < -0.45:                                        # and it is very deep
            return ("water", B, (i + h) % 4 == 0, 0)
        if k > 0:
            return ("water", A if (i + 2 * h) % 6 else W.BLUE, (i + h) % 4 == 0 and k > 0.25, 0)
        if k > -0.13:
            return ("beach", C if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", B if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0 and d @ S < 0.3, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    huge(w)
    cats(w)
    village(w)
    boat(w)
    gulls(w)
    sea(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    huge(w)
    cats(w)
    village(w)
    boat(w)
    gulls(w)
    sea(w)
    core(w)
    air.fill(w, "sheep", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="parcel")
    land.first(w, "hat", "arm", "man", "whisker", "nose", "eye", "ears", "tails", "ear", "face", "paw", "tail", "cat", "leg", "head", "body", "fish", "funnel", "cabin", "gull", "post", "plank", "wake", "deck", "hull", "window", "house", "roof", "beach", "water", "land", "core", "core")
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
    "whole": look(F * 520 + S * 960 + UP * 860, UP * 520, 104, UP),
    "her": look(G(110, 210, 330), G(0, 190, 20), 104, UP),
    "rows": look(G(-60, 40, 460), G(10, 80, 100), 104, UP),
    "boat": look(W.unit(S - UP * 0.10 + F * 0.33) * (R + 190), W.unit(S + UP * 0.30) * (R + 60), 104, W.unit(S + UP * 0.2)),
    "back": look(G(-150, 330, -300), G(0, 170, 60), 104, UP),
    "far": look(-F * 860 - S * 640 + UP * 640, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Fishingvillage", "cytoplasm": ("Minnow", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Uca", "Space", 4), ("Thunnus", "Charge", 4), ("Chelmon", "Mass", 4), ("Haliclystus", "Time", 4), ("CombJelly", "Time", 4))]
HIVES = []
