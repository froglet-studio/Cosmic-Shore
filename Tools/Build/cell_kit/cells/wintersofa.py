"""winter has fallen asleep on the sofa and will not get up
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wintersofa"
SEED = 4787
NAME = "It Is Nearly June"
DESCRIPTION = "Winter has gone to sleep on the sofa and it is nearly June. Spring is in the hall with its bags. They have tried the hoover. They have tried saying its name. All the lambs have been told to wait in the van. If you lift up an arm it goes flop and there is a small blizzard."
ORIGIN = {
    "maker": "winter, which only sat down for a minute",
    "today": "a sofa, and a rug over its knees",
    "needs": "five more minutes",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)


def P(x, y, z):
    return UP * (R + 14 + z) + F * x + S * y


def sofa(w):
    for j in range(-6, 7):
        y = 49 * j
        for i in range(3):
            w.part = "sofa"
            w.plate(P(-52 + 49 * i, y, 74), UP, F, (47, 42, 47), C if (i + j) % 5 else W.BLUE)
        for h in range(2):
            w.plate(P(76, y, 6 + 41 * h), F, UP, (47, 15, 40), C if (h + j) % 4 else W.BLUE)
        for h in range(5):
            w.plate(P(-102, y, 30 + 46 * h), F, UP, (47, 38, 45), C if (h * 2 + j) % 5 else W.BLUE)
        if j % 2 == 0:                                            # icicles
            w.part = "icicle"
            w.plate(P(86, y + 10, 30), F, UP, (11, 11, 62 + 18 * math.sin(j)), W.BLUE)
    for e in (-1, 1):
        for i in range(4):
            for h in range(3):
                w.part = "sofa"
                w.plate(P(-80 + 49 * i, 348 * e, 28 + 46 * h), S, UP, (47, 44, 45), C if (h + i) % 4 else W.BLUE)


def winter(w):
    """as big as it ever was"""
    m = 13
    for i in range(m):                                            # it goes up and down
        y = 196 - 36 * i
        q = (i + 0.5) / m
        r = 58 + 40 * math.sin(math.pi * min(1, q * 1.25)) ** 0.8 - 16 * q
        w.part = "winter"
        hoop(w, P(2, y, 104 + r), S, UP, r, max(8, round(math.tau * r / 42)), 35, 15, ((A, A, W.BLUE), (A,), (W.BLUE, A))[i % 3], tilt=0)
    for i in range(6):                                            # a rug over its knees
        for j in range(7):
            a = -1.25 + 2.5 * (j + 0.5) / 7
            y = -80 - 38 * i
            r = 104 - 3 * i
            c = P(2, y, 88 + 0.94 * r)
            o = UP * math.cos(a) + F * math.sin(a)
            w.part = "rug"
            w.plate(c + o * (r + 11), o, S, (2.5 / 7 * r * 1.05, 9, 36), (B, C)[(i + j) % 2] if (i * j) % 5 else W.BLUE)
    for e in (-1, 1):                                             # feet over the end
        w.part = "boot"
        for h in range(3):
            w.plate(P(8 + 34 * e, -330 - 4 * h, 176 + 34 * h), S, UP, (44, 40, 33), B)
    c = P(6, 268, 212)
    orb(w, c, W.unit(UP - S * 0.12), W.unit(F + UP * 0.55), 78, ((A,), (A, W.BLUE)), "winter", 7, 38)
    g = W.unit(F + UP * 0.55)
    x = S
    v = W.unit(np.cross(S, g))
    v = v if v @ UP > 0 else -v
    for e in (-1, 1):                                             # eyes shut
        for k in (-1, 0, 1):
            w.part = "eye"
            w.plate(c + g * 82 + x * (30 * e + 11 * k) - v * (4 - 5 * abs(k)) + v * 8, g, W.unit(x + v * 0.4 * k), (7, 11, 13), B)
        w.plate(c + g * 78 + x * 31 * e + v * 34, g, x, (15, 13, 36), W.BLUE)
    w.part = "eye"
    hoop(w, c + g * 80 - v * 32, g, v, 13, 7, 11, 10, (B,), tilt=0)
    for k in range(18):                                           # a beard of it
        a = 2.4 * k
        r = 13 * math.sqrt(k)
        w.part = "beard"
        w.plate(c + g * (70 - 0.6 * r) - v * (54 + 0.8 * r) + x * r * math.cos(a), W.unit(g - v * 0.5), W.unit(-v + x * 0.3 * math.cos(a)), (17, 10, 36), W.BLUE)
    for k in range(5):                                            # it goes: snore
        q = c + g * (100 + 38 * k) + UP * (26 + 40 * k) + x * 18 * math.sin(k)
        s1 = 13 + 5 * k
        for (a1, b1, vx) in ((0, 1, 0), (0, -1, 0), (0, 0, 1)):
            w.part = "snore"
            w.plate(q + UP * s1 * b1, g, S if not vx else W.unit(UP + S), (8, 8, s1 * (1.7 if not vx else 2.2)), W.BLUE)
    p = P(84, 118, 196)                                           # if you lift up an arm
    for k in range(5):
        w.part = "arm"
        hoop(w, p + F * (14 + 5 * k) - UP * (14 + 37 * k), UP, F, 27 - 2 * k, 7, 36, 12, (A, A, W.BLUE), tilt=0.1)
    for k in range(4):
        w.part = "arm"
        w.plate(p + F * 38 - UP * 214 + S * 14 * (k - 1.5), F, UP, (12, 14, 34), A)
    for k in range(60):                                           # there is a small blizzard
        a = 2.39996 * k
        r = 24 + 13 * math.sqrt(k)
        w.part = "flake"
        w.plate(P(150 + r * math.cos(a), 118 + r * math.sin(a), 16 + (37 * k) % 170), W.unit(UP + F * math.sin(k)), W.unit(F * math.cos(a) + S * math.sin(a)), (13, 6, 13), W.BLUE)


def hall(w):
    """spring, with its bags"""
    c, d, f, s = at_(0.92, -60, 0)
    g = W.unit(-f)
    x = np.cross(d, g)
    for h in range(5):
        r = (74, 62, 49, 37, 27)[h]
        w.part = "spring"
        hoop(w, c + d * (22 + 40 * h), d, g, r, max(7, round(math.tau * r / 38)), 40, 12, ((B, B, C), (B,))[h % 2], tilt=0.28)
    q = c + d * 244
    orb(w, q, d, g, 34, ((C,), (C, W.BLUE)), "spring", 5, 28)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(q + g * 38 + x * 12 * e + d * 4, g, d, (11, 9, 15), B)
        for i in range(3):
            v = W.unit(x * e - d * 0.8)
            w.part = "spring"
            w.plate(c + d * 196 + x * 32 * e + v * (16 + 32 * i), W.unit(np.cross(v, g)), v, (17, 15, 31), B)
        for i in (-1, 0, 1):
            for m in range(2):
                w.part = "bag"
                w.plate(c + x * 104 * e + g * 34 * i + d * (22 + 38 * m), x, d, (33, 38, 37), (C, B)[(i + m) % 2])
    for k in range(9):                                            # flowers in its hair
        a = math.tau * k / 9
        w.part = "bloom"
        w.plate(q + d * 30 + (g * math.cos(a) + x * math.sin(a)) * 27, W.unit(d + (g * math.cos(a) + x * math.sin(a)) * 0.7), g, (18, 9, 18), (C, W.BLUE, B)[k % 3])
    c, d, f, s = at_(1.42, 60, 0)                                 # the van, with lambs in
    for i in range(4):
        for h in range(3):
            for e in (-1, 1):
                w.part = "van"
                w.plate(c + s * 45 * (i - 1.5) + f * 50 * e + d * (36 + 40 * h), f, d, (44, 11, 39), W.BLUE if h == 1 and i < 3 else A)
        w.plate(c + s * 45 * (i - 1.5) + d * 142, d, s, (104, 11, 44), A if i % 2 else W.BLUE)
    for e in (-1, 1):
        w.plate(c + s * 94 * e + d * 76, s, d, (92, 11, 118), A)
        for i in (-1, 1):
            w.part = "wheel"
            hoop(w, c + s * 58 * e + f * 60 * i + d * 20, f, d, 19, 8, 13, 11, (B, C), tilt=0)
    for k in range(6):
        w.part = "lamb"
        q = c + s * 28 * (k - 2.5) - f * 60 + d * 78
        w.plate(q, f, d, (20, 14, 22), W.BLUE)
        w.plate(q - f * 10 - d * 2, f, d, (11, 10, 14), B)
    c, d, f, s = at_(0.50, 196, 0)                                # they have tried the hoover
    w.part = "folk"
    person(w, c, d, W.unit(-f), C, A, (1.0, 0.8), 1.5)
    w.part = "bag"
    for h in range(4):
        w.plate(c - f * 42 + s * 14 + d * (24 + 36 * h) + f * 9 * h, W.unit(f + d * 0.2), d, (30 - 5 * h, 24 - 4 * h, 35), B)
    w.plate(c - f * 76 + s * 14 + d * 10, d, s, (30, 16, 62), B)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return d @ UP > 0.66 or 0 < t < 1.62 and abs(y) < 210

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        warm = d @ F > 0.35
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (C, B, A)[k // 3 % 3], W.BLUE if not warm else (B, C, B)[k // 3 % 3], 1 + k % 2, 0.95, C)
        else:
            for h, r in ((0, 30), (1, 23), (2, 14)):
                w.part = "tree"
                hoop(w, c + d * (36 + 28 * h), d, f, r, 7 - h, 30, 10, (B, B, C) if warm else (W.BLUE, A), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
    spread(w, 178, clear, put)

    def paint(d, i, h):
        if d @ F > 0.42 + 0.06 * math.sin(7 * (d @ S)):
            return ("grass", B if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("snow", A if (i + 2 * h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(math.sin(3 * q)) < 0.3 else ((A if math.cos(q) < 0.3 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    winter(w)
    hall(w)
    sofa(w)
    rest(w)
    core(w)
    air.fill(w, "snowman", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="pillow")
    land.first(w, "eye", "snore", "beard", "flake", "bloom", "lamb", "folk", "bag", "wheel", "icicle", "arm", "boot", "rug", "winter", "spring", "van", "sofa", "window", "door", "house", "roof", "tree", "grass", "snow", "land", "core", "core")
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
    "whole": look(F * 920 + UP * 860 + S * 260, UP * 580, 106, UP),
    "asleep": look(P(480, 40, 300), P(0, 20, 170), 106, UP),
    "arm": look(P(260, 260, 70), P(70, 100, 130), 108, UP),
    "along": look(P(120, 470, 360), P(-10, 60, 190), 106, UP),
    "spring": look(at_(0.34, 110, 260)[0], at_(1.0, -40, 110)[0], 106, at_(0.7)[1]),
    "van": look(at_(1.95, -90, 230)[0], at_(1.2, 0, 110)[0], 106, at_(1.6)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Onlyforaminute", "cytoplasm": ("Pinewood", "layers"), "sky": "Pleats"}
FLORA = [
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Spruce", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.43},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("Megaloceros", "Mass", 2), ("Saiga", "Charge", 4), ("Siskin", "Time", 4), ("Waxwing", "Space", 3))]
HIVES = []
