"""A mountain being rowed across the sea by twenty hills
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mountainrowed"
SEED = 4898
NAME = "In, Out, Mind the Whale"
DESCRIPTION = "Twenty hills are rowing a mountain. The little one at the back has the megaphone. In, out, mind the whale. They have been going round in a circle since the second one lost its oar."
ORIGIN = {
    "maker": "a mountain, that is heavy",
    "today": "twenty hills, with an oar each",
    "needs": "a small one, with a megaphone",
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


def hill(w, c, u, f, r, hue, look_, cap=1):
    s = np.cross(u, f)
    for h in range(5):
        la = math.pi / 2 * (h + 0.4) / 5
        q = r * math.cos(la)
        w.part = "hill"
        hoop(w, c + u * r * 1.05 * math.sin(la), u, f, q, max(5, round(math.tau * q / 32)), r * 0.34, 12, (hue, hue, W.BLUE) if h < 4 or not cap else (W.BLUE,), tilt=la, off=h % 2)
    g = W.unit(f + s * look_ + u * 0.42)
    q = np.cross(u, g)
    for e in (-1, 1):
        w.part = "face"
        w.plate(c + W.unit(g + q * 0.32 * e) * (r + 9), g, u, (9, 9, 15), W.BLUE if hue != A else B)
        w.plate(c + W.unit(g + q * 0.13 * e - u * 0.32) * (r + 9), g, W.unit(q * e + u * 0.5), (7, 9, 15), W.BLUE if hue != A else B)


def rest(w):
    L = 420                                                       # the boat lies along F, level at the top of the world
    def beam(x):
        return 118 * max(0.08, 1 - abs(x / L) ** 2.6)
    def sheer(x):
        return 96 + 62 * (x / L) ** 2
    n = 18
    for i in range(n):
        x = 2 * L * ((i + 0.5) / n - 0.5)
        b = beam(x)
        db = (beam(x + 8) - beam(x - 8)) / 16
        for e in (-1, 1):
            t = W.unit(F + S * e * db + UP * 0.000704 * x)
            for h in range(3):
                o = W.unit(S * e + UP * (-0.7 + 0.3 * h))
                w.part = "hull"
                w.plate(P(x, 0, sheer(x) - 74 + 30 * h) + S * e * b * (0.68 + 0.16 * h), W.unit(np.cross(t, W.unit(UP + S * e * 0.6))) * e, t, (32, 11, 46), (C, C, B)[h] if i % 5 else W.BLUE)
            w.part = "hull"
            w.plate(P(x, 0, sheer(x) + 6) + S * e * b, UP, t, (15, 11, 46), W.BLUE)
        for j in range(3):
            w.part = "floor"
            w.plate(P(x, (j - 1) * b * 0.52, sheer(x) - 82), UP, F, (b * 0.5, 10, 45), B if j == 1 else C)
    for h in range(10):                                           # the mountain is sitting in the middle, being heavy
        r = 104 - 9.6 * h
        w.part = "mountain"
        hoop(w, P(0, 0, 62 + 37 * h), UP, F, r, max(5, round(math.tau * r / 38)), 42, 17, (B, B, B, W.BLUE) if h < 6 else (W.BLUE,), tilt=0.32, off=h % 2)
    for e in (-1, 1):                                             # and holding on to both sides
        w.part = "face"
        w.plate(P(84, 30 * e, 208), F, UP, (13, 27, 22), C)
        w.plate(P(78, 32 * e, 238), F, W.unit(S * e + UP * 0.6), (9, 27, 32), C)
        w.plate(P(92, 14 * e, 172), F, W.unit(S * e - UP * 0.4), (9, 25, 27), C)
        tube(w, [P(20, 78 * e, 170), P(34, 116 * e, 150), P(38, 112 * e, 108)], 13, (B, W.BLUE), "arm", 17)
    for i in range(10):                                           # twenty hills are rowing it
        x = 74 * (i - 4.5) + (40 if i > 4 else -40)
        if abs(x) > L * 0.94:
            x = math.copysign(L * 0.9, x)
        for e in (-1, 1):
            b = beam(x)
            if b < 40:
                continue
            c = P(x, e * b * 0.52, sheer(x) - 34)
            hill(w, c, UP, F, 31, (A, C)[(i + (e > 0)) % 2], 0.0, i % 2)
            if (i, e) == (7, 1):                                  # the second one has lost its oar
                for m in range(5):
                    q = W.unit(P(-300 - 34 * m, 330 + 12 * m, low(300, 330)))
                    w.part = "oar"
                    w.plate(q * (R + 40), q, turned(q, F - S * 0.3), (12 if m < 4 else 40, 9, 34 if m < 4 else 52), C)
                continue
            a = 0.36 * math.sin(0.5 * i + (0.4 if e > 0 else 0))
            v = W.unit(S * e + F * a - UP * 0.36)
            p0 = P(x, e * b * 1.0, sheer(x) + 18)
            for m in range(-2, 7):
                q = p0 + v * 35 * m
                if m == 6:
                    w.part = "oar"
                    w.plate(q, W.unit(F - v * a), v, (13, 40, 62), C if i % 2 else A)
                else:
                    w.part = "oar"
                    w.plate(q, W.unit(np.cross(v, F)), v, (10, 10, 34), W.BLUE if m % 3 else C)
            for m in range(5):                                    # splash
                w.part = "splash"
                q = p0 + v * 232 + (F * math.cos(1.26 * m) + S * math.sin(1.26 * m)) * 30
                w.plate(q + UP * (6 + 5 * m), W.unit(F * math.cos(1.26 * m) + S * math.sin(1.26 * m)), W.unit(UP + (F * math.cos(1.26 * m) + S * math.sin(1.26 * m)) * 0.6), (12, 6, 26), W.BLUE)
    c = P(-368, 0, sheer(-368) + 4)                               # the little one at the back has the megaphone
    hill(w, c, UP, F, 27, B, 0.0, 0)
    v = W.unit(F + UP * 0.75)
    for h, r in enumerate((8, 14, 22, 32)):
        w.part = "horn"
        hoop(w, c + v * (42 + 21 * h), v, S, r, 8, 21, 8, (C, W.BLUE) if h % 2 else (C,), tilt=-0.4, off=h % 2)
    for i in range(3):
        for m in range(8 + 2 * i):
            a = math.tau * m / (8 + 2 * i)
            o = S * math.cos(a) + np.cross(v, S) * math.sin(a)
            w.part = "horn"
            w.plate(c + v * (146 + 40 * i) + o * (46 + 21 * i), W.unit(o + v * 0.3), v, (14, 5, 13), W.BLUE)
    for i in range(96):                                           # they have been going round in a circle
        t = i / 96
        a = 0.45 + math.tau * t * 0.93
        r = 1.02
        d = W.unit(UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r))
        d2 = W.unit(UP * math.cos(r) + (F * math.cos(a + 0.05) + S * math.sin(a + 0.05)) * math.sin(r))
        g = W.unit(turned(d, d2 - d))
        for m in (-1, 0, 1):
            w.part = "wake"
            w.plate(d * (R + 26) + np.cross(d, g) * 34 * m, W.unit(d + np.cross(d, g) * 0.35 * m), g, (30, 8, 27), W.BLUE if m else C)
    wd = at_(2.05, 0, 0)                                          # mind the whale
    for i in range(12):
        x = 34 * (i - 5.5)
        r = 78 * math.sin(math.pi * min(1, (i + 1.2) / 12.6)) ** 0.7
        q = wd[1] * (R + 26) + wd[2] * x + wd[1] * 9
        n1 = max(5, round(math.pi * r / 36))
        for m in range(n1):
            a = math.pi * (m + 0.5) / n1
            o = wd[1] * math.sin(a) + wd[3] * math.cos(a)
            w.part = "whale"
            w.plate(q + o * r, o, wd[2], (math.pi * r / n1 * 0.95, 13, 33), B if (i + m) % 5 else W.BLUE)
    for e in (-1, 1):
        w.part = "whale"
        w.plate(wd[1] * (R + 62) - wd[2] * 214 + wd[3] * 44 * e, wd[1], W.unit(wd[3] * e - wd[2] * 0.6), (46, 11, 82), B)
        w.part = "face"
        w.plate(wd[1] * (R + 62) + wd[2] * 124 + wd[3] * 68 * e, W.unit(wd[3] * e + wd[2] * 0.4), wd[1], (13, 11, 13), C)
    for m in range(14):
        a = 2.4 * m
        w.part = "splash"
        w.plate(wd[1] * (R + 130 + 13 * m) + wd[2] * 70 + (wd[2] * math.cos(a) + wd[3] * math.sin(a)) * 3.4 * m, W.unit(wd[2] * math.cos(a) + wd[3] * math.sin(a)), wd[1], (11, 7, 24), W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.40 or d @ wd[1] > 0.84

    def put(k, d, x, z):                                          # the sea, which is watching this
        f = turned(d, UP + S * 0.7 * math.sin(k))
        s = np.cross(d, f)
        c1 = d * rise(d)
        if k % 6 == 0:                                            # and the ones that were not picked
            hill(w, c1 + d * 4, d, turned(d, UP), 46, (B, C, A)[k // 6 % 3], 0.0, 1)
            return
        for i in range(4):
            for m in range(2):
                a = 0.5 + 0.55 * m
                w.part = "wave"
                w.plate(c1 + s * 33 * (i - 1.5) + d * (12 + 24 * m) - f * (9 * m * m), W.unit(d * math.cos(a) + f * math.sin(a)), W.unit(f * math.cos(a) - d * math.sin(a)), (32, 9, 33), (A if k % 2 else W.BLUE) if m == 0 else (W.BLUE if i % 2 else C))
    spread(w, 104, clear, put)

    def paint(d, i, h):
        m = math.sin(9 * float(d @ F) + 3 * float(d @ S)) + math.sin(8 * float(d @ S) - 4 * float(d @ UP))
        return ("land", ((A if m > -0.1 else C) if (i + 2 * h) % 4 else B), (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if (int((lat + 1.6) * 5) + int(q * 5)) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "boat", "file", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="tree")
    land.first(w, "face", "horn", "hill", "arm", "mountain", "oar", "floor", "hull", "splash", "whale", "wake", "wave", "land", "core", "core")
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
    "whole": look(P(620, -640, 430), P(0, 0, 110), 108, UP),
    "crew": look(P(-430, 40, 270), P(60, 0, 130), 108, UP),
    "oars": look(P(170, 430, 170), P(-20, 40, 150), 110, UP),
    "mountain": look(P(330, -90, 270), P(0, 0, 210), 104, UP),
    "circle": look(P(0, 0, 690), P(20, 0, 0), 116, F),
    "whale": look(at_(1.45, 130, 220)[0], at_(2.05, 0, 90)[0], 106, at_(1.7)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Ripples", "cytoplasm": ("Seafront", "streams"), "sky": "Sheissittingstill"}
FLORA = [
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tyrannosaurus", "Charge", 2), ("Manis", "Space", 4), ("Kentrosaurus", "Time", 2), ("Torpedo", "Mass", 4), ("CoconutCrab", "Space", 4))]
HIVES = []
