"""A dark shed where the giant paper heads for a carnival are kept, two hundred of them on shelves, all smiling, eleven months of the year.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "waitingforfebruary"
SEED = 4360
NAME = "They Only Go Out in February"
DESCRIPTION = "They are as big as cars, and they are all laughing. There is a king with cheeks like cushions, and a cook, and a moon, and a policeman, and somebody who used to be prime minister, and they are up on shelves as high as the roof, looking at the door. Nobody comes in here in June. There is one light, and a ladder, and a woman with a pot of glue who does the ears, because it is always the ears. If you put one on you look out through the mouth. It takes two people to lift the king and then only one to be him. She talks to them while she works, and she tells them who won. On the last night they are all paraded round the town, and the oldest one gets burnt, and everybody cries. None of them has asked how old it is."
ORIGIN = {
    "maker": "a woman with a pot of glue",
    "today": "two hundred heads, and it is always the ears",
    "needs": "one week in February",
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
    return R + 4


def head(w, c, u, f, hue, k):
    """c is under its chin, and it is laughing"""
    s = np.cross(u, f)
    other = {A: C, B: C, C: B}[hue]
    P = lambda a, y, b: c + f * a + u * y + s * b
    w.part = "eye"
    for g in (-1, 1):
        w.plate(P(37, 52, 14 * g), W.unit(f + s * 0.2 * g), s, (14, 6, 16), W.BLUE)
        w.plate(P(41, 51, 13 * g), W.unit(f + s * 0.2 * g), s, (8, 5, 7), other)
        w.part = "brow"
        w.plate(P(39, 65, 15 * g), f, W.unit(s * g - u * (0.35 if k % 3 else -0.4)), (5, 6, 19), other)
        w.part = "eye"
    w.part = "nose"
    w.plate(P(46, 41, 0), W.unit(f + u * 0.2), u, (11 + k % 4, 17, 15), other)
    w.part = "cheek"
    for g in (-1, 1):
        w.plate(P(38, 32, 22 * g), W.unit(f + s * 0.5 * g), u, (15, 8, 14), other)
    w.part = "grin"
    for g in (-1, 0, 1):
        w.plate(P(43 - 3 * abs(g), 14 + 3 * abs(g), 12 * g), W.unit(f + s * 0.3 * g), W.unit(s + u * 0.4 * g), (8, 5, 13), W.BLUE)
    w.part = "ear"
    for g in (-1, 1):
        w.plate(P(0, 44, 45 * g), W.unit(s * g - f * 0.4), u, (13, 7, 21), other)
    w.part = "skull"
    for h in range(3):
        hoop(w, P(0, 14 + 24 * h, 0), u, f, (34, 38, 34)[h], 8, 23, 6, (hue,), (-0.2, 0, 0.25)[h], 0.5)
    if k % 4 == 0:                                                # a king
        w.part = "crown"
        hoop(w, P(0, 80, 0), u, f, 27, 6, 15, 5, (other, W.BLUE), -0.15)
    elif k % 4 == 1:                                              # a cook
        w.part = "crown"
        hoop(w, P(0, 84, 0), u, f, 22, 6, 22, 5, (W.BLUE,), -0.2)
        w.plate(P(0, 97, 0), u, f, (40, 7, 40), W.BLUE)
    elif k % 4 == 2:                                              # curls
        w.part = "crown"
        for m in range(5):
            q = math.tau * m / 5
            w.plate(P(20 * math.cos(q), 80, 20 * math.sin(q)), u, f, (17, 13, 17), other)
    else:                                                         # used to be prime minister
        w.part = "crown"
        w.plate(P(0, 76, 0), u, f, (62, 5, 62), other)
        w.plate(P(0, 88, 0), u, f, (38, 18, 38), other)


def shelves(w):
    n = 0
    for i in range(1, 7):
        t = 0.62 + 0.385 * (i - 1)
        m = int(math.tau * R * math.sin(t) / 143)
        for j in range(m):
            q = math.tau * (j + 0.5 * (i % 2)) / m
            d = W.unit(UP * math.cos(t) + (F * math.cos(q) + S * math.sin(q)) * math.sin(t))
            f = turned(d, UP)
            s = np.cross(d, f)
            wide = math.tau * R * math.sin(t) / m
            for h in range(2):
                n += 1
                c = d * (R + 28 + 142 * h)
                w.part = "shelf"
                w.plate(c, d, s, (76, 7, wide * (1 + 142 * h / R) * 0.95), C if h else B)
                if (n * 5) % 17 == 3:                             # one that is out
                    continue
                head(w, c + d * 5, d, W.unit(f + s * 0.25 * math.sin(2.1 * n)), (A, B, C, B, A)[(n * 7 + i) % 5], n)
            w.part = "post"
            e = d * (R + 28) + s * wide / 2
            for g in (-1, 1):
                stick(w, e + f * 45 * g - d * 20, e + f * 45 * g + d * 262, 7, 7, W.BLUE)


def king(w0):
    # it takes two people to lift him
    w = Bigger(w0, UP * (R + 40), 3.7)
    c, u, f, s = UP * (R + 40), UP, F, S
    P = lambda a, y, b: c + f * a + u * y + s * b
    w.part = "eye"
    for g in (-1, 1):
        w.plate(P(40, 57, 15 * g), W.unit(f + s * 0.25 * g), s, (13, 4, 15), W.BLUE)
        w.plate(P(43, 56, 14 * g), W.unit(f + s * 0.2 * g), s, (8, 4, 7), A)
        w.part = "brow"
        w.plate(P(41, 69, 16 * g), f, W.unit(s * g - u * 0.3), (4, 5, 20), A)
        w.part = "cheek"
        hoop(w, P(41, 38, 23 * g), W.unit(f + s * 0.5 * g), u, 5, 6, 6, 4, (C,), 0.5)
        w.plate(P(44.5, 38, 24.5 * g), W.unit(f + s * 0.5 * g), u, (8, 3, 8), C)
        w.part = "ear"
        hoop(w, P(-2, 48, 48 * g), W.unit(s * g - f * 0.4), u, 7, 6, 5, 3, (C,), 0, 0, 0.7)
        w.part = "eye"
    w.part = "nose"
    hoop(w, P(47, 47, 0), W.unit(f + u * 0.2), u, 5.5, 7, 9, 4, (C,), 0.4)
    w.part = "grin"                                               # you look out through the mouth
    for g in range(-3, 4):
        w.plate(P(41 - 0.9 * g * g, 32 + 0.8 * g * g, 5.6 * g), W.unit(f + s * 0.16 * g), u, (5, 3, 5), W.BLUE)
        w.plate(P(41 - 0.9 * g * g, 9 + 1.7 * g * g, 5.6 * g), W.unit(f + s * 0.16 * g), W.unit(s + u * 0.13 * g), (5, 5, 5.6), C)
    w.part = "beard"
    for k in range(11):
        q = -1.5 + 3.0 * k / 10
        w.plate(P(36 * math.cos(q), 1, 36 * math.sin(q)), W.unit(f * math.cos(q) + s * math.sin(q)), u, (9, 4, 14), W.BLUE)
    w.part = "skull"
    for h in range(8):
        y = 4 + 10.5 * h
        r = (34, 37, 39, 40, 40, 39, 36, 31)[h]
        for k in range(18):
            q = math.tau * k / 18
            if h in (1, 2) and min(q, math.tau - q) < 0.52:
                continue
            o = f * math.cos(q) + s * math.sin(q)
            w.plate(P(0, y, 0) + o * r, W.unit(o + u * (0, 0, 0, 0, 0, 0.1, 0.3, 0.5)[h]), np.cross(u, o), (9.8, 2.4, math.tau * r / 18 * 0.95), B)
    w.part = "crown"
    for h in range(2):
        hoop(w, P(0, 86 + 8 * h, 0), u, f, 31, 14, 7.5, 3, (C,) if h == 0 else (C, A), -0.12)
    for k in range(7):
        q = math.tau * k / 7
        o = f * math.cos(q) + s * math.sin(q)
        w.plate(P(0, 104, 0) + o * 33, o, u, (6, 3, 15), C)
    w0.part = "trestle"
    for i in (-1, 1):
        for j in (-1, 1):
            stick(w0, UP * (R + 4) + F * 92 * i + S * 84 * j, UP * (R + 38) + F * 78 * i + S * 72 * j, 11, 11, C)


def glue(w):
    # who tells them who won
    c = UP * (R + 6) + S * 244 + F * 10
    w.part = "ladder"
    for g in (-1, 1):
        stick(w, c + F * 24 * g, c + F * 18 * g + UP * 178 - S * 38, 6, 6, W.BLUE)
        stick(w, c + F * 24 * g + S * 74, c + F * 18 * g + UP * 178 - S * 30, 6, 6, W.BLUE)
    for h in range(7):
        w.plate(c + UP * (22 + 23 * h) - S * (4.8 + 4.9 * h), UP, F, (13, 4, 38), C)
    p = c + UP * 160 - S * 34
    person(w, p, UP, W.unit(-S - F * 0.2), A, C, (2.0, 1.4), 1.0)
    w.part = "pot"
    hoop(w, p + F * 40 + UP * 6, UP, F, 9, 6, 17, 4, (C,))
    for k in range(5):
        a = -0.5 + 0.55 * k
        person(w, UP * (R + 6) + (F * math.cos(a) + S * math.sin(a)) * 212, UP, W.unit(-F * math.cos(a) - S * math.sin(a)), (A, W.BLUE, B)[k % 3], (C, B)[k % 2], (2.6, 0.4) if k % 2 else (0.4, 1.5), 0.66)
    top = UP * (R + 560) + F * 190                                # there is one light
    w.part = "lamp"
    hoop(w, top, UP, F, 32, 9, 26, 6, (C,), 0.7)
    w.plate(top - UP * 12, UP, F, (22, 14, 22), A)


def boards(w):
    def paint(d, i, h):
        return ("land", A if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 46, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    king(w)
    glue(w)
    shelves(w)
    boards(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    king(w)
    glue(w)
    shelves(w)
    boards(w)
    core(w)
    land.first(w, "eye", "brow", "nose", "cheek", "grin", "ear", "hat", "head", "arm", "man", "pot", "lamp", "beard", "skull", "crown", "ladder", "shelf", "trestle", "post", "land", "core", "core")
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
    "whole": look(F * 900 + S * 420 + UP * 800, UP * 640, 104, UP),
    "king": look(UP * (R + 210) + F * 390 + S * 70, UP * (R + 220), 104, UP),
    "inside": look(UP * (R + 150) - F * 78, UP * (R + 136) + F * 200, 110, UP),
    "aisle": look(at(300, -250, 150), at(300, 80, 160), 104, axes(300, -250)[0]),
    "glue": look(UP * (R + 260) + S * 390 + F * 150, UP * (R + 230) + S * 120, 104, UP),
    "far": look(-F * 900 - S * 560 + UP * 420, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Masks", "membrane": "Comicpage", "cytoplasm": ("Matinee", "clumps"), "sky": "Attic"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Mass", 4), ("VampireSquid", "Charge", 4), ("Wisp", "Space", 4), ("Raccoon", "Time", 3), ("Acherontia", "Mass", 4))]
HIVES = []
