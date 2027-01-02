"""two mountains in bunk beds, arguing over the top one
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mountainbunks"
SEED = 4749
NAME = "It Had the Top One Last Ice Age"
DESCRIPTION = "Two mountains have got bunk beds. The little one has the top bunk, and there is snow coming down on the one below. They have been told twice. There is a ladder, with a goat on it, and a river that only goes to the edge and back because it does not like the drop."
ORIGIN = {
    "maker": "two mountains, and only one of them small",
    "today": "bunk beds, and being told twice",
    "needs": "it not to snow on the bottom one",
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


BED0, BED1 = 34, 330


def bunk(w, y, hue):
    for i in range(16):
        t = -0.56 + 0.075 * i
        K = (R + 12 + y) / R
        for j in range(-3, 4):
            c, d, f, s = at_(t, 50 * j, y)
            w.part = "bed"
            w.plate(c, d, f, (49 * K, 17, 0.075 * (R + 12 + y) * 0.95), (hue if (i // 2 + j // 2) % 2 else W.BLUE) if i > 4 else W.BLUE)
        for e in (-1, 1):
            c, d, f, s = at_(t, 178 * e, y + 5)
            w.part = "rail"
            w.plate(c, s, f, (30, 17, 0.075 * (R + y) * 0.97), C if i % 4 else W.BLUE)
            if y > 200 and (e < 0 or i < 11):                     # so that it does not roll out
                w.plate(c + d * 42, s, f, (15, 11, 0.075 * (R + y) * 0.97), C)
                if i % 2:
                    w.plate(c + d * 24, s, d, (11, 10, 26), C)
    for j in (-1.4, 0, 1.4):
        c, d, f, s = at_(-0.50, 72 * j, y + 26)
        w.part = "pillow"
        w.plate(c, W.unit(d + f * 0.25), s, (74, 30, 92 * (R + y) / R), W.BLUE)


def mountain(w, t0, y, r, tall, hue, cap, k, lying=0.0):
    """a mountain, with its feet at the other end"""
    c, d, f, s = at_(t0, 0, y)
    rows = 9 if tall > 180 else 7
    for h in range(rows):
        q = (h + 0.5) / rows
        rad = r * (1 - q) ** 0.9 + 12
        m = max(5, round(math.tau * rad / 47))
        for i in range(m):
            a = math.tau * (i + 0.5 * (h % 2)) / m
            o = f * math.cos(a) * 1.3 + s * math.sin(a)
            rr = rad * (1 + 0.13 * math.sin(3 * a + k) + 0.05 * math.sin(7 * a + h))
            p = c + d * (tall * q + 14) + o * rr
            w.part = "mountain"
            w.plate(p, W.unit(o + d * r / tall * 0.8), W.unit(d - o * r / tall * 0.8), (math.tau * rad / m * 1.05, 15, tall / rows * 1.35), (W.BLUE if q > cap else (hue if (i + h) % 5 else W.BLUE)))
    g = c + d * tall * 0.52
    for e in (-1, 1):
        w.part = "face"
        o = W.unit(f * 0.4 + s * 0.24 * e)
        p = c + d * (tall * 0.5) + f * (r * 0.62 * 1.3 + 16) + s * r * 0.2 * e
        w.plate(p, W.unit(f + d * 0.4), d, (r * 0.15, 13, r * 0.2), W.BLUE)
        w.plate(p + f * 11 + d * 4, W.unit(f + d * 0.4), d, (r * 0.07, 9, r * 0.09), C if hue == B else B)
        w.plate(p + d * r * 0.17 + f * 3 - f * 6, W.unit(f + d * 0.4), W.unit(s * e + d * (0.45 if y < 200 else -0.4)), (r * 0.05 + 4, 13, r * 0.2), C if hue == B else B)
    w.part = "face"
    for i in range(-2, 3):
        p = c + d * (tall * 0.33 + (2.2 if y > 200 else -2.2) * i * i) + f * (r * 0.78 * 1.3 + 17) + s * r * 0.085 * i
        w.plate(p, W.unit(f + d * 0.4), W.unit(s + d * 0.2 * i), (10, 12, r * 0.085), C if hue == B else B)
    for e in (-1, 1):                                             # feet
        p = at_(t0 + (r * 1.5 + 62) / (R + y), r * 0.4 * e, y + 12)
        w.part = "foot"
        for i in range(2):
            hoop(w, p[0] + p[1] * (20 + 25 * i), p[1], p[2], 24 - 5 * i, 7, 25, 12, (hue, W.BLUE), tilt=0.3 * i)


def beds(w):
    bunk(w, BED0, B)
    bunk(w, BED1, A)
    for e in (-1, 1):
        for t in (-0.60, 0.62):
            for h in range(11):
                c, d, f, s = at_(t, 182 * e, 18 + 42 * h)
                w.part = "post"
                w.plate(c, f, d, (30, 30, 41), C if h % 5 != 4 else W.BLUE)
            c, d, f, s = at_(t, 182 * e, 18 + 42 * 11)
            hoop(w, c + d * 4, d, f, 22, 7, 24, 14, (B,), tilt=0.2)
    for t in (-0.60, 0.62):
        for y in (80, 120, 400, 440):
            for j in range(-3, 4):
                c, d, f, s = at_(t, 50 * j, y)
                w.part = "rail"
                w.plate(c, f, s, (26, 14, 49 * (R + y) / R), C if (j + y // 40) % 4 else W.BLUE)
    for i in range(12):                                           # there is a ladder
        for e in (-1, 1):
            w.part = "ladder"
            w.plate(at_(0.42 + 0.052 * e, 246 - 4.5 * i, 16 + 34 * i)[0], at_(0.42)[3], at_(0.42, 220)[1], (12, 12, 34), W.BLUE)
        c, d, f, s = at_(0.42, 246 - 4.5 * i, 24 + 34 * i)
        w.plate(c, d, f, (12, 10, 58), W.BLUE)
    c, d, f, s = at_(0.42, 236, 208)                              # with a goat on it
    w.part = "goat"
    for i in range(3):
        w.plate(c + f * (22 * i - 22) + d * 24 + s * 14, d, f, (24, 28, 21), W.BLUE if i else A)
        for e in (-1, 1):
            if i != 1:
                w.plate(c + f * (22 * i - 22) + s * (14 + 9 * e) - d * 1, f, d, (6, 6, 24), A)
    w.plate(c + f * 38 + d * 50 + s * 14, d, f, (15, 17, 25), A)
    for e in (-1, 1):
        w.plate(c + f * 30 + d * 66 + s * (14 + 7 * e), s, W.unit(d - f * 0.8), (6, 6, 22), C)


def sleepers(w):
    mountain(w, -0.02, BED0 + 8, 126, 196, B, 0.86, 0.0)
    mountain(w, -0.06, BED1 + 8, 92, 178, C, 0.60, 2.0)
    for i in range(11):                                           # only goes to the edge and back
        a = math.pi * i / 10
        c, d, f, s = at_(0.30 + 0.10 * math.cos(a), 30 + 128 * math.sin(a), BED1 + 16)
        v = W.unit(f * -math.sin(a) * 60 + s * math.cos(a) * 128)
        w.part = "river"
        w.plate(c, d, v, (24, 8, 38), A if i % 3 else W.BLUE)
    for k in range(46):                                           # snow coming down on the one below
        q = (k * 0.618) % 1
        c, d, f, s = at_(-0.4 + 0.8 * ((k * 0.414) % 1), (190 + 22 * math.sin(k)) * (-1) ** k, BED1 - 300 * q)
        w.part = "snow"
        w.plate(c, W.unit(d + s * math.sin(k)), f, (12, 9, 12), W.BLUE)
    for k in range(13):
        c, d, f, s = at_(-0.35 + 0.055 * k, 150 * (-1) ** k + 14 * math.sin(k), BED0 + 22)
        w.part = "snow"
        w.plate(c, d, f, (44, 17, 40), W.BLUE)
    for i, e in ((0, -1), (1, 1), (2, 1)):                        # slippers
        c, d, f, s = at_(0.05 + 0.16 * i, -262 + 14 * e, 2)
        w.part = "slipper"
        w.plate(c + d * 7, d, f, (42, 11, 84), B)
        hoop(w, c + d * 14 + f * 20, f, d, 23, 6, 34, 10, (C, B), tilt=0)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -0.85 < t < 1.0 and abs(y) < 330

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        if k % 3 == 0:                                            # hills that have gone off already
            for h in range(4):
                q = (h + 0.5) / 4
                r = 62 * (1 - q * q) + 6
                m = max(5, round(math.tau * r / 42))
                w.part = "hill"
                hoop(w, c + d * (10 + 62 * q), d, f, r, m, 30, 12, ((A, C, B)[k // 3 % 3], (A, C, B)[k // 3 % 3], W.BLUE), tilt=0.5 + 0.5 * q)
        elif k % 3 == 1:
            hs(w, c + d * 3, d, f, (C, W.BLUE, A)[k // 3 % 3], (B, C, B)[k // 3 % 3], 1 + k % 2, 0.9, C)
        else:
            for h, r in ((0, 27), (1, 20), (2, 12)):
                w.part = "tree"
                hoop(w, c + d * (32 + 25 * h), d, f, r, 7 - h, 27, 9, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 12, f, d, (10, 10, 22), C)
    spread(w, 200, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        if clear(d, 0, 0):                                        # the bedroom carpet
            return ("carpet", A if (i // 2 + h // 2) % 2 else W.BLUE, False, 0)
        return ("land", ((C if d @ S > 0 else A) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if lat > 0.7 else ((B if math.sin(3 * q) > 0 else C), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    beds(w)
    sleepers(w)
    rest(w)
    core(w)
    air.fill(w, "pillow", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="sock")
    land.first(w, "face", "snow", "goat", "river", "slipper", "foot", "ladder", "pillow", "rail", "mountain", "post", "bed", "hill", "window", "door", "house", "roof", "tree", "carpet", "land", "core", "core")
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
    "whole": look(S * 860 + UP * 860 + F * 330, UP * 640, 104, UP),
    "between": look(at_(0.78, 40, 210)[0], at_(-0.1, 0, 150)[0], 108, at_(0.4)[1]),
    "top": look(at_(0.36, -50, BED1 + 210)[0], at_(-0.06, 0, BED1 + 80)[0], 104, at_(0.1)[1]),
    "ladder": look(at_(0.86, 330, 300)[0], at_(0.36, 190, 220)[0], 104, at_(0.6)[1]),
    "side": look(at_(0.12, 430, 230)[0], at_(-0.02, 0, 200)[0], 108, at_(0.0, 200)[1]),
    "back": look(at_(-1.2, 60, 380)[0], at_(-0.2, 0, 240)[0], 106, at_(-0.7)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Fairsfair", "cytoplasm": ("Pinewood", "layers"), "sky": "Shafts"}
FLORA = [
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Spruce", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.43},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Saiga", "Mass", 4), ("Bison", "Space", 2), ("MuskOx", "Charge", 2), ("Elasmotherium", "Time", 2), ("YetiCrab", "Mass", 4))]
HIVES = []
