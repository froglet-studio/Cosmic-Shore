"""A village where every wall is painted in stripes, steps and triangles, bigger and brighter than the one next door.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "withherfingers"
SEED = 4448
NAME = "She Did That One Without a Ruler"
DESCRIPTION = "Every wall in this village has been painted by whoever lives behind it, in stripes and steps and triangles, with thick black lines round everything. Nobody draws it first. She learned it from her mother, she has never used a ruler, and it is perfectly straight. When a daughter is getting married, or a son comes home, it is all done again and it is all different. You fly over the walls and in at the painted gates, and every yard is another picture."
ORIGIN = {
    "maker": "her mother, and her mother's mother",
    "today": "earth, chalk, soot and a feather",
    "needs": "somebody getting married",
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
    return R + 6 + 5 * math.sin(9 * (d @ F)) * math.sin(8 * (d @ S))


def stripe(kind, i, j, n):
    """what goes where on a wall. nobody has ever drawn one first"""
    c = abs(i - (n - 1) / 2)
    if j == 0:
        return 3
    if kind == 0:                                                 # arrows
        return int((c % 6 + j) // 2) % 3
    if kind == 1:                                                 # diamonds
        return int(abs(c % 6 - 3) + abs(j - 3)) % 3
    if kind == 2:                                                 # steps
        return 0 if j <= 1 + int(c % 6) // 2 * 2 else (1 if j <= 3 + int(c % 6) // 2 * 2 else 2)
    if kind == 3:                                                 # an aeroplane. she saw one
        return 0 if c < 1 or (j in (3, 4) and c < 5) else (1 if (int(c) + j) % 4 < 2 else 2)
    return (int(c) // 2 + j // 2) % 3                             # and blocks


PAL = [(C, W.BLUE, B, A), (A, C, W.BLUE, B), (B, W.BLUE, C, A), (C, A, W.BLUE, B), (W.BLUE, B, C, A), (A, W.BLUE, B, C)]


def picture(w, c, right, up, n, m, px, kind, pal):
    nn = np.cross(right, up)
    for i in range(n):
        j = 0
        while j < m:
            h = stripe(kind, i, j, n)
            e = j
            while e + 1 < m and stripe(kind, i, e + 1, n) == h:
                e += 1
            w.plate(c + right * px * (i - (n - 1) / 2) + up * px * ((j + e + 1) / 2), nn, up, (px * 0.93, 9, px * (e - j + 1) - 1.2), pal[h])
            j = e + 1


def yard(w, d, f, k, seed):
    s = np.cross(d, f)
    c = d * (rise(d) + 5)
    pal, kind = PAL[seed % 6], seed % 5
    px = 15.0 * k
    w.part = "front"                                              # the wall, with a gate in it
    for g in (-1, 1):
        picture(w, c + f * 118 * k + s * 82 * k * g, s, d, 7, 5, px, kind, pal)
        w.part = "gate"
        for h in range(5):
            w.plate(c + f * 118 * k + s * 23 * k * g + d * px * (h + 0.5) * 1.2, f, d, (15 * k - 3 * h * k * 0.4, 15 * k, px * 1.12), pal[(h + 1) % 3])
        w.part = "front"
    w.part = "hall"
    picture(w, c - f * 26 * k, s, d, 11, 8, px, (kind + 2) % 5, pal)
    w.part = "door"
    w.plate(c - f * 17 * k + d * 32 * k, f, d, (26 * k, 6 * k, 58 * k), pal[3])
    w.part = "wing_"
    for g in (-1, 1):
        for x in range(2):
            w.plate(c + s * 86 * k * g - f * (54 + 46 * x) * k + d * 56 * k, s, f, (108 * k, 9, 44 * k), pal[x])
        for x in range(3):                                        # low walls round the yard
            w.plate(c + s * 140 * k * g + f * (96 - 46 * x) * k + d * 24 * k, s, f, (44 * k, 9, 43 * k), pal[(x + 1) % 3])
    w.part = "top"
    for g in (-1, 1):
        for x in range(3):
            w.plate(c + s * 58 * k * (x - 1) - f * 62 * k + f * 24 * k * g + d * 128 * k, W.unit(d + f * 0.35 * g), s, (54 * k, 7, 55 * k), pal[3])
    n = 0
    for q, r, kind_ in ((0.5, 70, 1), (2.5, 62, 0), (4.0, 40, 0)):
        n += 1
        p = c + f * (54 + 20 * math.sin(q)) * k + s * r * math.cos(q) * k
        if kind_:
            person(w, c + f * 146 * k + s * 58 * k, d, -f, C, pal[0], (1.5, 0.4), 0.72 * k)
        else:
            person(w, p, d, f, (B, A)[n % 2], C, (0.4, 0.5), 0.72 * k)
    w.part = "pot"
    for e in range(3):
        p = c + f * (146 + 6 * e) * k + s * (20 - 17 * e) * k
        hoop(w, p + d * 8 * k, d, f, 7 * k, 7, 14 * k, 4, ((A, B, C)[e],))


def village(w):
    yard(w, UP, turned(UP, F), 1.75, 0)
    for k in range(25):
        z = 0.80 - 1.72 * (k + 0.5) / 25
        d = spot(2.39996 * k + 0.4, math.acos(z))
        yard(w, d, turned(d, UP if k % 3 else S), 1.0, k + 1)


def cattle(w):
    n = 0
    for k in range(60):
        d = spot(2.39996 * k + 1.7, math.acos(0.78 - 1.7 * (k + 0.5) / 60))
        near = max(d @ spot(2.39996 * j + 0.4, math.acos(0.80 - 1.72 * (j + 0.5) / 25)) for j in range(25))
        if near > math.cos(0.335):
            continue
        n += 1
        c = d * (rise(d) + 5)
        f = turned(d, F * math.cos(k) + S * math.sin(k))
        s = np.cross(d, f)
        if n % 3 == 0:                                            # a round hut with a grass hat
            w.part = "hut"
            hoop(w, c + d * 26, d, f, 32, 12, 52, 7, (W.BLUE, B, C))
            for h in range(3):
                hoop(w, c + d * (60 + 17 * h), d, f, (40, 27, 13)[h], (12, 10, 7)[h], 22, 6, (A,), tilt=0.75)
            continue
        w.part = "cow"
        w.plate(c + d * 34, d, f, (24, 24, 52), (C, B)[n % 2])
        w.plate(c + d * 44 + f * 34, d, f, (14, 14, 22), W.BLUE)
        for x in (-18, 18):
            for g in (-1, 1):
                stick(w, c + f * x + s * 8 * g, c + f * x + s * 8 * g + d * 22, 6, 6, (C, B)[n % 2])
        for g in (-1, 1):
            stick(w, c + d * 52 + f * 32 + s * 6 * g, c + d * 74 + f * 32 + s * 24 * g, 4, 4, W.BLUE)


def earth(w):
    def paint(d, i, h):
        a = math.atan2(d @ S, d @ F)
        hue = (C, B, A)[int((a + math.pi) / math.tau * 3 + 0.6 * d @ UP) % 3]
        return ("land", hue if (i * 3 + h) % 7 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    village(w)
    cattle(w)
    earth(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    village(w)
    cattle(w)
    earth(w)
    core(w)
    air.fill(w, "flower", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="pot")
    land.first(w, "pot", "hat", "arm", "man", "door", "gate", "front", "hall", "cow", "hut", "wing_", "top", "land", "core", "core")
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
    "whole": look(F * 660 + S * 260 + UP * 1010, UP * 440, 104, UP),
    "front": look(UP * (R + 200) + F * 430, UP * (R + 80), 104, UP),
    "yard": look(UP * (R + 95) + F * 160 + S * 60, UP * (R + 70) - F * 60, 108, UP),
    "street": look(spot(0.9, 0.95) * (R + 150), spot(0.4, 0.55) * (R + 40), 104, spot(0.9, 0.95)),
    "over": look(spot(3.4, 0.7) * (R + 330), spot(3.0, 1.0) * R, 104, UP),
    "far": look(-F * 860 + S * 660 + UP * 560, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Nestingdolls", "cytoplasm": ("Sundayclub", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Snakefly", "Mass", 4), ("Butterfly", "Space", 3), ("Macroglossum", "Time", 4), ("Spirobranchus", "Charge", 4), ("Gallus", "Time", 4))]
HIVES = []
