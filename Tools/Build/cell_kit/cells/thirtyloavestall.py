"""Four hundred girls walking through a town, each with a tower of bread and paper flowers on her head that is as tall as she is.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thirtyloavestall"
SEED = 4427
NAME = "As Tall as Whoever Is Under It"
DESCRIPTION = "The rule is that it has to be as tall as you are. It is thirty loaves on five sticks with paper flowers all the way up and a crown on the top. Every girl has a boy walking beside her, and the boy has one job, which is to catch it. There are blankets hung out of all of the windows and paper flowers over the street. Nobody has dropped one yet this year. One of the boys has stopped to do up his shoe."
ORIGIN = {
    "maker": "a queen who said thank you, a long time ago",
    "today": "twelve thousand loaves and a year of folding paper",
    "needs": "no wind at all",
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


def lane(t, z=0.0, h=0.0):
    u = UP * math.cos(t) + F * math.sin(t)
    b = 30 * math.sin(2 * t)
    f = W.unit(F * math.cos(t) - UP * math.sin(t) + S * 60 * math.cos(2 * t) / (R + 16))
    s = np.cross(u, f)
    return u * (R + 16 + h) + S * b + s * z, u, f, s


HALF_ = 132.0


def rise(d):
    return R + 6 + 34 * smooth(0.40, 0.8, abs(d @ S)) * (0.6 + 0.4 * math.sin(5 * (d @ F) + 4 * (d @ UP)))


def girl(w, c, u, f, k, K=1.0):
    s = np.cross(u, f)
    top = c + u * 98 * K
    hue = (C, B, A)[k % 3]
    w.part = "crown"
    p = top + u * 122 * K
    for m in range(4):
        q = math.tau * m / 4
        v = f * math.cos(q) + s * math.sin(q)
        w.plate(p + v * 6 * K, W.unit(v + u * 0.7), np.cross(u, v), (15 * K, 4, 9 * K), C)
    w.plate(p + u * 17 * K, f, u, (4, 4, 17 * K), W.BLUE)
    w.plate(p + u * 18 * K, f, s, (4, 4, 13 * K), W.BLUE)
    for h in range(5):
        w.part = "loaf" if h % 2 == 0 else "flower"
        y = 16 + 21 * h
        for m in range(6):
            q = math.tau * (m + 0.5 * (h % 2)) / 6
            v = f * math.cos(q) + s * math.sin(q)
            if h % 2 == 0:
                w.plate(top + (u * y + v * 14) * K, v, np.cross(u, v), (18 * K, 11 * K, 14 * K), C if hue != C else W.BLUE)
            else:
                w.plate(top + (u * y + v * 16) * K, W.unit(v + u * 0.25 * (-1) ** m), np.cross(u, v), (17 * K, 9 * K, 16 * K), hue)
    w.part = "basket"
    hoop(w, top + u * 4 * K, u, f, 15 * K, 8, 9 * K, 5, (B,) if hue != B else (A,), tilt=-0.4)
    w.part = "dress"
    for h in range(2):
        hoop(w, c + u * (13 + 21 * h) * K, u, f, (19 - 5 * h) * K, 8, 21 * K, 5, (W.BLUE,), tilt=0.24, off=0.5 * h)
    w.part = "sash"
    w.plate(c + u * 62 * K + f * 12 * K, f, W.unit(u + s), (8 * K, 4, 36 * K), hue)
    person(w, c, u, f, W.BLUE, hue, (2.75, 0.5) if k % 2 else (0.5, 2.75), K)


def march(w):
    n = 34
    for k in range(n):
        t = math.tau * k / n
        for g in (-1, 1):
            c, u, f, s = lane(t + (0.02 if g > 0 else 0), 40 * g, 2)
            girl(w, c, u, f, k + (g > 0), 1.0)
            if k == 1 and g > 0:                                  # one has stopped to do up a shoe
                c, u, f, s = lane(t - 0.14, 84 * g, 2)
                w.part = "man"
                w.plate(c + u * 14, u, f, (17, 14, 38), C)
                w.plate(c + u * 34 + f * 7, W.unit(u + f), f, (21, 15, 34), W.BLUE)
                w.plate(c + u * 47 + f * 25, u, f, (15, 15, 15), C)
                for m in (-1, 1):
                    stick(w, c + u * 36 + f * 16 + s * 9 * m, c + u * 8 + f * 30 + s * 3 * m, 5, 5, W.BLUE)
                continue
            c, u, f, s = lane(t + (0.02 if g > 0 else 0) - 0.01, 82 * g, 2)
            person(w, c, u, f, W.BLUE, B if k % 2 else C, (1.9, 0.4) if g > 0 else (0.4, 1.9), 0.92)


def street(w):
    n = 28
    for k in range(n):
        for g in (-1, 1):
            t = math.tau * (k + 0.5 * (g > 0)) / n
            c, u, f, s = lane(t, HALF_ * g)
            v = -s * g
            j = k * 2 + (g > 0)
            fl = 3 + (j * 3) % 2
            hue = (A, W.BLUE, B, W.BLUE, A)[j % 5]
            wide = 98
            for h in range(fl):
                o = c + u * (27 + 54 * h)
                w.part = "blanket"
                if h == 1 or (h == 2 and j % 2):
                    for m in (-1, 1):
                        w.plate(o + v * 13 + f * 23 * m - u * 17, v, f, (38, 5, 35), (C, B, C, A)[(j + h + m) % 4])
                w.part = "wall"
                for m in (-1, 1):
                    w.plate(o + f * 25 * m, v, u, (48, 9, 52), hue if (h + m) % 4 else W.BLUE)
                w.part = "pane"
                if h != 1:
                    for m in (-1, 1):
                        w.plate(o + v * 7 + f * 23 * m + u * 4, v, u, (18, 5, 28), C)
                w.part = "wall"
                for m in (-1, 1):
                    w.plate(o + f * 50 * m - v * 34, f * m, v, (52, 8, 58), hue)
            w.part = "roof"
            y = 54 * fl + 4
            for h in range(2):
                w.plate(c - v * (8 + 28 * h) + u * (y + 8 + 14 * h), W.unit(u + v * 0.55), f, (34, 8, 108), B if hue != B else A)
    w.part = "garland"
    for k in range(24):                                           # paper flowers over the street
        t = math.tau * (k + 0.5) / 24
        a, u, f, s = lane(t, -118, 250)
        for m in range(9):
            z = -112 + 28 * m
            c, u, f, s = lane(t, z, 262 - 46 * (1 - (z / 118) ** 2))
            w.plate(c, W.unit(u + s * 0.6 * z / 118), s, (17, 5, 25), (C, W.BLUE, B, A)[(k + m // 3) % 4])
            if m % 2:
                w.plate(c - u * 15, f, u, (20, 5, 17), (B, C, A, C)[(k + m // 3) % 4])
    w.part = "cobble"
    m = 62
    for k in range(m):
        t = math.tau * k / m
        for j in range(6):
            c, u, f, s = lane(t, 41 * (j - 2.5), -5)
            w.plate(c, u, f, (38, 8, 47), B if (k + j) % 4 else W.BLUE)


def country(w):
    def clear(d, x, z):
        return abs(d @ S) < 0.60

    def put(k, d, x, z):                                          # olive trees
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        w.part = "tree"
        for h in range(2):
            hoop(w, c + d * (56 + 25 * h), d, f, (33, 24)[h], 8, 27, 7, (A,) if d @ S > 0 else (B,), tilt=(-0.3, 0.7)[h], off=0.5 * (h % 2))
        stick(w, c, c + d * 46, 12, 9, C)
    spread(w, 122, clear, put)

    def paint(d, i, h):
        if abs(d @ S) < 0.33:
            return None
        return ("land", C if d @ S > 0 else A, (i + h) % 2 == 0 and abs(d @ S) > 0.52, 0)
    ground(w, rise, 56, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    march(w)
    street(w)
    country(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    march(w)
    street(w)
    country(w)
    core(w)
    land.first(w, "crown", "loaf", "flower", "basket", "sash", "hat", "arm", "man", "dress", "garland", "blanket", "pane", "wall", "roof", "cobble", "tree", "land", "core", "core")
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
    "whole": look(S * 700 + F * 420 + UP * 960, UP * 380, 104, UP),
    "street": look(lane(-0.10, 0, 226)[0], lane(0.62, 0, 130)[0], 104, lane(0.1)[1]),
    "face": look(lane(1.60, 0, 176)[0], lane(1.0, 0, 120)[0], 104, lane(1.5)[1]),
    "between": look(lane(2.24, 0, 188)[0], lane(2.75, 0, 150)[0], 104, lane(2.3)[1]),
    "shoe": look(lane(-0.25, 62, 170)[0], lane(0.10, 80, 40)[0], 104, lane(0)[1]),
    "far": look(-S * 820 - F * 560 + UP * 520, UP * 140, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Houseofcards", "cytoplasm": ("Orchard", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hops", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Micromys", "Mass", 4), ("Dynastes", "Charge", 4), ("Helix", "Time", 4), ("Badger", "Space", 4), ("Meleagris", "Charge", 4))]
HIVES = []
