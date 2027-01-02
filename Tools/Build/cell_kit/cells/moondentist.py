"""the moon in a dentist's chair
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "moondentist"
SEED = 4794
NAME = "Rather Wider, If You Can"
DESCRIPTION = "The moon has got a bad tooth, round at the back. It has been put in the chair and tipped, and it has a bib on. Rather wider, if you can, says the dentist, who has gone in with a lamp and a rope round the middle. The stars are in the waiting room, reading about boats."
ORIGIN = {
    "maker": "a tooth, round at the back",
    "today": "the moon, and somebody with a lamp",
    "needs": "it to stop talking",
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


Q = UP * 842
M = 232
FA = W.unit(F * 0.86 + UP * 0.50)                                 # tipped
FU = W.unit(UP * 0.86 - F * 0.50)


def moon(w):
    n = 17
    for i in range(n):
        la = math.pi * ((i + 0.5) / n - 0.5)
        rr = M * math.cos(la)
        k = max(4, round(math.tau * rr / 44))
        for j in range(k):
            a = math.tau * (j + 0.5 * (i % 2)) / k
            o = (FA * math.cos(a) + S * math.sin(a)) * math.cos(la) + FU * math.sin(la)
            mx, my = float(o @ S), float(o @ FU) + 0.24
            if o @ FA > 0 and (mx / 0.62) ** 2 + (my / 0.50) ** 2 < 1:    # rather wider, if you can
                continue
            w.part = "moon"
            crater = min(np.linalg.norm(o - W.unit(np.array(v))) for v in ((0.2, 0.9, 0.5), (-0.7, 0.2, 0.7), (0.6, -0.6, -0.5), (-0.5, -0.8, 0.1), (0.1, 0.1, -1.0))) < 0.22
            w.plate(Q + o * (M - (9 if crater else 0)), o, W.unit(FU - o * (o @ FU) + 1e-6 * S), (math.tau * rr / k * 0.95, 13, math.pi * M / n * 0.95), W.BLUE if crater or (i * 5 + j) % 13 == 0 else A)
    for k in range(26):                                           # lips
        a = math.tau * k / 26
        x, y = 0.66 * math.cos(a), 0.54 * math.sin(a) - 0.24
        o = W.unit(S * x + FU * y + FA * math.sqrt(max(0.05, 1 - x * x - y * y)))
        t = W.unit(-S * math.sin(a) * 0.66 + FU * math.cos(a) * 0.54)
        w.part = "lip"
        w.plate(Q + o * (M + 11), o, W.unit(t - o * (t @ o)), (26, 20, 33), B)
    for e in (-1, 1):                                             # teeth
        for k in range(7):
            x = (k - 3) * 0.150
            if e < 0 and k == 5:
                continue
            y = e * 0.40 * math.sqrt(max(0.1, 1 - (x / 0.62) ** 2)) - 0.24
            o = W.unit(S * x + FU * y + FA * math.sqrt(1 - x * x - y * y))
            w.part = "tooth"
            w.plate(Q + o * (M - 24) - FU * e * 3, FA, FU, (30, 16, 40), W.BLUE)
    for e in (-1, 1):                                             # looking somewhere else
        o = W.unit(FA * 0.72 + FU * 0.62 + S * 0.36 * e)
        v = W.unit(FU - o * (o @ FU))
        x = np.cross(o, v)
        w.part = "eye"
        for h in (-1, 0, 1):
            w.plate(Q + o * (M + 11) + v * 18 * h, o, x, (17, 11, 56 - 15 * abs(h)), W.BLUE)
        w.plate(Q + o * (M + 22) + v * 14, o, v, (20, 10, 22), B)
        w.plate(Q + o * (M + 13) + v * 44, o, W.unit(x * e - v * 0.55), (11, 13, 58), C)
    for k in range(6):                                            # tongue
        w.part = "tongue"
        q = k / 5
        w.plate(Q + FA * (150 - 230 * q) - FU * (150 - 46 * math.sin(3.0 * q)), W.unit(FU + FA * 0.5 * math.cos(3.0 * q)), S, (47, 15, 104 - 30 * (k == 0)), B if k % 3 else W.BLUE)
    c = Q - FA * 150 + S * 92 - FU * 66                           # there it is
    for h in range(3):
        w.part = "bad"
        hoop(w, c + FU * 38 * h, FU, FA, 34 - 3 * h, 7, 37, 14, (C, C, C, W.BLUE), tilt=0.06 * h)
    for k in range(5):
        a = math.tau * k / 5
        w.plate(c + FU * 106 + (FA * math.cos(a) + S * math.sin(a)) * 24, W.unit(FA * math.cos(a) + S * math.sin(a)), FU, (20, 12, 24), C if k % 2 else B)


def surgery(w):
    p = Q - FA * 62 + S * 20 - FU * 104                           # who has gone in
    w.part = "folk"
    person(w, p, FU, W.unit(-FA + S * 0.7), W.BLUE, C, (1.7, 1.5), 1.25)
    w.part = "lamp"
    hoop(w, p + FU * 96 - FA * 48 + S * 20, W.unit(-FA + S * 0.6), FU, 15, 6, 22, 9, (C, W.BLUE), tilt=0.5)
    a, b = p + FU * 58 + FA * 26, Q + FA * 300 - FU * 118
    for i in range(9):                                            # a rope round the middle
        q = (i + 0.5) / 9
        w.part = "rope"
        w.plate(a + (b - a) * q - FU * 26 * math.sin(math.pi * q), FU, W.unit(b - a - FU * 80 * math.cos(math.pi * q)), (7, 7, float(np.linalg.norm(b - a)) / 9 * 0.94), C)
    n = Q + FA * 318 - FU * 236                                   # and somebody on the end of it
    w.part = "tray"
    w.plate(n - UP * 9, UP, F, (120, 13, 92), W.BLUE)
    v = n - UP * 9
    for h in range(6):
        z = float(v @ UP) - 16 - 40 * h
        w.part = "stand"
        if z > R + 40:
            w.plate(v - UP * (26 + 40 * h) + F * 0, F, UP, (15, 15, 39), B)
    w.part = "folk"
    person(w, n, UP, W.unit(-F), C, W.BLUE, (1.4, 1.6), 1.1)
    for k in range(4):
        w.part = "tool"
        w.plate(n + S * (30 + 9 * k) + UP * 5 + F * 8, UP, W.unit(F + S * 0.1 * k), (5, 6, 46), W.BLUE if k % 2 else B)
    for r, m in ((248, 9),):                                      # the bib
        for i in range(-4, 5):
            for h in range(3):
                x = i * 0.135
                y = -0.86 - 0.02 * h
                o = W.unit(S * x + FU * y + FA * (0.50 - 0.20 * h))
                w.part = "bib"
                w.plate(Q + o * (M + 17), o, W.unit(FA - o * (o @ FA)), (32, 8, 46), W.BLUE if (i + h) % 2 else C)
    for i in range(7):                                            # the chair
        q = i / 6
        y = 62 - 175 * q
        for j in (-2, -1, 0, 1, 2):
            v = W.unit(-FA + FU * 0.0)
            w.part = "chair"
            w.plate(Q - FA * (M + 26) + FU * (110 - 52 * i) + S * 50 * j - FA * 0, FA, FU, (48, 17, 50), B if (i + j) % 4 else W.BLUE)
    for i in range(6):
        for j in (-2, -1, 0, 1, 2):
            if i < 1:
                continue
            w.part = "chair"
            w.plate(Q - FU * (M + 34) - FA * (M - 52 * i - 6) + S * 50 * j, FU, FA, (48, 17, 50), B if (i + j) % 4 else W.BLUE)
    for e in (-1, 1):
        for i in range(5):
            w.part = "arm"
            w.plate(Q + S * (M + 32) * e - FU * 74 - FA * (110 - 50 * i), FU, FA, (38, 16, 48), C)
        for h in range(3):
            w.plate(Q + S * (M + 32) * e - FU * (104 + 46 * h) - FA * 60, S, FU, (32, 14, 45), W.BLUE if h % 2 else C)
    for h in range(3):
        w.part = "stand"
        hoop(w, UP * (R + 22 + 36 * h) - F * 20, UP, F, 74 - 16 * h, 10 - h, 37, 15, (B, C), tilt=0)
    c = Q + FA * 318 + FU * 84 - S * 170                                   # the light
    g = W.unit(Q + FA * 100 - c)
    for r, k in ((68, 11), (40, 7)):
        w.part = "lamp"
        hoop(w, c + g * (68 - r) * -0.9, g, S, r, k, 24, 11, (C, C, W.BLUE), tilt=0.6)
    w.plate(c - g * 44, g, S, (40, 13, 40), W.BLUE)
    a, b, z = c - g * 60, Q + FU * 262 + FA * 30 - S * 120, Q - FA * 286 + FU * 130
    for u, v in ((a, b), (b, z)):
        L = float(np.linalg.norm(v - u))
        m = round(L / 44)
        for i in range(m):
            w.part = "stand"
            w.plate(u + (v - u) * (i + 0.5) / m, S, W.unit(v - u), (17, 17, L / m * 0.94), B if i % 3 else W.BLUE)


def star(w, c, n, u, k, hue):
    x = np.cross(n, u)
    for a in range(5):
        o = u * math.cos(math.tau * a / 5) + x * math.sin(math.tau * a / 5)
        w.part = "star"
        w.plate(c + o * 13 * k, n, o, (9 * k, 8, 18 * k), hue)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.80

    def put(k, d, x, z):                                          # the stars are in the waiting room
        f = turned(d, UP + S * 0.1)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 4 == 3:
            w.part = "bench"
            w.plate(c + d * 26, d, f, (62, 10, 62), C)
            w.plate(c + d * 12, f, d, (13, 13, 20), W.BLUE)
            for m in range(3):
                w.part = "mag"
                w.plate(c + d * (35 + 5 * m) + s * 8 * m, d, W.unit(f + s * 0.4 * m), (28, 4, 36), (A, W.BLUE, B)[m])
            return
        hue = (B, A, B)[k % 3]
        for m in (-1, 1):
            q = c + s * 40 * m
            w.part = "bench"
            w.plate(q + d * 34, d, f, (66, 10, 46), hue)
            w.plate(q + d * 66 - f * 26, f, d, (66, 10, 52), hue)
            w.plate(q + d * 13, s, d, (40, 9, 28), W.BLUE)
            star(w, q + d * 78 - f * 4, f, d, 1.35, C)
            if (k + m) % 3:
                w.part = "mag"
                for e in (-1, 1):
                    w.plate(q + d * 62 + f * 25 + s * 12 * e, W.unit(f + s * 0.4 * e), d, (22, 5, 30), W.BLUE if m > 0 else A)
    spread(w, 156, clear, put)

    def paint(d, i, h):
        return ("floor", ((A if (i // 2 + h // 2) % 2 else C) if d @ UP > -0.55 else B) if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE if abs(lat) < 0.2 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    moon(w)
    surgery(w)
    rest(w)
    core(w)
    air.fill(w, "chair", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "star", "mag", "lamp", "tool", "rope", "folk", "eye", "bad", "tooth", "lip", "tongue", "bib", "tray", "arm", "stand", "chair", "moon", "bench", "floor", "land", "core", "core")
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
    "whole": look(F * 900 + UP * 900 + S * 420, UP * 760, 106, UP),
    "wider": look(Q + FA * 420 - FU * 20, Q - FU * 50, 104, FU),
    "in": look(Q + FA * 175 - FU * 20 - S * 60, Q - FA * 150 + S * 60 - FU * 50, 112, FU),
    "lamp": look(Q + FA * 390 + FU * 60 + S * 300, Q + FU * 20, 106, UP),
    "waiting": look(at_(1.15, 60, 150)[0], at_(0.35, 0, 260)[0], 108, at_(0.8)[1]),
    "out": look(Q - FA * 120 + FU * 40 - S * 60, Q + FA * 200 - FU * 60, 112, FU),
}
PARTS = {"nucleus": "Peel", "membrane": "Thiswonthurt", "cytoplasm": ("Pockets", "layers"), "sky": "Hush"}
FLORA = [
    {"species": "BleedingHeart", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wisp", "Mass", 4), ("Opabinia", "Time", 4), ("Firefish", "Space", 4), ("Vipera", "Charge", 4), ("SeaAngel", "Charge", 4))]
HIVES = []
