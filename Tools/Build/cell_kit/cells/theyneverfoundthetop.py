"""A white staircase going round and round with three hundred people dancing on it in feathers, for a film.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theyneverfoundthetop"
SEED = 4397
NAME = "The One on the Top Has Not Eaten Since Tuesday"
DESCRIPTION = "It weighs two hundred tons and it is on a turntable. There are a hundred and eighty of them, and four hundred yards of curtain, and it is all one shot, so if anybody falls off they have to do it again. They have done it again twenty five times. It is supposed to be a dream. Nobody has ever been able to say what it has got to do with the story."
ORIGIN = {
    "maker": "a man who always thought that there could be more of them",
    "today": "one stair, going round",
    "needs": "a hundred and eighty of everybody",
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


TURNS = 3.4


def rise(d):
    return table(d, 390, 1.0)


def stair(t):
    """how far round, how far out, and how high"""
    return math.tau * TURNS * t + 0.4, 288 - 218 * t, 16 + 408 * t


def cake(w):
    n = 96
    for i in range(n):
        t = (i + 0.5) / n * 0.985
        # they are closer together at the bottom, where it is longer round
        t = 1 - math.sqrt(1 - t * (1 - (70 / 288) ** 2)) if t < 1 else t
        t = t / (1 - 70 / 288)
        q, r, y = stair(min(t, 1.0))
        v = F * math.cos(q) + S * math.sin(q)
        u = np.cross(UP, v) * -1
        step = math.tau * TURNS * (288 + 70) / 2 / n
        w.part = "step"
        w.plate(G(0, y, 0) + v * r, UP, u, (58, 7, step * 0.93), W.BLUE if i % 3 else C)
        w.part = "side"
        low = max(0.0, y - 118)
        if y > 26:
            w.plate(G(0, (y + low) / 2 - 5, 0) + v * (r + 31), v, UP, (step * 0.90, 6, y - low - 8), A if i % 2 else W.BLUE)
        w.part = "trim"
        w.plate(G(0, y - 5, 0) + v * (r + 34), v, u, (8, 8, step * 0.94), C)
    w.part = "table"                                              # and it is on a turntable
    for k in range(40):
        q = math.tau * k / 40
        v = F * math.cos(q) + S * math.sin(q)
        w.plate(G(0, 7, 0) + v * 347, UP, np.cross(UP, v), (30, 9, math.tau * 347 / 40 * 0.94), C if k % 2 else W.BLUE)
    w.part = "top"
    for h in range(3):
        hoop(w, G(0, 432 + 13 * h, 0), UP, F, 45 - 11 * h, 11, 12, 11, (W.BLUE, C), tilt=0.3)


def dancer(w, p, f, k, K, fan):
    s = np.cross(UP, f)
    person(w, p, UP, f, W.BLUE, B, (2.5, 2.5) if k % 2 else (1.5, 1.5), K)
    hue = (B, C, B, A)[k % 4]
    w.part = "plume"
    for m in range(fan):                                          # these are ostriches
        q = math.pi * (0.10 + 0.8 * (m + 0.5) / fan)
        v = W.unit(s * math.cos(q) + UP * math.sin(q) - f * 0.25)
        w.plate(p + (UP * 72 - f * 15 + v * 62) * K, W.unit(np.cross(v, np.cross(f, v))), v, (21 * K, 5 * K, 62 * K), hue)
    w.part = "skirt"
    for g in (-1, 0, 1):
        v = W.unit(-UP * 0.85 + s * g * 0.75 - f * (0.6 if g == 0 else 0.1))
        w.plate(p + (UP * 38 - f * 8 + v * 19) * K, W.unit(np.cross(v, np.cross(f, v)) if g == 0 else np.cross(v, f)), v, (22 * K, 4 * K, 31 * K), hue)


def dancers(w):
    n = 74
    for i in range(n):
        t = 0.015 + 0.96 * (1 - (1 - i / n) ** 0.62)
        q, r, y = stair(t)
        v = F * math.cos(q) + S * math.sin(q)
        dancer(w, G(0, y + 5, 0) + v * (r + 3), v, i, 0.66, 3)
    dancer(w, G(0, 476, 0), W.unit(S + F * 0.3), 1, 1.15, 9)      # and she has not had her dinner
    for k in range(20):                                           # and these are only holding the bottom up
        q = math.tau * k / 20
        v = F * math.cos(q) + S * math.sin(q)
        person(w, G(0, 13, 0) + v * 349, UP, v, B, B, (0.4, 2.3) if k % 2 else (2.3, 0.4), 0.72)


def curtain(w):
    n = 46
    for k in range(n):
        q = math.pi * (0.62 + 0.76 * (k + 0.5) / n) + math.pi / 2 - math.pi / 2
        v = F * math.cos(q) + S * math.sin(q)
        r = 432 + 13 * (k % 2)
        part = abs(k - n / 2 + 0.5) / (n / 2)
        w.part = "curtain"
        low = 8 + 170 * (1 - part) ** 1.5                         # it is going up
        for h in range(3):
            a, b = low + (505 - low) * h / 3, low + (505 - low) * (h + 1) / 3
            w.plate(G(0, (a + b) / 2, 0) + v * r, W.unit(v + np.cross(UP, v) * 0.5 * (-1) ** k), UP, (27, 6, (b - a) * 0.96), C if (k + h) % 7 else B)
        w.part = "fringe"
        w.plate(G(0, low - 3, 0) + v * (r - 4), v, np.cross(UP, v), (17, 9, 26), A)


def film(w):
    w.part = "track"
    for g in (-1, 1):
        for k in range(8):
            w.plate(G(424, 3, 0) + F * 17 * g + S * 48 * (k - 3.5), UP, S, (6, 6, 46), W.BLUE)
    c = G(424, 12, 40)                                            # it is all one shot
    w.part = "crane"
    w.plate(c + UP * 9, UP, S, (50, 11, 76), B)
    stick(w, c + UP * 16, c + UP * 92, 15, 15, B)
    e = c + UP * 226 - F * 62 + S * 40
    stick(w, c + UP * 74 + F * 34 - S * 21, e, 11, 11, C)
    w.plate(c + UP * 62 + F * 45 - S * 27, UP, F, (32, 32, 32), B)
    w.part = "camera"
    to = W.unit(G(0, 260, 0) - e)
    side = W.unit(np.cross(UP, to))
    w.plate(e + UP * 22, UP, to, (22, 28, 44), W.BLUE)
    hoop(w, e + UP * 22 + to * 31, to, UP, 9, 7, 17, 4, (A,))
    for m in (-1, 1):
        hoop(w, e + UP * 50 + to * 14 * m, side, UP, 14, 9, 9, 5, (B,))
    person(w, e - to * 40 - UP * 8, UP, to, A, C, (1.5, 1.5), 0.6)
    w.part = "beam"
    for g in (-1, 1):
        for x in (330, 440):
            b = G(x, 0, 300 * g if x < 400 else 190 * g)
            stick(w, b, b + UP * 118, 7, 7, W.BLUE)
            v = W.unit(G(0, 330, 0) - b - UP * 118)
            hoop(w, b + UP * 124, v, UP, 17, 8, 27, 5, (B,))
            for m in range(3):
                r = 11 + 7 * m
                w.plate(b + UP * 124 + v * (42 + 55 * m), W.unit(np.cross(v, S)), v, (r, r, 50), W.BLUE)
    for k in range(9):
        person(w, G(390 + 34 * math.sin(2 * k), 4, -230 + 52 * k), UP, -F, (A, B, W.BLUE)[k % 3], (C, W.BLUE)[k % 2], ((1.7, 0.4), (0.4, 0.4), (2.6, 2.6))[k % 3], 0.72)


def studio(w):
    def clear(d, x, z):
        return d @ UP > 0.47

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if k % 5 == 2:                                            # and this one is a western
            w.part = "palm"
            stick(w, c, c + d * 92, 9, 9, C)
            for m in range(6):
                v = W.unit(f * math.cos(1.05 * m) + s * math.sin(1.05 * m) + d * 0.25)
                w.plate(c + d * 96 + v * 27, W.unit(np.cross(v, np.cross(d, v))), v, (13, 4, 46), A)
            return
        w.part = "shed"
        hue = (B, W.BLUE, A)[k % 3]
        for g in (-1, 1):
            w.plate(c + s * 40 * g + d * 38, s, f, (74, 7, 98), hue)
            w.plate(c + f * 49 * g + d * 38, f, s, (74, 7, 72), hue)
        w.part = "roof"
        for m in range(4):
            q = math.pi * (m + 0.5) / 4
            v = s * math.cos(q) + d * math.sin(q)
            w.plate(c + d * 72 + v * 41, v, f, (32, 6, 102), C if k % 3 != 2 else B)
    spread(w, 128, clear, put)


def lot(w):
    def paint(d, i, h):
        if d @ UP > 0.47:
            return ("land", B if (i + h) % 4 else W.BLUE, False, 0)
        if d @ F > 0:
            return ("land", A, (i + h) % 2 == 0, 0)
        return ("land", B if d @ S > 0 else C, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    dancers(w)
    cake(w)
    curtain(w)
    film(w)
    studio(w)
    lot(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dancers(w)
    cake(w)
    curtain(w)
    film(w)
    studio(w)
    lot(w)
    core(w)
    air.fill(w, "lamp", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "hat", "arm", "man", "skirt", "plume", "trim", "step", "side", "top", "table", "fringe", "curtain", "camera", "beam", "crane", "track", "palm", "shed", "roof", "land", "core", "core")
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
    "whole": look(F * 1120 + S * 420 + UP * 1000, UP * 660, 104, UP),
    "bottom": look(G(400, 90, 110), G(0, 250, 0), 104, UP),
    "round": look(G(250, 262, 250), G(0, 250, 0), 104, UP),
    "top": look(G(100, 590, 110), G(0, 440, 0), 104, UP),
    "behind": look(G(-380, 60, 60), G(0, 260, 0), 104, UP),
    "far": look(-F * 900 - S * 700 + UP * 760, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Palazzo", "cytoplasm": ("Redskirts", "clumps"), "sky": "Shafts"}
FLORA = [
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("StarMole", "Mass", 4), ("MoonMoth", "Space", 4), ("Duskbat", "Time", 4), ("Tomopteris", "Charge", 4), ("BarnOwl", "Space", 4))]
HIVES = []
