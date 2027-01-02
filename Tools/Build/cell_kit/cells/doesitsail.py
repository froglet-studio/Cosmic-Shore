"""Three tall towers standing side by side with one very long ship on top of all of them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "doesitsail"
SEED = 4546
NAME = "It Is Not Going Anywhere, It Is a Bar"
DESCRIPTION = "Three hotels sixty floors high that share a roof, and the roof is a ship as long as they are wide, with palm trees, a restaurant and a swimming pool along the whole of one side with no edge to it. Fly along the water and off the end."
ORIGIN = {
    "maker": "a man who had seen a pack of cards leaning on another one",
    "today": "three towers and a very big crane",
    "needs": "an anchor, in case",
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
    return table(d, 440, 0.95)


TOP_ = 432.0


def towers(w):
    for k, z0 in enumerate((-215, 0, 215)):
        for h in range(12):
            y = 22 + 34 * h
            t = h / 11
            lean = 62 * (1 - t) ** 1.7
            for g in (-1, 1):                                     # each one is two, and they lean on one another
                x = g * (18 + (lean if g > 0 else 0.35 * lean))
                w.part = "floor"
                for e in (-1, 1):
                    w.plate(G(x, y, z0 + 34 * e), UP, S, (31, 7, 62), W.BLUE)
                w.part = "glass"
                for i in range(4):
                    z = z0 - 51 + 34 * i
                    if (i + 2 * h + k) % 9 == 0:
                        continue
                    w.plate(G(x + 14 * g, y + 17, z), W.unit(F * g + UP * 0.12), UP, (31, 6, 24), (A, A, C, A, W.BLUE)[(i * 3 + h * 2 + k) % 5])
        w.part = "end"
        for h in range(6):
            t = h / 5
            lean = 62 * (1 - t) ** 1.7
            for e in (-1, 1):
                w.plate(G(0.32 * lean, 42 + 68 * h, z0 + 71 * e), S, UP, (30 + lean * 0.6, 7, 63), B)
        w.part = "atrium"
        for i in range(5):
            w.plate(G(40, 20 + 7 * i, z0 - 40 + 20 * i), UP, F, (13, 6, 40), C)


def half(z):
    """how wide it is there; it is longer than what it stands on"""
    t = (z + 20) / 400.0
    return 66 * max(0.0, 1 - abs(t) ** 3.2) ** 0.6


def ship(w):
    for i in range(24):
        z = -402 + 33.6 * (i + 0.5)
        b = half(z)
        if b < 12:
            continue
        w.part = "deck"
        w.plate(G(b * 0.42, TOP_ + 40, z), UP, S, (b * 1.02, 8, 31), W.BLUE if i % 2 else C)
        w.part = "hull"
        for g in (-1, 1):
            v = W.unit(F * g - UP * 0.45)
            w.plate(G(g * (b + 1), TOP_ + 26, z), v, S, (34, 9, 32), C)
            w.plate(G(g * b * 0.62, TOP_ + 7, z), W.unit(F * g * 0.4 - UP), S, (b * 0.68, 9, 32), B)
        w.part = "pool"                                           # no edge to it at all, that is what you are paying for
        w.plate(G(-b * 0.62, TOP_ + 44, z), UP, S, (b * 0.62, 7, 32), A)
    w.part = "palm"
    for i in range(11):
        z = -330 + 60 * i
        c = G(half(z) * 0.62, TOP_ + 44, z)
        for h in range(3):
            w.plate(c + UP * (11 + 20 * h) + S * 2 * h, F, UP, (8, 8, 19), B)
        for j in range(7):
            a = math.tau * j / 7
            v = F * math.cos(a) + S * math.sin(a)
            w.plate(c + UP * 71 + v * 18 + S * 6, W.unit(UP + v * 0.45), W.unit(v - UP * 0.4), (10, 5, 30), A if j % 3 else B)
    w.part = "bar"
    c = G(20, TOP_ + 44, -374 + 20)
    hoop(w, G(6, TOP_ + 60, 250 + 22), UP, F, 30, 9, 31, 7, (C, W.BLUE))
    hoop(w, G(6, TOP_ + 86, 250 + 22), UP, F, 24, 7, 25, 7, (B,), tilt=0.9)
    n = 0
    for i in range(15):
        z = -330 + 44 * i
        n += 1
        w.part = "bed"
        if abs(z - 272) > 50:
            w.plate(G(4, TOP_ + 49, z + 12), W.unit(UP + S * 0.25), F, (15, 6, 34), W.BLUE if i % 2 else C)
        w.part = "head"
        if i % 2:
            w.plate(G(-half(z) * 0.62, TOP_ + 54, z), UP, F, (10, 10, 10), C)
        else:
            person(w, G(26, TOP_ + 44, z - 14), UP, W.unit(-F + S * math.sin(i)), (B, A, C)[i % 3], W.BLUE, (0.5, 1.7), 0.36)


def bay(w):
    w.part = "petal"                                              # and a flower, because there was room
    c = G(300, 6, -120)
    for i in range(9):
        a = math.tau * i / 9
        v = F * math.cos(a) + S * math.sin(a)
        for h in range(4):
            q = 0.35 * h
            w.plate(c + v * (24 + 26 * h) + UP * (22 + 26 * h * (0.6 + 0.12 * h)), W.unit(UP - v * (0.6 + 0.25 * h)), W.unit(v + UP * (0.6 + 0.25 * h)), (22 - 2 * h, 7, 31), W.BLUE if h % 2 else B)
    w.part = "trunk"
    for i in range(7):                                            # those are not trees either
        x, z = -250 + 34 * (i % 3), -210 + 74 * i
        c = G(x, 6, z)
        for h in range(3):
            hoop(w, c + UP * (18 + 38 * h), UP, F, 13 + 3 * h * h, 6, 36, 6, (B, C), off=0.2 * h, tilt=-0.15 * h)
        for j in range(10):
            a = math.tau * j / 10
            v = F * math.cos(a) + S * math.sin(a)
            w.plate(c + UP * 140 + v * 38, W.unit(UP - v * 0.5), W.unit(v + UP * 0.5), (13, 6, 42), B if j % 2 else C)
    w.part = "boat"
    for i in range(16):
        d = W.unit(UP * (0.3 - 0.09 * (i % 5)) + F * math.cos(0.42 * i) + S * math.sin(0.42 * i))
        f = turned(d, UP * 0.2 + S)
        s = np.cross(d, f)
        c = d * (rise(d) + 14)
        for j in range(4):
            for e in (-1, 1):
                w.plate(c + f * 32 * (j - 1.5) + s * e * (18 - 5 * abs(j - 1.5)), W.unit(s * e + d * 0.6), f, (28, 8, 31), C if i % 2 else B)
        w.plate(c + d * 28 - f * 32, d, f, (24, 28, 26), W.BLUE)
        for m in range(3):
            w.plate(c + d * 23 + f * (0 + 21 * m), d, s, (18, 17, 23), (A, C, B)[(m + i) % 3])

    def clear(d, x, z):
        return d @ UP > 0.56 or d @ F > -0.1

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        high = 2 + k % 4
        w.part = "block"
        for h in range(high):
            w.plate(d * (rise(d) + 28 + 46 * h), f, d, (50, 50, 43), ((B, W.BLUE), (C, W.BLUE), (A, W.BLUE))[k % 3][h % 2])
    spread(w, 210, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.72:
            return ("garden", A if (i + h) % 3 else W.BLUE, (i + h) % 3 == 0, 0)
        if d @ F > -0.12:
            return ("water", B if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("streets", C if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(3 * lat)) > 0.8 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ship(w)
    towers(w)
    bay(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="barrel")
    land.first(w, "head", "hat", "arm", "man", "bed", "bar", "palm", "pool", "deck", "hull", "glass", "end", "atrium", "floor", "petal", "trunk", "boat", "block", "garden", "water", "streets", "core", "core")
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
    "whole": look(F * 820 + S * 300 + UP * 1080, UP * 780, 104, UP),
    "pool": look(G(-70, TOP_ + 92, -420), G(-20, TOP_ + 40, 60), 104, UP),
    "under": look(G(230, 60, -120), G(-10, TOP_, 40), 108, UP),
    "between": look(G(150, 190, 108), G(-160, 230, 108), 106, UP),
    "bay": look(G(360, 130, -330), G(0, 260, 20), 104, UP),
    "far": look(-F * 640 - S * 560 + UP * 1000, UP * 700, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "CityLights", "cytoplasm": ("Puddle", "even"), "sky": "Topfloor"}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Remora", "Mass", 4), ("Puffer", "Space", 4), ("Guitarfish", "Time", 4), ("Fregata", "Charge", 4), ("Pagurus", "Mass", 4))]
HIVES = []
