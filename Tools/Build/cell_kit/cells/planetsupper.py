"""a giant ladle serving stars at a soup kitchen for planets
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "planetsupper"
SEED = 4758
NAME = "One Each, and Then There May Be Seconds"
DESCRIPTION = "The planets have come round for their supper. They are standing in a line with their bowls, and the big one has been twice. There is a pot as big as a town with the light in it, and a lady with a ladle. The little one at the end is not sure if it is allowed."
ORIGIN = {
    "maker": "the planets, who had come a long way round",
    "today": "a pot of light, and a very long ladle",
    "needs": "the little one to be told that it may",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)


def bowl(w, c, u, f, r, hue, full):
    for i, (q, y) in enumerate(((0.5, 0), (0.85, 0.34), (1.0, 0.74))):
        w.part = "bowl"
        hoop(w, c + u * r * y, u, f, r * q, max(6, 6 + 2 * i), r * 0.46, 9, (W.BLUE, hue), tilt=(1.0, 0.5, 0.15)[i])
    if full:
        w.part = "light"
        w.plate(c + u * r * 0.8, u, f, (r * 1.2, 10, r * 1.2), C)


def planet(w, c, u, f, r, hues, k, ring=False, full=False):
    """with its bowl held out"""
    s = np.cross(u, f)
    p = c + u * (r + 46)
    orb(w, p, u, f, r, hues, "planet")
    if ring:
        v = W.unit(u + s * 0.28)
        for q, m in ((1.42, 22), (1.74, 26)):
            hoop(w, p, v, f, r * q, m, 9, r * 0.27, (W.BLUE, C), tilt=math.pi / 2 * 0 , flat=1)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(p + f * (r + 6) + s * r * 0.32 * e + u * r * 0.22, f, u, (r * 0.26, 11, r * 0.32), W.BLUE)
        w.plate(p + f * (r + 14) + s * r * 0.32 * e + u * r * 0.24, f, u, (r * 0.11, 9, r * 0.13), B if hues[0][0] != B else C)
        w.part = "leg"
        hoop(w, c + u * 28 + s * r * 0.36 * e, u, f, 11, 6, 36, 9, (hues[0][0],), tilt=0)
        w.plate(c + u * 8 + s * r * 0.36 * e + f * 9, u, f, (20, 12, 34), W.BLUE)
        w.plate(p + f * r * 0.98 + s * r * 0.55 * e - u * r * 0.42, s, f, (13, 13, r * 0.55), hues[0][0])
    bowl(w, p + f * (r * 1.42 + 8) - u * r * 0.50, u, f, r * 0.42, hues[0][0], full)


def queue(w):
    """a line"""
    rows = ((0.72, 0, 62, ((C,), (C, W.BLUE)), 0), (1.02, 22, 70, ((B,), (B, B, W.BLUE)), 0), (1.36, -10, 100, ((C,), (B,), (C, W.BLUE)), 0), (1.86, 10, 82, ((A,), (A, W.BLUE)), 1), (2.30, -24, 58, ((B,), (W.BLUE,)), 0), (2.62, 12, 50, ((A,), (C,)), 0), (2.92, 0, 28, ((C,), (W.BLUE,)), 0))
    for k, (t, z, r, hues, ring) in enumerate(rows):
        c, d, f, s = at_(t, z, 0)
        planet(w, c, d, W.unit(-f + s * 0.12 * (-1) ** k), r, hues, k, bool(ring))
    c, d, f, s = at_(0.58, 262, 0)                                # and has been twice
    planet(w, c, d, W.unit(s + f * 0.3), 92, ((C,), (B,), (C, W.BLUE)), 9, full=True)
    for i in range(19):
        for e in (-1, 1):
            c, d, f, s = at_(0.58 + 0.13 * i, 138 * e + (90 if e > 0 and i < 4 else 0) * 0, 0)
            if e > 0 and i < 4:
                continue
            w.part = "rope"
            w.plate(c + d * 34, f, d, (12, 12, 66), W.BLUE)
            for h in range(2):
                p = at_(0.58 + 0.13 * (i + (h + 0.5) / 2), 138 * e, 52)[0]
                w.plate(p, d, f, (9, 9, 26), B)


def pot(w):
    """as big as a town"""
    c = UP * (R + 14)
    prof = ((24, 118), (66, 150), (112, 164), (158, 162), (200, 150))
    for i, (y, r) in enumerate(prof):
        w.part = "pot"
        hoop(w, c + UP * y, UP, F, r, 24, 44, 18, (B, B, B, W.BLUE) if i % 2 else (B,), tilt=(0.55, 0.3, 0.05, -0.1, -0.3)[i])
    hoop(w, c + UP * 226, UP, F, 158, 24, 14, 34, (A, W.BLUE), tilt=0)
    for e in (-1, 1):
        hoop(w, c + UP * 170 + S * 196 * e, F, UP, 32, 9, 18, 16, (A,), tilt=0)
    for i in range(4):                                            # with the light in it
        r = 22 + 34 * i
        for k in range(max(5, round(math.tau * r / 36))):
            a = math.tau * k / max(5, round(math.tau * r / 36)) + i
            w.part = "light"
            w.plate(c + UP * (196 + 7 * math.sin(3 * a + i)) + (F * math.cos(a) + S * math.sin(a)) * r, UP, W.unit(F * math.cos(a) + S * math.sin(a)), (34, 12, 32), C if (i + k) % 4 else W.BLUE)
    for k in range(17):                                           # and it is nearly boiling
        a = 2.4 * k
        w.part = "star"
        p = c + UP * (250 + 17 * k) + (F * math.cos(a) + S * math.sin(a)) * (96 - 4 * k)
        w.plate(p, F, UP, (13, 12, 26), C)
        w.plate(p + S * 14, F, S, (11, 10, 13), C)
        w.plate(p - S * 14, F, S, (11, 10, 13), C)
    for k in range(9):
        a = math.tau * k / 9
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "log"
        w.plate((c + o * 172) * 0.995, W.unit(UP + o * 0.2), o, (27, 24, 104), C if k % 2 else W.BLUE)


def lady(w):
    c, d, f, s = at_(-0.62, 0, 0)
    g = f
    for h in range(8):
        r = 104 - 8.5 * h
        w.part = "skirt"
        hoop(w, c + d * (22 + 38 * h), d, g, r, max(8, round(math.tau * r / 42)), 37, 15, (A, A, W.BLUE) if h % 3 else (A,), tilt=0.14)
    for h in range(5):                                            # an apron
        for j in range(-1, 2):
            w.part = "apron"
            w.plate(c + d * (52 + 40 * h) + g * (112 - 9.5 * h) + s * (38 - 3 * h) * j, W.unit(g + s * 0.3 * j + d * 0.2), d, (36 - 3 * h, 13, 38), W.BLUE)
    q = c + d * 392
    orb(w, q, d, g, 54, ((C,), (C, W.BLUE)), "head", 6)
    for h, (r, y) in enumerate(((58, 34), (50, 62), (30, 84))):
        w.part = "hat"
        hoop(w, q + d * y, d, g, r, 11 - 2 * h, 26, 14, (W.BLUE, B), tilt=0.3 + 0.3 * h)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(q + g * 60 + s * 19 * e + d * 6, g, d, (14, 11, 17), W.BLUE)
        w.plate(q + g * 67 + s * 19 * e + d * 4, g, d, (7, 8, 8), B)
    a = c + d * 306 + s * 58
    hand = UP * (R + 14 + 420) + S * 60 + F * -60
    for p0, p1 in ((a, a + s * 60 + g * 70 - d * 10), (a + s * 60 + g * 70 - d * 10, hand)):
        v = W.unit(p1 - p0)
        L = float(np.linalg.norm(p1 - p0))
        n = max(2, round(L / 34))
        for i in range(n):
            w.part = "arm"
            hoop(w, p0 + v * L * (i + 0.5) / n, v, d, 25, 8, L / n * 0.96, 13, (A, A, W.BLUE), tilt=0)
    b = UP * (R + 14 + 318) + F * 232 + S * 10                    # and a ladle
    v = W.unit(b + UP * 70 - hand)
    L = float(np.linalg.norm(b + UP * 70 - hand))
    for i in range(8):
        w.part = "ladle"
        w.plate(hand + v * L * (i + 0.5) / 8, UP, v, (17, 17, L / 8 * 0.96), W.BLUE if i % 3 else A)
    for i, (r, y) in enumerate(((22, 0), (44, 17), (54, 44))):
        w.part = "ladle"
        hoop(w, b + UP * y, UP, F, r, 6 + 3 * i, 26, 13, (A, W.BLUE), tilt=(1.0, 0.7, 0.2)[i])
    w.part = "light"
    w.plate(b + UP * 46, UP, F, (62, 13, 62), C)
    for k in range(6):
        w.plate(b - UP * (24 + 23 * k) + F * (46 + 5 * k), F, UP, (13 - k, 12 - k, 17), C)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return (t > 0.3 or t < -3.0) and abs(y) < 200 or abs(t) < 0.95 and abs(y) < 400

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        if k % 3 == 0:                                            # tables, for afterwards
            w.part = "table"
            for i in range(-1, 2):
                for j in (-1, 1):
                    w.plate(c + f * 42 * i + s * 21 * j + d * 60, d, f, (41, 12, 41), C)
                w.plate(c + f * 48 * i + d * 28, f, d, (30, 12, 54), W.BLUE)
            for i in (-1, 1):
                bowl(w, c + f * 34 * i + d * 72, d, f, 19, A, k % 2)
        elif k % 3 == 1:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 3 % 3], (B, C, C)[k // 3 % 3], 1 + k % 2, 0.95, A)
        else:
            for h, r in ((0, 27), (1, 20), (2, 12)):
                w.part = "tree"
                hoop(w, c + d * (34 + 25 * h), d, f, r, 7 - h, 27, 9, (A, A, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
    spread(w, 200, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if (t > 0.42 or t < -3.05) and abs(y) < 122:
            return ("path", W.BLUE if (i + h) % 4 else C, False, 0)
        return ("land", ((A if d @ UP > 0.1 else B) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(7 * q) * math.cos(lat) > 0.6 else ((B if lat > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    pot(w)
    lady(w)
    queue(w)
    rest(w)
    core(w)
    air.fill(w, "star", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="spoon")
    land.first(w, "eye", "star", "light", "rope", "hat", "leg", "bowl", "ladle", "apron", "arm", "head", "log", "table", "planet", "skirt", "pot", "window", "door", "house", "roof", "tree", "path", "land", "core", "core")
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
    "whole": look(F * 940 + UP * 780 + S * 260, UP * 460 + F * 80, 106, UP),
    "queue": look(at_(2.35, -210, 250)[0], at_(1.2, 0, 110)[0], 106, at_(1.8)[1]),
    "pot": look(UP * (R + 500) + F * 300 - S * 230, UP * (R + 230), 102, UP),
    "lady": look(at_(0.62, -190, 330)[0], at_(-0.42, 0, 300)[0], 104, at_(0.1)[1]),
    "bowls": look(at_(0.34, -100, 190)[0], at_(1.1, 10, 120)[0], 108, at_(0.7)[1]),
    "little": look(at_(2.55, 130, 110)[0], at_(2.92, 0, 50)[0], 100, at_(2.7)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Onemorespoonful", "cytoplasm": ("Kitchen", "streams"), "sky": "Spiral"}
FLORA = [
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Grapevine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zeus", "Charge", 4), ("Caligo", "Mass", 4), ("Whale", "Space", 2), ("Orthocone", "Time", 4), ("BarnOwl", "Time", 4))]
HIVES = []
