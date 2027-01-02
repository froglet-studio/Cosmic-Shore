"""A spider made of wood and steel, as big as a town hall, walking down the high street.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "turnleftatthebank"
SEED = 4548
NAME = "It Has Only Come for a Look Round"
DESCRIPTION = "A machine shaped like a spider with eight jointed legs that stretch over the tops of the buses, twelve drivers sitting in its body with levers, a crane holding up its back, and a whole city out to see it. Fly under it, between the legs."
ORIGIN = {
    "maker": "some people who used to make theatre",
    "today": "forty tons of wood and twelve drivers",
    "needs": "wide streets, and for somebody to move that car",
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


def rise(d):
    return table(d, 460, 0.95)


def bone(w, a, b, wide, hue, part, n=2):
    w.part = part
    v = W.unit(b - a)
    g = np.linalg.norm(b - a)
    s = W.unit(np.cross(v, UP + F * 0.01))
    o = np.cross(s, v)
    for i in range(n):
        q = wide * (1 - 0.22 * i)
        c = a + v * g * (i + 0.5) / n
        for e in (-1, 1):
            w.plate(c + s * q * 0.42 * e, s, v, (q, 6, g / n * 0.93), hue)
        w.plate(c + o * q * 0.52, o, v, (q * 0.66, 6, g / n * 0.93), W.BLUE)


def spider(w):
    c = G(-20, 236, 0)
    w.part = "abdomen"
    m = c - F * 112 + UP * 26
    for j in range(8):
        q = -1.25 + 2.5 * (j + 0.5) / 8
        n = max(6, int(17 * math.cos(q)))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            v = W.unit((UP * math.cos(a) + S * math.sin(a)) * math.cos(q) + F * math.sin(q))
            p = m + F * 108 * (v @ F) + UP * 74 * (v @ UP) + S * 82 * (v @ S)
            nn = W.unit(F * (v @ F) / 108 + UP * (v @ UP) / 74 + S * (v @ S) / 82)
            w.plate(p, nn, W.unit(np.cross(nn, np.cross(F, nn) + S * 0.01)), (math.tau * 78 * math.cos(q) / n * 0.9, 9, 33), B if (i + j) % 4 else W.BLUE)
    w.part = "thorax"
    for i in range(5):
        for g in (-1, 1):
            w.plate(c + F * (12 + 27 * i) + S * (52 - 4 * abs(i - 2)) * g, W.unit(S * g + UP * 0.3), F, (42, 10, 25), C if i % 2 else B)
        w.plate(c + F * (12 + 27 * i) - UP * 24, UP, S, (25, 9, 84), W.BLUE)
    for i in range(12):                                           # twelve drivers, one of them is for the eyes
        x, z = 14 + 21 * (i % 6), -24 if i < 6 else 24
        person(w, c + F * x + S * z - UP * 18, UP, W.unit(F * 0.6 + S * (-1 if z < 0 else 1)), (A, C)[i % 2], W.BLUE, (1.4, 1.6), 0.5)
    w.part = "face"
    h = c + F * 158
    for i in range(9):
        a = math.tau * i / 9
        v = UP * math.cos(a) + S * math.sin(a)
        w.plate(h + v * 38, W.unit(v + F * 0.4), F, (25, 9, 47), B)
        if i in (0, 1, 8, 7, 2):
            w.plate(h + F * 29 + v * 24, F, v, (14, 9, 14), A)
    for e in (-1, 1):                                             # it squirts water, everybody was warned
        w.plate(h + F * 28 - UP * 34 + S * 14 * e, S, W.unit(F * 0.4 - UP), (15, 10, 42), C)
    k = 0
    for e in (-1, 1):
        for i, (x0, x1, y1) in enumerate(((126, 330, 14), (92, 170, 60), (56, -80, 20), (22, -300, 14))):
            k += 1
            a = c + F * x0 + S * 58 * e - UP * 4
            q = 1.0 if (i + (e > 0)) % 2 else 0.86
            foot = G(x1 * q, y1 if (i + (e > 0)) % 2 else 8, e * (268 if i in (1, 2) else 226))
            knee = a + (foot - a) * 0.42 + UP * ((372 if i in (0, 3) else 348) - (a + (foot - a) * 0.42 - G(0, 0, 0)) @ UP)
            shin = knee + (foot - knee) * 0.55 + S * 22 * e + UP * 24
            bone(w, a, knee, 27, C, "thigh", 3)
            bone(w, knee, shin, 21, B if i % 2 else C, "shin", 2)
            bone(w, shin, foot, 14, C, "foot", 2)
            w.part = "joint"
            for p in (knee, shin):
                hoop(w, p, S, UP, 15, 6, 34, 7, (W.BLUE, A))
    w.part = "crane"                                              # do not look at this bit
    for i in range(9):
        w.plate(G(-190, 26 + 48 * i, 0), F, UP, (21, 21, 45), W.BLUE if i % 2 else A)
    for i in range(6):
        w.plate(G(-172 + 29 * i, 446 - 9 * i, 0), UP, F, (17, 17, 27), A)
    for e in (-1, 1):
        stick(w, G(-40, 398, 0), c - F * 60 * e + UP * 96, 5, 5, W.BLUE)
    w.plate(G(-190, 16, 0), UP, F, (88, 24, 124), A)


def street(w):
    n = 0
    for e in (-1, 1):
        for i in range(8):
            x = -395 + 113 * i
            z = 344 * e
            high = 4 + (3 * i + (e > 0)) % 3
            hue = (C, W.BLUE, B, A)[(i + 2 * (e > 0)) % 4]
            w.part = "window"
            for h in range(high):
                for g in (-1, 0, 1):
                    w.plate(G(x + 33 * g, 34 + 50 * h, z - 6 * e), S, UP, (20, 5, 32), A if hue is not A else C)
            w.part = "front"
            for h in range(high):
                for g in (-1, 1):
                    w.plate(G(x + 27 * g, 28 + 50 * h, z + 4 * e), S, F, (47, 9, 51), hue)
            w.part = "roof"
            w.plate(G(x, 22 + 50 * high, z + 26 * e), W.unit(UP - S * 0.8 * e), F, (66, 8, 110), B if hue is not B else W.BLUE)
        for i in range(34):
            x = -420 + 25.5 * i
            for m in range(2):
                n += 1
                if (5 * n) % 7 < 2:
                    continue
                person(w, G(x + 9 * m, 5, (306 - 27 * m) * e), UP, W.unit(-S * e + F * 0.2 * math.sin(n)), (A, C, B)[(n + m) % 3], (W.BLUE, B, C)[n % 3], (2.6, 0.3) if n % 5 == 0 else (0.4, 0.4), 0.56 if n % 4 else 0.38)
    w.part = "bus"
    for x, z, hue in ((60, -110, C), (-330, 120, A)):
        for h in range(2):
            for i in range(3):
                w.plate(G(x + 42 * (i - 1), 32 + 34 * h, z), UP, F, (46, 31, 40), hue if h == 0 or i % 2 == 0 else W.BLUE)
    w.plate(G(330, 22, 60), UP, F, (38, 20, 70), B)               # that car
    w.plate(G(326, 38, 60), UP, F, (32, 12, 36), W.BLUE)


def city(w):
    def clear(d, x, z):
        return d @ UP > 0.52

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (C, B, W.BLUE, A)[k % 4], (B, C, B, C)[k % 4], 1.4, 1 + k % 3, W.BLUE if k % 4 == 3 else A)
    spread(w, 128, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("road", W.BLUE if (i + h) % 3 else A, False, 0)
        return ("streets", (B if d @ F > 0 else C) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(4 * q + 0.4)) < 0.24 or abs(math.sin(4 * lat)) < 0.2 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    spider(w)
    street(w)
    city(w)
    core(w)
    air.fill(w, "brolly", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "hat", "arm", "man", "face", "joint", "thigh", "shin", "foot", "thorax", "abdomen", "crane", "bus", "window", "front", "house", "roof", "wall", "road", "streets", "core", "core")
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
    "whole": look(F * 740 + S * 380 + UP * 1080, UP * 640, 104, UP),
    "face": look(G(420, 120, -70), G(20, 230, 0), 104, UP),
    "under": look(G(210, 50, 90), G(-80, 200, -30), 110, UP),
    "street": look(G(-430, 180, -170), G(80, 200, 30), 104, UP),
    "top": look(G(-260, 540, 230), G(30, 180, 0), 102, UP),
    "far": look(-F * 640 - S * 560 + UP * 960, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Stilldrawingit", "cytoplasm": ("Drop", "streams"), "sky": "Verypatient"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapirus", "Charge", 2), ("Dachshund", "Time", 4), ("Earwig", "Mass", 4), ("Starling", "Space", 5), ("Dryocopus", "Mass", 4))]
HIVES = []
