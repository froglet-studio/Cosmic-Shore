"""A world being thrown on a potter's wheel by two enormous hands
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "worldonwheel"
SEED = 4885
NAME = "That Was Going to Be a Vase"
DESCRIPTION = "Somebody is making a world on a potter's wheel. It was going to be a vase. There is a shelf of the ones that went wrong, and one of them has got rings where he slipped."
ORIGIN = {
    "maker": "a lump, and a lot of water",
    "today": "somebody's two hands",
    "needs": "a shelf, for the ones that went wrong",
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
    return R + 12


def hand(w, c, side, hue):
    """cupped against the clay; side is the way out from it"""
    t = np.cross(UP, side)
    for m in range(4):                                            # fingers, lying round it
        z = 74 - 46 * m
        for j in range(5):
            a = 0.24 * (j - 0.4)
            o = side * math.cos(a) + t * math.sin(a)
            r = 226 - abs(z) * 0.16
            w.part = "hand"
            w.plate(c + o * r + UP * z, o, np.cross(UP, o), (40, 32, 53), hue if (m + j) % 5 else W.BLUE)
        a = 0.24 * 4.75
        o = side * math.cos(a) + t * math.sin(a)
        w.part = "nail"
        w.plate(c + o * (226 - abs(z) * 0.16) + o * 19 + UP * z, o, np.cross(UP, o), (25, 8, 25), W.BLUE)
    for i in range(4):
        for j in range(4):
            a = -0.24 * (j + 0.9)
            o = side * math.cos(a) + t * math.sin(a)
            w.part = "hand"
            w.plate(c + o * (236 + 9 * j) + UP * (72 - 47 * i), o, np.cross(UP, o), (45, 36, 55), hue if (i + j) % 5 else W.BLUE)
    for j in range(4):                                            # a thumb, over the top
        w.part = "hand"
        w.plate(c + side * (196 - 40 * j) - t * (92 - 21 * j) + UP * (128 + 22 * j), W.unit(UP + side * (0.9 - 0.2 * j)), W.unit(-side + t * 0.5 + UP * 0.3), (43, 31, 46), hue)
    a = -0.24 * 4.9
    o = side * math.cos(a) + t * math.sin(a)
    b = c + o * 282 
    v = W.unit(-t + side * 0.65 + UP * 0.12)
    for h in range(10):
        r = 62 + 5.5 * h
        q = b + v * (22 + 45 * h)
        w.part = "sleeve" if h > 3 else "hand"
        hoop(w, q, v, UP, r + (17 if h > 3 else 0), round(math.tau * r / 42), 43, 16, ((B, B, W.BLUE) if h % 2 else (B,)) if h > 3 else (hue, hue, W.BLUE), tilt=0, off=h % 2)


def rest(w):
    c = UP * (R + 372)
    for h in range(17):                                           # it was going to be a vase
        z = -262 + 31 * h
        t = h / 16
        r = 84 + 124 * math.sin(math.pi * min(1, 0.1 + 0.86 * t)) ** 0.9 - (30 if h > 13 else 0) + (24 if h > 14 else 0)
        n = round(math.tau * r / 46)
        for i in range(n):
            a = math.tau * (i + 0.09 * h * n / 6) / n
            o = F * math.cos(a) + S * math.sin(a)
            la = z / 262
            m = math.sin(3 * a + 1.1 * h * 0.35) + math.sin(5 * a - 0.7 * h) + 0.4 * math.sin(2 * h)
            w.part = "world"
            hue = W.BLUE if abs(la) > 0.82 else (C if m > 0.35 else A)
            w.plate(c + o * (r + (9 if m > 0.35 else 0)) + UP * z, W.unit(o + UP * 0.5 * la), W.unit(np.cross(UP, o)), (30, 14, math.tau * r / n * 0.97), hue)
    for q, (r, z, hue) in enumerate(((290, 76, B), (246, 76, B), (200, 76, B), (158, 76, B), (116, 76, B), (300, 42, C))):
        n = round(math.tau * r / 52)                              # the wheel
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n
            o = F * math.cos(a) + S * math.sin(a)
            w.part = "wheel"
            if q < 5:
                w.plate(UP * (R + z) + o * r, UP, np.cross(UP, o), (40, 15, math.tau * r / n * 0.96), hue if i % 5 else W.BLUE)
            else:
                w.plate(UP * (R + z) + o * r, o, np.cross(UP, o), (46, 15, math.tau * r / n * 0.96), hue if i % 5 else W.BLUE)
    hand(w, c - UP * 20, W.unit(S + F * 0.2), C)
    hand(w, c - UP * 20, W.unit(-S - F * 0.2), C)
    for i in range(46):                                           # it goes everywhere
        a = 2.4 * i
        r = 330 + 5.0 * i
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "slip"
        w.plate(UP * (R + 96 + 150 * abs(math.sin(1.7 * i))) + o * r, W.unit(o + UP * 0.5), W.unit(np.cross(UP, o) + UP * 0.4), (14, 11, 34), A if i % 3 else W.BLUE)
    for i in range(9):                                            # the shelf, right round, for the ones that went wrong
        t = 1.34 + 0.45 * i
        c1, d, f1, s1 = at_(t, 0, 0)
        for m in range(4):
            for e in (-1, 1):
                w.part = "shelf"
                v = W.unit(d + f1 * 0.112 * (m - 1.5))
                w.plate(v * (R + 78) + s1 * 31 * e, v, turned(v, f1), (60, 15, 56), B if (m + i) % 3 else W.BLUE)
        for e in (-1, 1):
            w.part = "shelf"
            v = W.unit(d - f1 * 0.22)
            w.plate(v * (R + 42) + s1 * 40 * e, f1, d, (17, 17, 54), C)
        kk = i % 5
        r0 = 62
        p = d * (R + 90 + r0)
        for h in range(7):
            la = math.pi * ((h + 0.5) / 7 - 0.5)
            r = r0 * math.cos(la)
            z = r0 * math.sin(la)
            if kk == 1:                                           # this one went flat
                r, z = r * 1.35, z * 0.45 - 30
            if kk == 3 and h > 3:                                 # this one has got no lid
                r = r0 * 1.05
            if kk == 4:                                           # and this one is square
                r = r0 * 0.94
            u1 = W.unit(d + s1 * (0.35 if kk == 2 else 0))
            n = 4 if kk == 4 else max(5, round(math.tau * r / 26))
            w.part = "wrong"
            hoop(w, p + u1 * z, u1, f1, r, n, 27 if kk != 1 else 14, 10, ((C, A, W.BLUE), (A, B, W.BLUE), (C, C, W.BLUE), (B, A, W.BLUE), (A, C, W.BLUE))[kk], tilt=la * (0 if kk == 4 else 0.9), off=h % 2 if kk != 4 else 0)
        if kk == 2:                                               # one of them has got rings, where he slipped
            for q in range(2):
                hoop(w, p, W.unit(d + s1 * 0.35), f1, 88 + 25 * q, 17 + 4 * q, 21, 6, (B, B, W.BLUE) if q else (A,), tilt=1.57)

    def clear(d, x, z):
        return d @ UP > 0.44 or abs(d @ S) < 0.36

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        s = np.cross(d, f)
        if k % 3 == 0:                                            # brushes, and a sponge
            for h, r in enumerate((33, 37, 35, 29)):
                w.part = "pot"
                hoop(w, c + d * (18 + 30 * h), d, f, r, 9, 29, 10, (C, C, W.BLUE), tilt=0.1, off=h % 2)
            for m in range(4):
                v = W.unit(d + (f * math.cos(1.57 * m + k) + s * math.sin(1.57 * m + k)) * 0.25)
                for h in range(2):
                    w.part = "brush"
                    w.plate(c + v * (146 + 40 * h), f, v, (8, 8, 38), W.BLUE)
                w.plate(c + v * 212, f, v, (17, 17, 32), (A, B)[m % 2])
        elif k % 3 == 1:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 2], C, 1, 1.0, A)
        else:
            for h, r in enumerate((26, 40, 45, 38, 24, 28)):
                w.part = "pot"
                hoop(w, c + d * (17 + 28 * h), d, f, r, 9, 27, 10, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=(-0.4, -0.3, 0, 0.3, 0.3, -0.3)[h], off=h % 2)
    spread(w, 116, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", ((A if (h // 3) % 2 else B) if d @ UP < 0.5 else B) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int(q * 5 + lat * 6) % 2 else C) if int((lat + 1.6) * 6) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "wheel", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="pot")
    land.first(w, "nail", "hand", "sleeve", "world", "slip", "wheel", "wrong", "shelf", "brush", "pot", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(840, 60, 460), P(0, 0, 290), 108, UP),
    "hands": look(P(440, -60, 500), P(0, 0, 350), 108, UP),
    "wheel": look(P(400, 240, 150), P(-60, -40, 230), 112, UP),
    "shelf": look(at_(1.5, 130, 170)[0], at_(2.4, 0, 110)[0], 108, at_(1.9)[1]),
    "rings": look(at_(2.05, -190, 190)[0], at_(2.24, 0, 130)[0], 104, at_(2.24)[1]),
    "top": look(P(170, 0, 690), P(-20, 0, 380), 110, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Swirl", "cytoplasm": ("Puddle", "streams"), "sky": "Onthree"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Coneflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SwordBill", "Mass", 4), ("Panorpa", "Time", 4), ("Mantid", "Space", 4), ("Spirobranchus", "Charge", 4), ("Meleagris", "Charge", 4))]
HIVES = []
