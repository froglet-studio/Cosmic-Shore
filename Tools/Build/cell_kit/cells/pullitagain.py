"""A statue with a sheet over it, a brass band, and the sheet will not come off.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "pullitagain"
SEED = 4537
NAME = "Pull It Again"
DESCRIPTION = "The unveiling of a very large statue in a town square, with a sheet still caught on its ear, the band on its third time through, and eight people on the end of one rope. Fly up under the sheet and see who it is."
ORIGIN = {
    "maker": "a committee, and a sculptor who has gone home",
    "today": "one sheet, one rope and a brass band",
    "needs": "a ladder, but nobody will ask",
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
    return table(d, 460, 1.0)


def statue(w):
    w.part = "plinth"
    for h in range(4):
        q = 88 - 9 * h
        for i in range(4):
            v = (F, S, -F, -S)[i]
            for e in (-1, 1):
                w.plate(G(0, 20 + 28 * h, 0) + v * q + np.cross(UP, v) * q * 0.5 * e, v, UP, (q * 0.94, 11, 26), W.BLUE if h % 2 else B)
    w.plate(G(0, 126, 0), UP, F, (128, 11, 128), W.BLUE)
    big = Bigger(w, G(0, 132, 0), 3.0)                            # whoever it is, he is pointing at the bus station
    person(big, G(0, 132, 0), UP, F, C, C, (0.35, 1.62), 1.0)
    w.part = "coat"
    for i in range(12):
        a = math.tau * i / 12
        v = F * math.cos(a) + S * math.sin(a)
        if v @ F > 0.8:
            continue
        for h in range(3):
            w.plate(G(0, 192 + 42 * h, 0) + v * (76 - 9 * h), W.unit(v + UP * 0.2), UP, (34, 7, 39), C)


def sheet(w):
    w.part = "sheet"                                              # it is caught on his ear
    for j in range(11):
        for i in range(26):
            a = math.tau * i / 26
            v = F * math.cos(a) + S * math.sin(a)
            low = 0.5 + 0.5 * math.cos(a - 0.9)                   # it has come up a good way on one side
            if j > 10 - 6.0 * low:
                continue
            t = j / 10
            r = 44 + 92 * t ** 0.62 + 9 * math.sin(6 * a) * t
            y = 456 - 300 * t ** 1.25
            n = W.unit(v + UP * (1.3 - 1.2 * t))
            w.plate(G(0, y, 0) + v * r, n, W.unit(np.cross(np.cross(UP, v), n)), (math.tau * r / 26 * 0.92, 6, 31), A if i % 4 else W.BLUE)
    for i in range(7):
        a = math.tau * i / 7
        w.plate(G(0, 466, 0) + (F * math.cos(a) + S * math.sin(a)) * 22, UP, F * math.cos(a) + S * math.sin(a), (17, 6, 25), A)
    w.part = "rope"
    a, b = G(118, 330, 64), G(330, 58, 120)
    for i in range(12):
        t = (i + 0.5) / 12
        w.plate(a + (b - a) * t - UP * 26 * math.sin(math.pi * t), S, W.unit(b - a), (7, 7, 26), W.BLUE)
    v = W.unit((b - a) - UP * ((b - a) @ UP))
    for i in range(8):                                            # and pull
        p = G(262, 0, 97) + v * (0 + 26 * i)
        if i < 8:
            person(w, p + UP * 6 + np.cross(UP, v) * 14 * (1 if i % 2 else -1), W.unit(UP + v * 0.5), -v, (B, C, A)[i % 3], W.BLUE, (1.6, 1.6), 0.92)


def band(w):
    k = 0
    for m in range(3):
        for i in range(6 + m):
            a = -1.25 + 0.17 * i - 0.03 * m
            r = 226 + 58 * m
            v = F * math.cos(a) + S * math.sin(a)
            k += 1
            p = G(0, 6, 0) + v * r
            person(w, p, UP, W.unit(v), B, C, (1.5, 1.8), 0.9)
            w.part = "horn"
            q = W.unit(v + UP * 0.35)
            if k % 3 == 0:
                hoop(w, p + v * 34 + UP * 50, v, UP, 22, 9, 16, 7, (C, W.BLUE))
            else:
                for j in range(3):
                    hoop(w, p + UP * 64 + q * (30 + 13 * j), q, UP, 6 + 5 * j, 7, 12, 6, (C,))
    w.part = "stand"
    person(w, G(170, 26, -330), UP, -F, W.BLUE, B, (2.4, 2.4), 1.0)
    w.plate(G(170, 16, -330), UP, F, (46, 20, 46), B)
    n = 0
    for m in range(5):                                            # a crowd, being very good about it
        for i in range(24 + 3 * m):
            a = 0.86 + 4.0 * (i + 0.5) / (24 + 3 * m)
            r = 244 + 42 * m
            n += 1
            if (7 * n) % 5 == 0:
                continue
            v = F * math.cos(a) + S * math.sin(a)
            person(w, G(0, 5, 0) + v * r, UP, -v, (A, C, B)[(n + m) % 3], (W.BLUE, B, C)[n % 3], (0.3, 2.2) if n % 6 == 0 else (0.3, 0.3), 0.8)


def square(w):
    for i in range(20):                                           # the bank, the hotel, and the other bank
        a = math.tau * (i + 0.5) / 20
        v = F * math.cos(a) + S * math.sin(a)
        s = np.cross(UP, v)
        c = UP * (BASE - 6) + v * 500
        high = 3 + i % 2
        hue = (C, B, W.BLUE)[i % 3]
        w.part = "window"
        for h in range(high):
            for e in (-1, 1):
                w.plate(c - v * 7 + UP * (42 + 56 * h) + s * 32 * e, v, UP, (25, 6, 36), A)
        w.part = "front"
        for h in range(high):
            w.plate(c + UP * (30 + 56 * h), v, s, (53, 9, 134), hue)
        w.part = "cornice"
        w.plate(c + UP * (24 + 56 * high) - v * 5, W.unit(UP * 0.7 - v), s, (30, 9, 138), W.BLUE if hue is not W.BLUE else C)

    def clear(d, x, z):
        return d @ UP > 0.44

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (C, B, W.BLUE)[k % 3], (B, C, C)[k % 3], 1.4, 1 + k % 3, A)
    spread(w, 104, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.70:
            return ("cobble", B if (i + h) % 3 else W.BLUE, False, 0)
        return ("streets", (A if d @ F > 0 else C) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if (int(6 * q / math.pi) + int(4 * lat + 8)) % 4 == 0 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    statue(w)
    sheet(w)
    band(w)
    square(w)
    core(w)
    air.fill(w, "trumpet", "flags", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="drum")
    land.first(w, "horn", "rope", "hat", "arm", "man", "coat", "plinth", "sheet", "stand", "window", "cornice", "front", "house", "roof", "wall", "cobble", "streets", "core", "core")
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
    "whole": look(F * 720 + S * 420 + UP * 1080, UP * 640, 104, UP),
    "pull": look(G(300, 180, 20), G(10, 270, 20), 104, UP),
    "under": look(G(130, 130, 100), G(0, 400, 0), 108, UP),
    "band": look(G(250, 170, -240), G(0, 220, 0), 104, UP),
    "above": look(G(-250, 560, -160), G(60, 60, 40), 100, UP),
    "far": look(-F * 760 + S * 460 + UP * 960, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Itiscoming", "cytoplasm": ("Parade", "layers"), "sky": "Veryloud"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Flytrap", "element": "Mass", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Mass", 4), ("Lyrebird", "Time", 4), ("Theraphosa", "Space", 4), ("Velociraptor", "Charge", 2), ("Tiger", "Time", 2))]
HIVES = []
