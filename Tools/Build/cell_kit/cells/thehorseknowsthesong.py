"""Apples in heaps as high as a house, a horse walking round and round with a stone wheel, and a press with a tree for a handle.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thehorseknowsthesong"
SEED = 4495
NAME = "The Horse Knows All the Words by Now"
DESCRIPTION = "They are the sort of apples that you cannot eat, and there are eleven heaps of them. The horse goes round, and the stone goes round after the horse, and the noise is like somebody walking on very wet snow. Then it is all put up in layers with straw, like a cake for a giant, and nine people hang on the end of a tree until it runs out brown at the bottom. The wasps have been here since Tuesday and can no longer fly straight. Everybody sings the same song, because it is the right speed. The horse stops dead at the end of the last verse, and he will not go on until somebody starts again."
ORIGIN = {
    "maker": "eleven heaps of apples that you can't eat",
    "today": "a horse, a stone, some straw and a whole tree",
    "needs": "wasps",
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


def rise(d):
    return table(d, 470, 1.0)


MX, MZ, MR = 120.0, -60.0, 142.0


def mill(w):
    w.part = "trough"                                             # it goes round, and round
    M = 26
    for m in range(M):
        a = math.tau * (m + 0.5) / M
        v = F * math.cos(a) + S * math.sin(a)
        t = np.cross(UP, v)
        c = G(MX, 0, MZ) + v * MR
        L = math.tau * MR / M
        w.plate(c + UP * 9, UP, t, (44, 12, L * 0.94), C if m % 3 else B)
        for g in (-1, 1):
            w.plate(c + v * 30 * g + UP * 21, v, t, (32, 11, L * (1 + 0.2 * g) * 0.94), W.BLUE)
    w.part = "stone"                                              # the stone
    a = 0.9
    v = F * math.cos(a) + S * math.sin(a)
    t = np.cross(UP, v)
    c = G(MX, 88, MZ) + v * MR
    for lay in range(3):
        hoop(w, c, v, UP, 24 + 22 * lay, 8 + 4 * lay, 27, 20, (W.BLUE, W.BLUE, B) if lay == 2 else (W.BLUE,))
    w.part = "axle"
    o = G(MX, 0, MZ)
    w.plate(o + UP * 62, F, UP, (26, 26, 122), C)
    w.plate(o + UP * 130, UP, F, (40, 12, 40), B)
    for m in range(6):
        w.plate(o + UP * 88 + v * (24 + 38 * m), UP, v, (13, 13, 36), C)
    q = o + v * 246 + t * 78 * -1
    for m in range(3):
        stick(w, o + UP * 88 + v * 232 - t * 28 * m, o + UP * 88 + v * 232 - t * 28 * (m + 1) + UP * 2, 9, 9, C)
    horse(w, o + v * 236 - t * 150, W.unit(-t + v * 0.06), 1.5, C)
    p = o + v * 236 - t * 262
    person(w, p + v * 34, UP, W.unit(-t), A, B, (2.4, 0.6), 1.05)


def horse(w, c, f, k, hue):
    s = np.cross(UP, f)

    def q(x, y, z=0.0):
        return c + (f * x + UP * y + s * z) * k
    w.part = "horse"
    for m in range(5):
        hoop(w, q(-40 + 20 * m, 78), f, UP, (18, 21, 20, 21, 18)[m] * k, 9, 19 * k, 6, (hue, hue, W.BLUE) if m == 2 else (hue,))
    for x in (-36, 36):
        for z in (-11, 11):
            st = 8 * (1 if (x > 0) == (z > 0) else -1)
            stick(w, q(x, 62, z), q(x + st * 0.5, 30, z), 11 * k, 11 * k, hue)
            stick(w, q(x + st * 0.5, 29, z), q(x + st, 2, z), 8 * k, 8 * k, W.BLUE)
    for m in range(3):
        w.plate(q(50 + 10 * m, 92 + 14 * m), W.unit(f + UP * 0.8), W.unit(UP + f * 0.7), ((21 - 2 * m) * k, 15 * k, 18 * k), hue)
        w.plate(q(40 + 10 * m, 100 + 14 * m), W.unit(f + UP * 0.8), W.unit(UP + f * 0.7), (6 * k, 9 * k, 18 * k), B)
    w.plate(q(88, 122), W.unit(UP + f * 0.8), W.unit(f - UP * 0.8), (14 * k, 15 * k, 36 * k), hue)
    w.plate(q(-62, 64), f, W.unit(UP + f * 0.3), (9 * k, 7 * k, 48 * k), B)
    w.part = "collar"
    hoop(w, q(47, 90), W.unit(f + UP * 0.5), UP, 23 * k, 10, 8 * k, 6 * k, (B, A))


def press(w):
    c = G(-196, 0, 60)
    w.part = "bed"
    for i in range(3):
        w.plate(c + UP * 34 + S * 54 * (i - 1), UP, F, (52, 14, 164), W.BLUE)
    for e in (-1, 1):
        for g in (-1, 1):
            w.plate(c + F * 66 * e + S * 64 * g + UP * 13, F, UP, (22, 22, 25), C)
    w.part = "cheese"                                             # like a cake for a giant
    for h in range(7):
        y = 50 + 21 * h
        for i in range(4):
            for j in range(4):
                if 0 < i < 3 and 0 < j < 3:
                    continue
                w.plate(c + F * 34 * (i - 1.5) + S * 34 * (j - 1.5) + UP * y, UP, F, (32, 14, 32), C if h % 2 == 0 else B)
        for g in range(8):                                        # straw
            a = math.tau * g / 8 + 0.3 * h
            v = F * math.cos(a) + S * math.sin(a)
            w.plate(c + v * 88 + UP * (y + 9), UP, v, (7, 4, 22), W.BLUE)
    w.part = "juice"
    for g in (-1, 0, 1):
        for m in range(2):
            w.plate(c + F * 98 + S * 34 * g + UP * (27 - 16 * m), F, UP, (11, 6, 15), C)
    w.part = "vat"
    for m in range(2):
        hoop(w, c + F * 126 + UP * (12 + 18 * m), UP, F, 32, 12, 17, 6, (B, W.BLUE) if m else (B,))
    w.plate(c + F * 126 + UP * 20, UP, F, (40, 5, 40), C)
    w.part = "lever"                                              # the tree, and nine people on the end of it
    a, b = c - F * 118 + UP * 236, c + F * 356 + UP * 186
    a, b = c - S * 116 + UP * 246, c + S * 300 + UP * 190
    v = W.unit(b - a)
    for m in range(9):
        p = a + (b - a) * (m + 0.5) / 9
        w.plate(p, W.unit(np.cross(F, v)), v, (36 - 2.0 * m, 36 - 2.0 * m, float(np.linalg.norm(b - a)) / 9 * 0.95), W.BLUE if m % 4 == 3 else B)
    w.plate(c + UP * 209, UP, F, (120, 12, 120), W.BLUE)
    for g in (-1, 1):
        w.plate(c - S * 104 + F * 34 * g + UP * 140, F, UP, (22, 20, 276), C)
    n = 0
    for m in range(5):
        for g in (-1, 1):
            if m == 4 and g > 0:
                continue
            n += 1
            t = 0.60 + 0.085 * m
            p = a + (b - a) * t - UP * 128 + F * 21 * g
            person(w, p, UP, -F * g, (A, C, A)[n % 3], (B, W.BLUE, C)[n % 3], (2.75, 2.75), 1.04)


def heaps(w):
    w.part = "apple"
    k = 0
    for x, z, r in ((-20, -300, 74), (-170, -240, 62), (-300, -110, 66), (-330, 60, 60), (-60, 330, 70), (110, 320, 62), (260, 220, 66), (330, 90, 52), (300, -230, 60), (160, -330, 56), (-250, 260, 58)):
        k += 1
        hue = (C, C, A)[k % 3]
        for lay in range(5):
            rr = r * (1 - lay / 5) + 6
            n = max(1, int(math.tau * rr / 28))
            for m in range(n):
                a = math.tau * (m + 0.5 * (lay % 2)) / n
                v = F * math.cos(a) + S * math.sin(a)
                c = G(x, 12 + 21 * lay, z) + v * (rr if n > 1 else 0)
                w.plate(c, W.unit(UP + v * 0.8), np.cross(UP, v), (24, 20, 24), hue if (m + lay) % 6 else W.BLUE)
    for m in range(12):                                           # wasps. they can no longer fly straight
        a = 2.4 * m
        c = G(-190 + (120 + 20 * (m % 4)) * math.cos(a), 236 + 26 * (m % 5), 60 + (120 + 20 * (m % 4)) * math.sin(a))
        f = W.unit(F * math.cos(3 * m) + S * math.sin(3 * m) + UP * 0.4 * math.sin(m))
        s = W.unit(np.cross(UP, f))
        w.part = "wasp"
        for i in range(4):
            w.plate(c + f * 9 * (i - 1.5), UP, f, (13 - 2 * abs(i - 1), 12, 8.5), C if i % 2 else B)
        for g in (-1, 1):
            w.plate(c + s * 17 * g + UP * 8, W.unit(UP + s * 0.4 * g), s, (10, 3, 23), W.BLUE)


def orchard(w):
    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        c = d * (rise(d) + 4)
        f = turned(d, F)
        if k % 6 == 5:
            home(w, d, f, W.BLUE, B, 1.3, 1, C)
            return
        w.part = "trunk"
        w.plate(c + d * 24, f, d, (17, 17, 46), B)
        w.part = "leaves"
        for m in range(3):
            hoop(w, c + d * (62 + 29 * m), d, f, (42, 52, 32)[m], (9, 10, 7)[m], 30, 11, (A, A, A, A, W.BLUE), tilt=(-0.4, 0.05, 0.65)[m], off=0.5 * (m % 2))
        w.part = "hanging"
        for m in range(5):
            a = math.tau * m / 5 + k
            v = f * math.cos(a) + np.cross(d, f) * math.sin(a)
            w.plate(c + d * (72 + 12 * (m % 2)) + v * 62, v, d, (15, 13, 15), C)
    spread(w, 116, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("yard", W.BLUE if (i + h) % 3 else B, False, 0)
        return ("land", (B if d @ F > 0.3 else C) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(5 * q) > -0.3 else (A, 0))


def build(w):
    mill(w)
    press(w)
    heaps(w)
    orchard(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    mill(w)
    press(w)
    heaps(w)
    orchard(w)
    core(w)
    air.fill(w, "barrel", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="wheel")
    land.first(w, "collar", "hat", "arm", "man", "wasp", "juice", "hanging", "lever", "horse", "axle", "stone", "trough", "vat", "cheese", "bed", "apple", "trunk", "leaves", "window", "house", "wall", "roof", "yard", "land", "core", "core")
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
    "whole": look(F * 700 - S * 440 + UP * 1130, UP * 640, 104, UP),
    "mill": look(G(320, 230, 60), G(70, 60, -60), 104, UP),
    "press": look(G(20, 190, 300), G(-200, 130, 50), 104, UP),
    "under": look(G(-120, 150, 400), G(-200, 190, 40), 108, UP),
    "horse": look(G(-30, 120, -210), G(240, 80, 60), 104, UP),
    "far": look(-F * 760 + S * 460 + UP * 960, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Trojanhorse", "cytoplasm": ("Orchard", "streams"), "sky": "Window"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Flytrap", "element": "Mass", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Time", 4), ("Hedgehog", "Charge", 3), ("Helix", "Space", 4), ("Theraphosa", "Mass", 4), ("Fox", "Time", 2))]
HIVES = []
