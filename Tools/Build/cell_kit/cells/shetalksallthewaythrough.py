"""A film shown on the side of a church on a summer night, with everybody sitting on a chair from their own kitchen.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shetalksallthewaythrough"
SEED = 4522
NAME = "She Talks All the Way Through It"
DESCRIPTION = "A film being shown on a sheet hung on the front of a church in the square, on a hot night, with the whole town sitting on chairs that they have carried from home, more people watching from the windows, and a dog walking through the beam."
ORIGIN = {
    "maker": "nobody can sleep in this heat",
    "today": "a bed sheet, a church and a man with a machine",
    "needs": "chairs, bring your own",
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
    return table(d, 470, 1.0)


FACE = ("................", ".....BBBBBB.....", "....BBBBBBBB....", "...BBBCCCCBBB...", "...BBCCCCCCBB...", "...BCCCCCCCCB...", "...CAACCCCAAC...", "...CCCCCCCCCC...", "....CCCCCCCC....", ".....CAAAAC.....", ".....CCCCCC.....", "......CCCC......", "....BBBCCBBB....", "..BBBBBBBBBBBB..")


def church(w):
    xx = -380.0
    w.part = "screen"                                             # she is thirty feet high and she is about to cry
    for i in range(16):
        for h, row in enumerate(FACE):
            c = {".": W.BLUE, "A": A, "B": B, "C": C}[row[i]]
            w.plate(G(xx + 14, 402 - 21.5 * h, -160 + 21.3 * i), F, UP, (20.4, 6, 20.6), c)
    w.part = "church"
    for g in (-1, 1):
        for h in range(4):
            w.plate(G(xx - 6, 44 + 86 * h, 214 * g), F, UP, (76, 14, 83), C)
        for h in range(5):                                        # two towers
            w.plate(G(xx - 60, 44 + 86 * h, 176 * g), S, UP, (92, 12, 83), C)
            w.plate(G(xx - 60, 44 + 86 * h, 254 * g), S, UP, (92, 12, 83), C)
        w.plate(G(xx - 6, 44 + 86 * 4, 214 * g), F, UP, (76, 14, 83), W.BLUE)
        for m in range(4):
            hoop(w, G(xx - 60, 448 + 25 * m, 214 * g), UP, F, 48 - 12 * m, 8 - m, 27, 8, (B,), tilt=0.38)
    for i in range(4):                                            # and a front like a hat between them
        w.plate(G(xx - 10, 430 + 26 * i, 0), F, S, (24, 13, 320 - 86 * i), C if i % 2 == 0 else W.BLUE)
    for h in range(2):
        w.plate(G(xx - 6, 20 + 38 * h, 0), F, S, (36, 14, 336), C)


def film(w):
    w.part = "beam"                                               # there is a dog in it
    a = G(424, 150, 0)
    for i in range(4):
        for g in (-1, 1):
            for e in (-1, 1):
                b = G(-352, 262 + 142 * e, 160 * g)
                p, q = a + (b - a) * (0.12 + 0.2 * i), a + (b - a) * (0.24 + 0.2 * i)
                stick(w, p, q, 6, 6, W.BLUE)
    w.part = "machine"
    for e in (-1, 1):
        w.plate(G(438, 70, 24 * e), S, UP, (12, 8, 124), C)
    w.plate(G(436, 150, 0), UP, F, (40, 44, 62), B)
    for e in (-1, 1):
        hoop(w, G(436 + 30 * e, 206, 0), S, UP, 26, 10, 9, 8, (C, W.BLUE))
    person(w, G(480, 4, 34), UP, -F, W.BLUE, C, (1.3, 0.6), 1.2)


def town(w):
    n = 0
    for i in range(9):                                            # everybody has brought the wrong size of chair
        for h in range(11):
            n += 1
            x = -250 + 66 * i + 9 * math.sin(3 * n)
            z = -240 + 48 * h + 7 * math.sin(5 * n)
            if abs(z) < 16 and i % 2:
                continue
            k = 1.15 if n % 17 == 0 else 0.84 + 0.08 * (n % 3)
            c = G(x, 4, z)
            hue = (B, A, B, C, A)[(n * 3) % 5]
            v = W.unit(-F + S * 0.0012 * -z)
            s = np.cross(UP, v)
            w.part = "chair"
            hc = C if hue != C else W.BLUE
            w.plate(c + UP * 25 * k, UP, v, (28 * k, 6 * k, 28 * k), hc)
            w.plate(c + (UP * 52 - v * 16) * k, v, UP, (27 * k, 5 * k, 44 * k), hc)
            for e in (-1, 1):
                w.plate(c + (UP * 11 + s * 11 * e) * k, s, UP, (22 * k, 4 * k, 20 * k), hc)
            w.part = "neighbour"
            w.plate(c + UP * 49 * k, v, UP, (24 * k, 16 * k, 38 * k), hue)
            w.plate(c + (UP * 34 + v * 17) * k, UP, v, (24 * k, 11 * k, 24 * k), hue)
            to = W.unit(v + s * (1.6 if n % 17 == 0 else 0))
            w.plate(c + UP * 79 * k, to, UP, (17 * k, 17 * k, 19 * k), W.BLUE)
            w.plate(c + (UP * 92 - v * 4) * k, UP, v, (20 * k, 8 * k, 20 * k), B if hue != B else C)
    w.part = "dog"
    c = G(-120, 4, 0)
    w.plate(c + UP * 30, UP, S, (18, 18, 46), C)
    w.plate(c + UP * 46 + S * 29, UP, S, (16, 15, 24), C)
    w.plate(c + UP * 48 - S * 32, F, W.unit(UP - S * 0.5), (7, 7, 30), C)
    for e in (-1, 1):
        for g in (-1, 1):
            w.plate(c + UP * 10 + S * 16 * e + F * 6 * g, F, UP, (6, 6, 20), C)
    for g in (-1, 1):                                             # the houses round the square, with people in the windows
        for i in range(7):
            x = -262 + 106 * i
            hue = (B, C, A, B, A, C, B)[(i + (g > 0) * 3) % 7]
            hi = 3 + (i * 3 + g) % 2
            c = G(x, 0, 326 * g)
            v = -S * g
            w.part = "watcher"
            for h in range(1, hi):
                for e in (-1, 1):
                    q = c + v * 8 + UP * (20 + 76 * h) + F * 24 * e
                    if (i + h + e) % 3:
                        w.plate(q + v * 4, v, UP, (15, 13, 22), (C, B, A)[(i + h) % 3] if (C, B, A)[(i + h) % 3] != hue else W.BLUE)
                        w.plate(q + v * 5 + UP * 20, v, UP, (12, 12, 13), W.BLUE)
            w.part = "window"
            for h in range(1, hi):
                for e in (-1, 1):
                    w.plate(c + v * 6 + UP * (32 + 76 * h) + F * 24 * e, v, UP, (28, 5, 52), W.BLUE)
            w.part = "house"
            for h in range(hi):
                w.plate(c + UP * (38 + 76 * h), v, F, (74, 9, 102), hue)
            w.plate(c + v * 6 + UP * 30, v, UP, (30, 5, 56), C if hue != C else B)
            w.part = "roof"
            w.plate(c - v * 20 + UP * (76 * hi + 14), W.unit(UP + v * 0.55), F, (60, 9, 104), C if hue != C else B)


def country(w):
    def clear(d, x, z):
        return d @ UP > 0.36

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (rise(d) + 4)
        if k % 3 == 0:
            home(w, d, f, (C, W.BLUE)[k // 3 % 2], B, 1.4, 1 + k % 2, A)
            return
        w.part = "cypress"
        for m in range(5):
            hoop(w, c + d * (22 + 29 * m), d, f, (20, 25, 22, 15, 8)[m], (7, 8, 7, 6, 4)[m], 30, 8, (A, A, W.BLUE), tilt=0.1 * m)
    spread(w, 104, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("square", W.BLUE if (i + h) % 3 else A, False, 0)
        return ("vines", (C if d @ F > 0.1 else A if d @ S > 0 else B) if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(6 * q) > -0.2 else (C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    film(w)
    town(w)
    church(w)
    country(w)
    core(w)
    air.fill(w, "chair", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="lamp")
    land.first(w, "dog", "watcher", "hat", "arm", "man", "machine", "beam", "neighbour", "chair", "screen", "window", "house", "roof", "church", "wall", "cypress", "square", "vines", "core", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 1130, UP * 690, 104, UP),
    "film": look(G(240, 230, 60), G(-380, 230, 0), 104, UP),
    "faces": look(G(-330, 190, 60), G(120, 60, -20), 108, UP),
    "machine": look(G(330, 230, 110), G(450, 120, 0), 104, UP),
    "front": look(G(-150, 130, -24), G(-380, 260, 0), 112, UP),
    "far": look(F * 820 - S * 460 + UP * 960, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "CityLights", "cytoplasm": ("Midnight", "even"), "sky": "Lunchbreak"}
FLORA = [
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmeleon", "Time", 4), ("Upupa", "Charge", 4), ("Basilisk", "Space", 4), ("Ostrich", "Mass", 2), ("Gazelle", "Space", 4))]
HIVES = []
