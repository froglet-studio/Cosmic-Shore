"""Everything that was in the house, out on the grass, and a van.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "movingday"
SEED = 4000
NAME = "It All Came Out of There"
DESCRIPTION = "Everything that was in the house is out on the grass, in the same places, with the carpets down and the lamp on. It has all got to go in the van. It did last time."
ORIGIN = {
    "maker": "thirty years in the same house",
    "today": "the same house, with no house round it",
    "needs": "two more people on the end of that piano",
}
G0 = 456.0
H = W.frame([0.96, -0.12, 0.24], [0.14, 0.99, -0.06])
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


def rise(d):
    return 467 + 4 * math.sin(5 * (d @ X)) * math.sin(5 * (d @ Y) + 1)


VAN = W.unit(Z)
HOME = W.unit(-Z * 0.30 + X * 0.95)
ROOMS = [W.unit(v) for v in ((0.62, 0.72, 0.30), (-0.42, 0.86, 0.28), (-0.93, 0.10, 0.34), (-0.40, -0.84, 0.36), (0.45, -0.86, 0.20), (0.05, 0.72, -0.69), (-0.75, 0.42, -0.52), (-0.62, -0.52, -0.60), (0.36, -0.48, -0.80), (0.0, 0.05, -1.0))]
ROOMS = [W.unit(X * r[0] + Y * r[1] + Z * r[2]) for r in ROOMS]


class Room:
    """One carpet, and what stood on it. P puts a thing where it was."""
    def __init__(self, w, d, f, K, rug, edge):
        self.w, self.d, self.f, self.s, self.K = w, d, f, np.cross(d, f), K
        w.part = "rug"
        for i in range(5):
            for j in range(4):
                p = W.unit(d * 470 + f * (i - 2) * 52 * K + self.s * (j - 1.5) * 52 * K)
                w.plate(p * (rise(p) + 9), p, turned(p, f), (49 * K, 7, 49 * K), edge if i in (0, 4) or j in (0, 3) else rug)

    def box(self, part, x, y, z, a, b, c, hue):
        """x along, y across and z up to the middle of it; a along, b across, c high."""
        p = W.unit(self.d * 470 + (self.f * x + self.s * y) * self.K)
        q = p * (rise(p) + 13 + z * self.K)
        self.w.part = part
        f = turned(p, self.f)
        self.w.plate(q, p, f, (b * self.K, c * self.K, a * self.K), hue)


def lounge(r, h, k):
    r.box("sofa", -62, 0, 17, 40, 128, 26, h)
    r.box("sofa", -84, 0, 47, 15, 128, 40, h)
    for z in (-1, 1):
        r.box("sofa", -62, z * 72, 32, 44, 15, 46, h)
    r.box("table", 6, 0, 22, 36, 72, 7, W.BLUE)
    r.box("table", 6, 0, 9, 9, 40, 17, k)
    r.box("lamp", -70, 96, 46, 7, 7, 92, W.BLUE)
    r.box("lamp", -70, 96, 104, 35, 35, 25, C)
    r.box("telly", 92, 0, 47, 12, 84, 52, k)
    r.box("telly", 84, 0, 47, 5, 70, 41, W.BLUE)
    r.box("table", 95, 0, 10, 27, 62, 19, h)


def bedroom(r, h, k):
    r.box("bed", 0, 0, 20, 138, 88, 22, W.BLUE)
    r.box("bed", 20, 0, 36, 100, 94, 12, h)
    r.box("bed", -77, 0, 42, 10, 94, 82, k)
    for z in (-1, 1):
        r.box("bed", -52, z * 22, 38, 28, 37, 13, k)
        r.box("table", -62, z * 72, 20, 30, 30, 38, h)
        r.box("lamp", -62, z * 72, 54, 17, 17, 25, C if h != C else B)
    r.box("wardrobe", 104, 34, 66, 38, 78, 130, k)
    r.box("wardrobe", 83, 53, 66, 5, 32, 112, W.BLUE)
    r.box("wardrobe", 83, 16, 66, 5, 32, 112, h)


def kitchen(r, h, k):
    r.box("table", 0, 0, 47, 96, 64, 8, h)
    for x in (-1, 1):
        for y in (-1, 1):
            r.box("table", x * 40, y * 25, 21, 8, 8, 42, W.BLUE)
            r.box("chair", x * 28, y * 58, 26, 28, 28, 7, k)
            r.box("chair", x * 28, y * 71, 52, 28, 6, 52, k)
    r.box("cooker", 102, -46, 34, 46, 46, 66, k)
    r.box("cooker", 102, -46, 70, 38, 38, 5, W.BLUE)
    r.box("cooker", 102, -46, 82, 22, 22, 18, C if k != C else A)
    r.box("fridge", 102, 20, 60, 48, 50, 118, W.BLUE)
    r.box("fridge", 76, 20, 82, 5, 44, 62, h)
    r.box("table", 0, 0, 57, 17, 17, 13, C if h != C else B)


def bathroom(r, h, k):
    """Do not lock it. There is nothing to lock."""
    for z in (-1, 1):
        r.box("bath", 0, z * 34, 31, 142, 10, 46, h)
        r.box("bath", z * 68, 0, 31, 10, 60, 46, h)
    r.box("bath", 0, 0, 39, 122, 56, 6, W.BLUE)
    r.box("duck", 24, 6, 50, 20, 14, 13, C)
    r.box("duck", 33, 6, 62, 11, 11, 11, C)
    r.box("loo", 84, 78, 22, 36, 30, 34, W.BLUE)
    r.box("loo", 104, 78, 48, 14, 37, 34, W.BLUE)
    r.box("mirror", -96, 40, 80, 7, 50, 62, k)
    r.box("loo", -90, 40, 36, 32, 44, 24, W.BLUE)


def study(r, h, k):
    for i in range(3):
        r.box("shelves", 94, -76 + 76 * i, 68, 26, 72, 6, k)
        r.box("shelves", 94, -76 + 76 * i, 104, 26, 72, 6, k)
        r.box("shelves", 94, -76 + 76 * i, 32, 26, 72, 6, k)
        for h2 in range(3):
            for j in range(5):
                r.box("books", 92, -76 + 76 * i + (j - 2) * 13, 15 + 36 * h2, 17, 10, 22 + 4 * ((j + i) % 2), (A, B, C, W.BLUE)[(i * 3 + j + h2) % 4])
    r.box("table", -18, 0, 45, 54, 104, 8, h)
    for y in (-1, 1):
        r.box("table", -18, y * 42, 21, 46, 17, 40, h)
    r.box("chair", -72, 0, 26, 32, 32, 9, k)
    r.box("chair", -88, 0, 54, 8, 32, 52, k)
    r.box("lamp", -10, 36, 65, 15, 15, 30, C if h != C else B)


def rooms(w):
    kinds = (lounge, bedroom, kitchen, bathroom, study)
    for k, d in enumerate(ROOMS):
        f = turned(d, VAN - d) if d @ VAN > -0.9 else turned(d, X)
        r = Room(w, d, f, 1.12, (A, B, C)[k % 3], (C, A, B)[k % 3])
        kinds[k % 5](r, (B, C, A)[k % 3], (C, A, B)[k % 3])
        if k % 5 == 0:                                            # they have not told him yet
            p = W.unit(d * 470 - f * 70 + np.cross(d, f) * 10)
            w.part = "people"
            person(w, p * (rise(p) + 44), W.unit(p - f * 0.3), f, C if k else A, W.BLUE, (0.9, 0.9), 0.95)


def van(w):
    d = VAN
    f = turned(d, X)
    s = np.cross(d, f)
    c = d * (rise(d) + 8)
    for z in (-1, 1):
        for i in range(4):
            for h in range(3):
                w.part = "van"
                w.plate(c + f * (-20 + 74 * i) + s * z * 84 + d * (54 + 60 * h), s, f, (57, 10, 71), B if h != 1 else W.BLUE)
        for i in (0, 3.4):
            for j in range(10):
                o = f * math.cos(math.tau * j / 10) + d * math.sin(math.tau * j / 10)
                w.part = "wheel"
                w.plate(c + f * (0 + 74 * i) + s * z * 95 + d * 24 + o * 24, o, s, (15, 13, 17), A)
        w.part = "door"
        w.plate(c - f * 74 + s * z * 128 + d * 114, W.unit(s * z * 0.4 + f), d, (78, 8, 172), B)
    for i in range(4):
        w.part = "van"
        w.plate(c + f * (-20 + 74 * i) + d * 209, d, f, (170, 10, 71), B)
        w.plate(c + f * (-20 + 74 * i) + d * 26, d, f, (152, 9, 71), W.BLUE)
    w.plate(c + f * 242 + d * 116, f, s, (176, 9, 154), W.BLUE)
    for z in (-1, 1):
        w.part = "cab"
        w.plate(c + f * 292 + s * z * 74 + d * 72, s, f, (92, 10, 84), C)
        w.plate(c + f * 306 + s * z * 71 + d * 142, W.unit(s * z + d * 0.2), f, (42, 6, 58), W.BLUE)
    w.plate(c + f * 337 + d * 64, f, s, (74, 11, 138), C)
    w.plate(c + f * 330 + d * 133, W.unit(f + d * 0.4), s, (62, 7, 134), W.BLUE)
    w.plate(c + f * 290 + d * 172, d, f, (150, 9, 74), C)
    for i in range(5):                                            # and a plank to get things up
        w.part = "ramp"
        w.plate(c - f * (74 + 37 * i) + d * (22 - 7 * i) , W.unit(d - f * 0.15), f, (66, 6, 35), C if i % 2 else W.BLUE)
    for i in range(4):
        w.part = "boxes"
        w.plate(c + f * (190 - 50 * (i // 2)) + s * (40 if i % 2 else -36) + d * 58, d, f, (52, 48, 45), (A, C, B, A)[i])


def piano(w):
    """To me. To you. No, to me."""
    d = W.unit(VAN * 470 - turned(VAN, X) * 330)
    f = turned(d, VAN - d)
    s = np.cross(d, f)
    c = d * (rise(d) + 52)
    w.part = "piano"
    w.plate(c + d * 40 - s * 14, s, f, (92, 25, 128), A)
    w.plate(c + d * 34 + s * 21, d, f, (36, 13, 122), A)
    w.plate(c + d * 45 + s * 21, d, f, (25, 5, 114), W.BLUE)
    w.plate(c + d * 92 - s * 12, d, f, (42, 8, 134), B)
    for x, z in ((-92, 0), (92, 0), (-36, -52), (40, 60)):
        m = c + f * x + s * z - d * 48
        w.part = "people"
        v = -f * (1 if x > 0 else -1) if z == 0 else -s * (1 if z > 0 else -1)
        person(w, m, W.unit(d + v * 0.15), v, C, W.BLUE if z else B, (1.6, 1.6), 1.05)
    w.part = "cat"
    w.plate(c + d * 107 - s * 12, d, f, (17, 21, 36), C)
    w.plate(c + d * 124 - s * 12 + f * 18, d, f, (17, 17, 17), C)
    for z in (-1, 1):
        w.plate(c + d * 137 - s * (12 + 5 * z) + f * 18, f, d, (6, 5, 11), C)
    w.plate(c + d * 113 - s * 12 - f * 31, s, W.unit(d - f * 0.7), (6, 6, 32), C)


def house(w):
    """It has got an echo now."""
    d = HOME
    f = turned(d, VAN - d)
    s = np.cross(d, f)
    c = d * (rise(d) - 4)
    for h in range(2):
        for x in (-1, 0, 1):
            for z in (-1, 1):
                w.part = "wall"
                if not (x == 0 and h == 0 and z == 1):
                    w.plate(c + s * x * 78 + f * z * 74 + d * (48 + 88 * h), f, s, (84, 11, 75), B if x else W.BLUE)
                if x:
                    w.part = "window"
                    w.plate(c + s * x * 78 + f * z * 82 + d * (54 + 88 * h), f, s, (38, 6, 36), A)
        for z in (-1, 1):
            for y in (-1, 1):
                w.part = "wall"
                w.plate(c + s * z * 118 + f * y * 36 + d * (48 + 88 * h), s, f, (84, 11, 68), B)
    for z in (-1, 1):
        for x in (-1, 0, 1):
            w.part = "tiles"
            w.plate(c + f * z * 41 + s * x * 84 + d * 221, W.unit(d + f * z * 0.85), s, (116, 10, 82), C)
    w.part = "chimney"
    w.plate(c + s * 84 + d * 304, f, d, (34, 34, 76), A)
    m = W.unit(HOME * 470 + f * 150 + s * 60)
    w.part = "people"
    person(w, m * (rise(m) + 4), m, turned(m, HOME - m), A, C, (0.4, 0.4), 1.05)
    person(w, m * (rise(m) + 4) + s * 48, m, turned(m, HOME - m), W.BLUE, B, (0.4, 1.1), 1.0)


def rest(w):
    k = 0
    for i, d in enumerate(W.fibonacci(170)):
        if max(float(d @ r) for r in ROOMS) > 0.90 or d @ HOME > 0.88 or d @ VAN > 0.76:
            continue
        k += 1
        f = turned(d, VAN - d)
        if k % 3 == 0:
            w.sow(d * (rise(d) + 8), d, (W.BED, W.CLIMB, W.LEDGE)[k // 3 % 3])
        elif k % 3 == 1:
            for h in range(1 + k % 4):
                w.part = "boxes"
                v = W.unit(f + np.cross(d, f) * 0.3 * math.sin(3 * h + k))
                w.plate(d * (rise(d) + 27 + 40 * h), d, v, (42 - 3 * h, 38, 42 - 3 * h), (C, B, A)[(k + h) % 3])
        else:
            w.part = "people"
            person(w, d * (rise(d) + 4), W.unit(d - f * 0.1), f, (B, C, W.BLUE)[k % 3], (A, W.BLUE, C)[k % 3], (1.4, 1.4), 1.0)
            w.part = "boxes"
            w.plate(d * (rise(d) + 62) + f * 42, d, f, (38, 31, 34), (A, B, C)[k // 3 % 3])


def lawn(w):
    def paint(d, i, h):
        return ("lawn", (A if i % 3 else B) if h % 2 else W.BLUE, False, 0)
    ground(w, rise, 30, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    rooms(w)
    van(w)
    piano(w)
    house(w)
    rest(w)
    lawn(w)
    core(w)
    air.fill(w, "chair", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="parcel")
    land.first(w, "people", "cat", "duck", "lamp", "books", "piano", "telly", "table", "chair", "bed", "sofa", "bath", "loo", "mirror", "cooker", "fridge", "shelves", "wardrobe", "boxes", "rug", "ramp", "door", "wheel", "cab", "van", "window", "wall", "tiles", "chimney", "lawn", "core")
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
    "whole": look(Z * 900 - X * 560 + Y * 520, Z * 380, 104, Z),
    "van": look(VAN * 700 - X * 420 + Y * 160, VAN * 590, 102, Z),
    "room": look(ROOMS[0] * 720 - turned(ROOMS[0], VAN - ROOMS[0]) * 60 + np.cross(ROOMS[0], VAN) * 230, ROOMS[0] * 500, 102, ROOMS[0]),
    "house": look(HOME * 740 + Z * 420 - Y * 160, HOME * 590, 102, HOME),
    "bath": look(ROOMS[3] * 740 + X * 190, ROOMS[3] * 500, 102, ROOMS[3]),
    "far": look(-Z * 760 - X * 480 + Y * 560, Z * 0, 108, Y),
}
PARTS = {"nucleus": "Village", "membrane": "Dandelions", "cytoplasm": ("Boxingmatch", "even"), "sky": "Sayinggrace"}
FLORA = [
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Space", 4), ("Alucita", "Mass", 4), ("Ichneumon", "Time", 4), ("Duskbat", "Charge", 4), ("Opabinia", "Space", 4))]
HIVES = []
