"""A street of tall houses where everybody has come out on the balcony at the same time to play something.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itstartedwithonetrumpet"
SEED = 4445
NAME = "Nobody Is Allowed Out, So They Sing"
DESCRIPTION = "A tall narrow street, and nobody has been let out of doors for weeks. At six o'clock somebody opened a window and played one tune on a trumpet, and by five past six there was somebody on every balcony with a guitar, a saucepan or an accordion. They have never met. They are nearly all in time. You fly up the middle of the street between them, with the washing over your head and nobody at all on the road below."
ORIGIN = {
    "maker": "a whole street that had never spoken",
    "today": "one trumpet, eleven guitars and some saucepans",
    "needs": "six o'clock",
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
    return table(d, 468, 1.0)


HALF = 106.0                                                      # from the middle of the road to a front door
TALL = 66.0
HUES = [(C, B), (B, W.BLUE), (A, C), (C, A), (B, C), (A, B), (C, W.BLUE), (A, C)]


def tune(w, o, f, s, kind, hue):
    """what they have got to play it on. o is about where their hands are"""
    if kind == 0:                                                 # a trumpet. it began it
        w.part = "brass"
        stick(w, o + UP * 26 + f * 6, o + UP * 32 + f * 44, 6, 6, C)
        hoop(w, o + UP * 33 + f * 50, W.unit(f + UP * 0.15), UP, 11, 7, 11, 4, (C,), tilt=-0.5)
    elif kind == 1:                                               # a guitar
        w.part = "guitar"
        e = W.unit(-s * 0.9 + UP * 0.4)
        w.plate(o - e * 8, f, e, (25, 8, 22), hue)
        w.plate(o + e * 10, f, e, (19, 8, 15), hue)
        stick(w, o + e * 18, o + e * 56, 5, 5, W.BLUE)
    elif kind == 2:                                               # a saucepan and a spoon
        w.part = "pan"
        hoop(w, o + UP * 12 - s * 9, W.unit(f + UP * 0.4), UP, 13, 8, 12, 4, (A,))
        stick(w, o + UP * 8 + s * 26, o + UP * 30 + s * 6, 5, 4, C)
    elif kind == 3:                                               # an accordion
        w.part = "squeeze"
        for m in range(5):
            w.plate(o + s * 9 * (m - 2) + f * 3 * (2 - abs(m - 2)), s, UP, (17, 6, 31 - 4 * (m % 2)), hue if m in (0, 4) else W.BLUE)
    elif kind == 4:                                               # a violin
        w.part = "guitar"
        e = W.unit(-s + f * 0.4 + UP * 0.1)
        w.plate(o + UP * 26 + e * 14, UP, e, (13, 5, 24), hue)
        stick(w, o + UP * 26 + e * 28, o + UP * 26 + e * 50, 4, 4, W.BLUE)
        stick(w, o + UP * 32 + e * 18 - f * 20, o + UP * 34 + e * 22 + f * 32, 3, 3, C)


def balconies(w):
    n = 0
    for g in (-1, 1):
        for i in range(8):
            hue, trim = HUES[(i * 3 + (g > 0) * 2) % 8]
            for h in range(1, 5):
                for j in (-1, 1):
                    if (i * 5 + h * 3 + j + g) % 7 == 0:
                        continue
                    n += 1
                    c = G(108 * (i - 3.5) + 25 * j, TALL * h + 4, (HALF - 22) * g)
                    f = -S * g
                    s = np.cross(UP, f)
                    w.part = "ledge"
                    w.plate(c, UP, F, (42, 7, 46), W.BLUE)
                    w.part = "rail"
                    w.plate(c + f * 20 + UP * 31, f, F, (5, 4, 46), trim)
                    for x in range(4):
                        w.plate(c + f * 20 + F * (13.5 * (x - 1.5)) + UP * 17, f, UP, (4, 4, 22), trim)
                    if n % 5 == 4:                                # geraniums. they are not joining in
                        w.part = "pots"
                        for x in range(3):
                            w.plate(c + f * 4 + F * 14 * (x - 1) + UP * 11, UP, F, (11, 15, 11), C)
                            w.plate(c + f * 4 + F * 14 * (x - 1) + UP * 26, W.unit(UP + F * 0.3 * (x - 1)), F, (15, 13, 15), B)
                        continue
                    kind = 0 if n == 9 else (1, 2, 3, 4, 1, 5)[n % 6]
                    look_ = W.unit(f + F * 0.35 * math.sin(2 * n))
                    p = c + f * 3 + UP * 4
                    person(w, p, UP, look_, (A, C, B, W.BLUE)[(n * 3 + h) % 4], (B, W.BLUE, C)[n % 3], (2.6, 2.7) if kind == 5 else (1.4, 1.3), 0.6)
                    tune(w, p + UP * 34 + look_ * 15, look_, np.cross(UP, look_), kind, C if hue != C else A)


def fronts(w):
    for g in (-1, 1):
        for i in range(8):
            hue, trim = HUES[(i * 3 + (g > 0) * 2) % 8]
            x0 = 108 * (i - 3.5)
            top = 5 + (i + g) % 2
            for h in range(top):
                y = TALL * h
                w.part = "wall"
                for x in (-1, 1):
                    w.plate(G(x0 + 26 * x, y + 33, (HALF + 6) * g), S, UP, (50, 9, 63), hue)
                w.part = "pane"
                for x in (-1, 1):
                    w.plate(G(x0 + 25 * x, y + 31, (HALF - 1.5) * g), S, UP, (19, 4, 46), W.BLUE if (h + x + i) % 3 else C)
                    if h:
                        for e in (-1, 1):
                            w.plate(G(x0 + 25 * x + 15 * e, y + 31, (HALF - 2) * g), W.unit(S + F * 0.2 * e), UP, (9, 4, 46), trim)
            w.part = "eave"
            y = TALL * top
            w.plate(G(x0, y + 6, (HALF + 2) * g), UP, F, (30, 11, 104), trim)
            for m in range(2):
                w.plate(G(x0, y + 24 + 20 * m, (HALF + 26 + 34 * m) * g), W.unit(UP - S * g * 0.55), F, (39, 8, 104), trim if m else W.BLUE)
            w.part = "wall"
            for h in range(3):                                    # round the back it is just as tall
                w.plate(G(x0, TALL * (top * (h + 0.5) / 3), (HALF + 76) * g), S, F, (TALL * top / 3 * 0.95, 9, 102), hue)
            if i in (0, 7):
                for h in range(top):
                    w.plate(G(x0 + (52 if i else -52), TALL * h + 33, (HALF + 41) * g), F, S, (62, 7, 60), hue)


def washing(w):
    n = 0
    for k in range(11):
        x = 78 * (k - 5)
        y = 172 + 62 * (k * 2 % 3)
        w.part = "line"
        pts = [G(x, y - 16 * (1 - (m / 3 - 1) ** 2), 78 * (m / 3 - 1)) for m in range(7)]
        for a, b in zip(pts, pts[1:]):
            stick(w, a, b, 3, 3, W.BLUE)
        w.part = "wash"
        for m in range(1, 6):
            n += 1
            if n % 4 == 0:
                continue
            p = pts[m] - UP * 4
            hue = (A, B, C, W.BLUE)[(n * 3 + k) % 4]
            if n % 3:
                w.plate(p - UP * 17, F, UP, (20, 3, 30), hue)
                if n % 2:
                    w.plate(p - UP * 9, F, S, (10, 4, 25), hue)
            else:
                for g in (-1, 1):
                    w.plate(p - UP * 19 + S * 5.5 * g, F, W.unit(UP + S * 0.1 * g), (8, 3, 34), hue)


def road(w):
    w.part = "road"                                               # nobody. not even a bicycle
    for i in range(20):
        for k in range(5):
            w.plate(G(46 * (i - 9.5), -4, 41 * (k - 2)), UP, F, (39, 8, 43), A if k in (1, 2, 3) else W.BLUE)
    w.part = "lamp"
    for i in range(4):
        for g in (-1, 1):
            c = G(216 * (i - 1.5) + 50 * g, 0, 62 * g)
            stick(w, c, c + UP * 84, 6, 6, B)
            w.plate(c + UP * 94, UP, F, (14, 19, 14), C)
    w.part = "cat"
    c = G(20, 0, 8)
    w.plate(c + UP * 12, UP, F, (13, 13, 27), C)
    w.plate(c + UP * 22 + F * 16, UP, F, (11, 11, 11), C)
    stick(w, c + UP * 16 - F * 13, c + UP * 38 - F * 22, 4, 4, C)
    for x in (-8, 8):
        for z in (-4, 4):
            stick(w, c + F * x + S * z, c + F * x + S * z + UP * 6, 3, 3, C)


def notes(w):
    w.part = "note"                                               # up it goes
    for k in range(44):
        a = 2.4 * k
        c = G(840 * ((k * 0.618) % 1) - 420, 150 + 7.4 * k, 44 * math.sin(a))
        f = W.unit(F * math.cos(a) + S * math.sin(a))
        hue = (C, B, A)[k % 3]
        w.plate(c, W.unit(UP + f * 0.5), f, (11, 7, 15), hue)
        stick(w, c + f * 7, c + f * 7 + UP * 34, 3, 3, hue)
        w.plate(c + f * 14 + UP * 31, UP, f, (4, 6, 13), hue)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.40

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, B, A)[k % 3], (C, C, B)[k % 3], 1.15, 2 + k % 3, C)
    spread(w, 122, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.42:
            return ("land", W.BLUE if (i + h) % 2 else A, False, 0)
        return ("land", B if d @ S > 0 else C, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    balconies(w)
    washing(w)
    fronts(w)
    road(w)
    notes(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    balconies(w)
    washing(w)
    fronts(w)
    road(w)
    notes(w)
    town(w)
    core(w)
    air.fill(w, "trumpet", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="drum")
    land.first(w, "brass", "guitar", "pan", "squeeze", "pots", "hat", "arm", "man", "rail", "ledge", "cat", "note", "wash", "line", "pane", "eave", "lamp", "wall", "road", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 700 - S * 560 + UP * 1160, UP * 700, 104, UP),
    "street": look(G(-400, 210, 6), G(200, 190, 0), 108, UP),
    "balcony": look(G(70, 250, 50), G(-70, 214, -92), 104, UP),
    "up": look(G(60, 24, 10), G(-70, 330, -4), 112, F),
    "over": look(G(420, 470, 0), G(-60, 120, 0), 104, UP),
    "far": look(-F * 960 + S * 260 + UP * 760, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Chimneytops", "cytoplasm": ("Birdsong", "streams"), "sky": "Soot"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Monstera", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fuchsia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Charge", 4), ("ViolinBeetle", "Space", 4), ("Cockroach", "Time", 4), ("Poodle", "Mass", 4), ("Starling", "Charge", 5))]
HIVES = []
