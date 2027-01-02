"""a hill asleep in a hammock between two mountains, with a village on it
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillhammock"
SEED = 4798
NAME = "Whatever You Do, Do Not Rock It"
DESCRIPTION = "The hill has got itself a hammock. It is slung between two mountains and it is having ten minutes. There is a village on it, and they have been told to walk in the middle. Whatever you do, do not rock it. Mrs Bell has gone to the edge to see. The soup has gone down one end."
ORIGIN = {
    "maker": "a hill, which has been up since the ice",
    "today": "two mountains, and some canvas",
    "needs": "ten minutes",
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


T0 = 0.66
TIP = 965


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


XT, ZT = TIP * math.sin(T0), TIP * math.cos(T0) - R - 12          # the top of a mountain
XE = 446


def half(x):
    return 34 + 166 * (1 - (abs(x) / XE) ** 2.6)


def slung(x, y):
    q = abs(x) / XE
    return ZT - 22 - 100 * (1 - q * q) + 74 * (y / 200) ** 2


def canvas(w):
    nx = 21
    for i in range(nx):
        x = -XE + 2 * XE * (i + 0.5) / nx
        k = max(3, round(2 * half(x) / 44))
        for j in range(k):
            y = half(x) * (2 * (j + 0.5) / k - 1)
            e = 3
            a = P(x + e, y, slung(x + e, y)) - P(x - e, y, slung(x - e, y))
            b = P(x, y + e, slung(x, y + e)) - P(x, y - e, slung(x, y - e))
            w.part = "canvas"
            w.plate(P(x, y, slung(x, y)), W.unit(np.cross(a, b)), W.unit(a), (2 * half(x) / k * 0.98, 11, 2 * XE / nx * 1.02), C if (i // 2) % 3 else W.BLUE)
        for e in (-1, 1):                                         # a fringe
            w.part = "fringe"
            y = (half(x) + 4) * e
            w.plate(P(x, y, slung(x, y) - 23), S, UP, (24, 5, 32), W.BLUE if i % 2 else C)
    for e in (-1, 1):
        for j in range(5):                                        # and it is tied on
            y = (j - 2) * 15
            p, q = P(XE * e, y, slung(XE, y)), UP * (R + 12 + ZT - 30) + F * (XT - 14) * e
            w.part = "rope"
            for m in range(3):
                w.plate(p + (q - p) * (m + 0.5) / 3, UP, W.unit(q - p), (6, 7, float(np.linalg.norm(q - p)) / 3 * 0.92), W.BLUE)


XH, BH, HH = 338, 140, 176


def skin(x, a):
    """the hill, on its back"""
    k = math.sqrt(max(0.0, 1 - (x / XH) ** 2)) ** 0.8
    lump = 1 + 0.16 * math.sin(x / 62 + 0.8)
    y = BH * k * math.cos(a)
    return P(x, y, slung(x, y * 0.7) + 16 + HH * k * lump * math.sin(a))


def hill(w):
    nx = 17
    for i in range(nx):
        x = -XH + 2 * XH * (i + 0.5) / nx
        k = math.sqrt(max(0.0, 1 - (x / XH) ** 2)) ** 0.8
        n = max(3, round((math.pi * (BH + HH) / 2 * k) / 43))
        for j in range(n):
            a = math.pi * (j + 0.5) / n
            u = skin(x + 4, a) - skin(x - 4, a)
            v = skin(x, a + 0.04) - skin(x, a - 0.04)
            L = float(np.linalg.norm(skin(x, a + math.pi / n / 2) - skin(x, a - math.pi / n / 2)))
            o = W.unit(np.cross(u, v))
            w.part = "hill"
            w.plate(skin(x, a), o, W.unit(u), (L * 0.96, 13, min(60, 2 * XH / nx * float(np.linalg.norm(u)) / 8 * 0.95)), A if (i * 2 + j) % 7 else W.BLUE)

    def on(x, a, off=0):
        u = W.unit(skin(x + 4, a) - skin(x - 4, a))
        v = W.unit(skin(x, a + 0.04) - skin(x, a - 0.04))
        o = W.unit(np.cross(u, v))
        if o @ UP < 0:
            o = -o
        return skin(x, a) + o * off, o, u, v
    for e in (-1, 1):                                             # fast asleep
        p, o, u, v = on(246, 1.571 + 0.52 * e, 13)
        for m in range(3):
            w.part = "face"
            w.plate(p + v * 19 * (m - 1) - u * (9 if m == 1 else 0), o, W.unit(v + u * 0.45 * (m - 1)), (12, 13, 20), B)
        w.plate(p + u * 34, o, W.unit(v + u * 0.2 * e), (11, 15, 44), C)
    p, o, u, v = on(214, 1.571, 24)
    w.part = "face"
    w.plate(p, o, u, (32, 44, 48), A)
    p, o, u, v = on(158, 1.571, 14)
    hoop(w, p, o, u, 22, 7, 19, 12, (B, W.BLUE), tilt=0)
    for k in range(4):                                            # you can hear it from Leek
        c = P(150 - 26 * k, 26 * math.sin(2 * k), 0) + UP * (float(p @ UP) - R - 12 + 72 + 48 * k)
        g, s = 1 + 0.22 * k, S
        w.part = "snore"
        for z in (-1, 1):
            w.plate(c + UP * 15 * g * z, F, s, (8 * g, 7, 34 * g), C if k % 2 else W.BLUE)
        w.plate(c, F, W.unit(UP + s * 1.05), (7 * g, 7, 30 * g), C if k % 2 else W.BLUE)
    for e in (-1, 1):                                             # its feet
        c = P(-352, 40 * e, slung(352, 0) + 44)
        w.part = "foot"
        for h in range(3):
            hoop(w, c + UP * 30 * h - F * 7 * h, W.unit(UP - F * 0.25), F, 25 - h, 7, 28, 12, (A, W.BLUE) if h == 1 else (A,), tilt=0)
        for m in range(4):
            w.plate(c + UP * 92 - F * 26 + S * (m - 1.5) * 12, F, UP, (10, 13, 18), C)
    for k in range(5):                                            # one arm has come out
        x = 96
        y = -half(x) - 20 + 3 * k
        c = P(x + 5 * k, y, slung(x, half(x)) + 22 - 38 * k)
        w.part = "foot"
        hoop(w, c, UP, F, 21 - k, 7, 36, 11, (A, A, W.BLUE), tilt=0)
    for m in range(4):
        w.plate(P(104 + 10 * m, -half(96) - 6, slung(96, half(96)) - 172), S, UP, (8, 10, 26), A)
    for i, x in enumerate(range(-240, 121, 60)):                  # the village
        for e in (-1, 1):
            p, o, u, v = on(x, 1.571 + 0.60 * e, 4)
            q = W.unit(o + UP * 0.8)
            hs(w, p + UP * 6, q, W.unit(-v * e - q * (-v * e @ q)), (C, W.BLUE, B)[(i + e) % 3], (B, C, C)[(i + e) % 3], 1 + (i + (e > 0)) % 2, 0.72, A)
        p, o, u, v = on(x + 28, 1.571, 6)                         # walk in the middle
        q = W.unit(o + UP * 2)
        w.part = "folk"
        person(w, p, q, W.unit(u - q * (u @ q)), (B, C, W.BLUE)[i % 3], C if i % 3 != 1 else B, (1.3, 1.3), 0.6)
    p = P(-60, half(-60) - 14, slung(-60, half(-60)) + 8)         # Mrs Bell
    w.part = "folk"
    person(w, p, UP, S, B, W.BLUE, (0.9, 0.9), 0.8)
    c = P(-404, 0, slung(404, 0) + 14)                            # the soup
    w.part = "soup"
    hoop(w, c + UP * 14, W.unit(UP - F * 0.3), S, 27, 8, 30, 9, (C, W.BLUE), tilt=-0.3)
    for m in range(6):
        w.plate(P(-410 + 4 * m, 46 + 5 * m, slung(410, 40) - 14 - 34 * m), S, UP, (24 - 2 * m, 9, 31), C)


def mountains(w):
    for e in (-1, 1):
        d = W.unit(UP * math.cos(T0) + F * e * math.sin(T0))
        H = TIP - R - 12
        f = W.unit(UP - d * (UP @ d))
        n = 11
        for h in range(n):
            q = (h + 0.5) / n
            r = 176 * (1 - q) ** 1.1 + 20
            r2 = 176 * max(0.001, 1 - q - 0.05) ** 1.1 + 20
            r1 = 176 * (1 - q + 0.05) ** 1.1 + 20
            w.part = "mount"
            hoop(w, d * (R + 12 + H * q), d, f, r, max(5, round(math.tau * r / 45)), H / n * 1.02, 14, (W.BLUE,) if q > 0.8 else (B, B, W.BLUE, B, B) if h % 2 else (B,), tilt=math.atan((r1 - r2) / (0.1 * H)), off=h % 2)
        w.part = "knot"
        hoop(w, d * (TIP - 40), d, f, 44, 9, 15, 13, (C,), tilt=0)
        hoop(w, d * (TIP - 60), d, f, 50, 10, 15, 13, (C, W.BLUE), tilt=0)


def rest(w):
    def clear(d, x, z):
        return any(d @ W.unit(UP * math.cos(T0) + F * e * math.sin(T0)) > 0.915 for e in (-1, 1)) or d @ UP > 0.95

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3:
            for h, r in ((0, 33), (1, 26), (2, 16)):
                w.part = "tree"
                hoop(w, c + d * (38 + 31 * h), d, f, r, 7 - h, 33, 10, (A, A, W.BLUE) if k % 2 else (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, C)[k % 3], (B, C, A)[k % 3], 1 + k % 2, 0.95, A)
    spread(w, 166, clear, put)
    for k in range(9):                                            # some people underneath, being quiet
        c, d, f, s = at_(-0.26 + 0.065 * k, 62 * (1 if k % 2 else -1) + 9 * math.sin(k), 0)
        w.part = "folk"
        person(w, c, d, W.unit(f * (1 if k % 3 else -1)), (C, W.BLUE, B)[k % 3], (B, C, W.BLUE)[k % 3], (0.4, 2.6), 0.95)

    def paint(d, i, h):
        y = float(d @ S)
        if abs(y - 0.05 * math.sin(4 * math.atan2(d @ F, d @ UP))) < 0.07:
            return ("path", C if i % 4 else W.BLUE, False, 0)
        return ("land", ((C if y > 0.45 or y < -0.45 else A) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B, A)[int((lat * 3 + 0.5 * math.sin(3 * q)) % 2)], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hill(w)
    canvas(w)
    mountains(w)
    rest(w)
    core(w)
    air.fill(w, "palm", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="tree")
    land.first(w, "face", "snore", "folk", "soup", "rope", "knot", "fringe", "foot", "window", "door", "house", "roof", "hill", "canvas", "mount", "tree", "path", "land", "core", "core")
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
    "whole": look(S * 960 + UP * 760 + F * 160, UP * 560, 106, UP),
    "side": look(P(120, 520, 260), P(-20, 0, 190), 106, UP),
    "under": look(at_(0.57, -12, 110)[0], P(-90, 0, 96), 112, UP),
    "face": look(P(120, 190, 480), P(215, 0, 330), 104, F),
    "village": look(P(-330, 70, 460), P(0, 0, 300), 104, UP),
    "mountain": look(P(720, -230, 420), P(150, 0, 220), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Contours", "cytoplasm": ("Birdsong", "layers"), "sky": "Itwasntverysteep"}
FLORA = [
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.05},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ammon", "Time", 3), ("Diplodocus", "Charge", 2), ("Rupicola", "Space", 4), ("Kentrosaurus", "Mass", 2), ("Styracosaurus", "Time", 2))]
HIVES = []
