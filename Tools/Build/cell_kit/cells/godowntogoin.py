"""A pyramid made of nothing but glass, in the middle of the courtyard of a very old palace, with the way in underneath it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "godowntogoin"
SEED = 4421
NAME = "Everybody Said That It Would Look Silly"
DESCRIPTION = "They wanted a front door, and the palace already had nine hundred windows and no way in. So somebody put a pyramid in the yard, made of glass, and everybody was very cross for about ten years. You go in at the top and down a stair that winds round nothing, and all the pictures are under your feet. There is another pyramid down there. It is upside down."
ORIGIN = {
    "maker": "an architect they said nasty things about",
    "today": "six hundred panes of glass and an empty yard",
    "needs": "about ten years",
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


YARD = 196.0                                                       # the yard is the lid of something
BIG = 142.0                                                        # half of the pyramid
WALL = 344.0


def rise(d):
    return table(d, 470, 1.0)


def pyramid(w, c, half, high, n, hue, pane):
    """c is the middle of the square end. high can go down"""
    top = c + UP * high
    for q in range(4):
        v = (F, S, -F, -S)[q]
        t = np.cross(UP, v)
        P = lambda a, b: c + (v * half + t * half * a) * (1 - b) + UP * high * b
        e = W.unit(np.cross(P(1, 0) - P(-1, 0), top - P(0, 0)))
        e = e if e @ v > 0 else -e
        w.part = "strut"
        for i in range(n):                                        # one lot this way and one lot that way
            for m in range(n - i):
                a0 = -1 + 2 * (i + m) / n
                for g in (-1, 1):
                    def spot2(h):
                        b = h / n
                        x = g * (-1 + 2 * i / n) * 1.0
                        full = x + g * b * 1.0
                        return c + v * half * (1 - b) + t * half * full + UP * high * b
                    p, r = spot2(m), spot2(m + 0.94)
                    stick(w, p + e * 2 * g, r + e * 2 * g, 5, 5, hue)
        w.part = "glass"
        for h in range(n):
            b = (h + 0.45) / n
            cells = n - h
            for m in range(cells):
                if (h * 3 + m + q) % 3 == 0:
                    continue
                x = (2 * (m + 0.5) / cells - 1) * (1 - b)
                w.plate(c + v * half * (1 - b) + t * half * x + UP * high * b - e * 7, e, t, (half / n * 0.72, 3, half / n * 0.9), pane)
        w.part = "edge"
        for m in range(5):
            p, r = P(1, m / 5), P(1, (m + 0.95) / 5)
            stick(w, p, r, 9, 9, hue)
        stick(w, P(-1, 0), P(-0.02, 0), 9, 9, hue)
        stick(w, P(0.02, 0), P(1, 0), 9, 9, hue)


def glass_(w):
    pyramid(w, G(0, YARD + 8, 0), BIG, 206, 8, A, W.BLUE)
    pyramid(w, G(238, YARD - 10, 0), 66, -118, 5, C, W.BLUE)
    w.part = "stone_"                                             # and the smallest one there is
    for h in range(3):
        w.plate(G(238, 10 + 16 * h, 0), UP, F, (46 - 15 * h, 14, 46 - 15 * h), C)
    for g in (-1, 1):                                             # and it has got children
        for x in (1,):
            pyramid(w, G(-20, YARD + 6, 214 * g), 34, 48, 3, A, W.BLUE)


def stair(w):
    w.part = "step"
    n = 44
    for k in range(n):
        q = 0.6 + 1.75 * math.tau * k / n
        v = F * math.cos(q) + S * math.sin(q)
        y = 8 + (YARD - 12) * k / n
        w.plate(G(0, y, 0) + v * 60, UP, v, (math.tau * 60 * 1.75 / n * 1.0, 6, 44), C if k % 2 else W.BLUE)
        w.part = "rail"
        for r in (36, 84):
            w.plate(G(0, y + 23, 0) + v * r, v, UP, (4, 4, 34), A if r > 40 else W.BLUE)
        w.part = "step"
        if k % 6 == 3:
            person(w, G(0, y + 4, 0) + v * 62, UP, np.cross(UP, v) * (-1) ** (k // 6), (B, A, C)[k // 6 % 3], W.BLUE, (0.4, 1.4), 0.62)
            w.part = "step"
    w.part = "post"                                               # it goes round this, and it is a lift
    for h in range(4):
        hoop(w, G(0, 26 + 46 * h, 0), UP, F, 20, 9, 42, 5, (B, W.BLUE) if h == 2 else (W.BLUE,))


def yard(w):
    w.part = "yard"
    N = 13
    for i in range(N):
        for j in range(N):
            x, z = WALL * (2 * (i + 0.5) / N - 1), WALL * (2 * (j + 0.5) / N - 1)
            if max(abs(x), abs(z)) < BIG - 6 or max(abs(x - 238), abs(z)) < 70:
                continue
            if abs(z) > 226 and abs(x) < 140 or abs(abs(z) - 214) < 34 and abs(x + 20) < 34:
                w.part = "pool"                                   # water, up to the edge
                w.plate(G(x, YARD - 1, z), UP, F, (51, 7, 51), A)
                w.part = "yard"
                continue
            w.plate(G(x, YARD - 1, z), UP, F, (50, 9, 50), W.BLUE if (i + j) % 2 else C)
    w.part = "column"
    for g in (-1, 1):
        for e in (-1, 1):
            for x in (166, 300):
                for h in range(4):
                    hoop(w, G(x * g, 25 + 46 * h, 176 * e), UP, F, 13, 8, 44, 6, (C,) if h % 2 else (W.BLUE,), off=0.5 * (h % 2))


def pictures(w):
    """this is what it is all for"""
    n = 0
    for q in range(3):
        v = (S, -F, -S)[q]
        t = np.cross(UP, v)
        for k in range(6):
            n += 1
            c = G(0, 98, 0) + v * (WALL - 18) + t * 104 * (k - 2.5)
            tall, wide = (112, 76) if n % 3 else (74, 92)
            if n == 9:                                            # yes. it is quite small
                tall, wide = 40, 30
            w.part = "frame"
            for g in (-1, 1):
                w.plate(c + t * g * wide / 2, -v, UP, (9, 11, tall + 9), C)
                w.plate(c + UP * g * tall / 2, -v, t, (9, 11, wide - 9), C)
            w.part = "paint"
            hue = (A, B, W.BLUE)[n % 3]
            w.plate(c + v * 3 + UP * tall * 0.23, -v, t, (tall * 0.46, 4, wide - 9), hue)
            w.plate(c + v * 3 - UP * tall * 0.23, -v, t, (tall * 0.46, 4, wide - 9), (B, C, A)[n % 3])
            if n % 2:
                w.plate(c - v * 1 + UP * tall * 0.05, -v, UP, (wide * 0.26, 4, tall * 0.62), (C, W.BLUE, B)[n % 3])
            else:
                hoop(w, c - v * 2 + UP * tall * 0.16, -v, UP, wide * 0.17, 8, 5, 4, (C, W.BLUE)[n // 2 % 2:][:1])
            for m in range(6 if n == 9 else 1):                   # nearly everybody has come for this one
                person(w, G(0, 4, 0) + v * (WALL - 78 - 26 * (m // 3)) + t * (104 * (k - 2.5) + 28 * (m % 3 - 1) * (n == 9)), UP, v, (A, B, C)[(n + m) % 3], (W.BLUE, C)[m % 2], ((0.4, 0.4), (0.4, 2.3))[m % 2], 0.68)
    w.part = "wall_"
    for q in range(3):
        v = (S, -F, -S)[q]
        t = np.cross(UP, v)
        for i in range(12):
            for h in range(4):
                w.plate(G(0, 24 + 47 * h, 0) + v * (WALL - 2) + t * 57 * (i - 5.5), v, UP, (54, 10, 44), B if (i + h) % 4 else W.BLUE)


def palace(w):
    y0 = YARD + 6
    for q in range(3):
        v = (S, -F, -S)[q]
        t = np.cross(UP, v)
        for k in range(11):
            x = 60 * (k - 5)
            c = G(0, y0, 0) + v * (WALL - 26) + t * x
            for h in range(3):
                w.part = "pane"
                w.plate(c + UP * (30 + 54 * h) + v * 6, -v, UP, (27, 5, 37 if h < 2 else 25), A if h != 1 else W.BLUE)
                w.part = "pier"
                w.plate(c + t * 30 + UP * (29 + 54 * h), -v, UP, (28, 14, 50), C if h % 2 == 0 else W.BLUE)
                w.part = "band"
                w.plate(c + UP * (56 + 54 * h) - v * 3, UP, t, (22, 6, 57), C)
            w.part = "slate"
            for h in range(2):
                w.plate(c + UP * (176 + 32 * h) + v * (8 + 16 * h), W.unit(-v + UP * (0.45 + 0.3 * h)), t, (35, 9, 57), B if (k + h) % 5 else W.BLUE)
            w.plate(c + UP * 190 + v * 52, W.unit(v + UP * 0.4), t, (64, 9, 57), B)
            w.part = "back"
            for h in range(3):
                w.plate(c + UP * (28 + 54 * h) + v * 56, v, UP, (56, 9, 50), W.BLUE if (k + h) % 2 else C)
            if k % 3 == 1:
                w.part = "chimney"
                w.plate(c + UP * 234 + v * 30, v, UP, (22, 14, 40), C)
    for e in (-1, 1):
        c = G(-WALL + 10, y0, (WALL - 10) * e)
        w.part = "dome"
        for h in range(4):
            hoop(w, c + UP * (196 + 31 * h), UP, F, 57 - 5 * h * h, 10, 33, 8, (B, C) if h == 0 else (B,), tilt=0.12 + 0.2 * h, off=0.5 * (h % 2))
        stick(w, c + UP * 306, c + UP * 346, 6, 6, C)
    n = 0
    for k in range(26):                                           # one hand up, so that it looks as if they are holding it
        q = 2.4 * k
        c = G(214 * math.cos(q), y0, 196 * math.sin(q) + 20)
        if max(abs(c @ F), abs(c @ S)) < BIG + 16 or max(abs((c @ F) - 238), abs(c @ S)) < 76:
            continue
        n += 1
        person(w, c, UP, W.unit(-c + UP * (c @ UP)), (A, B, C)[n % 3], (C, W.BLUE)[n % 2], (0.4, 2.0) if n % 2 else (0.4, 0.4), 0.70)


def city(w):
    w.part = "floor"
    for i in range(12):
        for j in range(12):
            x, z = 57 * (i - 5.5), 57 * (j - 5.5)
            w.plate(G(x, 0, z), UP, F, (54, 6, 54), B if (i + j) % 2 else W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.30

    def put(k, d, x, z):
        f = turned(d, UP)
        home(w, d, f, (W.BLUE, C, A)[k % 3], (B, B, C)[k % 3], 1.1, 2 + k % 3, (C, A, C)[k % 3])
    spread(w, 112, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.30:
            return ("land", B if (i + h) % 4 else W.BLUE, False, 0) if max(abs(v) for v in flat(d)) > WALL + 20 else None
        return ("land", C if d @ F > 0 else A, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    glass_(w)
    stair(w)
    pictures(w)
    palace(w)
    yard(w)
    city(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    glass_(w)
    stair(w)
    pictures(w)
    palace(w)
    yard(w)
    city(w)
    core(w)
    air.fill(w, "drop", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="page")
    land.first(w, "hat", "arm", "man", "edge", "strut", "glass", "stone_", "rail", "step", "post", "paint", "frame", "pane", "pier", "band", "chimney", "dome", "slate", "back", "pool", "yard", "column", "wall_", "floor", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 960 + S * 260 + UP * 1010, UP * 660, 104, UP),
    "yard": look(G(330, YARD + 110, 170), G(-60, YARD + 70, 0), 104, UP),
    "up": look(G(26, 60, 118), G(0, YARD + 160, 0), 104, UP),
    "hall": look(G(420, 110, 60), G(-60, 100, 0), 104, UP),
    "tip": look(G(150, 70, -130), G(238, 100, 0), 104, UP),
    "far": look(-F * 800 - S * 760 + UP * 960, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Zellige", "cytoplasm": ("Fourlegsatdawn", "even"), "sky": "Beingreasonable"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Snakefly", "Time", 4), ("Merops", "Charge", 4), ("Tapejara", "Space", 2), ("Spoonwing", "Mass", 4), ("Macroglossum", "Mass", 4))]
HIVES = []
