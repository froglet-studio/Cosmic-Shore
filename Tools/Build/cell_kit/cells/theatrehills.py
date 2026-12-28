"""A row of hills in a theatre with a mountain sitting in front
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theatrehills"
SEED = 4911
NAME = "Would You Mind Taking It Off"
DESCRIPTION = "The hills have saved up for the sunset since May. A mountain has come and sat down in front with its hat on. Would you mind, says the one behind. It is not a hat. It is the rest of him."
ORIGIN = {
    "maker": "a mountain, in the front row",
    "today": "eleven rows, and no slope to speak of",
    "needs": "a sunset, at a quarter to eight",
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


def rest(w):
    X0 = 470                                                      # the sunset, on the stage, at the far end
    def floor_(x, y):
        return low(x, y) + 20
    sc = P(X0, 0, 170)
    for h in range(9):
        z = -10 + 36 * h
        half = math.sqrt(max(0.0, 230 ** 2 - (z - 10) ** 2)) if z > -40 else 0
        n = max(1, round(2 * half / 44))
        for i in range(n):
            y = 2 * half * ((i + 0.5) / n - 0.5)
            w.part = "sun"
            w.plate(P(X0, y, z + 30), F, UP, (2 * half / n * 0.96, 13, 34), C if h % 3 != 1 else (W.BLUE if h < 4 else C))
    for i in range(17):                                           # with rays, that somebody is winding
        a = math.pi * (i + 0.5) / 17
        o = UP * math.sin(a) + S * math.cos(a)
        for m in range(4):
            c = P(X0 + 8, 0, 26) + o * (262 + 40 * m)
            if (c - P(0, 0, 0)) @ UP > 470 or abs(c @ S) > 330:
                continue
            w.part = "ray"
            w.plate(c, F, o, (22 + 8 * m, 10, 37), C if i % 2 else B)
    for i in range(16):                                           # a sea, on rollers
        for m in range(3):
            y = 46 * (i - 7.5)
            w.part = "waves"
            w.plate(P(X0 - 26 - 34 * m, y + 12 * m, 16 - 26 * m + 12 * ((i + m) % 2)), W.unit(-F + UP * 0.5), UP, (44, 12, 40), A if (i + m) % 3 else W.BLUE)
    for e in (-1, 1):                                             # and the curtains
        for i in range(4):
            for h in range(13):
                w.part = "curtain"
                z = -56 + 42 * h
                y = e * (352 + 38 * i - 30 * math.exp(-((z - 170) / 90) ** 2) * (i - 3) * 0.4)
                w.plate(P(X0 - 60 + 16 * (i % 2), y, z), W.unit(-F + S * 0.5 * (-1) ** i), UP, (38, 12, 41), B if h % 6 else W.BLUE)
    for i in range(19):
        y = 46 * (i - 9)
        for m in range(3):
            w.part = "curtain"
            z = 520 - 40 * m - (24 * abs(math.sin(0.8 * i)) if m == 2 else 0)
            w.plate(P(X0 - 60, y, z), W.unit(-F + S * 0.4 * (-1) ** i), UP, (45, 12, 40), (B, B, C)[m])
    for r1 in range(8):                                           # they have saved up since May
        x = 210 - 84 * r1
        n = 9 if r1 else 7
        for i in range(n):
            y = 74 * (i - (n - 1) / 2) + 18 * (r1 % 2)
            z = floor_(x, y) + 5 * r1
            u = W.unit(W.unit(P(x, y, low(x, y))) + UP)
            f = W.unit(F - u * float(F @ u))
            s = np.cross(u, f)
            if r1 == 0 and i == 3:
                continue
            for m in range(2):                                    # a seat
                w.part = "seat"
                w.plate(P(x, y, z) + u * (26 + 34 * m) - f * 47, f, u, (62, 9, 33), B if (r1 + i) % 7 else W.BLUE)
            hue = (A, C, A, W.BLUE)[(r1 * 3 + i) % 4]
            lean = 0.0
            if abs(y) < 210 and r1:                               # would you mind, says the one behind
                lean = 0.45 if y > 0 else -0.45
            g = W.unit(u + s * lean)
            tall = 3 + (r1 * 5 + i * 3) % 2
            for h in range(tall):
                rr = 32 - 26 * h / tall
                w.part = "hill"
                hoop(w, P(x, y, z) + u * 20 + g * (10 + 26 * h), g, f, rr, max(5, round(math.tau * rr / 27)), 28, 10, (hue, hue, W.BLUE) if h < tall - 1 else (W.BLUE,), tilt=0.45, off=h % 2)
            if (r1 + 2 * i) % 5 == 0:                             # one with glasses on a stick
                for e in (-1, 1):
                    w.part = "glass"
                    w.plate(P(x, y, z) + u * 62 + f * 36 + s * 10 * e, f, u, (15, 17, 15), C)
    mt = P(210, 0, floor_(210, 0) + 4)                            # and this has come and sat down in front
    for h in range(12):
        r = 104 - 8.0 * h
        w.part = "mountain"
        hoop(w, mt + UP * (18 + 37 * h), UP, F, r, max(5, round(math.tau * r / 38)), 41, 17, (B, B, W.BLUE, B) if h < 8 else (W.BLUE,), tilt=0.2, off=h % 2)
    f0 = W.unit(-F + S * 0.45)                                    # it is looking round to see who that was
    s0 = np.cross(UP, f0)
    for e in (-1, 1):
        w.part = "face"
        w.plate(mt + UP * 232 + f0 * 84 + s0 * 26 * e, f0, UP, (24, 12, 32), W.BLUE)
        w.plate(mt + UP * 228 + f0 * 94 + s0 * 30 * e, f0, UP, (11, 10, 14), C)
        w.plate(mt + UP * 268 + f0 * 78 + s0 * 28 * e, f0, W.unit(s0 * e + UP * 0.3), (9, 13, 36), C)
        tube(w, [mt + UP * 150 + S * 92 * e, mt + UP * 90 + S * 134 * e + F * 20, mt + UP * 60 + S * 104 * e + F * 74], 15, (B, W.BLUE), "arm", 22)
    w.part = "face"
    w.plate(mt + UP * 186 + f0 * 96, f0, s0, (12, 13, 26), C)
    for m in range(8):                                            # a very big box of sweets
        w.part = "glass"
        w.plate(mt + UP * (52 + 20 * (m // 4)) + F * (112 + 20 * (m // 2 % 2)) + S * 24 * (m % 2 - 0.5), UP, F, (22, 17, 18), (C, A, W.BLUE)[m % 3])
    for e in (-1, 1):                                             # boxes, up the side, for the sort of hill that has one
        for i in range(3):
            for h in range(2):
                c = P(150 - 170 * i, 420 * e, 40 + 150 * h - 20 * i)
                for a in range(3):
                    w.part = "box"
                    w.plate(c - S * 44 * e + F * 44 * (a - 1), S, F, (46, 12, 42), C if a != 1 else W.BLUE)
                    w.plate(c + F * 44 * (a - 1) - UP * 24 - S * 10 * e, UP, F, (62, 11, 42), B)
                    w.plate(c + S * 26 * e + F * 44 * (a - 1) + UP * 44, S, F, (134, 11, 42), B if (a + h) % 2 else A)
                for q in range(2):
                    for m in range(3):
                        rr = 26 - 9 * m
                        w.part = "hill"
                        hoop(w, c + F * 58 * (q - 0.5) + UP * (6 + 24 * m), UP, F, rr, 5, 26, 9, (A, W.BLUE) if q else (C, W.BLUE), tilt=0.45, off=m % 2)

    def clear(d1, x, z):
        return d1 @ UP > 0.34 and abs(float(d1 @ S)) < 0.86 or d1 @ UP > 0.62

    def put(k, d1, x, z):                                         # outside, where it is also doing it, for nothing
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 3 % 3], C, 1 + k % 2, 1.0, (A, B)[k % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 116, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (B if d1 @ UP > 0.5 else (A if (h // 3) % 2 else C)) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6) % 2 else A) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "chair", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "face", "glass", "arm", "hill", "mountain", "seat", "box", "ray", "sun", "waves", "curtain", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(-560, 330, 520), P(200, 0, 130), 110, UP),
    "behind": look(P(-60, 30, 170), P(470, 0, 200), 112, UP),
    "sunset": look(P(330, 130, 210), P(470, -10, 170), 114, UP),
    "faces": look(P(330, -150, 330), P(-120, 40, 40), 110, UP),
    "round": look(P(40, 90, 250), P(210, 0, 270), 104, UP),
    "above": look(P(-90, 0, 690), P(60, 0, 40), 112, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Lampions", "cytoplasm": ("Parade", "layers"), "sky": "Currents"}
FLORA = [
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "RockJasmine", "element": "Time", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Hoodia", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.3},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Protoceratops", "Space", 2), ("Chameleon", "Charge", 2), ("Rupicola", "Mass", 4), ("Kentrosaurus", "Time", 2), ("Zebra", "Space", 2))]
HIVES = []
