"""A bridge that is a cat's back and arches when the river goes under
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "bridgecat"
SEED = 4933
NAME = "It Does That When It Is Stroked"
DESCRIPTION = "The bridge was quite flat this morning. Then the river went by underneath and rubbed along it. It does that when it is stroked."
ORIGIN = {
    "maker": "a bridge, quite flat until this morning",
    "today": "a river, that rubs along things",
    "needs": "a cart, half way over",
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


def back(x):
    """it does that when it is stroked"""
    return 118 + 196 * math.cos(math.pi * x / 640) ** 1.4


def rest(w):
    n = 19
    for i in range(n):                                            # its back
        x = 30 * (i - 9)
        dz = (back(x + 6) - back(x - 6)) / 12
        v = W.unit(F + UP * dz)
        u = W.unit(UP - F * dz)
        r = 60 + 16 * math.cos(math.pi * x / 600)
        w.part = "cat"
        hoop(w, P(x, 0, back(x)), v, u, r, 12, 33 * math.hypot(1, dz), 15, (B, B, B, W.BLUE) if i % 3 else (B, C), tilt=0, off=i % 2)
        for e in (-1, 0, 1):                                      # there is a road on it
            w.part = "road"
            w.plate(P(x, 36 * e, back(x)) + u * (r + 15 - 5 * abs(e)), u, v, (35, 11, 30 * math.hypot(1, dz)), C if (i + e) % 4 else W.BLUE)
        for e in (-1, 1):
            w.part = "wall"
            w.plate(P(x, 60 * e, back(x)) + u * (r + 16), S, v, (28, 11, 30 * math.hypot(1, dz)), W.BLUE if i % 2 else A)
    for x in (-236, 236):                                         # four feet, and two of them are wet
        for e in (-1, 1):
            zt = back(x) - 10
            zb = low(x, 62) + 12
            tube(w, [P(x, 48 * e, zt), P(x * 1.06, 66 * e, (zt + zb) / 2), P(x * 1.04, 70 * e, zb)], 30, (B, B, W.BLUE), "cat", 27)
            for m in range(3):
                w.part = "cat"
                w.plate(P(x * 1.04 + 26, 70 * e + 20 * (m - 1), zb + 10), UP, F, (18, 22, 40), W.BLUE)
    hc = P(330, 0, 206)
    orb(w, hc, UP, F, 82, ((B, B, W.BLUE), (B,)), "cat", 7, 34)
    for e in (-1, 1):                                             # the towers are listening
        for h in range(4):
            w.part = "ear"
            r = 27 - 6.5 * h
            hoop(w, hc + UP * (76 + 22 * h) + S * (50 + 5 * h) * e, W.unit(UP + S * 0.2 * e), F, r, max(4, 6 - h // 2), 24, 10, (B, C) if h else (B,), tilt=0.25, off=h % 2)
        w.part = "face"
        w.plate(hc + W.unit(F + S * 0.42 * e + UP * 0.18) * 95, F, W.unit(S + UP * 0.12 * e), (10, 13, 36), C)
        w.plate(hc + W.unit(F + S * 0.46 * e + UP * 0.12) * 95, F, W.unit(S * e - UP * 0.7), (8, 12, 18), C)
        for m in range(3):
            v = W.unit(S * e + UP * 0.22 * (m - 1) + F * 0.25)
            w.part = "face"
            w.plate(hc + F * 74 - UP * 22 + S * 42 * e + v * 58, F, v, (5, 6, 92), W.BLUE)
        orb(w, hc + F * 78 - UP * 28 + S * 17 * e, F, UP, 20, ((W.BLUE,), (W.BLUE, B)), "face", 4, 17)
    w.part = "face"
    w.plate(hc + F * 101 - UP * 14, F, S, (15, 14, 20), C)
    ts = [P(-284, 0, 176), P(-340, 0, 240), P(-346, 14, 330), P(-300, 30, 420), P(-312, 38, 500)]
    tube(w, ts, 24, (B, B, C), "cat", 24)                         # its tail is the street lamp
    orb(w, ts[-1] + UP * 34, UP, F, 34, ((C,), (C, W.BLUE)), "lamp", 5, 24)
    for i in range(48):                                           # it only wanted to get past
        t = -1.62 + 0.069 * i
        for j in range(5):
            y = R * math.sin(t)
            d = W.unit(UP * math.cos(t) + S * math.sin(t) + F * (36 * (j - 2) + 24 * math.sin(3 * t)) / R)
            f = turned(d, S * math.cos(t) - UP * math.sin(t))
            z = 34 + 136 * math.exp(-(t / 0.24) ** 2) * (1 - 0.12 * abs(j - 2)) + 8 * math.sin(2.2 * i + j)
            sl = (136 * math.exp(-((t + 0.03) / 0.24) ** 2) - 136 * math.exp(-((t - 0.03) / 0.24) ** 2)) / (0.06 * R)
            w.part = "river"
            w.plate(d * (R + z), W.unit(d - f * sl), W.unit(f + d * sl), (35, 13, 33 * math.hypot(1, sl)), A if (i + 2 * j) % 6 else W.BLUE)
    for x, y, hue in ((-60, 0, A), (56, 0, C)):                   # a cart, holding on
        dz = (back(x + 6) - back(x - 6)) / 12
        v = W.unit(F + UP * dz)
        u = W.unit(UP - F * dz)
        c = P(x, y, back(x)) + u * 94
        for m in range(3):
            for e in (-1, 1):
                w.part = "cart"
                w.plate(c + v * 24 * (m - 1) + S * 22 * e + u * 22, S, v, (23, 8, 23), hue)
        for e in (-1, 1):
            w.part = "cart"
            hoop(w, c + S * 32 * e + u * 8, S, u, 19, 7, 15, 7, (W.BLUE, hue), tilt=0)
        orb(w, c + u * 40, u, v, 24, ((C,), (W.BLUE, C)), "cart", 4, 18)
    for i in range(9):
        x = -240 + 60 * i
        if abs(x) in (60, 0):
            continue
        dz = (back(x + 6) - back(x - 6)) / 12
        u = W.unit(UP - F * dz)
        w.part = "folk"
        person(w, P(x, 20 * (-1) ** i, back(x)) + u * 84, W.unit(UP + u), W.unit(F * (-1) ** i), (A, C, W.BLUE)[i % 3], (C, A, B)[i % 3], (2.2, 2.2) if i % 2 else (0.6, 2.4), 0.9)
    for i, t in enumerate((-1.32, 1.25, 1.95)):                   # the ones further down are still asleep
        d = W.unit(UP * math.cos(t) + S * math.sin(t))
        f = turned(d, F)
        s = np.cross(d, f)
        hue = (C, W.BLUE, A)[i]
        for m in range(17):
            a = 0.5 + 5.0 * m / 16
            o = f * math.cos(a) + s * math.sin(a)
            w.part = "asleep"
            hoop(w, d * (R + 62) + o * 96, np.cross(d, o), d, 40 - 12 * max(0, m / 16 - 0.6) * 2.4, 8, 34, 12, (hue, hue, B), tilt=0, off=m % 2)
        o = W.unit(f * math.cos(0.18) + s * math.sin(0.18))
        hh = d * (R + 78) + o * 92
        orb(w, hh, d, o, 48, ((hue,), (hue, B)), "asleep", 5, 28)
        for e in (-1, 1):
            q = np.cross(d, o) * e
            w.part = "asleep"
            w.plate(hh + d * 48 + q * 28, o, W.unit(d + q * 0.3), (26, 11, 32), hue)
            w.part = "face"
            w.plate(hh + W.unit(o + q * 0.4) * 60, o, q, (7, 10, 20), A)

    def clear(d1, x, z):
        t = math.atan2(float(d1 @ S), float(d1 @ UP))
        return d1 @ UP > 0.76 or abs(float(d1 @ F)) * R < 138 or any(d1 @ W.unit(UP * math.cos(q) + S * math.sin(q)) > 0.90 for q in (-1.32, 1.25, 1.95)) or d1 @ UP > 0.5 and abs(d1 @ S) < 0.24

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 != 1:
            hs(w, c1 + d1 * 2, d1, f1, (C, W.BLUE, C)[k // 3 % 3], (B, C, A)[k // 3 % 3], 1 + k % 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 110, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", C if (i + 2 * h) % 3 else (W.BLUE if h % 2 else B), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "fish", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="boat")
    land.first(w, "face", "ear", "lamp", "folk", "cart", "road", "wall", "cat", "asleep", "river", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(330, -760, 330), P(20, 0, 130), 108, UP),
    "arch": look(P(20, -430, 170), P(10, 0, 200), 110, UP),
    "head": look(P(640, -170, 280), P(290, 0, 230), 104, UP),
    "over": look(P(-190, 90, 520), P(250, 0, 260), 108, UP),
    "tail": look(P(-520, -330, 430), P(-160, 0, 290), 106, UP),
    "asleep": look(P(330, 640, 90), P(0, 560, -240), 108, W.unit(UP + S)),
}
PARTS = {"nucleus": "Peel", "membrane": "Itwaslikethat", "cytoplasm": ("Pond", "streams"), "sky": "Inorderoftail"}
FLORA = [
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Heron", "Space", 4), ("Matamata", "Mass", 4), ("Carassius", "Time", 4), ("Egret", "Charge", 4), ("Aix", "Charge", 4))]
HIVES = []
