"""A great square at dusk, with smoke going up from a hundred kitchens, and in every gap a ring of people round somebody who is telling a story.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sitdownandlisten"
SEED = 4439
NAME = "He Always Stops at the Good Part"
DESCRIPTION = "Nobody lives here. In the day it is only a very big empty piece of ground. When the sun goes down they bring the kitchens, and the lamps, and the smoke goes up over everything as high as the tower. Wherever there is a gap there is a ring of people. In this one there is a man with a snake, and in that one somebody is standing on somebody. In the smallest one an old man is telling a story, and he has just stopped, and is holding out his hat."
ORIGIN = {
    "maker": "somebody who knew how it ended and would not say",
    "today": "an empty square, some smoke and the dark",
    "needs": "a hat to put money in",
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
    return R + 4


def place(a, r):
    """r along the ground from the middle of the square"""
    p = r / R
    d = UP * math.cos(p) + (F * math.cos(a) + S * math.sin(a)) * math.sin(p)
    return d, d * (R + 10)


RINGS = [(0.45 + math.tau * k / 7, 352) for k in range(7)] + [(0.2 + math.tau * k / 9, 560) for k in range(9)]


def tales(w):
    for k, (a, r) in enumerate(RINGS):
        d, c = place(a, r)
        f = turned(d, UP) if r > 1 else F
        s = np.cross(d, f)
        rad = 82 + 6 * (k % 3)
        m = 13
        for i in range(m):
            if i == 0:
                continue                                          # somewhere to get in
            q = math.tau * i / m
            v = f * math.cos(q) + s * math.sin(q)
            person(w, c + v * rad, d, W.unit(-v), (A, W.BLUE, A, B)[(i + k) % 4], (B, C, W.BLUE)[(i * 2 + k) % 3], ((0.4, 0.4), (0.4, 1.8), (1.4, 1.4))[i % 3], 0.80 if i % 4 else 0.58)
        kind = k % 5
        if kind == 0:                                             # a man with a snake
            person(w, c - f * 26, d, f, C, W.BLUE, (1.5, 1.4), 0.70)
            w.part = "snake"
            hoop(w, c + f * 24 + d * 12, d, f, 15, 9, 23, 5, (B, C), tilt=-0.1)
            p = c + f * 24 + d * 18
            for h in range(7):
                q = p + d * 15 + (f * math.sin(1.1 * h) + s * math.cos(1.1 * h)) * 9
                stick(w, p, q, 10, 9, A if h % 2 else C)
                p = q
            w.plate(p + d * 6 - f * 6, W.unit(d + f * 0.4), f, (20, 9, 22), A)
        elif kind == 1:                                           # somebody is standing on somebody
            for i in range(3):
                person(w, c + s * 40 * (i - 1), d, f, C, W.BLUE, (2.2, 2.2), 0.78)
            for i in range(2):
                person(w, c + s * 40 * (i - 0.5) + d * 78, d, f, B, C, (2.2, 2.2), 0.72)
            person(w, c + d * 150, d, f, C, B, (2.6, 2.6), 0.62)
        elif kind == 2:                                           # drums
            for i in range(4):
                q = math.tau * i / 4 + 0.4
                v = f * math.cos(q) + s * math.sin(q)
                person(w, c + v * 32, d, v, C, B, (1.4, 1.9), 0.72)
                w.part = "drum"
                hoop(w, c + v * 57 + d * 20, d, f, 13, 8, 34, 5, (B, C), tilt=0.1)
        elif kind == 3:                                           # and he has just stopped
            w.part = "rug"
            w.plate(c + d * 2, d, f, (74, 5, 100), C)
            w.plate(c + d * 6, d, f, (46, 4, 70), B)
            person(w, c + d * 7, d, f, W.BLUE, C, (1.7, 0.5), 0.92)
            w.part = "hatt"
            hoop(w, c + d * 74 + f * 62 + s * 13, d, f, 13, 8, 12, 4, (C,), tilt=-0.4)
        else:                                                     # somebody eating fire
            person(w, c, d, f, C, B, (2.4, 0.4), 0.95)
            w.part = "flame"
            for h in range(8):
                w.plate(c + d * (100 + 9 * h) + f * (24 + 13 * h) + s * 6 * math.sin(2 * h), W.unit(s + d * math.sin(h)), W.unit(f + d * 0.7), (12 + 4 * h, 7, 22), C if h % 3 else W.BLUE)


def kitchens(w):
    for i in range(-3, 4):
        for j in range(-2, 3):
            x, z = 74 * i, 86 * j
            if math.hypot(x, z) > 246:
                continue
            a, r = math.atan2(z, x), math.hypot(x, z)
            d, c = place(a, r)
            f = turned(d, F if r < 1 else F - d * (d @ F))
            s = np.cross(d, f)
            n = i * 5 + j
            hue = (C, B, C, A)[n % 4]
            w.part = "table"
            w.plate(c + d * 30, d, f, (30, 7, 56), hue)
            for m in (-1, 1):
                w.plate(c + s * 28 * m + d * 14, d, f, (12, 6, 52), W.BLUE)
            for e in (-1, 1):
                w.part = "post"
                for m in (-1, 1):
                    stick(w, c + f * 28 * e + s * 30 * m + d * 4, c + f * 28 * e + s * 30 * m + d * 96, 5, 5, W.BLUE)
            w.part = "awning"
            for m in (-1, 1):
                w.plate(c + s * 17 * m + d * 106, W.unit(d + s * 0.4 * m), f, (36, 6, 64), hue if m > 0 else W.BLUE)
            w.part = "pan"
            hoop(w, c + d * 40 + f * 13, d, f, 12, 8, 10, 4, (C if hue != C else A,), tilt=-0.4)
            w.part = "bulb"
            w.plate(c + d * 84, d, f, (13, 13, 13), C)
            if n % 2 == 0:
                person(w, c + s * 43, d, -s, (A, B)[n // 2 % 2], W.BLUE, (0.4, 1.6), 0.7)
            w.part = "smoke"
            if n % 3 == 0:
                for h in range(11):
                    lean = 0.055 * h * h
                    p = c + d * (128 + 27 * h) + F * lean * 7 + (f * math.sin(1.1 * h + n) + s * math.cos(1.3 * h)) * (5 + 2.2 * h)
                    w.plate(p, W.unit(f + s * math.sin(h + n)), W.unit(d + F * 0.03 * h), (20 + 3.2 * h, 7, 32), W.BLUE)


def town(w):
    # the tower, that you can see from everywhere
    d, c = place(-2.45, 520)
    f = turned(d, UP)
    s = np.cross(d, f)
    w.part = "tower"
    for h in range(8):
        for v in (f, -f, s, -s):
            t = np.cross(d, v)
            for m in (-1, 1):
                w.plate(c + v * 48 + t * 24 * m + d * (24 + 47 * h), v, d, (46, 9, 45), C if (h + m) % 4 else W.BLUE)
            if h in (3, 5, 6):
                w.part = "pane"
                w.plate(c + v * 55 + d * (24 + 47 * h), v, d, (22, 6, 31), A)
                w.part = "tower"
    for v in (f, -f, s, -s):
        t = np.cross(d, v)
        for m in (-1, 0, 1):
            w.plate(c + v * 48 + t * 36 * m + d * 402, v, d, (18, 9, 22), C)
        w.plate(c + v * 22 + d * 424, v, d, (42, 8, 54), C)
    hoop(w, c + d * 462, d, f, 17, 9, 24, 7, (A,), tilt=0.5)
    for h in range(3):
        w.plate(c + d * (486 + 18 * h), d, f, (13 - 3 * h, 14, 13 - 3 * h), C)
    n = 26
    for k in range(n):                                            # round the edge, with people on the roofs
        a = math.tau * (k + 0.5) / n
        if abs((a + 2.45 + math.pi) % math.tau - math.pi) < 0.16:
            continue
        d, c = place(a, 712)
        f = turned(d, UP)
        s = np.cross(d, f)
        fl = 2 + k % 2
        hue = (B, C, B, W.BLUE)[k % 4]
        for h in range(fl):
            w.part = "wall"
            for m in (-1, 1):
                w.plate(c + d * (26 + 50 * h) + s * 27 * m, f, d, (52, 10, 48), hue)
                w.plate(c + d * (26 + 50 * h) + s * 54 * m - f * 34, s * m, f, (48, 9, 60), hue)
            w.part = "pane"
            for m in (-1, 1):
                w.plate(c + d * (26 + 50 * h) + s * 26 * m + f * 8, f, d, (20, 6, 30), A if hue != A else C)
        w.part = "roof"
        w.plate(c + d * (50 * fl + 6) - f * 32, d, s, (62, 9, 112), W.BLUE)
        for m in range(2):
            person(w, c + d * (50 * fl + 11) - f * 16 + s * 30 * (2 * m - 1), d, f, (A, C)[m], (C, B)[m], ((0.4, 2.6), (0.4, 0.4))[(k + m) % 2], 0.72)

    def clear(d, x, z):
        return math.acos(max(-1, min(1, d @ UP))) < 1.78

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        w.part = "palm"
        for h in range(4):
            stick(w, c + d * 30 * h, c + d * (30 * h + 29), 11 - h, 10 - h, C)
        for m in range(7):
            q = math.tau * m / 7
            v = f * math.cos(q) + np.cross(d, f) * math.sin(q)
            w.plate(c + d * 126 + v * 26, W.unit(d + v * 0.25), v, (15, 5, 40), A)
            w.plate(c + d * 113 + v * 57, W.unit(d + v * 1.1), W.unit(v - d * 0.9), (13, 5, 32), A)
    spread(w, 108, clear, put)

    def paint(d, i, h):
        p = math.acos(max(-1, min(1, d @ UP))) * R
        if p < 660:
            return ("square", A if (i + h) % 4 else W.BLUE, (i * 3 + h) % 7 == 0 and p > 640, 0)
        if p < 810:
            return ("land", B, False, 0)
        return ("land", C, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    tales(w)
    kitchens(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tales(w)
    kitchens(w)
    town(w)
    core(w)
    air.fill(w, "lamp", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="teapot")
    land.first(w, "hatt", "snake", "flame", "drum", "bulb", "pan", "hat", "arm", "man", "rug", "table", "post", "awning", "smoke", "pane", "tower", "wall", "roof", "palm", "square", "land", "core", "core")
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
    "whole": look(F * 660 + S * 460 + UP * 1010, UP * 440, 104, UP),
    "smoke": look(F * 330 + S * 300 + UP * (R + 190), UP * (R + 120) - F * 90, 104, UP),
    "snake": look(place(0.45, 250)[1] + place(0.45, 250)[0] * 130, place(0.45, 380)[1] + place(0.45, 380)[0] * 40, 104, place(0.45, 300)[0]),
    "tower": look(place(-2.2, 330)[0] * (R + 160), place(-2.45, 520)[0] * (R + 230), 104, place(-2.4, 420)[0]),
    "roofs": look(place(1.9, 740)[0] * (R + 260), place(1.0, 200)[0] * (R + 60), 104, place(1.7, 560)[0]),
    "far": look(-F * 760 + S * 760 + UP * 560, UP * 240, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Chimneytops", "cytoplasm": ("Charmed", "streams"), "sky": "Afterglow"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raphus", "Time", 4), ("Solifuge", "Mass", 4), ("Myrmecocystus", "Space", 4), ("Monitor", "Charge", 4), ("Geococcyx", "Time", 4))]
HIVES = []
