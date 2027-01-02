"""A glass ball as high as a house with all of the countries painted on it, and a bridge through the middle to look at them from.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "youarestandinginit"
SEED = 4426
NAME = "You Have Never Seen It from This Side"
DESCRIPTION = "It is the whole world, and you are inside it. All of the countries are made of coloured glass with lamps behind them, and they are the right way round, which they would not be if you thought about it. A glass bridge goes through from one side to the other. If you whisper at one end, somebody at the far end hears it in their ear. Somebody has just found that out, and what they whispered was not meant for anyone."
ORIGIN = {
    "maker": "a newspaper that wanted a bigger globe than anybody else",
    "today": "six hundred panes of coloured glass and a lot of lamps",
    "needs": "a visitor who whispers",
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


BIG = 935.0
E = np.cross(UP, F)                                               # east is on your right, from in here

LANDS = (
    (0, ((-168, 66), (-140, 70), (-95, 72), (-80, 63), (-94, 58), (-80, 52), (-65, 60), (-55, 52), (-66, 44), (-76, 36), (-81, 26), (-90, 30), (-97, 26), (-95, 17), (-87, 21), (-83, 10), (-78, 8), (-92, 14), (-106, 21), (-117, 33), (-124, 42), (-130, 54), (-152, 58))),
    (1, ((-55, 60), (-44, 60), (-22, 71), (-20, 81), (-60, 82), (-70, 77))),
    (2, ((-78, 8), (-62, 11), (-50, 1), (-35, -7), (-40, -22), (-55, -34), (-65, -42), (-68, -55), (-74, -50), (-71, -20), (-81, -5))),
    (3, ((-10, 36), (-9, 44), (-1, 47), (5, 53), (12, 56), (6, 60), (15, 69), (30, 71), (60, 70), (60, 50), (48, 42), (28, 41), (22, 37), (17, 41), (8, 44), (0, 38))),
    (4, ((-17, 15), (-16, 27), (-6, 36), (10, 37), (20, 31), (33, 31), (43, 12), (51, 11), (40, -5), (40, -16), (32, -28), (20, -35), (15, -26), (12, -8), (9, 4), (-8, 5))),
    (5, ((60, 70), (105, 78), (140, 73), (178, 68), (162, 58), (142, 58), (130, 43), (122, 38), (121, 28), (108, 20), (108, 10), (100, 12), (102, 1), (94, 18), (80, 14), (77, 8), (72, 20), (58, 25), (52, 13), (43, 13), (35, 30), (36, 37), (48, 40), (60, 50))),
    (6, ((114, -22), (130, -12), (137, -12), (142, -11), (153, -27), (148, -38), (136, -34), (116, -34))),
    (7, ((95, 5), (106, -6), (118, -8), (119, 5), (110, 3))),
    (7, ((131, -1), (150, -6), (147, -10), (138, -8))),
    (1, ((-6, 50), (2, 52), (-3, 59), (-7, 57))),
    (3, ((130, 32), (140, 36), (145, 44), (141, 45), (136, 37))),
    (0, ((43, -14), (50, -15), (47, -26), (43, -23))),
    (2, ((167, -46), (174, -35), (179, -38), (170, -47))),
)


def which(lon, lat):
    """which land a pane is in, or None for the sea"""
    if lat < -71:
        return 1
    for n, poly in LANDS:
        inside = False
        for k in range(len(poly)):
            x0, y0 = poly[k]
            x1, y1 = poly[k - 1]
            if (y0 > lat) != (y1 > lat) and lon < (x1 - x0) * (lat - y0) / (y1 - y0) + x0:
                inside = not inside
        if inside:
            return n
    return None


def way(lon, lat):
    q, p = math.radians(lon), math.radians(lat)
    return (F * math.cos(q) + E * math.sin(q)) * math.cos(p) + UP * math.sin(p)


BY = 500.0                                                        # how high the bridge is
REACH = math.sqrt(BIG ** 2 - BY ** 2)


def world(w):
    step = 4.3
    rows = 37
    for i in range(rows):
        lat = -79.5 + 159.0 * (i + 0.5) / rows
        n = max(6, round(360 * math.cos(math.radians(lat)) / step))
        for k in range(n):
            lon = -180 + 360 * (k + 0.5 * (i % 2)) / n
            d = way(lon, lat)
            if abs(d @ S) * BIG < 70 and BY - 45 < d @ UP * BIG < BY + 105:
                continue                                          # a door at each end of the bridge
            land_ = which((lon + 180) % 360 - 180, lat)
            v = W.unit(np.cross(UP, d))
            wide = math.tau * BIG * math.cos(math.radians(lat)) / n
            tall = math.radians(159.0 / rows) * BIG
            if land_ is None:
                w.part = "ocean"
                w.plate(d * BIG, d, v, (tall * 0.95, 7, wide * 0.95), A if (i * 3 + k) % 11 else W.BLUE)
            else:
                w.part = "country"
                hue = (C, B, C)[int(land_ + math.floor(lon / 15) + 2 * math.floor(lat / 13)) % 3]
                w.plate(d * (BIG - 9), d, v, (tall * 0.95, 14, wide * 0.95), hue)
    w.part = "bronze"
    for m in range(12):                                           # what holds the panes in, on the outside
        for k in range(30):
            lat = -78 + 156 * (k + 0.5) / 30
            d = way(30 * m + 15, lat)
            t = W.unit(UP - d * (d @ UP))
            if abs(d @ S) * BIG < 90 and BY - 60 < d @ UP * BIG < BY + 120:
                continue
            w.plate(d * (BIG + 20), d, t, (13, 16, 80), C)
    for g in (-1, 1):
        for k in range(24):
            d = way(15 * k, 80.5 * g)
            w.plate(d * (BIG + 4), W.unit(d - UP * (d @ UP)), np.cross(UP, d), (26, 12, 40), C)


def lamps(w):
    w.part = "lamp"
    for i in range(7):
        lat = -66 + 22 * i
        n = max(4, round(12 * math.cos(math.radians(lat))))
        for k in range(n):
            d = way(360 * k / n + 15 * (i % 2) + 7, lat)
            hoop(w, d * (BIG + 74), d, turned(d, F), 15, 7, 20, 6, (B, W.BLUE))
            w.plate(d * (BIG + 92), d, turned(d, F), (26, 6, 26), B)


def bridge(w):
    n = 32
    L = REACH - 6
    w.part = "deck"
    for k in range(n):
        x = -L + 2 * L * (k + 0.5) / n
        for g in (-1, 1):
            w.plate(UP * (BY - 7) + F * x + S * 27 * g, UP, F, (50, 7, 2 * L / n * 0.95), W.BLUE if (k + (g > 0)) % 2 else A)
    w.part = "beam"
    for g in (-1, 1):
        for k in range(n):
            x = -L + 2 * L * (k + 0.5) / n
            w.plate(UP * (BY - 24) + F * x + S * 45 * g, S, F, (18, 9, 2 * L / n * 0.96), C)
        w.part = "rail"
        for k in range(n + 1):
            x = -L + 2 * L * k / n
            stick(w, UP * BY + F * x + S * 56 * g, UP * (BY + 52) + F * x + S * 56 * g, 4, 4, C)
        for k in range(n):
            x = -L + 2 * L * (k + 0.5) / n
            w.plate(UP * (BY + 57) + F * x + S * 56 * g, UP, F, (9, 6, 2 * L / n * 0.95), C)
        w.part = "beam"
    # one at each end, and the rest of them looking at where they live
    person(w, UP * BY + F * (L - 38), UP, F, C, B, (1.9, 0.4), 0.92)
    person(w, UP * BY - F * (L - 38), UP, -F, B, C, (2.4, 2.4), 0.92)
    for k in range(17):
        x = -560 + 70 * k + 14 * math.sin(5 * k)
        g = -1 if k % 2 else 1
        q = 0.5 * math.sin(3 * k)
        person(w, UP * BY + F * x + S * 24 * g, UP, W.unit(S * g + F * q), (A, B, C)[k % 3], (C, W.BLUE, B)[k % 3], ((0.4, 1.9), (0.4, 0.4), (2.4, 0.4), (0.7, 0.7))[k % 4], 0.80)


def rise(d):
    return R + 5 * math.cos(16 * math.atan2(d @ E, d @ F)) * (1 - abs(d @ UP))


def floor_(w):
    def paint(d, i, h):                                           # a compass, for whoever falls off
        q = math.atan2(d @ E, d @ F)
        p = math.acos(max(-1, min(1, d @ UP)))
        near = min(p, math.pi - p)
        ray = abs((q * 8 / math.tau + 0.5) % 1 - 0.5) * 2
        if near < 1.25 * (1 - ray) + 0.10:
            return ("land", C if (q * 8 / math.tau) % 1 < 0.5 else B, (i + h) % 3 == 0, 0)
        return ("land", B if d @ UP < 0 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    bridge(w)
    world(w)
    lamps(w)
    floor_(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bridge(w)
    world(w)
    lamps(w)
    floor_(w)
    core(w)
    land.first(w, "hat", "arm", "man", "rail", "deck", "beam", "country", "ocean", "bronze", "lamp", "land", "core", "core")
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
    "whole": look(-UP * 180 + F * 560 - E * 520, UP * 260 - F * 500 + E * 240, 108, UP),
    "bridge": look(UP * (BY + 96) + F * 700 + S * 4, UP * (BY + 70) - F * 300, 104, UP),
    "africa": look(UP * 560 - F * 300 - E * 160, way(12, 14) * BIG, 108, UP),
    "asia": look(UP * 440 - E * 460 - F * 230, way(82, 32) * BIG, 108, UP),
    "under": look(-UP * 640 - F * 200 - E * 300, -UP * 300 + F * 300 + E * 700, 108, UP),
    "out": look(F * 1000 + E * 420 + UP * 1160, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Orbits", "cytoplasm": ("Midnight", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Sundew", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lepas", "Time", 4), ("Axolotl", "Mass", 2), ("Platypus", "Charge", 3), ("Apteryx", "Space", 4), ("VelvetWorm", "Space", 4))]
HIVES = []
