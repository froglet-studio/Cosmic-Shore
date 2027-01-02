"""An iron tube as long as a street, slung in a great wooden frame in a back garden, and pointed at the sky.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "holdtheladder"
SEED = 4447
NAME = "He Is Up There and She Is Writing It Down"
DESCRIPTION = "He plays the organ in a church, and he thinks that there is something between the stars. So he has built a telescope as long as six carts in the garden, in a wooden frame that turns round on wheels. He stands on a little platform at the very top, in the cold, and shouts down what he sees. His sister sits at the bottom at an open window with a lamp and writes it all down, and on her own nights off she has found eight comets. Before the mirror went in, a king walked through the tube."
ORIGIN = {
    "maker": "an organist and a singer, who are brother and sister",
    "today": "an iron tube, a great deal of timber and a clear night",
    "needs": "a king who likes this sort of thing",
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
    return table(d, 440, 1.0)


T = W.unit(F * 0.56 + UP * 0.83)                                  # where they are looking tonight
FOOT = G(-150, 66, 0)
LONG = 520.0
UPT = W.unit(np.cross(S, T)) if np.cross(S, T) @ UP > 0 else -W.unit(np.cross(S, T))


def tube(w):
    w.part = "tube"
    n = 13
    for i in range(n):
        hoop(w, FOOT + T * LONG * (i + 0.5) / n, T, S, 62, 16, LONG / n * 0.95, 7, (C,) if i % 4 else (B,), off=0.5 * (i % 2))
    hoop(w, FOOT + T * (LONG + 5), T, S, 68, 16, 12, 11, (B,))
    w.part = "mirror"                                             # it took three goes, and the second one nearly killed them
    for r, m in ((0, 1), (22, 6), (42, 12)):
        for k in range(m):
            q = math.tau * k / m
            v = S * math.cos(q) + UPT * math.sin(q)
            w.plate(FOOT + T * (6 + r * r / 240) + v * r, W.unit(T - v * r / 130), v if m > 1 else S, (19, 6, 19), A)


def frame(w):
    def beam(p, q, n, a, hue):
        for m in range(n):
            stick(w, p + (q - p) * (m + 0.02) / n, p + (q - p) * (m + 0.97) / n, a, a, hue)
    w.part = "beam"
    top = 545
    for g in (-1, 1):
        z = 104 * g
        crown = G(96, top, z * 0.62)
        for x, lean in ((-196, 1), (-120, 0), (236, 0), (292, 1)):
            beam(G(x, 26, z * (1.45 if lean else 1.0)), crown + F * (-8 if x < 0 else 8), 8, 15 if lean else 12, B)
        w.part = "tie"
        for h in range(1, 7):
            t = h / 7.4
            a = G(-196, 26, z * 1.45) * (1 - t) + crown * t
            b = G(292, 26, z * 1.45) * (1 - t) + crown * t
            beam(a, b, max(1, 5 - h // 2), 9, W.BLUE if h % 2 else B)
        w.part = "rung"                                           # hold it still
        for m in range(26):
            t = (m + 1) / 28
            p = G(292, 26, z * 1.45) * (1 - t) + crown * t
            w.plate(p + F * 16, F, S, (5, 5, 34), A)
        w.part = "beam"
    for m in range(3):
        w.plate(G(96, top + 4 - 40 * m, 0), UP, S, (15, 13, 126 + 16 * m), A)
    w.part = "rope"
    mouth = FOOT + T * (LONG - 40) + UPT * 66
    for z in (-34, 34):
        for m in range(3):
            stick(w, G(96, top - 8, z) + (mouth + S * z - G(96, top - 8, z)) * m / 3, G(96, top - 8, z) + (mouth + S * z - G(96, top - 8, z)) * (m + 0.95) / 3, 5, 5, W.BLUE)
    w.part = "wheel"                                              # and the whole thing goes round
    for r in (238, 330):
        m = 40 if r > 300 else 30
        for k in range(m):
            q = math.tau * (k + 0.5) / m
            w.plate(G(48, 5, 0) + (F * math.cos(q) + S * math.sin(q)) * r, UP, F * -math.sin(q) + S * math.cos(q), (20, 8, math.tau * r / m * 0.93), A)
    for k in range(12):
        q = math.tau * k / 12
        v = F * math.cos(q) + S * math.sin(q)
        hoop(w, G(48, 21, 0) + v * 238, v, UP, 11, 8, 13, 5, (C,))
    w.part = "beam"
    for x in (-196, 292):
        beam(G(x, 34, -150), G(x, 34, 150), 4, 16, B)
    for z in (-150, 150):
        beam(G(-190, 34, z), G(286, 34, z), 6, 16, B)


def him(w):
    w.part = "perch"
    o = FOOT + T * LONG - UPT * 40 + F * 52 - UP * 30
    for m in range(4):
        w.plate(o + F * 21 * (m - 1.2), UP, S, (19, 7, 122), W.BLUE)
    for z in (-58, 58):
        w.plate(o + S * z + UP * 38 + F * 6, S, F, (6, 5, 88), C)
        for x in (-34, 6, 44):
            stick(w, o + S * z + F * x, o + S * z + F * x + UP * 38, 5, 5, C)
        stick(w, o + S * z - F * 8 - UP * 6, G(200, 330, z * 1.3), 9, 9, B)
    person(w, o + UP * 5 + F * 8, UP, -F, A, W.BLUE, (2.0, 1.6), 1.05)


def her(w):
    """at the window, with the lamp"""
    c = G(-318, 0, 170)
    f = W.unit(F * 0.75 - S * 0.65)
    s = np.cross(UP, f)
    w.part = "house"
    for h in range(4):
        for e in (-1, 0, 1):
            if h == 0 and e == 0:
                continue
            w.plate(c + f * 48 + s * 47 * e + UP * (30 + 54 * h), f, UP, (45, 8, 51), W.BLUE if e else C)
        for e in (-1, 1):
            for x in range(2):
                w.plate(c + s * 74 * e + f * 46 * (x - 0.6) + UP * (30 + 54 * h), s, UP, (43, 8, 51), W.BLUE)
        w.part = "window"
        if h:
            for e in (-1, 1):
                w.plate(c + f * 55 + s * 47 * e + UP * (34 + 54 * h), f, UP, (20, 4, 30), C if (h + e) % 3 else A)
        w.part = "house"
    w.part = "roof"
    for e in (-1, 1):
        for x in range(2):
            w.plate(c + s * 40 * e + f * (52 * (x - 0.5)) + UP * 236, W.unit(UP + s * e * 0.62), f, (92, 8, 50), B)
    w.part = "desk"
    w.plate(c + f * 78 + UP * 34, UP, s, (32, 6, 52), B)
    w.plate(c + f * 80 + UP * 39 - s * 4, UP, s, (18, 3, 24), W.BLUE)
    w.plate(c + f * 80 + UP * 50 + s * 19, UP, s, (9, 22, 9), C)
    person(w, c + f * 40, UP, f, B, W.BLUE, (1.3, 1.6), 0.95)


def visitors(w):
    n = 0
    for x, z, a in ((-64, -196, 0.5), (-108, -232, 0.4), (-20, -236, 0.8), (150, -250, 1.7), (196, -226, 1.9), (330, 90, 3.0), (352, 140, 3.2), (-210, 60, 0.1), (60, 232, 4.4), (108, 254, 4.3)):
        n += 1
        person(w, G(x, 2, z), W.unit(UP - F * 0.1), W.unit(F * math.cos(a) + S * math.sin(a)), (C, A, W.BLUE)[n % 3], (C, W.BLUE, B)[(n + 1) % 3], ((0.4, 2.6), (0.4, 0.4))[n % 2], 0.8)
    w.part = "crown"                                              # come, my lord bishop, I will show you the way to heaven
    hoop(w, G(-64, 88, -196), UP, F, 11, 7, 9, 3, (C,))
    w.part = "tree"
    for k in range(15):
        q = 2.4 * k
        c = G(405 * math.cos(q), 0, 405 * math.sin(q))
        if math.hypot(405 * math.cos(q) + 318, 405 * math.sin(q) - 170) < 150:
            continue
        for h in range(4 + k % 3):
            hoop(w, c + UP * (24 + 32 * h), UP, F, 19 if 0 < h < 3 + k % 3 else 11, 8, 32, 7, (B if h % 2 else A,), off=0.5 * (h % 2))
    w.part = "lawn"
    for i in range(18):
        for k in range(18):
            x, z = 48 * (i - 8.5), 48 * (k - 8.5)
            if math.hypot(x, z) < 432:
                w.plate(G(x, -4, z), UP, F, (45, 7, 45), A if (i // 2 + k // 2) % 2 else W.BLUE)


def comets(w):
    """hers. all eight"""
    w.part = "comet"
    for k in range(8):
        d = spot(0.4 + math.tau * k / 8, 0.62 + 0.34 * (k % 3))
        t = turned(d, S * math.cos(k * 1.7) + F * math.sin(k * 1.7))
        c = d * 1010
        w.plate(c, d, t, (28, 28, 28), C)
        s = np.cross(d, t)
        for m in range(9):
            for e in (-1, 0, 1):
                if e and m < 2:
                    continue
                w.plate(c - t * (32 + 27 * m) + s * e * (6 + 3.4 * m) - d * 0.5 * m * m, d, W.unit(t - s * e * 0.13), (12 - m * 0.6, 5, 23), C if m < 4 else W.BLUE)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.40

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, B)[k % 2], (B, C)[k % 2], 1.15, 1 + k % 3, C)
    spread(w, 92, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.42:
            return ("land", A, False, 0)
        return ("land", B if d @ F > 0.1 else C, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    tube(w)
    him(w)
    her(w)
    frame(w)
    comets(w)
    visitors(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tube(w)
    him(w)
    her(w)
    frame(w)
    comets(w)
    visitors(w)
    town(w)
    core(w)
    air.fill(w, "lamp", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "mirror", "crown", "hat", "arm", "man", "desk", "rope", "rung", "perch", "comet", "tube", "wheel", "tie", "beam", "window", "house", "roof", "tree", "lawn", "land", "core", "core")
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
    "whole": look(-S * 900 + F * 160 + UP * 960, UP * 740, 104, UP),
    "side": look(G(40, 300, -430), G(50, 290, 0), 108, UP),
    "mouth": look(FOOT + T * (LONG + 170), FOOT, 100, S),
    "in": look(FOOT + T * 70, FOOT + T * 600, 112, S),
    "her": look(G(-180, 150, 60), G(-320, 90, 170), 104, UP),
    "far": look(F * 860 + S * 700 + UP * 760, UP * 700, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Heiscomingdown", "cytoplasm": ("Midnight", "even"), "sky": "Neighbour"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Time", 4), ("PeacockSpider", "Space", 4), ("Paradisaea", "Mass", 4), ("Wolf", "Charge", 2), ("StarMole", "Mass", 4))]
HIVES = []
