"""The people who put the colour back every morning, before you can see that it has gone.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "colourputback"
SEED = 4695
NAME = "That Was Never That Blue"
DESCRIPTION = "It drains out in the night and runs down to the sea. They have it all in buckets. Grass goes first because there is such a lot. One man does only post boxes. They have to be quick and there is some of it that never gets done, and that is what pigeons are. The tigers are done asleep by somebody very brave. A girl has got a rainbow to do from memory. The sea always takes too much. There is a street they did not get to and the people in it think that it is Monday. Somebody has done a cat green and is hoping. Fly down the line between the part with colour and the part without, along the ladders, and out over the buckets."
ORIGIN = {
    "maker": "forty of them, before anybody is up",
    "today": "all of it, in buckets",
    "needs": "one more minute",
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


def edge(z):
    """how far they have got"""
    return 0.0 + 0.11 * math.sin(z / 70) + 0.05 * math.sin(z / 27 + 1)


def rise(d):
    return R + 10 + 11 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z) + 1)


def done(d):
    t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
    return t < edge(z)


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def painter(w, c, d, f, hue, reach):
    s = np.cross(d, f)
    person(w, c, d, f, W.BLUE, hue, (0.5, reach), 0.95)
    w.part = "brush"
    w.plate(c + d * 88 + s * 26 + f * 30, d, W.unit(f + d * 0.4), (6, 6, 34), C if hue != C else B)
    w.plate(c + d * 98 + s * 26 + f * 53, d, W.unit(f + d * 0.4), (13, 9, 18), hue)


def bucket(w, c, d, f, k, hue):
    w.part = "bucket"
    for h in range(2):
        hoop(w, c + d * (13 + 22 * h) * k, d, f, (17 + 4 * h) * k, 8, 22 * k, 6 * k, (W.BLUE,), tilt=-0.2)
    w.part = "paint"
    w.plate(c + d * 41 * k, d, f, (30 * k, 7 * k, 30 * k), hue)


def line(w):
    """it is quick work"""
    for k in range(-6, 7):
        z = 66 * k
        t = edge(z)
        hue = (A, C, B)[k % 3]
        c, d, f, s = put_(t + 0.02, z + 12)
        w.part = "painter"
        if k % 2:                                                 # along the ladders
            v = W.unit(d - f * 0.34)
            q = put_(t + 0.12, z)[0]
            w.part = "ladder"
            for e in (-1, 1):
                for i in range(6):
                    w.plate(q + s * 17 * e + v * (22 + 42 * i), s, v, (6, 8, 40), C)
            for i in range(10):
                w.plate(q + v * (24 + 24 * i), W.unit(np.cross(v, s)), s, (6, 6, 28), C)
            w.part = "painter"
            painter(w, q + v * 128 + d * 10, d, -f, hue, 1.9)
        else:
            painter(w, c + f * 30, d, -f, hue, 1.4)
            bucket(w, c + f * 44 + s * 42, d, f, 0.8, hue)
        c, d, f, s = put_(t - 0.06, z)                            # half of this one
        w.part = "tree"
        big = 1.45
        for i in range(2):
            w.plate(c + d * (17 + 32 * i), f, d, (17, 17, 30), C)
        for h, r in ((0, 34), (1, 44), (2, 30)):
            m = 9
            for j in range(m):
                a = math.tau * j / m
                o = f * math.cos(a) + s * math.sin(a)
                w.plate(c + d * (84 + 32 * h) + o * r * big * 0.8, W.unit(o + d * 0.5 * (h - 1)), W.unit(np.cross(d, o)), (30, 10, math.tau * r * big * 0.8 / m * 0.9), hue if o @ f < 0.15 else W.BLUE)


def rainbow(w):
    """a girl has got this to do from memory"""
    c0 = 0.86
    for r in range(4):
        n = 30
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            q = 212 + 27 * r
            p, d, f, s = at_(c0, -20 - q * math.cos(a), 6)
            u = at_(c0, 0)[1]
            s0 = at_(c0, 0)[3]
            p = u * (R + 6) + s0 * (-20 - q * math.cos(a)) + u * q * math.sin(a) * 1.1
            o = W.unit(-s0 * math.cos(a) + u * math.sin(a) / 1.1)
            v = W.unit(np.cross(o, F * math.cos(c0) - UP * math.sin(c0)))
            w.part = "rainbow"
            w.plate(p, o, v, (30, 22, math.pi * q / n * 0.98), (B, A, W.BLUE, C)[r] if i < 19 else W.BLUE)
    a = math.pi * 19.4 / 30
    u, f0, s0 = at_(c0, 0)[1], at_(c0, 0)[2], at_(c0, 0)[3]
    q = 212 + 27 * 3 + 16
    c = u * (R + 6) + s0 * (-20 - q * math.cos(a)) + u * q * math.sin(a) * 1.1
    w.part = "painter"
    painter(w, c, u, s0, B, 0.8)
    for i, h in enumerate((A, C, B)):
        bucket(w, c - s0 * (42 + 34 * i) + u * 14, u, f0, 0.6, h)


def tiger(w):
    """asleep, and somebody very brave"""
    c, d, f, s = put_(-0.55, -170)
    v = W.unit(s + f * 0.2)
    m = np.cross(d, v)
    w.part = "tiger"
    for i in range(8):
        w.plate(c + d * 34 + v * (24 * i - 84), v, d, (54 - 3 * abs(i - 4), 56 - 3 * abs(i - 4), 22), C if i % 2 == 0 else W.BLUE)
    w.plate(c + d * 36 + v * 128, v, d, (50, 48, 44), C)
    w.plate(c + d * 26 + v * 158, v, d, (28, 24, 18), W.BLUE)
    for e in (-1, 1):
        w.plate(c + d * 66 + v * 122 + m * 19 * e, v, d, (15, 9, 15), C)
        w.plate(c + d * 10 + v * 150 + m * 34 * e, d, v, (17, 15, 50), C)
        w.plate(c + d * 42 + v * 153 + m * 14 * e, v, m, (4, 6, 13), B)
    for i in range(6):
        w.plate(c + d * 14 - v * (102 + 17 * i) + m * 5 * i * i * 0.6, d, W.unit(-v + m * 0.24 * i), (13, 13, 19), C if i % 2 else W.BLUE)
    w.part = "painter"
    q, d, f, s = put_(-0.42, -190)
    painter(w, q, d, -f, C, 1.3)
    w.part = "cat"                                                # and is hoping
    q, d, f, s = put_(-0.3, 150)
    w.plate(q + d * 24, d, f, (22, 23, 46), A)
    w.plate(q + d * 48 + f * 26, f, d, (24, 22, 24), A)
    for e in (-1, 1):
        w.plate(q + d * 66 + f * 26 + s * 8 * e, f, d, (8, 6, 11), A)
        for g in (-1, 1):
            w.plate(q + d * 6 + f * 16 * g + s * 7 * e, f, d, (7, 7, 14), A)
    w.plate(q + d * 48 - f * 26, f, d, (7, 7, 44), A)


def yard(w):
    for k in range(34):
        t, z = 0.24 + 0.06 * (k % 9), 62 * (k // 9) - 86 + 9 * math.sin(k)
        c, d, f, s = put_(t, z)
        if k // 9 == 1:                                           # leave a way through
            continue
        bucket(w, c, d, f, 1.0 + 0.45 * ((k * 0.618) % 1), (A, C, B, A)[(k + k // 9) % 4])
    for k in range(9):                                            # it runs down to the sea
        w.part = "drain"
        for i in range(17):
            t = 1.3 + 0.075 * i
            c, d, f, s = put_(t, 60 * (k - 4) + 14 * math.sin(2 * t + k), 5)
            w.plate(c, d, f, (24, 7, 33), (A, C, B)[k % 3])


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return (abs(t - edge(z)) < 0.2 and abs(z) < 470) or (0.0 < t < 1.05 and abs(z) < 330) or (abs(z) < 290 and 1.2 < t < 2.6) or (-0.75 < t < -0.1 and (-300 < z < -40 or 90 < z < 210))

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        ok = done(d)
        g = lambda h: h if ok else W.BLUE
        if k % 5 == 0:                                            # that is what pigeons are
            w.part = "pigeon"
            for i in range(3):
                q = c + f * 34 * (i - 1) + d * 13
                w.plate(q, d, W.unit(f + np.cross(d, f) * 0.5 * (i - 1)), (13, 13, 24), W.BLUE)
                w.plate(q + d * 12 + f * 11, f, d, (8, 9, 12), W.BLUE)
        elif k % 2:
            hs(w, c + d * 3, d, f, g((B, C, A)[k // 2 % 3]), g((C, A, B)[k // 2 % 3]), 1 + k % 3 // 2, 1.0, g(A if k // 2 % 3 != 2 else C))
        else:
            w.part = "tree"
            for h, r in ((0, 24), (1, 30), (2, 17)):
                hoop(w, c + d * (36 + 21 * h), d, f, r, 8, 23, 8, (g((A, C)[k // 2 % 2]),), tilt=(h - 1) * 0.6)
            w.plate(c + d * 13, f, d, (10, 10, 26), g(C))
    spread(w, 210, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if t > 2.4:                                               # the sea always takes too much
            return ("sea", A, (i + h) % 2 == 0, 0)
        if not done(d):
            return ("bare", W.BLUE, (i + h) % 3 == 0, 0)
        q = math.sin(4 * t + z / 120) + math.cos(z / 85 - 2 * t)
        return ("grass", A if q > 0.35 else (B if q > -0.7 else C), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, C, B)[int((q + math.pi) * 3) % 3], 0) if lat > 0.5 * math.sin(3 * q) else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rainbow(w)
    line(w)
    tiger(w)
    yard(w)
    rest(w)
    core(w)
    air.fill(w, "bucket", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="leaf")
    land.first(w, "brush", "painter", "cat", "tiger", "paint", "bucket", "ladder", "rainbow", "drain", "pigeon", "window", "door", "tree", "house", "roof", "sea", "bare", "grass", "land", "core", "core")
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
    "whole": look(S * 700 + UP * 900 + F * 120, UP * 300, 104, UP),
    "line": look(at_(0.24, -400, 230)[0], at_(0.0, -20, 70)[0], 106, at_(0.05)[1]),
    "rainbow": look(at_(0.32, 0, 130)[0], at_(0.86, -20, 200)[0], 108, at_(0.6)[1]),
    "tiger": look(at_(-0.28, -20, 230)[0], at_(-0.56, -190, 40)[0], 104, at_(-0.4)[1]),
    "back": look(at_(0.72, 10, 210)[0], at_(-0.1, 0, 90)[0], 106, at_(0.3)[1]),
    "drain": look(at_(1.2, 0, 190)[0], at_(2.0, 0, 20)[0], 106, at_(1.6)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Spillikins", "cytoplasm": ("Workbench", "clumps"), "sky": "Pencil"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Solaster", "Time", 4), ("Flounder", "Space", 4), ("Hapalochlaena", "Charge", 4), ("Heterocentrotus", "Mass", 4), ("Scallop", "Space", 4))]
HIVES = []
