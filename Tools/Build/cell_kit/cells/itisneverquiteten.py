"""A long hall with a thousand clocks in it, all being wound up on a Monday morning.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisneverquiteten"
SEED = 4457
NAME = "They Do Not Agree about Ten"
DESCRIPTION = "He starts at the front door at six on a Monday with a box of keys, and he gets to the back stairs at a quarter to one. There are tall ones and fat ones, a ship that rocks and a skeleton with no clothes on, and an enormous pendulum hanging down through all three floors. They have never once agreed. Ten o'clock begins with a tiny silver one on the stairs, and it goes on for four and a half minutes. The old man thinks that it is the best bit of the week, and he always stops to listen to it with a bun."
ORIGIN = {
    "maker": "an old man with a box of keys",
    "today": "brass, springs and three floors of wall",
    "needs": "a bun",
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


def rise(d):
    return table(d, 470, 1.0)


HW, X0, X1 = 150.0, -368.0, 368.0
FL = 128.0                                                        # from one floor to the next


def dial(w, c, n, r, rim, face, hand, late, big=False):
    """as it looks from in front, where n is coming towards you"""
    n = W.unit(n)
    u = W.unit(UP - n * (UP @ n))
    rt = np.cross(u, -n)
    w.part = "hand"
    for deg, long_, wide in ((-60 + late * 0.5, 0.48, 0.12), (late * 6.0, 0.74, 0.08)):
        a = math.radians(deg)
        v = u * math.cos(a) + rt * math.sin(a)
        w.plate(c + n * (5 if long_ > 0.6 else 9) * max(1, r / 40) + v * r * (long_ / 2 - 0.02), n, v, (max(2.6, r * wide), max(2, r * 0.05), r * long_), hand)
    if not big:
        w.part = "dial"
        w.plate(c, n, u, (r * 1.34, 4, r * 1.34), face)
        w.part = "rim"
    hoop(w, c + n * 2, n, u, r, 10 if r < 30 else 14, max(6, r * 0.3), max(4, r * 0.15), (rim,))


def walls(w):
    n = 0
    for g in (-1, 1):
        for f in range(3):
            y = FL * f
            x = X0 + 30
            while x < X1 - 24:
                n += 1
                r = (24, 34, 18, 29, 22, 38, 20)[n % 7]
                x += r + 7
                if x + r > X1 - 8:
                    break
                yy = y + 72 + 12 * math.sin(2.3 * n)
                hue = (C, B, A)[n % 3]
                late = 7 * math.sin(1.9 * n)
                dial(w, G(x, yy, (HW - 9) * g), -S * g, r, hue, W.BLUE if n % 4 else (C if hue != C else A), (B, C, W.BLUE)[n % 3] if n % 4 else B, late)
                if r < 23:                                        # these have got something going to and fro
                    w.part = "bob"
                    a = 0.4 * math.sin(3 * n)
                    v = -UP * math.cos(a) + F * math.sin(a)
                    p = G(x, yy - r - 5, (HW - 12) * g)
                    w.plate(p + v * 11, S, v, (3, 3, 22), hue)
                    w.plate(p + v * 26, S, v, (11, 4, 11), C)
                x += r + 7
            w.part = "wall"
            for k in range(8):
                w.plate(G(X0 + 46 + 92 * k, y + 62, (HW + 6) * g), S, F, (118, 8, 89), (B, W.BLUE, B)[f] if k % 2 else (W.BLUE, B, W.BLUE)[f])
            if f:
                w.part = "gallery"
                for k in range(8):
                    w.plate(G(X0 + 46 + 92 * k, y - 2, (HW - 26) * g), UP, F, (50, 8, 89), C)
                    w.plate(G(X0 + 46 + 92 * k, y + 27, (HW - 50) * g), S, F, (5, 5, 89), A)
                    for m in range(4):
                        w.plate(G(X0 + 12 + 92 * k + 23 * m, y + 14, (HW - 50) * g), S, UP, (4, 4, 22), A)


def tall(w):
    n = 0
    for g in (-1, 1):                                             # grandfathers
        for k in range(8):
            n += 1
            c = G(-322 + 92 * k, 0, (HW - 42) * g)
            hue = (C, A, B)[n % 3]
            w.part = "case"
            w.plate(c + UP * 12, UP, F, (30, 22, 40), hue)
            for e in (-1, 1):
                w.plate(c + UP * 50 + F * 11 * e, F, UP, (20, 5, 52), hue)
            w.plate(c + UP * 50 + S * 8 * g, S, UP, (18, 4, 52), W.BLUE)
            w.plate(c + UP * 118, UP, F, (28, 9, 44), hue)
            dial(w, c + UP * 95 - S * 2 * g, -S * g, 17, hue, W.BLUE, B if hue != B else C, 9 * math.sin(2.1 * n + 1))
            w.part = "bob"
            w.plate(c + UP * 42, S, UP, (9, 4, 9), C if hue != C else A)
    for k in range(5):                                            # and the good ones, on tables down the middle
        c = G(-300 + 62 * k + 250 * (k > 1), 0, 0)
        w.part = "table"
        w.plate(c + UP * 36, UP, F, (46, 6, 46), B)
        stick(w, c + UP * 2, c + UP * 32, 14, 14, B)
        w.part = "case"
        if k == 0:                                                # a ship, that rocks
            t = W.unit(F + UP * 0.2)
            w.plate(c + UP * 50, W.unit(UP - F * 0.2), t, (18, 12, 40), C)
            for m in (-1, 1):
                w.plate(c + UP * 74 + F * 10 * m, F, UP, (22, 3, 28), W.BLUE)
        elif k == 1:                                              # a skeleton
            for m, (dx, dy, r) in enumerate(((-9, 58, 14), (12, 66, 11), (0, 84, 12))):
                hoop(w, c + F * dx + UP * dy, S, UP, r, 9, 5, 5, ((C, A, C)[m],))
                w.plate(c + F * dx + UP * dy, S, UP, (4, 4, 2 * r - 6), W.BLUE)
        else:
            for m in range(2):
                w.plate(c + UP * (52 + 24 * m), UP, F, (30 - 10 * m, 22, 30 - 10 * m), (A, C, B)[k - 2])
            dial(w, c + UP * 56 - F * 17, -F, 11, C, W.BLUE, B, 5 * math.sin(k))


def pendulum(w):
    """it comes down through all three floors"""
    a = 0.34
    v = W.unit(-UP * math.cos(a) + F * math.sin(a))
    o = G(-10, 462, 0)
    w.part = "rod"
    for m in range(6):
        stick(w, o + v * 58 * m, o + v * (58 * m + 55), 10, 10, C)
    c = o + v * 372
    w.part = "bobbin"
    for r, m, t in ((17, 6, 24), (40, 14, 18)):
        for k in range(m):
            q = math.tau * k / m
            e = v * math.cos(q) + np.cross(S, v) * math.sin(q)
            w.plate(c + e * r, S, e, (math.tau * r / m * 0.93, t, 21), A if r > 20 else C)
    hoop(w, c, S, v, 56, 16, 14, 8, (C,))


def works(w):
    """the end wall is one as well, and you can go in"""
    c = G(X1 - 6, 196, 0)
    dial(w, c, -F, 124, C, A, B, -4.4, big=True)
    w.part = "mark"
    rt = np.cross(UP, F)
    for k in range(12):
        a = math.tau * k / 12
        v = UP * math.cos(a) + rt * math.sin(a)
        w.plate(c + v * 96 - F * 2, F, v, (9 if k % 3 else 15, 8, 26), A if k % 3 else B)
    for i, (y, z, r, x, hue) in enumerate(((196, 0, 46, 46, C), (262, 58, 40, 60, A), (120, 66, 52, 60, B), (138, -70, 44, 52, A), (270, -62, 48, 66, B))):
        p = G(X1 + x - 20, y, z)
        w.part = "gear"
        m = round(r / 2.6)
        hoop(w, p, F, UP, r - 6, 12, 10, 10, (hue,))
        for k in range(m):
            q = math.tau * k / m
            v = UP * math.cos(q) + S * math.sin(q)
            w.plate(p + v * (r + 5), F, v, (8, 9, 12), hue)
        for k in range(3):
            q = math.pi * k / 3 + i
            w.plate(p + F * 4 * (k - 1), F, UP * math.cos(q) + S * math.sin(q), (6, 3.5, 2 * r - 24), W.BLUE)
    w.part = "wall"
    for z in (-1, 1):
        for h in range(5):
            w.plate(G(X1 + 6, 40 + 78 * h, 141 * z), F, UP, (24, 9, 74), W.BLUE)
    for y in (24, 372):
        for z in (-1, 1):
            w.plate(G(X1 + 6, y, 64 * z), F, S, (54, 9, 124), B)


def him(w):
    c = G(-120, 0, 66)                                            # up his ladder, with the keys
    w.part = "ladder"
    for e in (-1, 1):
        stick(w, c + F * 13 * e - S * 24, c + F * 13 * e + S * 30 + UP * 150, 5, 5, C)
    for m in range(8):
        w.plate(c - S * (24 - 6.4 * m) + UP * (12 + 17.5 * m), UP, F, (5, 4, 22), W.BLUE)
    person(w, c + UP * 58 - S * 12, UP, S, B, C, (2.6, 1.4), 0.8)
    w.part = "ladder"
    w.plate(c - S * 52 + F * 30 + UP * 9, UP, F, (20, 16, 30), A)
    for k, (x, z, y) in enumerate(((60, 40, 0), (92, 52, 0), (210, -46, 0), (-40, -118, FL), (150, 118, FL), (240, -118, 2 * FL), (-200, 118, 2 * FL))):
        person(w, G(x, y + 3, z), UP, W.unit(S * (1 if z > 0 else -1) + F * math.sin(k)), (A, W.BLUE, C)[k % 3], (C, B, W.BLUE)[k % 3], ((0.4, 0.4), (0.4, 2.4))[k % 2], 0.72)


def roof__(w):
    w.part = "rafter"
    for k in range(9):
        x = X0 + 92 * k
        for g in (-1, 1):
            stick(w, G(x, 388, (HW + 4) * g), G(x, 474, 10 * g), 12, 13, C)
        if k < 8:
            w.part = "tile"
            for g in (-1, 1):
                for m in range(2):
                    t = (m + 0.5) / 2
                    if (k + m) % 3 == 0:
                        continue
                    w.plate(G(x + 46, 394 + 88 * t, (HW + 4) * (1 - t) * g + 5 * g), W.unit(UP + S * 0.6 * g), F, (80, 7, 76), A if m else W.BLUE)
            w.part = "rafter"
    w.part = "floor"
    for i in range(16):
        for k in range(6):
            w.plate(G(X0 + 23 + 46 * i, -4, 48 * (k - 2.5)), UP, F, (45, 7, 43), A if (i + k) % 2 else W.BLUE)


def town(w):
    w.part = "yard"
    for i in range(20):
        for k in range(20):
            x, z = 47 * (i - 9.5), 47 * (k - 9.5)
            if math.hypot(x, z) < 452 and abs(z) > HW + 26:
                w.plate(G(x, -4, z), UP, F, (44, 7, 44), W.BLUE if (i + k) % 2 else B)

    def clear(d, x, z):
        return d @ UP > 0.38

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, A, W.BLUE)[k % 3], (B, C, A)[k % 3], 1.15, 1 + k % 3, C)
    spread(w, 104, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.42:
            return ("land", W.BLUE, False, 0)
        return ("land", B if d @ S > 0 else C, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    pendulum(w)
    works(w)
    him(w)
    tall(w)
    walls(w)
    roof__(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    pendulum(w)
    works(w)
    him(w)
    tall(w)
    walls(w)
    roof__(w)
    town(w)
    core(w)
    air.fill(w, "clock", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="key")
    land.first(w, "hand", "mark", "dial", "bob", "gear", "rod", "bobbin", "rim", "ladder", "hat", "arm", "man", "case", "table", "gallery", "rafter", "tile", "wall", "floor", "window", "house", "roof", "yard", "land", "core", "core")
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
    "whole": look(-F * 460 - S * 860 + UP * 1010, UP * 700, 104, UP),
    "hall": look(G(-350, 170, 0), G(200, 190, 0), 108, UP),
    "pendulum": look(G(0, 60, -70), G(90, 180, 30), 108, UP),
    "wall": look(G(-60, 190, -80), G(20, 200, 150), 104, UP),
    "works": look(G(180, 210, 30), G(370, 190, 0), 104, UP),
    "far": look(F * 900 + S * 560 + UP * 800, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Clockwork", "cytoplasm": ("Workbench", "layers"), "sky": "Pencil"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "BleedingHeart", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Time", 4), ("Fox", "Time", 2), ("FanWorm", "Space", 4), ("Shark", "Mass", 2), ("Cowfish", "Charge", 4))]
HIVES = []
