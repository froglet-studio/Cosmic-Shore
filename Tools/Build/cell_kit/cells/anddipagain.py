"""A workshop full of candles hanging by their wicks, going down into hot wax and coming up a little fatter each time.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "anddipagain"
SEED = 4444
NAME = "They Are a Little Fatter Each Time"
DESCRIPTION = "Great wheels hung with racks of candles turn slowly over a round vat of hot wax. Every rack goes down, comes up a little fatter, and waits for its next turn. The thin ones have only just begun, and the fat ones have been in thirty times. You fly between the rows of wicks, where it is warm and smells of honey, and then down to the vat, where somebody with a very steady hand is watching the wax."
ORIGIN = {
    "maker": "a family that has always done it like this",
    "today": "wax, string and a very great deal of patience",
    "needs": "bees",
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
    return table(d, 466, 1.0)


RING = 236.0                                                      # how far out the racks hang
NR = 18


def way(q):
    return F * math.cos(q) + S * math.sin(q)


def low(k):
    return k % 6 == 0                                             # over a vat, and in it


def racks(w):
    for k in range(NR):                                           # round once is one more coat
        q = math.tau * k / NR
        v, t = way(q), way(q + math.pi / 2)
        y = 176 if low(k) else 262
        c = G(0, y, 0) + v * RING
        fat = 7 + 17 * k / (NR - 1)
        long_ = 96 + 1.6 * k
        w.part = "rack"
        for x in (-1, 1):
            w.plate(c + v * 36 * x, UP, t, (9, 7, 74), B)
        w.plate(c + UP * 9, UP, v, (9, 7, 96), B)
        w.part = "chain"
        for m in range(4 if low(k) else 2):
            y0 = (372 - y - 16) / (4 if low(k) else 2)
            stick(w, c + UP * (15 + y0 * m), c + UP * (15 + y0 * (m + 1) - 3), 4, 4, W.BLUE)
        for a in (-1, 1):
            for b in (-1, 0, 1):
                p = c + v * 36 * a + t * 27 * b
                w.part = "wick"
                stick(w, p - UP * 5, p - UP * 24, 3, 3, W.BLUE)
                w.part = "candle"
                w.plate(p - UP * (26 + long_ * 0.25), v, UP, (fat, fat, long_ * 0.48), C if k > 3 else W.BLUE)
                w.plate(p - UP * (26 + long_ * 0.75), v, UP, (fat * 1.12, fat * 1.12, long_ * 0.48), C if k > 1 else W.BLUE)


def wheel(w):
    w.part = "wheel"                                              # it goes round so slowly that you have to look away and back
    for r, wide in ((RING, 15), (118, 13)):
        m = 36 if r > 200 else 18
        for k in range(m):
            q = math.tau * (k + 0.5) / m
            w.plate(G(0, 380, 0) + way(q) * r, UP, way(q + math.pi / 2), (wide, 13, math.tau * r / m * 0.94), A)
    for k in range(9):
        v = way(math.tau * k / 9 + 0.17)
        stick(w, G(0, 380, 0) + v * 30, G(0, 380, 0) + v * 108, 12, 11, B)
        stick(w, G(0, 380, 0) + v * 128, G(0, 380, 0) + v * 226, 12, 11, B)
        stick(w, G(0, 470, 0) + v * 24, G(0, 392, 0) + v * 180, 6, 6, W.BLUE)
    w.part = "post"
    for h in range(9):
        hoop(w, G(0, 28 + 54 * h, 0), UP, F, 23, 8, 51, 9, (A,) if h % 2 else (B,), off=0.5 * (h % 2))


def vats(w):
    for k in range(3):
        c = G(0, 0, 0) + way(math.tau * k / 3) * RING
        w.part = "wax"
        for r, m in ((14, 1), (40, 8)):
            for j in range(m):
                q = math.tau * j / 8
                w.plate(c + (way(q) * r if m > 1 else F * 0) + UP * 92, UP, way(q), (28, 5, 26), C)
        w.part = "vat"
        for h in range(3):
            hoop(w, c + UP * (30 + 31 * h), UP, F, 72, 16, 29, 9, (A, A, A, W.BLUE) if h != 1 else (B,), off=0.5 * (h % 2))
        hoop(w, c + UP * 110, UP, F, 75, 16, 6, 15, (B,))
        w.part = "fire"
        for j in range(9):
            v = way(math.tau * j / 9)
            w.plate(c + v * 90 + UP * 9, W.unit(v + UP), UP, (15, 6, 20 + 8 * (j % 3)), C)
        v = way(math.tau * k / 3)
        for g in (-1, 1):                                         # a very steady hand
            p = c + way(math.tau * k / 3 + g * 0.9) * 118 - v * 14
            person(w, p, UP, W.unit(c - p), (B, A)[g > 0], (W.BLUE, C)[g > 0], (1.7, 1.2), 1.0)


def shelves(w):
    n = 28                                                        # the walls are candles, more or less
    for k in range(n):
        q = math.tau * (k + 0.5) / n
        v, t = way(q), way(q + math.pi / 2)
        if k % 7 == 3:
            continue                                              # ways in
        w.part = "shelf"
        for h in range(3):
            w.plate(G(0, 44 + 86 * h, 0) + v * 404, UP, t, (38, 7, 84), B)
        w.part = "bundle"
        for h in range(3):
            hue = (A, C, B)[(k // 4 + h) % 3]
            for j in range(4):
                w.plate(G(0, 78 + 86 * h, 0) + v * 402 + t * 20 * (j - 1.5), v, UP, (15, 15, 54), hue)
            w.plate(G(0, 80 + 86 * h, 0) + v * 392, v, t, (9, 4, 74), W.BLUE)
        w.part = "frame"
        for g in (-1, 1):
            if g > 0 or k % 7 == 4:
                w.plate(G(0, 150, 0) + v * 420 + t * 46 * g, v, UP, (9, 12, 296), A)


def roof__(w):
    w.part = "beam"
    for k in range(14):
        v = way(math.tau * k / 14)
        a, b = G(0, 312, 0) + v * 430, G(0, 520, 0) + v * 40
        for m in range(4):
            stick(w, a + (b - a) * (m + 0.02) / 4, a + (b - a) * (m + 0.96) / 4, 15, 15, A if m % 2 else B)
    for i, (r, y) in enumerate(((392, 336), (292, 388), (192, 440), (96, 492))):
        m = (28, 21, 14, 7)[i]
        for k in range(m):
            q = math.tau * (k + 0.5) / m
            if (k + i) % 3 == 0:
                continue                                          # skylights, for the smell to get out
            v = way(q)
            w.plate(G(0, y + 16, 0) + v * r, W.unit(UP + v * 0.53), way(q + math.pi / 2), (76, 7, math.tau * r / m * 0.8), W.BLUE if k % 2 else C)


def floor_(w):
    w.part = "floor"
    for r in range(8):
        rr = 46 + 47 * r
        m = max(6, round(math.tau * rr / 48))
        for k in range(m):
            q = math.tau * (k + 0.5 * (r % 2)) / m
            w.plate(G(0, -4, 0) + way(q) * rr, UP, way(q), (math.tau * rr / m * 0.94, 7, 44), A if (r + k) % 3 else W.BLUE)
    w.part = "barrow"
    for k in range(5):
        q = 0.52 + math.tau * k / 5
        c = G(0, 0, 0) + way(q) * 332
        t = way(q + math.pi / 2)
        w.plate(c + UP * 32, UP, t, (46, 8, 70), B)
        for g in (-1, 1):
            hoop(w, c + UP * 16 + way(q) * 27 * g, way(q), UP, 13, 8, 7, 5, (C,))
        for j in range(6):
            w.plate(c + UP * (44 + 13 * (j // 3)) + way(q) * 14 * (j % 3 - 1), UP, t, (12, 11, 56), C)
        person(w, c - t * 66, UP, t, (A, B, W.BLUE)[k % 3], C, (1.0, 1.0), 0.92)


def outside(w):
    def clear(d, x, z):
        return d @ UP > 0.40

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        if k % 3 == 0:
            home(w, d, f, W.BLUE, (B, A)[k // 3 % 2], 1.1, 2, C)
            return
        w.part = "hive"                                           # this is where it all comes from
        for g in (-1, 0, 1):
            p = c + s * 38 * g
            for h in range(4):
                hoop(w, p + d * (12 + 15 * h), d, f, (17, 18, 14, 8)[h], 7, 14, 6, (C, C, C, B) if h == 0 else (C,), tilt=(0, 0, 0.2, 0.5)[h], off=0.5 * (h % 2))
        w.part = "bee"
        for j in range(7):
            q = 2.4 * j + k
            p = c + d * (92 + 11 * j) + (f * math.cos(q) + s * math.sin(q)) * (24 + 5 * j)
            w.plate(p, d, W.unit(f * math.sin(q) - s * math.cos(q)), (8, 7, 13), C if j % 2 else W.BLUE)
    spread(w, 122, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.42:
            return ("land", W.BLUE, False, 0)
        return ("land", B if (d @ F) * (d @ S) > 0 else A, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    racks(w)
    wheel(w)
    vats(w)
    shelves(w)
    roof__(w)
    floor_(w)
    outside(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    racks(w)
    wheel(w)
    vats(w)
    shelves(w)
    roof__(w)
    floor_(w)
    outside(w)
    core(w)
    land.first(w, "wick", "candle", "chain", "rack", "hat", "arm", "man", "wax", "fire", "bundle", "shelf", "barrow", "bee", "hive", "wheel", "vat", "post", "beam", "frame", "floor", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 760 + S * 660 + UP * 1010, UP * 700, 104, UP),
    "in": look(G(330, 250, 150), G(-60, 190, -60), 108, UP),
    "rows": look(G(96, 225, -120), G(-190, 175, -190), 108, UP),
    "vat": look(G(130, 150, 70), G(236, 90, 0), 104, UP),
    "up": look(G(96, 20, 90), G(-40, 440, -30), 110, F),
    "far": look(-F * 900 + S * 460 + UP * 700, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Itgoesonlikethat", "cytoplasm": ("Workbench", "layers"), "sky": "Armsfolded"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Boojum", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "DragonTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ceratotherium", "Space", 2), ("Heloderma", "Time", 4), ("Gazelle", "Mass", 4), ("DesertLocust", "Charge", 4), ("Vinegaroon", "Time", 4))]
HIVES = []
