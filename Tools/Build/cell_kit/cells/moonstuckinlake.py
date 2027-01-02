"""The moon has come down to the lake to see itself close up, and has got its face stuck.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "moonstuckinlake"
SEED = 4691
NAME = "Do Not Pull, It Will Leave a Mark"
DESCRIPTION = "It only leaned over a little. Now it is in up to the ears. The tide does not know where to go and is standing in the road. They have got a rope round it and a tractor and nine geese. A man says butter. Somebody rows out and tells it that everybody has done it once. The back of it is very dusty and nobody had ever seen, and there is a deck chair. The owls have been sent home. When it came out it went pop and there was a hole in the lake the same shape, with a fish looking up. Fly round the back where nobody has been, down along the rope, and under it where the face is, lit up and very cross."
ORIGIN = {
    "maker": "it only leaned over a little",
    "today": "one lake, and what is in it up to the ears",
    "needs": "butter, a man says",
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


TOP_, MR = 226.0, 176.0                                           # where the water comes up to, and how big it is
MC = UP * (R + TOP_ + 78)


def shore(d):
    return 0.80 + 0.05 * math.sin(3 * math.atan2(d @ S, d @ F) + 1) + 0.03 * math.sin(7 * math.atan2(d @ S, d @ F))


def rise(d):
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    q = math.atan2(d @ S, d @ F)
    e = shore(d)
    if abs(q) < 0.24:                                             # and this is where it lets itself out
        return R + 10
    return R + 10 + (TOP_ + 8) * smooth(e - 0.05, e + 0.03, a) * (1 - 0.94 * smooth(e + 0.36, e + 0.95, a))


def about(a, t):
    return UP * math.cos(t) + (F * math.cos(a) + S * math.sin(a)) * math.sin(t)


def moon(w):
    """now it is in up to the ears"""
    w.part = "moon"
    n = 13
    for i in range(n):
        lat = -math.pi / 2 + math.pi * (i + 0.5) / n
        r = MR * math.cos(lat)
        m = max(5, round(math.tau * r / 41))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            o = (F * math.cos(a) + S * math.sin(a)) * math.cos(lat) + UP * math.sin(lat)
            pit = any(o @ W.unit(UP * y + F * x + S * z) > c for x, y, z, c in ((0.5, 0.9, 0.2, 0.95), (-0.6, 0.7, 0.5, 0.965), (-0.1, 0.7, -0.8, 0.955)))
            w.plate(MC + o * (MR - (13 if pit else 0)), o, W.unit(np.cross(UP, o)), (math.pi * MR / n * 0.93, 12, math.tau * r / m * 0.92), (B if pit else (W.BLUE if (i * 3 + j) % 11 == 0 else C)))
    w.part = "face"                                               # lit up, and very cross
    for e in (-1, 1):
        o = W.unit(-UP + F * 0.24 + S * 0.36 * e)
        for h, r in ((0, 27), (1, 14)):
            hoop(w, MC + o * (MR + 12 + 5 * h), o, F, r, 9 - 2 * h, 13, 13, (W.BLUE,) if h == 0 else (B,), tilt=9)
        o = W.unit(-UP + F * 0.52 + S * 0.36 * e)
        for i in range(3):
            w.plate(MC + o * (MR + 14) + W.unit(S * e + F * 0.55) * 24 * (i - 1), o, W.unit(S * e + F * 0.55), (13, 11, 22), B)
    for i in range(9):
        a = 0.3 * (i - 4)
        o = W.unit(-UP - F * (0.42 - 0.18 * math.cos(1.2 * a) * 1.2) + S * 0.62 * math.sin(a))
        w.plate(MC + o * (MR + 12), o, W.unit(S + F * 0.6 * a), (13, 10, 25), B)
    for i in range(3):
        o = W.unit(-UP + F * (0.12 - 0.13 * i))
        w.plate(MC + o * (MR + 17 + 5 * i), o, F, (24 + 5 * i, 20, 22), W.BLUE)
    w.part = "chair"                                              # nobody had ever seen
    c = MC + UP * (MR + 8)
    for i in range(4):
        w.plate(c + UP * (22 + 11 * i) + S * (-26 + 17 * i), W.unit(UP - S * 0.65), F, (15, 5, 48), A if i % 2 else W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 22 + F * 27 * e, F, W.unit(UP + S * 0.9), (6, 6, 72), B)
        w.plate(c + UP * 20 + F * 33 * e, F, W.unit(UP - S * 0.9), (6, 5, 56), B)


def lake(w):
    def top(d):
        return R + TOP_ + 5 * math.sin(9 * math.acos(max(-1, min(1, d @ UP))) * 2)

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        q = math.atan2(d @ S, d @ F)
        if a > shore(d) - 0.075 or (abs(q) < 0.27 and a > 0.62):
            return None
        if np.linalg.norm(d * top(d) - MC) < MR + 26:
            return None
        if np.linalg.norm(d * top(d) - MC) < MR + 62:
            return ("ripple", W.BLUE, False, 0)
        return ("water", A if (i + 2 * h) % 5 else W.BLUE, False, 0)
    ground(w, top, 50, paint, UP)
    w.part = "fish"                                               # looking up
    for k in range(22):
        a, t = 2.4 * k + 0.5, 0.24 + 0.36 * ((k * 0.618) % 1)
        d = about(a, t)
        c = d * (R + 66 + 58 * ((k * 0.37) % 1))
        v = W.unit(turned(d, MC - UP * MR - c) + d * 0.55)
        s = W.unit(np.cross(d, v))
        w.plate(c, s, v, (19, 11, 33), (B, C)[k % 2])
        w.plate(c - v * 26, s, W.unit(-v + d * 0.8), (13, 5, 15), (B, C)[k % 2])


def pull(w):
    """a rope round it, and a tractor, and nine geese"""
    ax = W.unit(UP * 0.8 + S * 0.6)
    o1 = W.unit(np.cross(ax, F))
    w.part = "rope"
    for i in range(34):
        a = math.tau * i / 34
        o = F * math.cos(a) + o1 * math.sin(a)
        w.plate(MC + ax * 62 + o * 178, o, np.cross(ax, o), (11, 11, 29), A if i % 2 else W.BLUE)
    d = about(1.62, 1.02)
    c = d * (rise(d) + 30)
    q = MC + W.unit(S - UP * 0.3) * 178
    g = c - q
    for i in range(12):
        w.plate(q + g * (i + 0.5) / 12 - d * 24 * math.sin(math.pi * (i + 0.5) / 12), turned(W.unit(g), d), W.unit(g), (9, 9, float(np.linalg.norm(g)) / 12 * 0.9), A if i % 2 else W.BLUE)
    w.part = "tractor"
    f = turned(d, c - q)
    s = np.cross(d, f)
    b = d * (rise(d) + 2) + f * 66
    for i in range(3):
        w.plate(b + f * (34 * i - 14) + d * 46, f, d, (46, 40, 32), B if i else C)
    w.plate(b - f * 14 + d * 92, d, f, (56, 7, 46), C)
    for e in (-1, 1):
        hoop(w, b - f * 14 + s * 36 * e + d * 34, s, f, 34, 10, 20, 17, (W.BLUE, C), tilt=0)
        hoop(w, b + f * 58 + s * 30 * e + d * 18, s, f, 17, 7, 14, 12, (W.BLUE, C), tilt=0)
    w.part = "goose"
    for k in range(9):
        p = d * 1.0
        x = W.unit(b + f * (132 + 34 * (k // 2)) + s * 34 * (1 if k % 2 else -1) * (k > 0))
        c2 = x * (rise(x) + 3)
        w.plate(c2 + x * 24, x, f, (18, 19, 36), W.BLUE)
        w.plate(c2 + x * 46 + f * 19, f, x, (7, 7, 32), W.BLUE)
        w.plate(c2 + x * 64 + f * 28, x, f, (8, 8, 17), C)


def rest(w):
    k = 0
    for v in W.fibonacci(170):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        q = math.atan2(d @ S, d @ F)
        if a < shore(d) + 0.1 or (abs(q - 1.62) < 0.28 and a < 1.5) or abs(q) < 0.27 and a < 1.4:
            continue
        k += 1
        f = turned(d, UP)
        c = d * rise(d)
        if a < 1.12 and k % 2:                                    # everybody has done it once
            w.part = "folk"
            person(w, c + d * 3, d, f, (A, C, B)[k // 2 % 3], (B, W.BLUE, C)[k // 2 % 3], (0.4, 2.6) if k % 4 == 1 else (0.4, 0.4), 0.95)
        elif k % 3 == 0:
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k // 3 % 3], (C, B, C)[k // 3 % 3], 1 + k % 2, 0.95)
        else:
            w.part = "tree"
            for h, r in ((0, 26), (1, 20), (2, 12)):
                hoop(w, c + d * (32 + 24 * h), d, f, r, 7, 27, 8, (A, A, W.BLUE), tilt=0.6)
            w.plate(c + d * 12, f, d, (10, 10, 22), C)

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        q = math.atan2(d @ S, d @ F)
        if a < shore(d) - 0.06:
            return ("bed_", W.BLUE if (i + h) % 3 else A, (i + h) % 3 == 0, 0)
        if abs(q) < 0.25 and a < 2.2:
            return ("river", A if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", (B, C, W.BLUE, B)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if int((lat + 2) * 8) % 2 else (W.BLUE if int(q * 8) % 3 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    moon(w)
    pull(w)
    lake(w)
    rest(w)
    core(w)
    air.fill(w, "duck", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="boat")
    land.first(w, "face", "chair", "moon", "rope", "tractor", "goose", "fish", "ripple", "water", "folk", "window", "door", "house", "roof", "tree", "river", "bed_", "land", "core", "core")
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
    "whole": look(F * 760 + UP * 860 + S * 420, UP * 560, 104, UP),
    "under": look(about(0.1, 0.62) * (R + 70), UP * (R + 128), 108, UP),
    "face": look(about(0.0, 0.26) * (R + 34), UP * (R + 180), 108, F * -1 + UP * 0.4),
    "rope": look(about(1.95, 1.0) * (R + 420), about(1.5, 0.5) * (R + 270), 104, UP),
    "back": look(about(3.4, 0.62) * (R + 560), UP * (R + 420), 104, UP),
    "in": look(about(0.0, 1.35) * (R + 120), about(0, 0.4) * (R + 150), 106, about(0, 0.9)),
}
PARTS = {"nucleus": "Peel", "membrane": "Geese", "cytoplasm": ("Pond", "layers"), "sky": "Vigil"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "SpiralAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Saguaro", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chelodina", "Charge", 4), ("Lybia", "Mass", 4), ("Flyingfish", "Charge", 5), ("Chimaera", "Space", 4), ("MantisShrimp", "Time", 4))]
HIVES = []
