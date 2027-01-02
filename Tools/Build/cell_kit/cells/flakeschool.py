"""Snowflakes being taught to fall, from a high diving tower
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "flakeschool"
SEED = 4892
NAME = "Arms Out, and Do Not Look Down"
DESCRIPTION = "The flakes are learning to fall. There is a tower, and a ladder, and an instructor with a megaphone. Arms out, and do not look down. The rain is watching from the side and being rude."
ORIGIN = {
    "maker": "twenty flakes, who have not done it before",
    "today": "one very high tower",
    "needs": "a megaphone",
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


def flake(w, c, n, u, r, hue, k, bold=1):
    """six arms, and no two of them the same as anybody else's"""
    s = np.cross(n, u)
    for a in range(6):
        v = u * math.cos(math.pi * a / 3) + s * math.sin(math.pi * a / 3)
        q = np.cross(n, v)
        for m in range(4):
            w.part = "flake"
            w.plate(c + v * r * (0.24 + 0.22 * m), n, v, (r * 0.13, 9 * bold, r * 0.215), hue if m % 2 == 0 else W.BLUE)
        for m, z in ((0, (0.42, 0.5, 0.36)[k % 3]), (1, (0.72, 0.8, 0.62)[k % 3])):
            for e in (-1, 1):
                t = W.unit(v * (1, 0.6, 1.4)[k % 3] + q * e)
                l = r * ((0.34, 0.24), (0.22, 0.32), (0.3, 0.3))[k % 3][m]
                w.part = "flake"
                w.plate(c + v * r * z + t * (l * 0.5 + r * 0.05), n, t, (r * 0.10, 8 * bold, l), hue if m else W.BLUE)
        if k % 2:
            w.plate(c + v * r * 1.06, n, W.unit(v + q), (r * 0.16, 8 * bold, r * 0.16), hue)


def rest(w):
    for h in range(15):                                           # there is a tower
        for e in (-1, 1):
            for g in (-1, 1):
                w.part = "tower"
                k = 1.3 - 0.026 * h
                w.plate(P(-120 + 62 * g * k, 62 * e * k, 26 + 45 * h), F * g, UP, (17, 17, 43), B)
        for m, o in enumerate((F, S, -F, -S)):
            if (h + m) % 2:
                t = np.cross(UP, o)
                w.part = "tower"
                w.plate(P(-120, 0, 26 + 45 * h) + o * 62 * k, o, W.unit(t * 124 * k + UP * 45 * (-1) ** (h // 2)), (10, 10, 128 * k), W.BLUE)
    for h in range(21):                                           # and a ladder
        for e in (-1, 1):
            w.part = "rung"
            w.plate(P(-216 + 1.5 * h, 21 * e, 24 + 32 * h), F, UP, (8, 11, 31), C)
        w.plate(P(-216 + 1.5 * h, 0, 24 + 32 * h), F, S, (8, 8, 34), C)
    for fl, z in enumerate((226, 406, 626)):                      # three boards, and nobody is on the bottom one now
        for i in range(8 if fl < 2 else 9):
            for j in range(3):
                w.part = "board"
                w.plate(P(-166 + 46 * i, 44 * (j - 1), z), UP, F, (43, 11, 45), (A, C, A)[fl] if (i + j) % 4 else W.BLUE)
        for e in (-1, 1):
            for i in range(4):
                w.part = "rail"
                w.plate(P(-166 + 46 * i, 66 * e, z + 46), S, F, (8, 8, 44), B)
                w.plate(P(-166 + 46 * i, 66 * e, z + 24), S, UP, (8, 8, 36), W.BLUE)
    q = P(226, 0, 626)                                            # arms out, and do not look down
    flake(w, q + UP * 78, W.unit(F + UP * 0.1), UP, 74, C, 1, 1.5)
    for e in (-1, 1):
        w.part = "face"
        w.plate(q + UP * 88 + F * 14 + S * 11 * e, F, UP, (9, 8, 15), B)
    for i in range(4):                                            # the ones behind it have started counting
        flake(w, P(108 - 74 * i, 6 * (-1) ** i, 626 + 64), W.unit(F + S * 0.15 * (-1) ** i), W.unit(UP + S * 0.3 * math.sin(i)), 56, (A, B, C)[i % 3], i + 2, 1.3)
    for i in range(26):                                           # this is how it is supposed to look
        t = (i + 0.6) / 26
        a = 1.35 * math.tau * t
        q = P(330 + 150 * math.cos(a) - 60, 210 * math.sin(a), 610 - 540 * t)
        n = W.unit(UP + F * 0.8 * math.sin(3 * a) + S * 0.7 * math.cos(2 * a))
        flake(w, q, n, turned(n, F * math.cos(a) + S * math.sin(a)), 42 + 12 * (i % 3), (C, A, B)[i % 3], i, 1.0)
    c = P(290, -30, 0)                                            # a big soft drift, to land in
    for i in range(6):
        r = 44 + 42 * i
        for m in range(max(5, round(math.tau * r / 50))):
            a = math.tau * m / max(5, round(math.tau * r / 50))
            x, y = 290 + r * math.cos(a), -30 + r * math.sin(a)
            z = 62 * math.cos(math.pi * i / 13) ** 2 + 5 * math.sin(3 * a + i)
            d = W.unit(P(x, y, low(x, y)))
            w.part = "drift"
            w.plate(d * (R + 10 + z), W.unit(d + (F * math.cos(a) + S * math.sin(a)) * 0.3 * i / 6), turned(d, F * math.cos(a) + S * math.sin(a)), (46, 17, 41), W.BLUE if (i + m) % 3 else A)
    d = W.unit(P(120, 330, low(120, 330)))                        # an instructor, with a megaphone
    g = turned(d, P(260, 0, 0) - d * R)
    s = np.cross(d, g)
    w.part = "coach"
    person(w, d * (R + 12), d, g, C, B, (2.35, 0.4), 2.7)
    v = W.unit(g + d * 1.1)
    for h, r in enumerate((13, 21, 31, 42)):
        w.part = "horn"
        hoop(w, d * (R + 12 + 226) + g * 40 + v * (18 + 27 * h), v, s, r, 9, 27, 9, (A, W.BLUE) if h % 2 else (A,), tilt=-0.36, off=h % 2)
    for i in range(3):                                            # what it is saying
        r = 62 + 26 * i
        for m in range(9 + 2 * i):
            a = math.tau * m / (9 + 2 * i)
            o = s * math.cos(a) + np.cross(v, s) * math.sin(a)
            w.part = "horn"
            w.plate(d * (R + 238) + g * 40 + v * (150 + 46 * i) + o * r, W.unit(o + v * 0.3), v, (17, 6, 15), W.BLUE)
    for i in range(24):                                           # the rain is watching from the side, and being rude
        x, y = -40 + 37 * (i % 8) + 9 * math.sin(i), -330 - 40 * (i // 8)
        d = W.unit(P(x, y, low(x, y)))
        g = turned(d, S)
        s = np.cross(d, g)
        k = 1 + 0.16 * math.sin(3 * i)
        for h, r in enumerate((17, 21, 15, 7)):
            w.part = "drop"
            hoop(w, d * (R + 24 + 24 * h * k + 13 * (i // 8)), d, g, r * k, 7, 24 * k, 8, (A, A, B), tilt=(-0.5, 0, 0.5, 0.4)[h], off=h % 2)
        if i % 3 == 0:
            w.part = "face"
            w.plate(d * (R + 40 + 13 * (i // 8)) + g * 27 * k, g, s, (11, 9, 15), C)
        w.part = "face"
        for e in (-1, 1):
            w.plate(d * (R + 57 + 13 * (i // 8)) + g * 22 * k + s * 8 * e, g, d, (6, 7, 9), W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.52

    def put(k, d, x, z):                                          # and the ones that did it last year
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 4 == 0:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k // 4 % 2], W.BLUE, 1 + k % 3 // 2, 1.0, A)
            return
        for h, r in enumerate((46, 35, 23, 11)):
            w.part = "tree"
            hoop(w, c + d * (42 + 32 * h), d, f, r, 9 - h, 38, 10, ((B, B, C), (A, A, C), (C, C, B))[k % 3], tilt=0.75, off=h % 2)
        w.plate(c + d * 14, f, d, (14, 14, 26), B)
        if k % 2:
            flake(w, c + d * 178, W.unit(f + s * 0.3), d, 27, W.BLUE, k)
    spread(w, 122, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", (C if d @ UP > 0.6 else (B if (h // 3) % 2 else C)) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((W.BLUE if (int((lat + 1.6) * 5) + int(q * 5)) % 2 else A) if int(q * 5) % 5 else C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "face", "flake", "horn", "coach", "drop", "rung", "board", "rail", "tower", "drift", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(820, 460, 420), P(80, 0, 300), 108, UP),
    "jump": look(P(420, 130, 770), P(170, 0, 670), 104, UP),
    "fall": look(P(350, 0, 70), P(230, 20, 560), 114, F),
    "coach": look(P(330, 440, 330), P(110, 290, 200), 106, UP),
    "rain": look(P(150, -200, 200), P(20, -390, 60), 106, UP),
    "ladder": look(P(-300, 90, 90), P(-150, 0, 460), 112, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Lace", "cytoplasm": ("Pinewood", "layers"), "sky": "Twittwoisfour"}
FLORA = [
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MuskOx", "Mass", 2), ("Megaloceros", "Time", 2), ("YetiCrab", "Charge", 4), ("Siskin", "Space", 4), ("Elasmotherium", "Charge", 2))]
HIVES = []
