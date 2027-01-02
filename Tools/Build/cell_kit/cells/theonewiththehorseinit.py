"""Five steam engines having a race in a field in 1829, in front of ten thousand people in tall hats, to see which one gets to be the railway.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theonewiththehorseinit"
SEED = 4384
NAME = "The One With the Horse in It Broke"
DESCRIPTION = "There is five hundred pounds for the winner. The blue one is very fast and it keeps blowing up. The green one is too heavy. One of them has not got an engine at all, it has a horse inside, walking on a belt, and it has just gone through the floor. The yellow one is going past again."
ORIGIN = {
    "maker": "five men who each said that theirs was the best",
    "today": "two rails and a mile and three quarters",
    "needs": "five hundred pounds",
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


HALF = 62.0


def rise(d):
    x, z = flat(d)
    return R + (12 if abs(z) < HALF else 8 + 16 * smooth(210, 420, abs(z)))


class Local:
    """draws in the engine's own words. a is forward, y is up, b is across"""

    def __init__(self, w, x, z, K):
        self.w, self.K = w, K
        self.d, self.f, self.s = axes(x, z)
        self.c = self.d * (rise(self.d) + 12)

    def p(self, a, y, b=0.0):
        return self.c + (self.f * a + self.d * y + self.s * b) * self.K

    def v(self, a, y, b=0.0):
        return W.unit(self.f * a + self.d * y + self.s * b)

    def box(self, part, a, y, b, long, tall, wide, t, n=None):
        self.w.part = part
        self.w.plate(self.p(a, y, b), n if n is not None else self.d, self.f, (wide * self.K, tall * self.K, long * self.K), t)

    def tube(self, part, a, y, r, n, long, cols, v=None, ref=None, tilt=0.0, off=0.0, b=0.0, thick=4.0):
        self.w.part = part
        hoop(self.w, self.p(a, y, b), v if v is not None else self.f, ref if ref is not None else self.d, r * self.K, n, long * self.K, thick * self.K, cols, tilt=tilt, off=off)

    def wheel(self, a, r, b, t, n=12):
        for g in (-1, 1):
            self.tube("wheel", a, r, r - 2, n, 4.5, (t,), v=self.s, b=b * g, thick=4)
            self.w.part = "spoke"
            for m in range(3):
                q = math.pi * m / 3 + a
                self.w.plate(self.p(a, r, b * g), self.s, self.v(math.cos(q), math.sin(q)), (3.4 * self.K, 3 * self.K, (2 * r - 7) * self.K), t)


def rocket(w):
    e = Local(w, 0, -27, 2.7)                                     # this is going to be the railway
    e.wheel(28, 25, 21, C, 16)
    e.wheel(-22, 14, 21, C, 11)
    for j in range(4):
        e.tube("boiler", -19 + 16 * j, 37, 16, 10, 15.4, (C, C, W.BLUE), off=0.5 * (j % 2))
    e.box("box", -34, 32, 0, 14, 34, 28, C)
    for h in range(5):
        e.tube("chimney", 46, 44 + 17 * h, 6.5, 7, 16.5, (W.BLUE,), v=e.d, ref=e.f, thick=3)
    e.tube("crown", 46, 128, 9, 9, 9, (C,), v=e.d, ref=e.f, tilt=-0.7, thick=3)
    for g in (-1, 1):
        w.part = "rod"
        stick(w, e.p(-28, 50, 19 * g), e.p(8, 36, 24 * g), 8 * e.K, 8 * e.K, B)
        stick(w, e.p(8, 36, 25 * g), e.p(28, 16, 25 * g), 3 * e.K, 3 * e.K, W.BLUE)
    w.part = "smoke"
    for m in range(7):
        r = 13 + 4 * m
        e.tube("smoke", 38 - 25 * m, 146 + 6 * m + 3 * math.sin(m), r, 6, 17, (W.BLUE,), tilt=0.0, off=0.3 * m, thick=5)
    # and what it is pulling
    e.box("cart", -66, 24, 0, 34, 4, 34, C)
    for g in (-1, 1):
        e.box("cart", -66, 32, 17 * g, 34, 14, 4, C)
    e.tube("barrel", -72, 36, 10, 8, 20, (B, W.BLUE), v=e.s, ref=e.d, thick=3)
    e.wheel(-66, 11, 20, C, 9)
    person(w, e.p(-52, 26), e.d, e.f, B, B, (1.5, 0.6), 0.52 * e.K)


def others(w):
    # 1: it is very fast, and it has just gone off again
    e = Local(w, 610, 27, 2.0)
    e.box("box", 0, 22, 0, 84, 6, 36, A)
    for a in (-28, 28):
        e.wheel(a, 19, 21, A, 12)
    for h in range(3):
        e.tube("boiler", -30, 34 + 19 * h, 14, 8, 18, (A, W.BLUE), v=e.d, ref=e.f, off=0.5 * h)
    e.tube("chimney", 34, 52, 5, 6, 56, (A,), v=e.d, ref=e.f, thick=3)
    w.part = "bang"
    for k, v in enumerate(W.fibonacci(22)):
        u = W.unit(X * v[0] + Y * v[1] + Z * v[2] + e.d * 0.5)
        w.plate(e.p(-30, 88) + u * (54 + 26 * (k % 3)), W.tangent_pair(u)[0], u, (13, 9, 38), C if k % 3 else W.BLUE)
    # 2: it is a good engine and it is too fat
    e = Local(w, 1210, -27, 2.2)
    e.wheel(24, 20, 21, B, 12)
    e.wheel(-22, 20, 21, B, 12)
    for j in range(5):
        e.tube("boiler", -34 + 17 * j, 45, 21, 10, 16.4, (B, B, W.BLUE), off=0.5 * (j % 2))
    for h in range(3):
        e.tube("chimney", 40, 72 + 17 * h, 7, 7, 16.5, (B,), v=e.d, ref=e.f, thick=3)
    person(w, e.p(-58, 24), e.d, e.f, C, B, (1.4, 1.4), 0.5 * e.K)
    e.box("cart", -58, 22, 0, 30, 4, 34, B)
    # 3: the one with the horse in it
    e = Local(w, 1830, 27, 2.5)
    for a in (-30, 30):
        e.wheel(a, 13, 22, W.BLUE, 11)
    w.part = "belt"
    for m in range(9):
        if m in (4, 5):                                           # there it goes
            w.plate(e.p(-36 + 9 * m, 21 + 0.9 * m - 11), e.v(-0.6 + 1.2 * (m == 5), 1), e.f, (32 * e.K, 3 * e.K, 9 * e.K), C)
            continue
        w.plate(e.p(-36 + 9 * m, 21 + 0.9 * m), e.d, e.f, (32 * e.K, 3 * e.K, 7 * e.K), C)
    for g in (-1, 1):
        w.part = "rail"
        for y in (40, 58):
            stick(w, e.p(-44, y - 3, 19 * g), e.p(44, y + 4, 19 * g), 3.4 * e.K, 3.4 * e.K, C)
        for a in (-42, 0, 42):
            stick(w, e.p(a, 20, 19 * g), e.p(a, 62, 19 * g), 3.4 * e.K, 3.4 * e.K, C)
    f, u = e.v(1, 0.14), e.v(-0.14, 1)                            # who would like to get off
    w.part = "horse"
    K = e.K
    for m in (-1, 1):
        w.plate(e.p(-1, 48) + f * 11 * m * K, u, f, (18 * K, 19 * K, 21 * K), B)
        for g in (-1, 1):
            low = 21 if m < 0 else 30
            w.plate(e.p(-1, 48) + (f * 16 * m + e.s * 6 * g - u * (8 + low / 2)) * K, f, W.unit(u + f * 0.3 * g), (6 * K, 6 * K, low * K), B)
    n = W.unit(f + u * 1.1)
    w.plate(e.p(-1, 48) + (f * 25 + u * 17) * K, W.unit(u - f * 0.9), n, (10 * K, 11 * K, 28 * K), B)
    w.plate(e.p(-1, 48) + (f * 38 + u * 27) * K, u, W.unit(f - u * 0.5), (9 * K, 10 * K, 23 * K), B)
    for g in (-1, 1):
        w.plate(e.p(-1, 48) + (f * 31 + u * 37 + e.s * 4 * g) * K, f, u, (3.4 * K, 3 * K, 9 * K), B)
    w.part = "mane"
    w.plate(e.p(-1, 48) + (f * 17 + u * 23) * K, W.unit(u - f * 0.9), n, (4 * K, 8 * K, 27 * K), W.BLUE)
    w.plate(e.p(-1, 48) + (f * -25 + u * 1) * K, W.unit(f - u * 0.2), u, (6 * K, 6 * K, 25 * K), W.BLUE)
    # 4: this one fell off its cart on the way here
    e = Local(w, 2450, -27, 2.0)
    e.w.part = "box"
    e.f, e.d = W.unit(e.f + e.d * 0.18), W.unit(e.d - e.f * 0.18)
    e.wheel(24, 16, 21, A, 11)
    e.wheel(-22, 16, 21, A, 11)
    e.box("box", 0, 28, 0, 76, 6, 34, C)
    for h in range(3):
        e.tube("boiler", 0, 40 + 19 * h, 18 - 3 * h, 9, 18, (C, W.BLUE), v=e.d, ref=e.f, off=0.5 * h)
    for g in (-1, 1):
        person(w, e.p(-10, 0, 0) + e.s * 86 * g, e.d, -e.s * g, B, A, (1.6, 0.8), 0.9)


def rails(w):
    n = 60
    for z in (-27, 27):
        for k in range(n):
            x = math.tau * (R + 40) * k / n
            d, f, s = axes(x, z)
            w.part = "track"
            for g in (-1, 1):
                w.plate(d * (rise(d) + 9) + s * 19 * g, d, f, (6, 7, math.tau * (R + 20) / n * 0.96), W.BLUE)
            w.part = "sleeper"
            w.plate(d * (rise(d) + 4), d, s, (13, 5, 50), C)


def stands(w):
    # everybody, in their best hat
    n = 0
    for g in (-1, 1):
        for k in range(12):
            if (k + (g > 0)) % 2:
                continue
            x = math.tau * (R + 40) * k / 12 + 60 * g
            for h in range(4):
                z = g * (HALF + 40 + 30 * h)
                d, f, s = axes(x, z)
                w.part = "bench"
                y = rise(d) + 14 + 24 * h
                w.plate(d * y, d, f, (27, 6, 152), B if h % 2 else W.BLUE)
                w.plate(d * (y - 12) - s * g * 13, s, f, (20, 5, 152), C)
                for m in range(4):
                    if (m + h + k) % 4 == 3:
                        continue
                    n += 1
                    p = d * (y + 4) + f * (38 * (m - 1.5) + 8 * math.sin(n))
                    person(w, p, d, -s * g, (A, B, C, W.BLUE)[n % 4], W.BLUE if n % 4 != 3 else B, (2.6, 0.5) if n % 3 == 0 else (0.5, 0.6), 0.52)
                    w.part = "top"
                    w.plate(p + d * 60, d, f, (11, 21, 11), B if n % 4 != 1 else W.BLUE)
            if k % 4 == 0:
                w.part = "flag"
                d, f, s = axes(x, g * (HALF + 158))
                stick(w, d * (rise(d) + 4), d * (rise(d) + 236), 7, 7, W.BLUE)
                w.plate(d * (rise(d) + 214) + f * 33, s, f, (38, 4, 60), A if g > 0 else C)

    def clear(d, x, z):
        return abs(z) < 250

    def put(k, d, x, z):
        f = turned(d, -S if z > 0 else S)
        c = d * (rise(d) + 4)
        if k % 3 == 0:
            w.part = "tent"
            for h, (r, y, t) in enumerate(((34, 22, 0.05), (26, 58, 0.95), (9, 84, 1.3))):
                hoop(w, c + d * y, d, f, r, 8, (40, 38, 26)[h], 5, (A, W.BLUE) if z > 0 else (C, W.BLUE), tilt=t)
            return
        w.part = "leaf"
        for h in range(3):
            hoop(w, c + d * (62 + 23 * h), d, f, (29, 34, 20)[h], 7, 25, 9, (A,), off=0.5 * (h % 2), tilt=(-0.3, 0.1, 0.7)[h])
        w.part = "trunk"
        stick(w, c, c + d * 56, 12, 12, B)
    spread(w, 104, clear, put)


def field(w):
    def paint(d, i, h):
        x, z = flat(d)
        if abs(z) < HALF:
            return ("land", W.BLUE if (i + h) % 3 else C, False, 0)
        if z > 400:                                               # the corn is nearly ready, and nobody is looking at it
            return ("land", C, (i + h) % 2 == 0, 0)
        return ("land", (A if z > 0 else B) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    rocket(w)
    others(w)
    rails(w)
    stands(w)
    field(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rocket(w)
    others(w)
    rails(w)
    stands(w)
    field(w)
    core(w)
    air.fill(w, "barrel", "train", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="wheel")
    land.first(w, "hat", "arm", "man", "top", "mane", "horse", "rod", "spoke", "wheel", "barrel", "crown", "chimney", "boiler", "box", "cart", "belt", "rail", "smoke", "bang", "bench", "flag", "sleeper", "track", "tent", "leaf", "trunk", "land", "core", "core")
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
    "whole": look(F * 420 + S * 900 + UP * 960, UP * 500, 104, UP),
    "yellow": look(at(260, 150, 260), at(10, -20, 150), 104, UP),
    "horse": look(at(1780, 210, 215), at(1830, 27, 130), 104, axes(1830, 0)[0]),
    "track": look(at(-420, 27, 120), at(-120, 0, 90), 104, axes(-420, 0)[0]),
    "bang": look(at(860, 170, 240), at(600, 20, 130), 104, axes(860, 0)[0]),
    "far": look(-F * 860 - S * 760 + UP * 420, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Viaduct", "cytoplasm": ("Upstairswindows", "streams"), "sky": "Edge"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Coneflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Toucan", "Time", 4), ("Cicada", "Charge", 4), ("Grasshopper", "Space", 3), ("Corythosaurus", "Mass", 2), ("Parasaurolophus", "Time", 2))]
HIVES = []
