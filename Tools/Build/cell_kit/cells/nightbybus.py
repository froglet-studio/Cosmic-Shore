"""the night arrives by bus, in pieces, with a suitcase
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nightbybus"
SEED = 4775
NAME = "It Is Only Stopping Till Morning"
DESCRIPTION = "The night comes on the last bus. It gets down backwards, because there is such a lot of it. It has a suitcase, and an owl under one arm. The driver has to help with the end of it, which has caught in the door. It is only stopping till morning."
ORIGIN = {
    "maker": "the last bus, with only one passenger",
    "today": "a cloak, and a door that shuts too soon",
    "needs": "somewhere to put it down",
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


def P(x, y, z):
    return UP * (R + 14 + z) + F * x + S * y


def stud(w, c, n, u, k=1.0):
    """a star, sewn on"""
    x = np.cross(n, u)
    for a in range(5):
        o = u * math.cos(math.tau * a / 5) + x * math.sin(math.tau * a / 5)
        w.part = "star"
        w.plate(c + n * 15 + o * 13 * k, n, o, (8 * k, 8, 18 * k), C if a % 2 == 0 else W.BLUE)


def night(w):
    """there is such a lot of it; it looks away from the bus, and gets down backwards"""
    g = W.unit(F)                                                 # the bus is behind the camera's back, at F
    m = 11
    for h in range(m):                                            # the cloak
        q = (h + 0.5) / m
        z = 372 * q
        r = 62 + 178 * (1 - q) ** 1.35
        n = max(10, round(math.tau * r / 45))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o = F * math.cos(a) + S * math.sin(a)
            v = W.unit(UP - o * (0.10 + 0.9 * (1 - q) ** 1.2))
            nn = W.unit(np.cross(np.cross(UP, o), v))
            nn = nn if nn @ o > 0 else -nn
            rr = r * (1 + 0.06 * math.sin(9 * a) * (1 - q))
            w.part = "cloak"
            w.plate(P(0, 0, z) + o * rr, nn, v, (math.tau * r / n * 0.95, 13, 40 + 12 * (1 - q)), B if (i * 3 + h) % 8 else W.BLUE)
            if (i * 5 + h * 3) % 13 == 0:
                stud(w, P(0, 0, z) + o * rr, nn, v, 0.9 + 0.4 * (h % 2))
    w.part = "collar"
    hoop(w, P(0, 0, 392), UP, F, 74, 12, 42, 13, (B, W.BLUE), tilt=-0.5)
    c = P(0, 0, 452)
    orb(w, c, UP, g, 58, ((A,), (A, W.BLUE)), "head", 6, 34)
    x = np.cross(UP, g)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(c + g * 63 + x * 20 * e + UP * 8, g, UP, (20, 11, 24), W.BLUE)
        w.plate(c + g * 71 + x * (20 * e - 5) + UP * 3, g, UP, (9, 9, 11), B)
    for i in (-1, 0, 1):
        w.plate(c + g * 63 + x * 10 * i - UP * (22 - 3 * abs(i)), g, x, (6, 11, 11), B)
    for i in range(13):                                           # the moon, for a hat
        a = -0.35 + (math.pi + 0.7) * i / 12
        o = x * math.cos(a) + UP * math.sin(a)
        wide = 42 * math.sin(math.pi * (i + 0.7) / 13.4) + 8
        w.part = "moon"
        w.plate(c + UP * 82 + W.unit(-o) * 58 + o * 0, g, W.unit(np.cross(g, o)), (wide, 16, 15.5), C if i % 4 else W.BLUE)
    for e in (-1, 1):                                             # arms
        p = P(16, 74 * e, 350)
        v = W.unit(S * e * 0.8 - UP * (0.75 if e < 0 else 0.35) + F * 0.5)
        for k in range(4):
            w.part = "arm"
            hoop(w, p + v * (18 + 36 * k), v, F, 25 - 2 * k, 7, 34, 11, (B, B, W.BLUE), tilt=0)
        q = p + v * 172
        if e < 0:                                                 # a suitcase
            for i in (-1, 0, 1):
                for h in range(2):
                    w.part = "case"
                    w.plate(q - UP * (42 + 38 * h) + F * 40 * i, S, UP, (39, 42, 37), C if (i + h) % 2 else A)
            w.plate(q - UP * 10, S, F, (13, 13, 52), W.BLUE)
        else:                                                     # and an owl
            for h in range(3):
                w.part = "owl"
                hoop(w, q + UP * (4 + 25 * h) - S * 22, UP, F, (23, 28, 25)[h], 8, 25, 10, (C, C, W.BLUE), tilt=0)
            for i in (-1, 1):
                w.part = "eye"
                w.plate(q + UP * 54 - S * 22 + F * 31 + S * 11 * i, F, UP, (18, 9, 18), W.BLUE)
                w.plate(q + UP * 54 - S * 22 + F * 38 + S * 11 * i, F, UP, (8, 7, 9), B)
                w.plate(q + UP * 80 - S * 22 + S * 17 * i + F * 6, F, W.unit(UP + S * 0.4 * i), (10, 9, 22), C)


def train(w):
    """the end of it, which has caught in the door"""
    n = 19
    for i in range(n):
        q = i / (n - 1)
        t = 0.44 + 0.66 * q
        z = 20 + 13 * math.sin(7 * q) + 52 * smooth(0.8, 1.0, q)
        half = 200 * (1 - q) ** 0.8 + 26
        m = max(1, round(2 * half / 46))
        for j in range(m):
            y = (j - (m - 1) / 2) * 2 * half / m
            c, d, f, s = at_(t, y + 40 * q, z)
            tilt = 0.25 * math.cos(7 * q)
            w.part = "train"
            w.plate(c, W.unit(d - f * tilt), W.unit(f + d * tilt), (2 * half / m * 0.95 * (R + 30) / R, 12, 0.66 / (n - 1) * (R + 32) * 0.98), B if (i * 2 + j) % 7 else W.BLUE)
            if (i * 5 + j * 3) % 11 == 0:
                stud(w, c, d, f, 1.0)


def bus(w):
    T1 = 1.25
    for i in range(9):                                            # it stands across, with its door to us
        y = 44 * (i - 4) - 6
        for h in range(6):
            for e in (-1, 1):
                if e < 0 and 4 <= i <= 5 and h < 3:
                    continue
                c, d, f, s = at_(T1, y, 40 + 42 * h)
                lit = h in (2, 4)
                w.part = "bus"
                w.plate(c + f * 62 * e, f, d, (43 * (1 + h * 0.08), 12, 41), W.BLUE if lit and i % 3 else (C if h not in (2, 4) else A))
        for m in range(3):
            c, d, f, s = at_(T1, y, 0)
            w.part = "bus"
            w.plate(c + d * 278 + f * 40 * (m - 1), d, s, (39, 11, 43 * 1.5), C if (i + m) % 4 else W.BLUE)
    for e in (-1, 1):
        for h in range(6):
            for m in range(3):
                c, d, f, s = at_(T1, 204 * e - 6, 40 + 42 * h)
                w.part = "bus"
                w.plate(c + f * 40 * (m - 1), s, d, (39, 12, 41), W.BLUE if h in (2, 4) and m != 1 else C)
        for m in (-1, 1):
            c, d, f, s = at_(T1, 128 * e - 6, 0)
            w.part = "wheel"
            hoop(w, c + d * 26 + f * 74 * m, f, d, 24, 9, 16, 13, (B, A), tilt=0)
    for e in (-1, 1):                                             # a door that shuts too soon
        for h in range(3):
            c, d, f, s = at_(T1 - 0.135, 22 + 40 * e, 40 + 42 * h)
            w.part = "case"
            w.plate(c - f * 8, W.unit(f + s * 0.8 * e), d, (30, 9, 40), A)
    c, d, f, s = at_(T1 - 0.29, 92, 0)                            # the driver helps
    w.part = "folk"
    person(w, c, d, W.unit(-f - s * 0.6), C, A, (1.5, 1.3), 1.5)
    c, d, f, s = at_(T1 - 0.34, -150, 0)                          # the stop
    for h in range(5):
        w.part = "post"
        w.plate(c + d * (20 + 38 * h), f, d, (10, 10, 37), W.BLUE)
    w.plate(c + d * 208, f, d, (52, 11, 46), A)
    w.plate(c + d * 208 - f * 10, f, s, (13, 8, 40), W.BLUE)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return math.acos(max(-1.0, min(1.0, float(d @ UP)))) < 0.62 or 0 < t < 1.62 and abs(y) < 290

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        dark = d @ F < 0.1
        if k % 2:
            hs(w, c + d * 3, d, f, B if dark else (C, W.BLUE, A)[k // 2 % 3], A if dark else (B, C, C)[k // 2 % 3], 1 + k % 3, 0.95, C if dark else W.BLUE)
        else:
            for h in range(3):
                w.part = "tree"
                hoop(w, c + d * (58 + 27 * h), d, f, (24, 33, 21)[h], (6, 8, 6)[h], 27, 12, (B, B, W.BLUE) if dark else (A, A, W.BLUE), tilt=0.2 * (h - 1))
            w.plate(c + d * 23, f, d, (12, 12, 44), C)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(t - 1.25) < 0.24 and abs(y) < 560:
            return ("road", W.BLUE, False, 0)
        if d @ F < 0.12:
            return ("dark", B if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (A if d @ UP > 0.3 else C) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (B, 0) if math.cos(q) > 0 else (C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    night(w)
    train(w)
    bus(w)
    rest(w)
    core(w)
    air.fill(w, "star", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="case")
    land.first(w, "eye", "star", "owl", "case", "moon", "folk", "post", "wheel", "head", "collar", "arm", "cloak", "train", "bus", "window", "door", "house", "roof", "tree", "road", "dark", "land", "core", "core")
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
    "whole": look(S * 900 + UP * 760 + F * 420, UP * 440 + F * 180, 108, UP),
    "night": look(P(430, -150, 330), P(0, 0, 300), 104, UP),
    "train": look(at_(1.02, 30, 260)[0], P(0, 0, 230), 108, at_(0.7)[1]),
    "bus": look(at_(0.62, -120, 300)[0], at_(1.25, 0, 130)[0], 108, at_(0.9)[1]),
    "behind": look(P(-420, 180, 420), P(0, 0, 250), 106, UP),
    "owl": look(P(300, 330, 330), P(40, 130, 320), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Bats", "cytoplasm": ("Midnight", "even"), "sky": "Twilight"}
FLORA = [
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Cherry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wisp", "Time", 4), ("Acherontia", "Mass", 4), ("Whale", "Space", 2), ("Opabinia", "Charge", 4), ("Orthocone", "Mass", 4))]
HIVES = []
