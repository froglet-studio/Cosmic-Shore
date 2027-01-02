"""A street organ as big as a house, with a horse to pull it and a hundred little people on the front.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itneedsahorse"
SEED = 4539
NAME = "Drop It in the Hat"
DESCRIPTION = "A fairground street organ painted all over, pulled up in a cobbled square, with pipes and drums, wooden ladies who hit bells, folded books of holes going in at one end, and a man turning a wheel. Fly in behind the pipes with the cards."
ORIGIN = {
    "maker": "a family who all paint",
    "today": "eighty nine pipes and forty metres of folded card",
    "needs": "somebody to turn the wheel at the same speed",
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


BACK = -190.0


def pipes(w):
    w.part = "pipe"
    for g in (-1, 1):                                             # the tall ones at the outside
        for i in range(11):
            z = g * (92 + 17 * i)
            high = 96 + 13 * i
            q = 7.6 + 0.12 * i
            for h in range(4):
                for j in range(6):
                    a = math.tau * j / 6
                    if math.cos(a) < -0.6:
                        continue
                    v = F * math.cos(a) + S * math.sin(a)
                    w.plate(G(BACK + 52, 128 + high * (h + 0.5) / 4, z) + v * q, v, UP, (7.5, 5, high / 4 * 0.92), C if h else W.BLUE)
    for i in range(15):                                           # and the little ones in the middle, that do the birds
        z = 9.6 * (i - 7)
        high = 40 + 34 * math.cos(z / 50)
        w.plate(G(BACK + 74, 262 + high / 2, z), F, UP, (8, 11, high), A if i % 2 else C)


def front(w):
    w.part = "case"
    for i in range(8):
        z = -262 + 75 * i
        for h in range(5):
            if 1 <= h <= 3 and 0 < i < 7:
                continue
            w.plate(G(BACK + 30, 58 + 74 * h, z), F, S, (68, 14, 71), B if (i + h) % 2 else A)
    for h in range(5):                                            # you can go in at the sides
        for e in (-1, 1):
            if h in (1, 2):
                continue
            for j in range(2):
                w.plate(G(BACK - 8 - 62 * j, 58 + 74 * h, 298 * e), S, F, (68, 12, 58), B)
    w.part = "scroll"
    for g in (-1, 1):
        for i in range(19):
            t = i / 18
            a = 4.6 * t
            q = 74 * (1 - 0.72 * t)
            w.plate(G(BACK + 44, 432 + q * math.sin(a + 0.4), g * (214 - q * math.cos(a + 0.4))), F, W.unit(UP * math.cos(a + 0.4) + S * g * math.sin(a + 0.4)), (22 - 12 * t, 12, 21 - 11 * t), C)
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        w.plate(G(BACK + 44, 414 + 62 * math.sin(a), 104 * math.cos(a)), F, W.unit(S * math.sin(a) * 104 - UP * math.cos(a) * 62), (22, 13, 32), C if i % 2 else W.BLUE)
        w.plate(G(BACK + 40, 414 + 32 * math.sin(a), 56 * math.cos(a)), F, W.unit(S * math.cos(a) + UP * math.sin(a)), (15, 9, 42), A)
    w.part = "shelf"
    for i in range(8):
        w.plate(G(BACK + 82, 114, -262 + 75 * i), UP, S, (92, 13, 72), C)


def ladies(w):
    for i, z in enumerate((-196, -104, 0, 104, 196)):             # they turn their heads, and it is not at the music
        c = G(BACK + 96, 122, z)
        w.part = "skirt"
        for h in range(3):
            hoop(w, c + UP * (14 + 21 * h), UP, F, 27 - 6 * h, 9, 20, 7, ((A, W.BLUE), (B, W.BLUE))[i % 2])
        person(w, c + UP * 22, UP, W.unit(F + S * 0.3 * (1 if i % 2 else -1)), (A, B)[i % 2], C, ((1.3, 2.1), (2.1, 1.3))[i % 2], 1.0)
        w.part = "bell"
        for e in (-1, 1):
            hoop(w, c + F * 34 + UP * 76 + S * 33 * e, UP, F, 10, 7, 17, 5, (C,), tilt=0.3)
    w.part = "drumskin"
    for e in (-1, 1):
        c = G(BACK + 84, 72, 180 * e)
        hoop(w, c, F, UP, 42, 13, 32, 9, (C, B))
        for j in range(6):
            a = math.tau * j / 6
            v = UP * math.cos(a) + S * math.sin(a)
            w.plate(c + F * 17 + v * 20, F, v, (21, 6, 33), W.BLUE)


def book(w):
    w.part = "book"                                               # it is all in there, as holes
    for i in range(22):
        z = 330 + (i // 2) * 0
        g = 1 if i % 2 else -1
        w.plate(G(BACK - 40, 40 + 10.5 * i, 352 + 9 * g), W.unit(UP + S * 0.3 * g), F, (62, 5, 92), A if i % 2 else W.BLUE)
    for i in range(11):
        z = 290 - 56 * i
        w.plate(G(BACK - 46, 262 + 3 * math.sin(i), z), UP, S, (86, 6, 52), W.BLUE if i % 2 else A)
    w.part = "wheel"
    c = G(BACK - 40, 150, -352)
    hoop(w, c, S, UP, 78, 26, 16, 11, (C, C, B))
    for j in range(8):
        a = math.tau * j / 8
        v = UP * math.cos(a) + F * math.sin(a)
        w.plate(c + v * 38, S, v, (10, 9, 58), W.BLUE)
    person(w, G(BACK + 20, 6, -384), UP, -F, W.BLUE, B, (1.9, 1.2), 1.5)
    w.part = "cart"
    for e in (-1, 1):
        for z in (-230, 230):
            hoop(w, G(BACK + 30 + 40 * e, 30, z), S, UP, 27, 11, 14, 8, (C, W.BLUE))


def horse(w):
    c = G(130, 96, 236)                                           # he has heard it
    f, s, u = W.unit(-S * 0.75 + F * 0.65), W.unit(np.cross(UP, W.unit(-S * 0.75 + F * 0.65))), UP
    w.part = "horse"
    for i in range(4):
        w.plate(c + f * (34 * (i - 1.5)), s, f, (52 - 4 * abs(i - 1.5), 46, 32), B)
    for x in (-52, 50):
        for e in (-1, 1):
            w.plate(c + f * x + s * 16 * e - u * 44, s, u, (17, 15, 40), B)
            w.plate(c + f * (x + 3) + s * 16 * e - u * 78, s, u, (14, 14, 26), W.BLUE)
    n = W.unit(f * 0.7 + u)
    for i in range(3):
        w.plate(c + f * 62 + u * 14 + n * (18 + 21 * i), s, n, (34 - 5 * i, 21, 21), B)
        w.plate(c + f * 46 + u * 26 + n * (18 + 21 * i), s, n, (12, 9, 20), W.BLUE)
    h = c + f * 62 + u * 14 + n * 78
    w.plate(h + f * 18 - u * 4, s, W.unit(f - u * 0.7), (23, 19, 50), B)
    for e in (-1, 1):
        w.plate(h + u * 16 + s * 7 * e, s, u, (8, 6, 17), W.BLUE)
    w.plate(c - f * 76 - u * 14, s, W.unit(u + f * 0.3), (14, 12, 58), W.BLUE)
    w.part = "nosebag"
    hoop(w, h + f * 36 - u * 26, u, f, 14, 6, 24, 6, (C,))


def crowd(w):
    n = 0
    for m in range(4):
        for i in range(12 + 4 * m):
            a = -1.15 + 2.3 * (i + 0.5) / (12 + 4 * m)
            r = 262 + 44 * m
            n += 1
            p = G(-60 + r * math.cos(a), 5, r * math.sin(a) * 1.06)
            if n % 6 == 0 or np.linalg.norm(p - G(130, 5, 236)) < 105:
                continue
            person(w, p, UP, -F, (A, C, B)[(n + m) % 3], (W.BLUE, B, C)[n % 3], (0.3, 2.3) if n % 7 == 0 else (0.4, 0.4), 0.78 if n % 4 else 0.52)
    person(w, G(30, 5, 40), UP, F, C, A, (0.4, 1.5), 0.9)         # for the paint
    w.part = "tin"
    hoop(w, G(62, 62, 54), UP, F, 11, 6, 13, 6, (W.BLUE, A))

    def clear(d, x, z):
        return d @ UP > 0.40

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (C, B, W.BLUE)[k % 3], (B, C, A)[k % 3], 1.45, 2 + k % 2, A)
    spread(w, 108, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.69:
            return ("cobble", A if (i + h) % 3 else W.BLUE, False, 0)
        return ("streets", (C if d @ S > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(8 * q)) < 0.35 or abs(lat) < 0.12 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ladies(w)
    pipes(w)
    front(w)
    book(w)
    horse(w)
    crowd(w)
    core(w)
    air.fill(w, "drum", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="trumpet")
    land.first(w, "bell", "hat", "arm", "man", "skirt", "drumskin", "tin", "nosebag", "horse", "pipe", "scroll", "book", "wheel", "cart", "shelf", "case", "window", "house", "roof", "wall", "cobble", "streets", "core", "core")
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
    "whole": look(F * 760 + S * 300 + UP * 1040, UP * 680, 104, UP),
    "front": look(G(250, 190, -60), G(-190, 240, 10), 108, UP),
    "behind": look(G(-330, 210, -210), G(-150, 220, 120), 106, UP),
    "ladies": look(G(30, 210, -250), G(-120, 190, 60), 104, UP),
    "horse": look(G(20, 150, 90), G(170, 110, 250), 104, UP),
    "far": look(-F * 700 + S * 560 + UP * 960, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Chimneytops", "cytoplasm": ("Birdsong", "streams"), "sky": "Merrygorounds"}
FLORA = [
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macaw", "Time", 3), ("ViolinBeetle", "Charge", 4), ("Butterfly", "Space", 3), ("Paradisaea", "Mass", 4), ("Centrocercus", "Mass", 4))]
HIVES = []
