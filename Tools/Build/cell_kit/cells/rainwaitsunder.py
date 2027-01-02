"""the rain is sheltering under a bus shelter from the sun
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "rainwaitsunder"
SEED = 4747
NAME = "It Is Just Until It Clouds Over"
DESCRIPTION = "The rain has been caught out in the sun without anything on its head. It is sheltering under a bus shelter with all its drops squashed up at the back. It is just until it clouds over. A woman with an umbrella has moved up to make room, and she has lent it the umbrella."
ORIGIN = {
    "maker": "the rain, that came out without a hat",
    "today": "a bit of shelter, and a woman who moved up",
    "needs": "it to cloud over",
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


def drop_(w, c, u, f, r, hue, wide_=0.0, look_=0.0):
    """one of them"""
    g = W.unit(f)
    s = np.cross(u, g)
    for h, (y, q) in enumerate(((0.35, 0.72), (0.95, 1.0), (1.55, 0.78), (2.1, 0.42))):
        w.part = "drop"
        hoop(w, c + u * r * y, u, g, r * q, max(5, int(9 * q)), r * 0.62, 11, (hue, hue, W.BLUE) if h == 1 else (hue,), tilt=(-0.45, 0, 0.45, 0.6)[h])
    w.part = "tip"
    w.plate(c + u * r * 2.62, g, u, (r * 0.28, r * 0.28, r * 0.62), W.BLUE)
    w.part = "eye"
    for e in (-1, 1):
        w.plate(c + u * r * 1.28 + g * (r * 0.98 + 5) + s * r * 0.34 * e, g, u, (r * 0.26, 8, r * 0.34), W.BLUE)
        w.plate(c + u * r * 1.30 + g * (r * 0.98 + 12) + s * (r * 0.34 * e + r * 0.05 * look_), g, u, (r * 0.12, 7, r * 0.14), B)
    w.plate(c + u * r * 0.86 + g * (r * 0.98 + 6), g, s, (6, 7, r * 0.3), B)


def shelter(w):
    LONG = 6
    for i in range(-LONG, LONG + 1):
        z = 44 * i
        for h in range(7):                                        # the back
            c, d, f, s = at_(-0.20, z, 24 + 40 * h)
            glass = h in (2, 3, 4) and i % 4
            w.part = "back"
            w.plate(c, f, d, (42 * (R + 36 + 40 * h) / R, 9 if glass else 14, 38), W.BLUE if glass else C)
        for k in range(8):                                        # and a roof that comes over
            q = k / 7
            c, d, f, s = at_(-0.23 + 0.62 * q, z, 292 + 46 * math.sin(math.pi * (0.12 + 0.75 * q)))
            slope = 46 * math.pi * 0.75 * math.cos(math.pi * (0.12 + 0.75 * q)) / (0.62 * 780)
            w.part = "roof_"[:4]
            w.plate(c, W.unit(d - f * slope), W.unit(f + d * slope), (42 * 1.7, 14, 63), C if (k + i // 2) % 3 else W.BLUE)
    for e in (-1, 1):
        for t in (-0.12, -0.02, 0.08):
            for h in range(7):
                c, d, f, s = at_(t, 292 * e, 24 + 40 * h)
                w.part = "back"
                w.plate(c, s, d, (0.1 * (R + 24 + 40 * h) * 0.92, 11, 38), C if h in (0, 6) or t < -0.1 else W.BLUE)
        for h in range(8):
            c, d, f, s = at_(0.36, 274 * e, 20 + 38 * h)
            w.part = "pole"
            w.plate(c, f, d, (19, 19, 36), W.BLUE)
    for i in range(-6, 7):
        c, d, f, s = at_(-0.10, 42 * i, 46)
        w.part = "bench"
        w.plate(c, d, f, (40, 11, 44), B if i % 4 else W.BLUE)
        if i % 3 == 0:
            w.plate(c - d * 22, f, d, (12, 26, 32), B)


def rain(w):
    n = 0
    for row, (t, y, m) in enumerate(((-0.10, 54, 8), (0.06, 2, 8), (0.20, 2, 6))):
        for j in range(m):
            z = 66 * (j - (m - 1) / 2) + 6 * math.sin(3 * j + row)
            if row == 2 and j in (4, 5):                          # she has moved up
                continue
            c, d, f, s = at_(t, z, y)
            r = 27 + 4 * math.sin(2.3 * j + row)
            lean = 0.12 * math.sin(1.9 * j + row)
            drop_(w, c, W.unit(d + s * lean), W.unit(f + s * 0.3 * math.sin(j)), r, A if (j + row) % 4 else B, look_=math.sin(2 * j))
            n += 1
    c, d, f, s = at_(0.26, 142, 2)
    w.part = "woman"
    person(w, c, d, W.unit(f - s * 0.3), B, C, (0.4, 1.7), 1.25)
    q = at_(0.29, 40, 2)[0]                                       # and lent it the umbrella
    c, d, f, s = at_(0.33, 34, 2)
    drop_(w, c, d, W.unit(f + s * 0.2), 34, A, look_=1)
    for h in range(4):
        w.part = "stick"
        w.plate(c + s * 48 + f * 12 + d * (74 + 31 * h), f, d, (8, 8, 30), W.BLUE)
    p = c + s * 48 + f * 12 + d * 176
    for i, (r, y, m) in enumerate(((22, 40, 6), (56, 27, 10), (84, 3, 12))):
        w.part = "umbrella"
        hoop(w, p + d * y, d, f, r, m, 13, 37, (C, B), tilt=0.35 + 0.25 * i, off=0)


def late(w):
    """and these ones are running for it"""
    for k in range(9):
        t = 0.62 + 0.13 * (k // 2) + 0.05 * (k % 3)
        z = (-1) ** k * (54 + 27 * (k % 4))
        c, d, f, s = at_(t, z, 16 + 26 * (k % 3))
        r = 24 + 3 * (k % 4)
        u = W.unit(d - f * 0.38)
        drop_(w, c, u, -W.unit(f + d * 0.38), r, A if k % 3 else B)
        w.part = "bag"                                            # with something on their heads
        w.plate(c + u * r * 3.1, u, s, (34, 12, 50), C if k % 2 else W.BLUE)
        for e in (-1, 1):
            w.part = "tip"
            w.plate(c - d * 9 + s * 11 * e + f * 13 * e, f, W.unit(d + f * 0.8 * e), (8, 8, 20), W.BLUE)


def sun(w):
    c, d, f, s = at_(0.46, -330, 455)
    g = W.unit(at_(0.1, 0, 90)[0] - c)
    u = turned(g, d)
    x = np.cross(u, g)
    for i in range(8):
        a = -1.33 + 2.66 * i / 7
        r = 104 * math.cos(a)
        w.part = "sun"
        hoop(w, c + u * 104 * math.sin(a), u, g, max(18, r), max(6, round(math.tau * r / 38)), 37, 14, (C, C, W.BLUE) if i % 2 else (C,), tilt=-a * 0.9)
    for k in range(12):
        b = math.tau * k / 12
        o = u * math.cos(b) + x * math.sin(b)
        w.part = "ray"
        w.plate(c + o * (150 + 7 * (k % 2)), g, o, (24, 14, 46), C)
        w.plate(c + o * (187 + 7 * (k % 2)), g, o, (13, 12, 25), W.BLUE)
    w.part = "eye"
    for e in (-1, 1):
        w.plate(c + g * 113 + x * 32 * e + u * 20, g, u, (17, 12, 27), B)
    for i in range(-3, 4):
        w.plate(c + g * (109 - 3 * abs(i)) + x * 17 * i - u * (32 - 2.6 * i * i), g, W.unit(x + u * 0.3 * i), (11, 13, 18), B)


def stop(w):
    c, d, f, s = at_(0.46, 330, 0)                                # request only
    for h in range(7):
        w.part = "pole"
        w.plate(c + d * (18 + 35 * h), f, d, (13, 13, 34), W.BLUE)
    for i in range(3):
        for h in range(3):
            w.part = "sign"
            w.plate(c + d * (262 + 33 * h) + s * 34 * (i - 1), f, d, (33, 13, 32), B if h == 1 else W.BLUE)
    c, d, f, s = at_(-1.24, 0, 250)                               # a cloud is coming as fast as it can
    for k in range(6):
        q = c + s * (62 * (k - 2.5)) + d * (26 * math.sin(math.pi * (k + 0.5) / 6)) + f * 10 * (-1) ** k
        r = 48 + 27 * math.sin(math.pi * (k + 0.5) / 6)
        for i in range(4):
            a = -0.9 + 0.62 * i
            w.part = "cloud"
            hoop(w, q + d * r * math.sin(a), d, f, r * math.cos(a), max(6, round(math.tau * r * math.cos(a) / 40)), 33, 12, (B, W.BLUE, B), tilt=-a * 0.8)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -0.55 < t < 1.6 and abs(y) < 400 or -1.55 < t < -0.9 and abs(y) < 200

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (B, W.BLUE, C)[k // 3 % 3], (C, B, B)[k // 3 % 3], 1 + k % 2, 0.95, A)
        elif k % 3 == 1:                                          # having a lovely day
            for i in range(3):
                w.part = "towel"
                w.plate(c + f * 34 * (i - 1) + d * 8, d, f, (54, 9, 33), B if i % 2 else W.BLUE)
            for h in range(4):
                w.part = "stick"
                w.plate(c + s * 46 + d * (18 + 30 * h), f, d, (8, 8, 29), W.BLUE)
            for r, y, m in ((21, 32, 6), (53, 21, 10)):
                w.part = "umbrella"
                hoop(w, c + s * 46 + d * (118 + y), d, f, r, m, 12, 36, (B, W.BLUE), tilt=0.35)
        else:
            for h in range(3):
                w.part = "tree"
                hoop(w, c + d * (62 + 27 * h), d, f, (25, 34, 22)[h], (6, 8, 6)[h], 27, 12, (A, A, W.BLUE), tilt=0.2 * (h - 1))
            w.plate(c + d * 24, f, d, (12, 12, 46), C)
    spread(w, 210, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if 0.43 < t < 0.56 and abs(z) < 420:
            return ("kerb", W.BLUE, False, 0)
        if 0.56 <= t < 1.5:
            return ("road", B if (i + h) % 5 else W.BLUE, False, 0)
        return ("grass", (C if t > 0 or t < -2 else A) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if lat > 0 else ((A if math.sin(5 * q) > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    shelter(w)
    rain(w)
    late(w)
    sun(w)
    stop(w)
    rest(w)
    core(w)
    air.fill(w, "brolly", "washing", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="drop")
    land.first(w, "eye", "tip", "stick", "umbrella", "bag", "woman", "ray", "sign", "pole", "towel", "drop", "bench", "cloud", "sun", "back", "window", "door", "house", "roof", "tree", "kerb", "road", "grass", "core", "core")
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
    "whole": look(F * 900 + UP * 780 + S * 280, UP * 480, 104, UP),
    "front": look(at_(0.72, 60, 180)[0], at_(0.02, 0, 120)[0], 108, at_(0.4)[1]),
    "inside": look(at_(0.30, 262, 190)[0], at_(0.05, -90, 70)[0], 108, at_(0.2)[1]),
    "late": look(at_(1.45, -30, 230)[0], at_(0.5, 10, 100)[0], 106, at_(1.1)[1]),
    "sun": look(at_(0.62, 150, 250)[0], at_(0.4, -260, 380)[0], 106, at_(0.5)[1]),
    "cloud": look(at_(-1.95, 60, 330)[0], at_(-1.0, 0, 260)[0], 106, at_(-1.6)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Whosturnisit", "cytoplasm": ("Seafront", "layers"), "sky": "Colony"}
FLORA = [
    {"species": "DragonTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonwing", "Time", 4), ("Merops", "Charge", 4), ("Lycosa", "Space", 4), ("Macroglossum", "Mass", 4), ("Microraptor", "Time", 4))]
HIVES = []
