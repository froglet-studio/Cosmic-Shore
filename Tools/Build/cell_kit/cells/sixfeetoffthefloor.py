"""A town on a giant's staircase, with a ladder up every step and a different country on each one.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sixfeetoffthefloor"
SEED = 4631
NAME = "Mind the Top One, It Creaks"
DESCRIPTION = "There are nine of them and it takes about a week to do one. The people on the third grow beans. The people on the fifth have never been down. Somebody has put a railway up the banister, and it goes backwards very fast. In the middle there is a carpet, it is orange, and all the roads are on that because it is warmer. He is standing at the top in his slippers and cannot remember what he came up for. When he goes down again they ring a bell and everybody gets in against the wall. Fly up it, over the edge of every step, and out between his ankles."
ORIGIN = {
    "maker": "whoever lives upstairs",
    "today": "nine steps, and a town on every one",
    "needs": "somebody to oil the top one",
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


def rise(d):
    return table(d, 395, 1.1) + smooth(0.75, 0.45, d @ UP) * 9 * math.sin(8 * (d @ X)) * math.cos(9 * (d @ Z))


N, DEEP, UPS, WIDE = 9, 74, 44, 205


def edge(i):
    """where the front of step i is, and how high its top"""
    return -345 + DEEP * i, UPS * (i + 1)


LAND = ((A, W.BLUE), (W.BLUE, B), (A, A), (B, W.BLUE), (W.BLUE, W.BLUE), (A, C), (B, B), (A, W.BLUE), (W.BLUE, B))


def stairs(w):
    for i in range(N):
        x, y = edge(i)
        for j in range(10):
            z = -WIDE + 2 * WIDE * (j + 0.5) / 10
            red = abs(z) < 62
            w.part = "carpet" if red else "tread"
            for k in range(2):
                w.plate(G(x + DEEP * (k + 0.5) / 2, y, z), UP, F, (39, 10, 35), C if red else LAND[i][(j + k) % 2])
            w.part = "carpet" if red else "riser"
            w.plate(G(x - 3, y - UPS / 2 - 3, z), F, UP, (39, 9, 31), C if red else (B if (i + j) % 2 else W.BLUE))
        if i < N - 1:
            w.part = "rod"                                        # it keeps the carpet on
            w.plate(G(x + DEEP - 11, y + 9, 0), UP, S, (6, 6, 122), W.BLUE)
    for i in range(N):                                            # and this is the side of it
        x, y = edge(i)
        w.part = "side"
        for h in range(i + 1):
            if i > 5 and h < 4:
                continue                                          # there is a cupboard under there
            w.plate(G(x + DEEP / 2, UPS * (h + 0.5), -WIDE - 5), S, F, (UPS * 0.93, 9, DEEP * 0.94), (C, W.BLUE, B, A)[(i + 2 * h) % 4])
            w.plate(G(x + DEEP / 2, UPS * (h + 0.5), WIDE + 5), S, F, (UPS * 0.93, 9, DEEP * 0.94), (C, W.BLUE, B, A)[(i + 2 * h) % 4])


def giant(w):
    """he came up for something"""
    y = UPS * N + 6
    for e in (-1, 1):
        z = 64 * e
        x0 = edge(N - 1)[0] + 40
        w.part = "slipper"
        for h in range(5):
            half = (36, 40, 38, 33, 24)[h]
            for s_ in (-1, 1):
                w.plate(G(x0 + 72 - 30 * h, y + 14, z + s_ * half), S, F, (30, 9, 29), B)
            if h > 1:
                w.plate(G(x0 + 72 - 30 * h, y + 33 - 3 * (h - 2), z), UP, F, (half * 2, 9, 29), B if h < 4 else C)
        w.plate(G(x0 - 62, y + 15, z), F, UP, (46, 9, 27), C)
        w.part = "leg"
        for h in range(5):
            r = 28 + 3.6 * h
            hoop(w, G(x0 + 42 + 3 * h, y + 42 + 35 * h, z), UP, F, r, 8, 33, 9, (W.BLUE, C) if h > 1 else (A, A, W.BLUE), off=0.0 if h > 1 else 0.3)


def bannister(w):
    for i in range(N + 1):                                        # and a railway up the top
        x = edge(0)[0] + DEEP * i - 8
        y = UPS * max(i, 1) if i < N else UPS * N
        w.part = "post"
        for h in range(3):
            w.plate(G(x + 20, y + 20 + 33 * h, WIDE - 22), F, UP, (15 if h == 1 else 11, 15 if h == 1 else 11, 32), W.BLUE if h != 1 else C)
    a, b = G(edge(0)[0] - 10, UPS + 112, WIDE - 22), G(edge(0)[0] + DEEP * N - 14, UPS * N + 114, WIDE - 22)
    v = W.unit(b - a)
    n = W.unit(np.cross(v, S))
    n = n if n @ UP > 0 else -n
    w.part = "rail"
    for i in range(17):
        w.plate(a + (b - a) * (i + 0.5) / 17, n, v, (30, 12, float(np.linalg.norm(b - a)) / 17 * 0.95), C if i % 2 else B)
    w.part = "train"
    for i in range(5):
        c = a + (b - a) * (0.36 + 0.095 * i) + n * 26
        for e in (-1, 1):
            w.plate(c + S * 14 * e, S, v, (24, 6, 56), A if i else W.BLUE)
        w.plate(c + n * 17, n, v, (32, 6, 60), W.BLUE if i else C)
        if i == 0:
            hoop(w, c - v * 16 + n * 30, n, v, 7, 5, 19, 5, (C,))
        else:
            for e in (-1, 1):
                w.plate(c + S * 19 * e + n * 3, S, v, (11, 4, 34), W.BLUE)


def little(w, c, k, hue, tile):
    """a house, about as high as a shoe"""
    for e in (-1, 1):
        w.plate(c + UP * 14 + S * 13 * e, S, F, (26, 6, 25), hue)
        w.plate(c + UP * 14 + F * 13 * e, F, S, (26, 6, 19), W.BLUE if e < 0 and k % 2 else hue)
        w.plate(c + UP * 35 + S * 8 * e, W.unit(UP + S * e * 1.1), F, (25, 6, 33), tile)


def countries(w):
    n = 0
    for i in range(N - 1):
        x, y = edge(i)
        for j in range(8):
            z = (-184, -152, -120, -88, 88, 116, 144, 164)[j]
            if j == 7:
                continue
            c = G(x + 27, y + 6, z)
            n += 1
            if i == 2:                                            # beans
                w.part = "bean"
                for h in range(3):
                    w.plate(c + UP * (12 + 21 * h), F, UP, (6, 6, 20), C)
                    w.plate(c + UP * (18 + 21 * h) + S * (9 if h % 2 else -9), W.unit(UP + S * 0.4), S, (13, 5, 15), A)
            elif i == 4 and j % 2:                                # snow, and it is always four o'clock
                w.part = "fir"
                for h in range(3):
                    hoop(w, c + UP * (13 + 17 * h), UP, F, 15 - 4 * h, 6 - h, 15, 5, (W.BLUE, W.BLUE, A), tilt=0.7)
            elif (i + j) % 3 == 0:
                w.part = "tree"
                w.plate(c + UP * 11, F, UP, (7, 7, 20), C)
                hoop(w, c + UP * 32, UP, F, 12, 6, 22, 6, (A, W.BLUE))
            else:
                w.part = "house"
                little(w, c, n, (W.BLUE, C, B, A)[(i + j) % 4], (B, B, C, C)[(i + j) % 4])
        w.part = "ladder"                                         # and one of these for each
        z = 46 if i % 2 else -46
        if i:
            for e in (-1, 1):
                w.plate(G(x - 17, y - 16, z + 9 * e), F, W.unit(UP + F * 0.28), (5, 5, 62), B)
            for h in range(4):
                w.plate(G(x - 22 + 3.4 * h, y - 38 + 13 * h, z), F, S, (5, 5, 15), W.BLUE)
        w.part = "folk"
        for k in range(3):
            person(w, G(x + 24, y + 6, -32 + 32 * k + 7 * (i % 2)), UP, W.unit(F * (1 if k % 2 else -1) + S * 0.4), (A, B, W.BLUE)[(i + k) % 3], B if (i + k) % 3 != 1 else A, (0.5, 0.8) if k else (2.8, 0.6), 0.34)
    for k in range(9):
        person(w, G(edge(0)[0] - 38 - 9 * (k % 2), 4, -160 + 40 * k), UP, F, (A, B, C)[k % 3], (C, A, B)[k % 3], (2.6, 0.5) if k % 2 else (0.5, 0.5), 0.5)


def under(w):
    """he keeps the vacuum cleaner in there"""
    x0, x1 = edge(6)[0], edge(8)[0] + DEEP
    for e in (-1, 1):
        w.part = "cupboard"
        for h in range(4):
            for x in (x0 + 6, x1 - 6):
                w.plate(G(x, 22 + 44 * h, (WIDE + 8) * e), S, UP, (14, 13, 43), C)
        for k in range(4):
            w.plate(G(x0 + (x1 - x0) * (k + 0.5) / 4, 177, (WIDE + 8) * e), S, F, (14, 13, 54), C)
    w.part = "bulb"
    c = G((x0 + x1) / 2, 118, 0)
    for h in range(3):
        hoop(w, c + UP * (16 * h - 16), UP, F, (13, 20, 11)[h], 7, 16, 6, (C,), tilt=0.5 * (h - 1))
    w.plate(c + UP * 42, F, UP, (5, 5, 34), W.BLUE)
    w.part = "box"
    for k in range(7):
        c = G(x0 + 34 + 27 * k, 6, -130 + 260 * ((k * 0.618) % 1))
        for a, b in ((F, S), (S, F)):
            for e in (-1, 1):
                w.plate(c + UP * 20 + a * 18 * e, a, UP, (36, 7, 38), (A, B, C)[k % 3])


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.66

    def put(k, d, x, z):                                          # it is the hall down there
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 3 == 0:
            w.part = "bootlace"
            for h in range(5):
                a = 1.1 * h
                w.plate(c + d * (8 + 3 * math.sin(a)) + f * (26 * h - 52) + s * 15 * math.sin(a), d, W.unit(f + s * 0.6 * math.cos(a)), (8, 8, 28), W.BLUE if k % 2 else C)
        elif k % 3 == 1:
            home(w, d, f, (W.BLUE, C)[k % 2], B, 0.95, 1, C if k % 2 == 0 else A)
        else:
            w.part = "button"
            hoop(w, c + d * 7, d, f, 21, 9, 15, 8, (A, A, C), tilt=9)
    spread(w, 110, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.73:
            return ("floor", (B, W.BLUE)[(i // 2 + h) % 2], (i + h) % 3 == 0, 0)
        return ("floor", (C, A, W.BLUE, C)[(i // 3 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C if abs(math.sin(q * 1.5)) < 0.3 else (B if int((lat + 2) * 6) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bannister(w)
    giant(w)
    countries(w)
    stairs(w)
    under(w)
    rest(w)
    core(w)
    air.fill(w, "ladder", "steps", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="boot")
    land.first(w, "folk", "train", "ladder", "rod", "slipper", "leg", "bean", "fir", "tree", "house", "rail", "post", "bulb", "box", "cupboard", "carpet", "tread", "riser", "side", "button", "bootlace", "window", "door", "roof", "floor", "core", "core")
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
    "whole": look(-F * 700 + S * 640 + UP * 1010, UP * 680, 104, UP),
    "bottom": look(G(-470, 70, -20), G(0, 260, 0), 106, UP),
    "up": look(G(-290, 190, -80), G(210, 440, 30), 104, UP),
    "train": look(G(40, 420, 290), G(130, 380, 120), 104, UP),
    "cupboard": look(G(150, 90, 320), G(230, 100, -60), 104, UP),
    "down": look(G(300, 540, 0), G(-200, 150, 0), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Mindthecarpet", "cytoplasm": ("Button", "clumps"), "sky": "Hundredandfour"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Time", 4), ("Lyrebird", "Charge", 4), ("Agapornis", "Space", 4), ("Earwig", "Mass", 4), ("Centrocercus", "Time", 4))]
HIVES = []
