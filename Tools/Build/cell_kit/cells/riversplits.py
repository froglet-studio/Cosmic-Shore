"""A river that comes to a fork and can not make up its mind.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "riversplits"
SEED = 4876
NAME = "Well, Which Did We Say"
DESCRIPTION = "It was all right until the big rock. Now it can not make up its mind. Well, which did we say. Half of it has sat down. There is a duck that has been both ways and it is not telling."
ORIGIN = {
    "maker": "a river, as far as the big rock",
    "today": "two ways to go",
    "needs": "a duck that will not say",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)



def tube(w, pts, r, hue, part, tile=36):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        n = max(1, round(L / 42))
        for m in range(n):
            w.part = part
            hoop(w, a + v * L * (m + 0.5) / n, v, S if abs(v @ S) < 0.9 else F, r, max(6, round(math.tau * r / tile)), L / n * 0.96, 13, hue if m % 2 else hue[:1], tilt=0, off=m % 2)


def puff(w, c, u, f, r, hue, part, seed=0, tile=0.62, n=13, alt=W.BLUE):
    """a lump of cloud"""
    g = np.cross(u, f)
    for j in range(n):
        y = 1 - 2 * (j + 0.5) / n
        b = 2.39996 * j + seed
        q = math.sqrt(1 - y * y)
        o = u * y + f * q * math.cos(b) + g * q * math.sin(b)
        w.part = part
        w.plate(c + o * r, o, turned(o, u + f * 0.4), (r * tile, 12, r * tile), hue if j % 5 else alt)


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def low(x, y):
    return math.sqrt(max(1.0, R * R - x * x - y * y)) - R


def rise(d):
    return R + 12 + 34 * smooth(70, 150, abs(way(d)))


def path(t, side=0):
    """down the middle until the rock, and then one way or the other; t is the angle from UP"""
    y = 60 * math.sin(2.2 * t)
    if t > -0.2:
        y = 60 * math.sin(2.2 * -0.2) * (1 - smooth(-0.2, 0.5, t)) + side * 300 * smooth(-0.1, 0.95, t) * (1 - 0.35 * smooth(1.3, 2.5, t))
    return y


def way(d):
    """how far it is to the nearest bit of river bed"""
    t = math.atan2(d @ F, d @ UP)
    if t < -2.2:
        t += math.tau
    y = float(d @ S) * R
    if t > 2.7:
        t2 = t - math.tau
        return y - path(max(-3.5, t2))
    if t < -0.2:
        return y - path(t)
    return min((y - path(t, 1), y - path(t, -1)), key=abs)


def strip(w, t0, t1, side, half, hue, high, part):
    n = max(2, round((t1 - t0) * R / 40))
    k = round(2 * half / 38)
    for i in range(n):
        t = t0 + (t1 - t0) * (i + 0.5) / n
        c, d, f, s = at_(t, path(t, side), 0)
        c2 = at_(t + 0.02, path(t + 0.02, side), 0)[1]
        g = W.unit(turned(d, c2 - d))
        q = np.cross(d, g)
        for j in range(k):
            y = half * (2 * (j + 0.5) / k - 1)
            w.part = part
            w.plate(d * (R + high + 5 * math.sin(1.9 * i + j)) + q * y, W.unit(d + g * 0.12 * math.cos(1.9 * i + j)), g, (2 * half / k * 0.96, 9, (t1 - t0) * R / n * 0.99), hue if (i + 2 * j) % 5 else W.BLUE)


def somebody(w, c, u, f, k, up_, look_):
    """what a river looks like when it stands up to think"""
    s = np.cross(u, f)
    prof = ((132, 0), (112, 36), (94, 72), (82, 108), (76, 144), (76, 180), (80, 216), (84, 252), (76, 288), (58, 322))
    for h, (r, z) in enumerate(prof[:up_]):
        w.part = "water"
        hoop(w, c + u * (z + 20) * k, u, f, r * k, round(math.tau * r * k / 40), 35 * k, 13, (A, A, A, W.BLUE) if h % 2 else (A, A, W.BLUE), tilt=(1.4, 0.9, 0.5, 0.2, 0, 0, -0.1, 0, 0.4, 0.8)[h], off=h % 2)
    top = prof[up_ - 1][1] + 40
    m0 = c + u * (top + 62) * k
    g = W.unit(f + s * look_)
    q = np.cross(u, g)
    orb(w, m0, u, g, 72 * k, ((A, A, W.BLUE), (A,)), "head", 7, 32 * k)
    for m in range(13):                                           # its hair is a wave
        for j in range(3):
            w.part = "foam"
            w.plate(m0 + u * (52 + 15 * math.sin(0.25 * m * math.pi)) * k + q * (-66 + 11 * m) * k - g * (18 - 25 * j) * k + u * 14 * j * k * math.sin(0.25 * m * math.pi), W.unit(u + g * 0.4 * j), W.unit(q + u * 0.4 * math.cos(m)), (22 * k, 11, 22 * k), W.BLUE if (m + j) % 3 else C)
    for e in (-1, 1):
        w.part = "face"
        w.plate(m0 + W.unit(g + q * 0.38 * e + u * 0.14) * 80 * k, g, u, (15 * k, 11, 25 * k), B)
        w.plate(m0 + W.unit(g + q * 0.40 * e + u * 0.52) * 80 * k, g, W.unit(q * e + u * (0.45 if e > 0 else -0.1)), (10 * k, 11, 34 * k), B)
    w.part = "face"
    w.plate(m0 + W.unit(g + q * 0.08 - u * 0.36) * 80 * k, g, W.unit(q + u * 0.2), (11 * k, 11, 32 * k), B)
    return top, s


def rest(w):
    strip(w, -3.5, -0.34, 0, 92, A, 26, "river")                  # it was all right until the big rock
    d = W.unit(P(196, 0, low(196, 0)))                            # the rock
    f = turned(d, F)
    for h, r in enumerate((104, 98, 86, 70, 48, 22)):
        w.part = "rock"
        hoop(w, d * (R + 34 + 42 * h), d, f, r * (1 + 0.05 * math.sin(3 * h)), max(6, round(math.tau * r / 50)), 46, 21, (B, B, W.BLUE), tilt=(0, 0.1, 0.3, 0.6, 1.0, 1.8)[h], off=h % 2)
    c = P(-30, 0, -4)                                             # now it can not make up its mind
    top, s = somebody(w, c, UP, F, 1.05, 10, 0.55)
    k = 1.05
    q = c + UP * 268 * k
    tube(w, [q + S * 80, P(20, 210, 230), P(110, 290, 262)], 23, (A, A, W.BLUE), "arm", 25)      # that way, it thinks
    for m in range(4):
        w.part = "arm"
        w.plate(P(110, 290, 262) + W.unit(F + S * 0.8) * (24 + 30 * (m == 1)) + UP * (12 * (m - 1.5)), UP, W.unit(F + S * 0.8), (13, 12, 40 if m == 1 else 25), A)
    tube(w, [q - S * 80, P(50, -140, 200), P(66, -22, 326)], 23, (A, A, W.BLUE), "arm", 25)      # or was it, and it is holding its chin
    b = at_(0.62, path(0.62, -1) * 0.94, 0)                       # half of it has sat down
    g = W.unit(turned(b[1], UP * R - b[0]))
    s1 = np.cross(b[1], g)
    c1 = b[1] * (R + 20)
    somebody(w, c1, b[1], g, 0.72, 7, -0.4)
    for e in (-1, 1):
        tube(w, [c1 + b[1] * 60 + s1 * 44 * e, c1 + b[1] * 92 + s1 * 56 * e + g * 96, c1 + b[1] * 10 + s1 * 60 * e + g * 128], 23, (A, A, W.BLUE), "arm", 25)
    strip(w, 0.24, 2.64, 1, 78, C, 20, "bed")                     # they are both dry, and they both look all right
    strip(w, 0.24, 2.64, -1, 78, C, 20, "bed")
    for i in range(9):                                            # a post with two arms, and there is nothing on them
        w.part = "post"
        if i < 5:
            w.plate(d * (R + 262 + 38 * i), f, d, (17, 17, 36), W.BLUE)
        else:
            e = 1 if i % 2 else -1
            for m in range(3):
                w.plate(d * (R + 410 + 27 * (i // 7)) + W.unit(np.cross(d, f) * e + f * 0.3) * (28 + 41 * m) , f, W.unit(np.cross(d, f) * e + f * 0.3), (25 - 7 * (m == 2), 9, 40), C)
    a = at_(1.05, path(1.05, 1), 0)                               # the duck
    dd, ff = a[1], W.unit(-a[2] + a[3] * 0.3)
    db = dd * (R + 66)
    for m in range(5):
        r = (18, 33, 38, 31, 15)[m]
        w.part = "duck"
        hoop(w, db + ff * (-52 + 25 * m) + dd * (13 if m == 0 else 0), ff, dd, r, 9, 25, 10, (W.BLUE, B, W.BLUE), tilt=0, off=m % 2)
    orb(w, db + ff * 62 + dd * 58, dd, ff, 25, ((B,), (B, W.BLUE)), "duck", 5, 17)
    tube(w, [db + ff * 46 + dd * 14, db + ff * 58 + dd * 42], 14, (W.BLUE,), "duck", 14)
    w.part = "duck"
    w.plate(db + ff * 98 + dd * 54, dd, ff, (25, 9, 31), C)
    for e in (-1, 1):
        w.plate(db + ff * 74 + dd * 66 + np.cross(dd, ff) * 21 * e, np.cross(dd, ff) * e, ff, (8, 6, 9), W.BLUE)
    for i in range(8):                                            # everybody behind it has had to stop
        t = -0.62 - 0.32 * i
        c0, d0, f0, s0 = at_(t, path(t) + 40 * (-1) ** i, 0)
        for m in range(5):
            x = (m - 2) / 2
            for e in (-1, 1):
                w.part = "boat"
                w.plate(d0 * (R + 48 + 9 * x * x) + f0 * 48 * x + s0 * (21 - 11 * x * x) * e, W.unit(s0 * e + f0 * 0.4 * x), f0, (28, 9, 25), (C, B)[i % 2])
        for h in range(4):
            w.part = "sail"
            w.plate(d0 * (R + 86 + 34 * h) + f0 * (6 - 6 * h), s0, d0, (74 - 18 * h, 8, 33), (B, C)[i % 2] if h % 2 else W.BLUE)

    def clear(d, x, z):
        return abs(way(d)) < 158 or d @ UP > 0.86

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if d @ S > 0 and d @ F > 0 or k % 4 == 0:                 # one way there is a town, and the other way there is not
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 2], C, 1 + k % 3 // 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 104, clear, put)
    ground(w, rise, 52, lambda d, i, h: None if abs(way(d)) < 74 else ("land", ((B if (h // 3) % 2 else (A if d @ S < 0 else C))) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if math.cos(q) > 0 else C) if int((lat + 1.6) * 6) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="post")
    land.first(w, "face", "foam", "duck", "arm", "head", "water", "rock", "post", "boat", "sail", "bed", "river", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(620, -420, 480), P(40, 0, 120), 108, UP),
    "mind": look(P(330, 130, 330), P(-30, 0, 290), 104, UP),
    "sat": look(P(120, -40, 180), P(280, -190, 10), 106, UP),
    "behind": look(at_(-0.95, -40, 230)[0], P(-30, 0, 200), 108, at_(-0.6)[1]),
    "duck": look(at_(0.60, 230, 230)[0], at_(1.10, 190, 60)[0], 104, at_(0.8)[1]),
    "queue": look(at_(-2.7, 60, 190)[0], at_(-1.7, 0, 70)[0], 108, at_(-2.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Lilypads", "cytoplasm": ("Pond", "streams"), "sky": "Smoke"}
FLORA = [
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "WaterHyacinth", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manatee", "Charge", 2), ("WaterBug", "Mass", 4), ("Chelodina", "Time", 4), ("Matamata", "Space", 4), ("Pipa", "Charge", 4))]
HIVES = []
