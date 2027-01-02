"""A harbour where the clouds come in at night and are tied up to posts.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "pleasedonotfeedthebigone"
SEED = 4572
NAME = "Do Not Untie the Black One"
DESCRIPTION = "It has a harbour master with a book, and stone quays with numbers on, and iron posts, and all along them on ropes there are clouds, pulling a bit. The small white ones are allowed to go in and out as they like. The long grey ones are being filled up with rain out of barrels for the weekend. The black one at the end is on four chains and nobody has been to see it since Tuesday. Fly along the quay under the clouds and in between the ropes."
ORIGIN = {
    "maker": "a harbour master, who has it all in a book",
    "today": "somewhere for the weather to wait",
    "needs": "somebody to go and look at the black one",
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


def rise(d):
    k = smooth(0.86, 0.7, d @ UP)
    return table(d, 474, 0.98) + k * 9 * math.sin(13 * (d @ X) + 4) * math.cos(12 * (d @ Z))


QUAYS = (-246, -82, 82, 246)


def reach(z):
    return math.sqrt(max(0.0, 424 ** 2 - (abs(z) + 24) ** 2))


def quay(w):
    for n, z in enumerate(QUAYS):
        L = reach(z)
        m = int(2 * L / 42)
        for i in range(m):
            x = -L + 2 * L * (i + 0.5) / m
            w.part = "quay"
            for e in (-1, 1):
                w.plate(G(x, 34, z + 13 * e), UP, F, (25, 13, 2 * L / m * 0.96), C if (i + n) % 3 else W.BLUE)
                w.plate(G(x, 13, z + 23 * e), S, F, (27, 9, 2 * L / m * 0.96), W.BLUE if i % 2 else C)
            if i % 3 == 1:
                for e in (-1, 1):
                    w.part = "post"
                    hoop(w, G(x, 48, z + 19 * e), UP, F, 6, 6, 15, 7, (B,))
                    w.plate(G(x, 59, z + 19 * e), UP, F, (17, 7, 17), B)
        for i in range(5):                                        # which one it is
            w.part = "number"
            if i < n + 1:
                w.plate(G(L - 6, 78, z - 18 + 11 * i), F, UP, (6, 7, 27), A)
        w.part = "quay"
        w.plate(G(L - 12, 78, z), F, S, (40, 7, 56), W.BLUE)
        w.plate(G(L - 12, 50, z), F, UP, (10, 8, 24), W.BLUE)


def cloud(w, c, sx, sz, hy, top, under, seed):
    """puffs in a heap, flat underneath"""
    P_ = ((0, 0, 1.0), (0.62, 0.1, 0.74), (-0.62, -0.1, 0.78), (0.25, 0.62, 0.66), (-0.28, -0.62, 0.66), (1.05, -0.2, 0.46), (-1.08, 0.25, 0.5))
    for i, (x, z, k) in enumerate(P_):
        r = hy * k * (1 + 0.12 * math.sin(seed + 2 * i))
        p = c + F * x * sx + S * z * sz + UP * (r * 0.1)
        n = 9 if k > 0.7 else 7
        hoop(w, p + UP * r * 0.62, UP, F, r * 0.66, n, r * 0.62, 8, (top,), tilt=0.85, off=0.5 * (i % 2))
        hoop(w, p + UP * r * 0.14, UP, F, r * 0.92, n + 1, r * 0.62, 8, (top, top, W.BLUE), tilt=0.12)
        w.plate(p + UP * r * 0.95, UP, F, (r * 0.62, 8, r * 0.62), top)
        w.plate(p - UP * r * 0.16, UP, F, (r * 1.15, 8, r * 1.15), under)


def tie(w, a, b, wide=5, hue=None):
    n = max(2, int(np.linalg.norm(b - a) / 42))
    for i in range(n):
        def at(t):
            return a + (b - a) * t - UP * 10 * math.sin(math.pi * t)
        stick(w, at(i / n), at((i + 0.97) / n), wide, wide, W.BLUE if hue is None else hue)


def clouds(w):
    k = 0
    for n, z in enumerate(QUAYS):
        for x, big in (((-250, 0), (-60, 1), (150, 0)) if n % 3 else ((-150, 1), (90, 0))):
            k += 1
            if n == 1 and x == 150:
                continue
            h = (124, 158)[big] + 34 * ((k * 0.618) % 1)
            sz = (24, 34)[big]
            zz = z + (38, -38)[k % 2]
            w.part = "grey" if big else "white"
            cloud(w, G(x, h, zz), (46, 78)[big], sz, (42, 54)[big], B if big else W.BLUE, W.BLUE if big else A, k)
            w.part = "rope"
            for e in (-1, 1):
                tie(w, G(x + 50 * e, 60, z + 19 * (1 if zz > z else -1)), G(x + (34, 60)[big] * e, h - 6, zz))
            if big:                                               # rain, for Saturday
                w.part = "hose"
                tie(w, G(x + 8, 76, z), G(x - 6, h - 8, zz), 11, A)
                w.part = "barrel"
                for i in range(4):
                    for j in range(2):
                        hoop(w, G(x + 8 + 25 * (i - 1.5), 53 + 24 * j, z), UP, F, 10, 7, 22, 6, (A, A, W.BLUE))
    w.part = "black"                                              # nobody has been to see it since Tuesday
    for x, z, y, s in ((205, -82, 268, 1.0), (150, -150, 300, 0.8), (150, -10, 306, 0.8), (250, -30, 330, 0.7), (250, -135, 326, 0.7)):
        cloud(w, G(x, y, z), 84 * s, 62 * s, 76 * s, B, B, x + z)
    w.part = "bolt"
    for a, b in ((190, -70), (238, -120)):
        p = G(a, 250, b)
        for i in range(6):
            q = p + F * (17 if i % 2 else -13) + S * (9 if i % 3 else -14) - UP * 25
            stick(w, p, q, 13 - 1.4 * i, 13 - 1.4 * i, C)
            p = q
    w.part = "chain"
    for x, z, tx, tz in ((120, -101, 140, -130), (120, -63, 140, -30), (286, -101, 262, -140), (286, -63, 262, -30)):
        a, b = G(x, 52, z), G(tx, 258, tz)
        v = W.unit(b - a)
        s = W.unit(np.cross(v, F))
        n = int(np.linalg.norm(b - a) / 21)
        for i in range(n):
            o = s if i % 2 else np.cross(v, s)
            for e in (-1, 1):
                w.plate(a + v * 21 * (i + 0.5) + o * 7 * e, o, v, (6, 5, 24), C)


def office(w):
    w.part = "office"
    c = G(-330, 40, 0)
    for h in range(4):
        for i in range(4):
            for a, b in ((F, S), (S, -F), (-F, -S), (-S, F)):
                w.plate(c + UP * (14 + 27 * h) + a * 48 + b * (-36 + 24 * i), a, b, (26, 8, 23), (C if h in (1, 2) and i in (1, 2) else W.BLUE) if (h + i) % 5 else B)
    w.plate(c - UP * 14, UP, F, (118, 22, 118), W.BLUE)
    for h in range(4):
        r = 58 - 15 * h
        for a, b in ((F, S), (S, -F), (-F, -S), (-S, F)):
            for i in range(2):
                w.plate(c + UP * (118 + 13 * h) + a * r + b * r * (i - 0.5), W.unit(UP + a * 0.8), b, (20, 7, r * 0.96), B)
    stick(w, c + UP * 160, c + UP * 262, 8, 8, W.BLUE)
    for i in range(4):
        w.plate(c + UP * 240 + F * (18 + 22 * i), W.unit(UP + S * 0.2), F, (30 - 5 * i, 24 - 4 * i, 20), C if i % 2 else A)
    w.part = "light"
    c = G(300, 6, 300)
    for h in range(9):
        hoop(w, c + UP * (14 + 27 * h), UP, F, 27 - 1.6 * h, 9, 26, 8, (C,) if h % 2 else (W.BLUE,), off=0.5 * (h % 2))
    for j in range(6):
        a = math.tau * j / 6
        w.plate(c + UP * 272 + (F * math.cos(a) + S * math.sin(a)) * 17, F * math.cos(a) + S * math.sin(a), UP, (15, 6, 34), A)
    w.plate(c + UP * 298, UP, F, (46, 12, 46), B)
    w.part = "crew"
    for i in range(40):
        z = QUAYS[i % 4]
        x = (-0.92 + 1.84 * ((i * 0.618) % 1)) * reach(z)
        person(w, G(x, 41, z + 6 * math.sin(3 * i)), UP, F * math.cos(2 * i) + S * math.sin(2 * i), (B, A, C)[i % 3], (C, B, A)[i % 3], (0.4, 0.4) if i % 3 else (2.7, 1.2), 0.72)
    for i, (x, z, f) in enumerate(((-30, 164, F), (260, 164, F), (-220, -164, F), (60, 0, -F))):     # and one being brought in
        w.part = "boat"
        c = G(x, 12, z)
        for e in (-1, 1):
            w.plate(c + S * 13 * e, W.unit(S * e - UP * 0.5), F, (21, 7, 66), C)
            w.plate(c + f * 44 + S * 6 * e, W.unit(S * e + f * 0.6), W.unit(f - S * 0.4 * e), (19, 7, 28), C)
            stick(w, c + UP * 8 + S * 15 * e, c + S * 58 * e - f * 12, 5, 6, W.BLUE)
        w.part = "crew"
        person(w, c, UP, -f, B, A, (1.3, 1.3), 0.7)
        if i < 2:
            w.part = "white"
            q = c - f * 96 + UP * 74
            cloud(w, q, 38, 24, 34, W.BLUE, A, i)
            w.part = "rope"
            tie(w, c + UP * 12 - f * 30, q + f * 26 - UP * 5)


def sea(w):
    def clear(d, x, z):
        return d @ UP > 0.6

    def put(k, d, x, z):
        f = turned(d, UP)
        if k % 3 == 2:                                            # a place of its own, on a buoy
            w.part = "buoy"
            c = d * rise(d)
            hoop(w, c + d * 12, d, f, 15, 7, 22, 8, (C, W.BLUE), tilt=0.4)
            q = c + d * 96
            stick(w, c + d * 20, q, 5, 5, W.BLUE)
            w.part = "white"
            g = 42
            hoop(w, q + d * 26, d, f, g * 0.66, 8, g * 0.6, 8, (W.BLUE,), tilt=0.85)
            hoop(w, q + d * 6, d, f, g * 0.95, 9, g * 0.62, 8, (W.BLUE, W.BLUE, C), tilt=0.12)
            w.plate(q - d * 8, d, f, (g * 1.3, 8, g * 1.3), C)
            return
        home(w, d, f, (C, B)[k % 2], (B, C)[k % 2], 1.25, 1 + k % 2, A)
    spread(w, 112, clear, put)

    def paint(d, i, h):
        return ("water", A if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(math.sin(3 * lat + 0.7 * math.sin(3 * q))) < 0.2 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    office(w)
    clouds(w)
    quay(w)
    sea(w)
    core(w)
    air.fill(w, "cloud", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "hat", "bolt", "chain", "rope", "hose", "barrel", "number", "crew", "boat", "light", "office", "post", "black", "white", "grey", "quay", "buoy", "window", "house", "roof", "water", "core", "core")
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
    "whole": look(F * 560 + S * 560 + UP * 940, UP * 600, 104, UP),
    "quay": look(G(-209, 120, 44), G(200, 110, 70), 104, UP),
    "under": look(G(20, 70, -160), G(210, 250, -84), 104, UP),
    "ropes": look(G(330, 84, 0), G(-100, 110, 0), 104, UP),
    "above": look(G(-260, 330, -230), G(80, 90, 20), 104, UP),
    "far": look(-F * 700 + S * 500 + UP * 940, UP * 580, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Netting", "cytoplasm": ("Puddle", "streams"), "sky": "Nothingbutagull"}
FLORA = [
    {"species": "Birch", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Mass", 4), ("Macroglossum", "Charge", 4), ("Sagittarius", "Space", 4), ("Quetzalcoatlus", "Time", 2), ("Nyctosaurus", "Charge", 4))]
HIVES = []
