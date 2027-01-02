"""The horizon pulled down like a blind.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nightblind"
SEED = 4827
NAME = "Pull It and Let Go"
DESCRIPTION = "The evening is on a roller. You pull it and let go. Tonight it has gone up again with a bang, and it is broad daylight at eleven o'clock, and all of the owls have had to go back in. A man is standing on a chair."
ORIGIN = {
    "maker": "the man who does the evenings",
    "today": "one blind, a cord and a chair",
    "needs": "it to stay down this time",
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


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


TOP = 528
HALF = 430


def roller(w):
    for j in range(20):
        y = 2 * HALF * ((j + 0.5) / 20 - 0.5)
        w.part = "roller"
        hoop(w, P(-40, y, TOP), S, UP, 62, 10, 2 * HALF / 20 * 0.97, 13, (B, B, B, W.BLUE) if j % 2 else (B,), tilt=0, off=j % 2)
    for e in (-1, 1):
        w.part = "bracket"
        hoop(w, P(-40, (HALF + 20) * e, TOP), S, UP, 84, 12, 30, 15, (C, C, W.BLUE), tilt=0)
        w.plate(P(-40, (HALF + 36) * e, TOP), S, UP, (54, 13, 54), W.BLUE)
        for h in range(15):                                       # what it is all hanging on
            w.part = "frame"
            w.plate(P(-40, (HALF + 20) * e, TOP - 112 - 43 * h), F, UP, (60, 34, 41), C if h % 4 else W.BLUE)


def night(w):
    """as much of it as there is, this evening"""
    rows, cols = 7, 18
    for h in range(rows):
        z = TOP - 14 - 43 * (h + 0.5)
        for j in range(cols):
            y = 2 * (HALF - 14) * ((j + 0.5) / cols - 0.5)
            bow = 16 * math.sin(math.pi * (h + 0.5) / rows + 0.4) + 7 * math.sin(3 * y / HALF + h)
            w.part = "night"
            w.plate(P(26 + bow, y, z), W.unit(F + UP * 0.1 * math.cos(math.pi * h / rows)), UP, (2 * (HALF - 14) / cols * 0.96, 11, 42), B if (3 * h + 5 * j) % 11 else W.BLUE)
            if (h * 5 + j * 3) % 8 == 0 and h < rows - 1:         # it has got stars on both sides
                for g in (-1, 1):
                    for m in range(3):
                        a = math.pi * m / 3
                        w.part = "star"
                        w.plate(P(26 + bow + (13 + 5 * m) * g, y, z), F, UP * math.cos(a) + S * math.sin(a), (8, 6, 34), C if j % 2 else W.BLUE)
    for j in range(cols):                                         # the edge of it has got a wave, and a stick in
        y = 2 * (HALF - 14) * ((j + 0.5) / cols - 0.5)
        z = TOP - 14 - 43 * rows
        w.part = "stick"
        w.plate(P(32, y, z - 8), F, S, (17, 24, 2 * HALF / cols * 0.97), C)
        for m in (-1, 1):
            w.part = "frill"
            w.plate(P(32, y + 11 * m, z - 36 - 7 * (m > 0)), F, UP, (20, 9, 34), A if m > 0 else W.BLUE)
    for m in range(10):                                           # look at that for a moon
        a = math.tau * m / 10
        w.part = "moon"
        if 1 < m < 5:
            continue
        w.plate(P(58, -210 + 40 * math.cos(a), TOP - 136 + 40 * math.sin(a)), F, UP * math.cos(a) - S * math.sin(a), (30, 12, 29), C)
    z0 = TOP - 14 - 43 * rows - 42                                # the cord, and the man on the chair
    for m in range(4):
        w.part = "cord"
        w.plate(P(36 + 3 * m, 0, z0 - 14 - 25 * m), F, UP, (8, 8, 24), W.BLUE)
    w.part = "cord"
    hoop(w, P(50, 0, z0 - 124), F, UP, 16, 7, 9, 9, (C, W.BLUE), tilt=0)
    for a in (-1, 1):
        for b in (-1, 1):
            w.part = "chair"
            w.plate(P(80 + 27 * a, 27 * b, 24), F, UP, (9, 9, 46), C)
    w.plate(P(80, 0, 51), UP, F, (68, 9, 68), C)
    for h in range(2):
        w.plate(P(114, 0, 74 + 30 * h), F, S, (17, 8, 66), C if h else W.BLUE)
    w.part = "folk"
    person(w, P(82, 0, 56), UP, -F, A, B, (2.8, 1.2), 1.28)


def rest(w):
    roller(w)
    night(w)
    for k in range(9):                                            # all of the owls have had to go back in
        t, y = 0.44 + 0.24 * (k // 2), (150 + 26 * (k // 3)) * (1 if k % 2 else -1)
        c, d, f, s = at_(t, y, 0)
        for h in range(4):
            w.part = "trunk"
            hoop(w, c + d * (20 + 40 * h), d, f, 27 - 2 * h, 7, 39, 12, (C, C, W.BLUE), tilt=0, off=h % 2)
        g = W.unit(turned(d, UP) if k % 3 else f)
        q = np.cross(d, g)
        o = c + d * 178
        for m, r in enumerate((24, 29, 25)):
            w.part = "owl"
            hoop(w, o + d * (12 + 24 * m), d, g, r, 8, 24, 10, (B, B, W.BLUE), tilt=(0.2, 0, -0.2)[m], off=m % 2)
        for e in (-1, 1):
            w.part = "eye"
            w.plate(o + d * 62 + g * 30 + q * 13 * e, g, d, (21, 8, 21), W.BLUE)
            w.plate(o + d * 62 + g * 37 + q * 13 * e, g, d, (11, 6, 5), C)      # very nearly shut
            w.part = "owl"
            w.plate(o + d * 86 + q * 18 * e, g, W.unit(d + q * 0.5 * e), (12, 9, 23), B)
    for k in range(16):                                           # it is broad daylight at eleven o'clock
        t = -0.42 - 0.17 * (k // 3)
        c, d, f, s = at_(t, 120 * (k % 3 - 1) + 30 * math.sin(3 * k), 0)
        w.part = "folk"
        person(w, c, d, W.unit(turned(d, UP)), (B, C, W.BLUE)[k % 3], (C, B, C)[k % 3], (0.5, 2.7) if k % 2 else (2.5, 2.5), 1.1)
    for a in range(11):                                           # the sun had only just sat down
        q = math.tau * a / 11
        w.part = "sun"
        c, d, f, s = at_(-0.92, 0, 330)
        o = d * math.cos(q) + s * math.sin(q)
        g = W.unit(f)
        for m in range(2):
            w.plate(c + o * (132 + 42 * m), g, o, (30 - 12 * m, 12, 40), C if m == 0 else W.BLUE)
        w.plate(c + o * 84, W.unit(g + o * 0.3), o, (46, 15, 44), C)
        if a % 2:
            w.plate(c + o * 42 + g * 9, W.unit(g + o * 0.1), o, (30, 13, 40), C)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        return d @ UP > 0.80 or abs(d @ F) < 0.16 and d @ UP > 0 or 0 < t < 1.7 and abs(y) < 260 or -1.45 < t < 0 and abs(y) < 215

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.3)
        c = d * rise(d)
        if k % 3:
            hs(w, c + d * 3, d, f, (A, W.BLUE, B)[k % 3], (C, B, C)[k % 3], 1 + k % 2, 1.05, C)
        else:
            for h, r in ((0, 38), (1, 30), (2, 18)):
                w.part = "tree"
                hoop(w, c + d * (44 + 32 * h), d, f, r, 8 - h, 34, 10, (A, A, W.BLUE), tilt=0.5)
            w.plate(c + d * 14, f, d, (12, 12, 28), C)
    spread(w, 156, clear, put)
    ground(w, rise, 50, lambda d, i, h: ("land", ((A if d @ F > 0 else (C if d @ UP > 0 else A)) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if q < math.pi else B) if int((lat + 1.6) * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "star", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="feather")
    land.first(w, "eye", "star", "moon", "cord", "folk", "chair", "owl", "trunk", "sun", "stick", "frill", "night", "roller", "bracket", "frame", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(900, 260, 460), P(0, 0, 290), 104, UP),
    "chair": look(P(330, -150, 120), P(30, 10, 260), 108, UP),
    "day": look(P(-560, 130, 430), P(0, 0, 300), 106, UP),
    "under": look(P(190, 20, 170), P(-420, 0, 200), 112, UP),
    "owls": look(at_(1.10, 40, 230)[0], at_(0.45, 110, 230)[0], 106, at_(0.7)[1]),
    "roller": look(P(330, 560, 690), P(-30, -60, 480), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Lampions", "cytoplasm": ("Midnight", "layers"), "sky": "Veil"}
FLORA = [
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("LeafInsect", "Mass", 4), ("Alucita", "Space", 4), ("Wasp", "Charge", 4), ("StagBeetle", "Time", 4), ("Ichneumon", "Space", 4))]
HIVES = []
