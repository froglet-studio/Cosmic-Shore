"""A monastery that a rich man bought in Spain, taken to bits and packed in eleven thousand boxes.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "eleventhousandboxes"
SEED = 4370
NAME = "He Has Lost the Instructions"
DESCRIPTION = "A very rich man saw a monastery that he liked, so he bought it and had it sent home. Every stone has a number, and so has every box. Then somebody changed all the straw, and put the stones back in the wrong boxes."
ORIGIN = {
    "maker": "a man with a bigger house than yours",
    "today": "one monastery, some of it the right way up",
    "needs": "the bit of paper that came with it",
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


SIDE = 186.0


def rise(d):
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    if t < 0.95:
        return table(d, 330, 0.92)
    return R + 8


def crate(w, c, d, f, K, k, lid):
    """c is under the middle of it. The lid is off if anybody has looked"""
    s = np.cross(d, f)
    w.part = "crate"
    for g in (-1, 1):
        for m in range(2 if K > 1.5 else 1):
            h = (22 if K <= 1.5 else 11.5 + 21 * m) * K
            wide = (38 if K <= 1.5 else 18) * K
            w.plate(c + f * 25 * g * K + d * h, f, s, (wide, 4 * K, 52 * K), C)
            w.plate(c + s * 25 * g * K + d * h, s, f, (wide, 4 * K, 44 * K), C)
    w.part = "number"
    for m in range(1 + k % 3):
        w.plate(c + f * 29 * K + d * 22 * K + s * (9 * m - 9) * K, f, d, (4 * K, 3 * K, 17 * K), A)
    w.part = "lid"
    if lid:
        w.plate(c + d * 45 * K, d, f, (54 * K, 4 * K, 54 * K), C)
        return
    w.plate(c + s * 39 * K + d * 24 * K, W.unit(s + d * 0.35), f, (50 * K, 4 * K, 52 * K), C)
    w.part = "straw"
    for m in range(5):
        a = 1.3 * m + k
        w.plate(c + (f * math.cos(a) + s * math.sin(a)) * 11 * K + d * 42 * K, W.unit(s + f * math.cos(a)), W.unit(d + f * math.sin(a) * 0.8 + s * math.cos(a)), (4 * K, 4 * K, 25 * K), W.BLUE)


def cloister(w):
    n = 6
    step = 2 * SIDE / n
    for side in range(4):
        a, o = (F, S) if side % 2 == 0 else (S, F)
        o = o * (1 if side < 2 else -1)
        P = lambda x, y, z=0.0: UP * (BASE + y) + a * x + o * (SIDE + z)
        for i in range(n):
            x0 = -SIDE + step * i
            k = 7 * side + i
            wrong = k % 5 == 2
            if side == 2 and i > 3:                               # and that is as far as he has got
                continue
            w.part = "column"
            for m in range(5):
                j = (0, 1, 2, 3, 4)[m]
                fat = (24, 14, 14, 14, 25)[(j + (2 if wrong else 0)) % 5]    # that is the top, in the middle
                w.plate(P(x0 + (3 * math.sin(3 * k + m) if wrong else 0), 14 + 20 * m), o, UP, (fat, fat, 19.5), W.BLUE if fat > 20 else (B if (k + m) % 3 else C))
            for j in range(6):
                q = math.pi * (j + 0.5) / 6
                v = a * math.cos(q) + UP * math.sin(q)
                w.part = "arch"
                if wrong:                                         # it looked right on the floor
                    w.plate(P(x0 + step / 2, 160) + a * 25 * math.cos(q) - UP * 25 * math.sin(q), W.unit(a * math.cos(q) - UP * math.sin(q)), o, (13, 11, 24), A if j % 2 else C)
                else:
                    w.plate(P(x0 + step / 2, 108) + v * 27, v, o, (15.5, 12, 24), (A, B, C)[(j + k) % 3] if k % 3 == 0 else B)
            w.part = "wall"
            for m in range(2):
                w.plate(P(x0 + step * (m + 0.5) / 2, 172 if not wrong else 188), o, a, (22, 22, step / 2 * 0.95), W.BLUE if (k + m) % 2 else B)
            w.part = "tile"
            if k % 4 != 1:
                for m in range(2):
                    w.plate(P(x0 + step / 2, 196 + 17 * m + (12 if wrong else 0), 14 + 25 * m), W.unit(UP - o * 0.65), a, (31, 5, step * 0.95), C)
    # the bell tower, which has gone well except for one thing
    c = G(-SIDE - 34, 0, -SIDE - 34)
    for h in range(7):
        t = 0.12 * h if h != 4 else 1.2
        w.part = "tower"
        hoop(w, c + UP * (24 + 42 * h), UP, F * math.cos(t) + S * math.sin(t), 38 if h != 4 else 49, 4, 40, 9, (B if h % 2 else W.BLUE,))
    w.part = "tile"
    hoop(w, c + UP * 330, UP, F, 24, 4, 58, 6, (C,), tilt=0.85)
    w.part = "bell"
    for g in (-1, 1):
        w.plate(c + UP * 270 + F * 0.1 * g, W.unit(F + S * g), UP, (22, 22, 24), C)
    # a well, and everybody round it with a different idea
    w.part = "well"
    hoop(w, G(0, 18, 60), UP, F, 27, 8, 30, 8, (B, W.BLUE))
    for k in range(7):
        q = math.tau * k / 7
        o = F * math.cos(q) + S * math.sin(q)
        person(w, G(0, 8, 60) + o * 66, UP, -o, (A, C, A)[k % 3], (B, W.BLUE, C)[k % 3], (1.3 + 0.6 * (k % 3), 0.5), 0.62)


def boss(w):
    # and he paid for all of it
    b = Bigger(w, G(34, 8, -60), 2.3)
    c = G(34, 8, -60)
    f = W.unit(S + F * 0.35)
    s = np.cross(UP, f)
    w.part = "plan"
    b.plate(c + f * 44 + UP * 62, W.unit(UP + f * -0.9), s, (38, 3, 52), W.BLUE)
    w.part = "ink"
    for m in range(3):
        b.plate(c + f * (41 - 7 * (m - 1)) + UP * (66.5 - 7 * (m - 1)), W.unit(UP + f * -0.9), s, (3, 3, 34 - 9 * m), A)
    person(b, c, UP, f, A, A, (1.45, 1.45), 1.0)
    w.part = "hat"
    b.plate(c + UP * 112 - f * 2, UP, f, (19, 29, 19), A)
    w.part = "tache"
    for g in (-1, 1):
        b.plate(c + f * 11 + UP * 78 + s * 6 * g, f, W.unit(s * g - UP * 0.35), (5, 5, 13), C)


def boxes(w):
    big = ((250, 262, 2.6, False), (-250, 265, 2.2, True), (288, -120, 2.0, False))
    for k, (x, z, K, lid) in enumerate(big):
        crate(w, G(x, 5, z), UP, W.unit(-F * x - S * z), K, k + 2, lid)
    for k in range(24):
        q = math.tau * k / 24
        x, z = 118 * math.cos(q) * (1 + 0.12 * math.sin(5 * k)), 118 * math.sin(q)
        if math.hypot(x - 34, z + 60) < 74 or math.hypot(x, z - 60) < 88:
            continue
        crate(w, G(x, 5, z), UP, W.unit(F * math.cos(3 * k) + S * math.sin(3 * k)), 0.62, k, k % 3 == 0)

    def clear(d, x, z):
        return d @ UP > math.cos(0.80)

    def put(k, d, x, z):
        f = turned(d, UP + F * math.sin(3 * k))
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        for m in range(1 + (5 * k) % 4):
            crate(w, c + d * 47 * m + (f * math.sin(2 * k + m) + s * math.cos(3 * m + k)) * 5 * (m > 0), d, W.unit(f + s * 0.25 * math.sin(4 * m + k)), 1.0, k + m, m < (5 * k) % 4 or k % 3 == 0)
        if k % 3 == 1:
            person(w, c + f * 58 - s * 26, d, W.unit(-f), (A, B)[k % 2], W.BLUE, (1.6, 1.6), 0.72)
            w.part = "stone"                                      # that must go somewhere
            w.plate(c + f * 58 - s * 74 + d * 14, W.unit(f + d * 0.2), s, (22, 20, 28), B if k % 2 else A)
    spread(w, 150, clear, put)


def yard(w):
    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if t < 0.56:
            return ("floor", A if (i + h) % 3 else W.BLUE, (i + h) % 3 == 0, 0)
        return ("land", B if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    boss(w)
    cloister(w)
    boxes(w)
    yard(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    boss(w)
    cloister(w)
    boxes(w)
    yard(w)
    core(w)
    air.fill(w, "parcel", "train", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="bell")
    land.first(w, "hat", "head", "arm", "man", "tache", "ink", "plan", "number", "straw", "stone", "bell", "column", "arch", "well", "wall", "tower", "tile", "crate", "lid", "floor", "land", "core", "core")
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
    "whole": look(F * 800 + S * 800 + UP * 860, UP * 580, 104, UP),
    "boss": look(G(110, 190, 150), G(30, 170, -60), 104, UP),
    "arcade": look(G(60, 330, 330), G(0, 110, 0), 104, UP),
    "court": look(G(-140, 70, 130), G(70, 130, -120), 104, UP),
    "boxes": look(W.unit(UP * 0.5 + F * 0.9 + S * 0.2) * (R + 210), W.unit(UP * 0.1 + F + S * 0.1) * (R + 60), 104, UP),
    "far": look(-F * 860 - S * 640 + UP * 640, UP * 460, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Masonry", "cytoplasm": ("Redrag", "clumps"), "sky": "Heardaboutyou"}
FLORA = [
    {"species": "Gentian", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.9},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Styracosaurus", "Charge", 2), ("Kudu", "Time", 2), ("Pachycephalosaurus", "Mass", 2), ("Protoceratops", "Space", 2), ("Rupicola", "Mass", 4))]
HIVES = []
