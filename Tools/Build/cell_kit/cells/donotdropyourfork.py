"""A dinner table with eighteen people sitting round it, strapped in their chairs, hanging from a crane a very long way above a city.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "donotdropyourfork"
SEED = 4469
NAME = "The Soup Is Leaning"
DESCRIPTION = "The table is laid. There are candles, and there is a cook in the middle with a small stove, and nothing underneath anybody's feet. They have all got a belt on like in a car. The lift goes up first and then the starter. Everybody was very noisy until about the tenth floor, and then they all began to be extremely polite. The bread is going round. When the wind blows, the whole of the dinner turns slowly and looks at the river instead. Somebody has dropped a fork. They are all listening for it."
ORIGIN = {
    "maker": "eighteen people with belts on",
    "today": "a crane, a table and one small stove",
    "needs": "a very calm waiter",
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


def block(w, c, d, f, wide, deep, floors, hue, trim, glass=C):
    s = np.cross(d, f)
    nx, nz = max(2, round(wide / 46)), max(2, round(deep / 46))
    for h in range(floors):
        y = 28 + 56 * h
        for v, t, half, other, n in ((f, s, wide / 2, deep / 2, nx), (-f, s, wide / 2, deep / 2, nx), (s, f, deep / 2, wide / 2, nz), (-s, f, deep / 2, wide / 2, nz)):
            for k in range(n):
                x = 2 * half * ((k + 0.5) / n - 0.5)
                w.part = "wall"
                w.plate(c + v * other + t * x + d * y, v, d, (2 * half / n * 0.93, 9, 53), hue if (h + k) % 5 else W.BLUE)
                w.part = "pane"
                w.plate(c + v * (other + 7) + t * x + d * (y + 2), v, d, (20, 5, 32), glass if (h * 3 + k) % 4 else W.BLUE)
        if h == 0:
            w.part = "wall"
    w.part = "roof_"
    y = 56 * floors + 6
    for i in range(nx):
        for k in range(nz):
            w.plate(c + s * wide * ((i + 0.5) / nx - 0.5) + f * deep * ((k + 0.5) / nz - 0.5) + d * y, d, s, (deep / nz * 0.94, 9, wide / nx * 0.94), trim if (i + k) % 3 else W.BLUE)
    w.part = "edge"
    for v, t, half, other in ((f, s, wide / 2, deep / 2), (-f, s, wide / 2, deep / 2), (s, f, deep / 2, wide / 2), (-s, f, deep / 2, wide / 2)):
        w.plate(c + v * (other - 1) + d * (y + 14), v, t, (15, 7, 2 * half * 0.93), trim)
    return y


def rise(d):
    return table(d, 470, 1.0)


TY = 372.0                                                        # how high dinner is


def dinner(w):
    c = G(0, TY, 0)
    w.part = "board"                                              # the table goes all the way round the cook
    for g in (-1, 1):
        for m in range(6):
            w.plate(c + UP * 34 + S * 66 * g + F * 50 * (m - 2.5), UP, F, (46, 8, 48), C)
        for m in range(3):
            w.plate(c + UP * 34 + F * 172 * g + S * 58 * (m - 1), UP, S, (46, 8, 55), C)
    w.part = "deck"
    for m in range(6):
        w.plate(c + F * 50 * (m - 2.5), UP, S, (47, 9, 92), W.BLUE)
    w.part = "plate"
    seats = [(50 * (m - 2.5), 66 * g, S * g) for g in (-1, 1) for m in range(6)] + [(172 * g, 50 * (m - 1), F * g) for g in (-1, 1) for m in range(3)]
    for k, (x, z, v) in enumerate(seats):
        p = c + F * x + S * z
        t = np.cross(UP, v)
        w.part = "plate"
        hoop(w, p + UP * 42 + v * 8, UP, v, 9, 6, 9, 4, (W.BLUE,), tilt=0.3)
        w.part = "glass"
        w.plate(p + UP * 48 + t * 17, v, UP, (6, 6, 16), A)
        w.part = "seat"
        q = p + v * 62 - UP * 8
        w.plate(q + UP * 12, UP, v, (36, 8, 36), B)
        w.plate(q + UP * 45 + v * 21, v, UP, (38, 8, 78), B)
        for g in (-1, 1):
            stick(w, q + UP * 16 + t * 20 * g + v * 16, q + UP * 44 + t * 20 * g - v * 14, 6, 6, B)
        w.plate(q - UP * 34 - v * 20, UP, t, (15, 5, 40), W.BLUE)
        person(w, q + UP * 0 - v * 2, UP, -v, (A, C, W.BLUE, A)[k % 4], (C, W.BLUE, B)[k % 3], ((1.3, 1.3), (1.2, 2.2), (0.9, 1.6))[k % 3], 0.78)
        w.part = "seat"
        stick(w, p + UP * 6 + v * 26, q + UP * 6 - v * 14, 9, 7, W.BLUE)
    w.part = "cooker"
    w.plate(c + UP * 22 - F * 60, F, UP, (44, 38, 34), A)
    for g in (-1, 1):
        hoop(w, c + UP * 48 - F * 60 + S * 12 * g, UP, F, 9, 6, 15, 4, (B,))
    person(w, c + UP * 5 + F * 4, UP, -F, W.BLUE, W.BLUE, (1.3, 1.9), 0.86)
    person(w, c + UP * 5 + F * 92, UP, F, B, C, (0.6, 2.2), 0.86)
    w.part = "candle"
    for m in range(8):
        a = 2 * math.pi * (m + 0.5) / 8
        p = c + UP * 38 + F * 150 * math.cos(a) * 1.12 + S * 62 * math.sin(a)
        if abs(p @ F) > 145 or abs(p @ S) > 45:
            w.plate(p + UP * 13, F, UP, (5, 5, 20), W.BLUE)
            w.plate(p + UP * 28, F, UP, (6, 6, 8), C)


def tackle(w):
    c = G(0, TY, 0)
    w.part = "roof__"
    for g in (-1, 1):
        for m in range(8):
            w.plate(c + UP * 172 + S * 52 * g + F * 54 * (m - 3.5), W.unit(UP + S * g * 0.35), F, (106, 6, 51), B if m % 2 else W.BLUE)
    w.part = "post"
    for a in (-1, 1):
        for b in (-1, 1):
            for m in range(3):
                w.plate(c + F * 146 * a + S * 40 * b + UP * (28 + 48 * m), F, UP, (8, 8, 46), W.BLUE)
    w.part = "wire"
    h = c + UP * 312
    for a in (-1, 1):
        for b in (-1, 1):
            p = c + F * 150 * a + S * 60 * b + UP * 182
            for m in range(4):
                stick(w, p + (h - p) * (m + 0.03) / 4, p + (h - p) * (m + 0.96) / 4, 6, 6, C)
    w.part = "hook"
    w.plate(h + UP * 10, F, UP, (26, 26, 30), C)
    for m in range(3):
        w.plate(h + UP * (42 + 30 * m), F, UP, (9, 9, 28), W.BLUE)


def crane(w):
    foot = G(-360, 0, 250)
    top = G(0, TY + 430, 0)
    v = W.unit(top - foot)
    L = float(np.linalg.norm(top - foot))
    s = W.unit(np.cross(UP, v))
    n = np.cross(s, v)
    w.part = "jib"
    N = 17
    for m in range(N):
        a, b = m / N, (m + 1) / N
        r0, r1 = 24 - 13 * a, 24 - 13 * b
        for g in (-1, 1):
            for e in (-1, 1):
                p, q = foot + v * L * a + (s * g + n * e) * r0, foot + v * L * b + (s * g + n * e) * r1
                stick(w, p + (q - p) * 0.02, p + (q - p) * 0.97, 7, 7, C)
            stick(w, foot + v * L * a + (s * g - n) * r0, foot + v * L * b + (s * g + n) * r1, 5, 5, B)
        for e in (-1, 1):
            stick(w, foot + v * L * a + (-s + n * e) * r0, foot + v * L * b + (s + n * e) * r1, 5, 5, B)
    w.part = "lorry"
    d = W.unit(foot * 1.0)
    f = W.unit(G(0, 0, 0) - G(-360, 0, 250))
    t = np.cross(UP, f)
    for m in range(4):
        w.plate(foot - f * 50 * (m - 0.8) + UP * 34, UP, f, (66, 24, 48), C)
        for g in (-1, 1):
            hoop(w, foot - f * 50 * (m - 0.8) + t * 36 * g + UP * 16, t, UP, 15, 8, 10, 6, (B,))
    w.plate(foot + f * 86 + UP * 40, f, UP, (66, 40, 56), A)
    for g in (-1, 1):
        for x in (-110, 60):
            stick(w, foot + f * x + t * 30 * g + UP * 26, foot + f * x + t * 90 * g + UP * 4, 12, 12, W.BLUE)


def city(w):
    """and nothing at all under anybody's feet"""
    k = 0
    for i in range(-3, 4):
        for j in range(-3, 4):
            x, z = 132 * i, 132 * j
            if math.hypot(x, z) > 418 or (i, j) in ((-2, 2), (-3, 2), (-2, 1), (-1, 1), (-3, 1), (-1, 2)):
                continue
            k += 1
            far_ = math.hypot(x, z)
            floors = 1 + (3 * i + 5 * j + 20) % 3 + (1 if far_ > 250 else 0)
            y = block(w, G(x, 0, z), UP, F, 84, 84, floors, (B, W.BLUE, C, B)[k % 4], (C, A, B)[k % 3], A if k % 4 != 3 else C)
            if k % 3 == 0:
                w.part = "tank"
                hoop(w, G(x, y + 34, z), UP, F, 16, 7, 30, 6, (C,))
    w.part = "cab"
    for m in range(34):
        g = 66 + 132 * ((m % 6) - 3)
        x = -390 + 780 * ((m * 7) % 34) / 34
        if math.hypot(x, g) > 430:
            continue
        p = G(x, 10, g - 12) if m % 2 else G(g - 12, 10, x)
        v = F if m % 2 else S
        w.plate(p, UP, v, (17, 11, 36), C if m % 3 else W.BLUE)
        w.plate(p + UP * 10, UP, v, (14, 9, 18), B)
    w.part = "fork"                                               # they are all listening for it
    p = G(96, 216, 150)
    v = W.unit(UP + F * 0.5)
    w.plate(p, S, v, (4, 4, 34), W.BLUE)
    for m in range(3):
        w.plate(p - v * 26 + np.cross(S, v) * 5 * (m - 1), S, v, (3, 3, 15), W.BLUE)


def suburbs(w):
    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, B, W.BLUE)[k % 3], (C, C, B)[k % 3], 1.3, 1 + k % 3, A)
    spread(w, 126, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("street", A if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", (A if d @ F > -0.3 else C) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(9 * lat) < 0.4 else (C, 0))


def build(w):
    dinner(w)
    tackle(w)
    crane(w)
    city(w)
    suburbs(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dinner(w)
    tackle(w)
    crane(w)
    city(w)
    suburbs(w)
    core(w)
    air.fill(w, "spoon", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "fork", "candle", "glass", "plate", "cooker", "hat", "arm", "man", "seat", "board", "deck", "hook", "wire", "post", "roof__", "jib", "lorry", "cab", "tank", "edge", "pane", "wall", "roof_", "window", "house", "roof", "street", "land", "core", "core")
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
    "whole": look(F * 460 - S * 640 + UP * 1130, UP * 760, 104, UP),
    "table": look(G(270, TY + 130, -120), G(0, TY + 40, 0), 104, UP),
    "down": look(G(70, TY + 128, 6), G(150, 0, 110), 108, F),
    "under": look(G(210, 120, -200), G(0, TY, 0), 104, UP),
    "cook": look(G(214, TY + 142, 0), G(-120, TY + 40, 0), 108, UP),
    "far": look(-F * 700 - S * 760 + UP * 1010, UP * 720, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Grandhotel", "cytoplasm": ("Kitchen", "layers"), "sky": "Edge"}
FLORA = [
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Artichoke", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Cocoa", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Koala", "Space", 2), ("Myrmecobius", "Mass", 4), ("Musca", "Time", 4), ("Panda", "Charge", 2), ("Raphus", "Space", 4))]
HIVES = []
