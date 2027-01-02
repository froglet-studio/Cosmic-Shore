"""A theatre with a wooden road that goes from the stage right through the middle of the people having their dinner.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "rightthroughthesoup"
SEED = 4388
NAME = "He Comes Right Through the Dinner"
DESCRIPTION = "The best bit is not on the stage. It is half way down the path, beside your elbow, when he stops, and turns his head round three times, and crosses his eyes, and somebody at the back shouts out the name of his grandfather's house. The sword is six feet long. The sleeves are as big as kites. Do not reach for the pickles just now."
ORIGIN = {
    "maker": "somebody who got tired of looking straight ahead",
    "today": "a road made of planks, and a very big pair of sleeves",
    "needs": "four hours, with dinner",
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


ROAD = -108.0                                             # he comes along here


def rise(d):
    return table(d, 340, 1.0)


def hero(w):
    c = G(64, 26, ROAD)
    P = lambda a, y, b=0.0: c + F * a + UP * y + S * b            # a is along the road, b is towards the dinner
    w.part = "face"
    w.plate(P(0, 214, 13), S, UP, (46, 24, 50), W.BLUE)
    w.part = "paint"                                              # so that you know what he is like
    for g in (-1, 1):
        w.plate(P(10 * g, 227, 28), S, W.unit(F * g + UP * 0.75), (5, 5, 22), C)
        w.plate(P(17 * g, 208, 28), S, W.unit(F * g * 0.35 + UP), (5, 5, 24), C)
        w.plate(P(9 * g, 216, 28), S, F, (6, 5, 9), A)
    w.plate(P(0, 197, 28), S, F, (6, 5, 17), C)
    w.part = "hair"
    w.plate(P(0, 246, 6), UP, F, (40, 14, 62), B)
    for k in range(9):
        q = math.pi * (k + 0.5) / 9
        v = W.unit(F * math.cos(q) + UP * (0.25 + math.sin(q)) - S * 0.25)
        w.plate(P(0, 222, -6) + v * 58, S, v, (13, 11, 44), B)
    for g in (-1, 1):
        w.plate(P(33 * g, 205, 2), W.unit(F * g), UP, (30, 9, 46), B)
    w.part = "sleeve"                                             # as big as kites
    for g in (-1, 1):
        n = W.unit(S + F * g * 0.30)
        v = W.unit(np.cross(UP, n))
        q = P(108 * g, 134, 20)
        for ring, (r, hue) in enumerate(((15, W.BLUE), (39, C), (63, C if g > 0 else C))):
            if ring == 0:
                w.plate(q, n, UP, (28, 9, 28), W.BLUE)
                continue
            for k in range(4):
                e = (UP, v, -UP, -v)[k]
                a = (v, UP, v, UP)[k]
                w.plate(q + e * r, n, a, (20, 9, 2 * r + 18), hue if ring == 2 else (W.BLUE if k % 2 == 5 else B))
        w.part = "hand"
        w.plate(P(176 * g, 150, 46), S, UP, (18, 14, 21), W.BLUE)
        for m in range(4):
            w.plate(P(176 * g + 6 * (m - 1.5), 168, 46), S, W.unit(UP + F * 0.2 * (m - 1.5)), (4.5, 6, 18), W.BLUE)
        w.part = "sleeve"
    w.part = "robe"
    for h, (y, r, tall) in enumerate(((22, 60, 38), (58, 50, 36), (92, 42, 34), (125, 37, 32), (156, 34, 30), (181, 24, 19))):
        hoop(w, P(0, y), UP, S, r, 12, tall, 8, (C, C, B) if h % 2 else (C, B, C), off=0.5 * (h % 2), tilt=(0.3, 0.25, 0.2, 0.1, 0.1, 0.5)[h], flat=0.72)
    w.part = "sash"
    for g in (-1, 1):
        for m in range(3):
            v = W.unit(F * g * (0.5 + 0.4 * m) + UP * (0.9 - 0.7 * m))
            w.plate(P(0, 108, 42) + v * 32, S, v, (12, 6, 40), A)
    w.part = "sword"                                              # six feet long
    for k in range(5):
        stick(w, P(-30 - 46 * k, 104 - 9 * k, 46), P(-72 - 46 * k, 96 - 9 * k, 46), 11, 6, W.BLUE if k else C)
    w.part = "crest"
    for g in (-1, 1):
        w.plate(P(20 * g, 158, 36), S, W.unit(UP + F), (15, 5, 15), W.BLUE)


def house(w):
    w.part = "road"
    for k in range(12):
        w.plate(G(-172 + 42 * k, 20, ROAD), UP, F, (62, 7, 40), W.BLUE if k % 3 == 1 else A)
        for g in (-1, 1):
            w.plate(G(-172 + 42 * k, 10, ROAD + 32 * g), S, F, (12, 5, 40), A)
    w.part = "stage"
    for k in range(9):
        w.plate(G(-242, 20, 44 * (k - 4)), UP, F, (42, 7, 96), W.BLUE if k % 3 == 1 else A)
        w.plate(G(-190, 9, 44 * (k - 4)), F, S, (13, 5, 42), A)
    w.part = "curtain"                                            # it goes sideways
    for k in range(13):
        z = 196 - 18 * k if k < 9 else -196 + 9 * (12 - k)
        w.plate(G(-222 + 6 * (k % 2), 122, z), W.unit(F + S * 0.4 * (-1) ** k), UP, (18 if k < 9 else 9, 5, 186), (B, C, A)[k % 3])
    w.part = "scene"                                              # a mountain, and the sun, and one tree
    for i in range(15):
        for h in range(9):
            z, y = -148 + 13.4 * i, 34 + 21 * h
            sun = math.hypot(i - 10, 1.4 * (h - 6)) < 2.4
            hill = h < 6.4 - 0.95 * abs(i - 4.6)
            snow = hill and h > 3.6
            w.plate(G(-288, y, z), F, UP, (12.6, 5, 20), C if sun else W.BLUE if snow else B if hill else A)
    w.part = "pillar"
    for x in (-288, -190, -72, 46, 164, 282):
        for g in (-1, 1):
            for h in range(4):
                stick(w, G(x, 2 + 74 * h, 204 * g), G(x, 72 + 74 * h, 204 * g), 13, 13, B)
    w.part = "beam"
    for x in (-190, -72, 164, 282):
        for g in (-1, 1):
            w.plate(G(x, 306, 104 * g), UP, S, (13, 16, 200), B)
    for g in (-1, 1):
        for k in range(5):
            w.plate(G(-239 + 118 * k, 306, 204 * g), UP, F, (13, 16, 102), B)
        for k in range(10):                                       # and it has a roof, round the edge
            w.part = "tile"
            w.plate(G(-270 + 59 * k, 318, 228 * g), W.unit(UP + S * g * 0.6), F, (74, 7, 56), B if k % 2 else W.BLUE)
            w.part = "beam"


def upstairs(w):
    n = 0
    for g in (-1, 1):
        for h, y in enumerate((92, 182)):
            for k in range(5):
                x = -131 + 94 * k
                w.part = "floor"
                w.plate(G(x, y, 222 * g), UP, F, (62, 7, 92), A if (k + h) % 2 else W.BLUE)
                w.part = "rail"
                w.plate(G(x, y + 25, 193 * g), S, F, (6, 5, 92), C)
                w.part = "folk"
                for m in range(3):
                    n += 1
                    seat(w, G(x + 29 * (m - 1), y + 5, 213 * g), -S * g, n)
                w.part = "lantern"
                for m in (-1, 1):
                    hoop(w, G(x + 23 * m, y - 20, 190 * g), UP, F, 8, 6, 21, 4, (C,))


def seat(w, p, f, n):
    """somebody sitting on the floor"""
    hue = (A, B, W.BLUE, C)[n % 4]
    w.part = "folk"
    w.plate(p + UP * 5, UP, f, (25, 9, 25), hue)
    w.plate(p + UP * 21 - f * 4, f, UP, (18, 11, 21), hue)
    w.plate(p + UP * 39 - f * 3, f, UP, (12, 11, 12), W.BLUE)
    w.plate(p + UP * 48 - f * 5, UP, f, (13, 5, 13), B)


def dinner(w):
    n = 0
    for i in range(6):
        for j in range(4):
            x, z = -146 + 74 * i, -46 + 66 * j
            w.part = "box"
            w.plate(G(x, 6, z), UP, F, (60, 5, 68), A if (i + j) % 2 else W.BLUE)
            w.plate(G(x + 37, 13, z), F, S, (15, 5, 60), C)
            w.plate(G(x, 13, z + 33), S, F, (15, 5, 68), C)
            for m in range(3):
                n += 1
                if n % 7 == 3:
                    continue
                q = 2.2 * m + n
                v = F * (18 * (m - 1)) + S * (13 * (1 if m % 2 else -1))
                look_at = W.unit(G(64, 0, ROAD) - G(x, 0, z) + F * 0.1)
                seat(w, G(x, 9, z) + v, look_at, n)
            w.part = "soup"
            w.plate(G(x - 21, 13, z + 17), UP, F, (13, 6, 15), C)


def street(w):
    def clear(d, x, z):
        return d @ UP > 0.50

    def put(k, d, x, z):
        f = turned(d, UP)
        if k % 3 == 1:                                            # to say who is on
            w.part = "banner"
            c = d * (rise(d) + 2)
            stick(w, c, c + d * 196, 6, 6, W.BLUE)
            for h in range(4):
                w.plate(c + d * (178 - 38 * h) + np.cross(d, f) * 19, f, d, (32, 4, 37), (C, A, B)[k // 3 % 3] if h % 2 == 0 else W.BLUE)
            return
        home(w, d, f, (W.BLUE, A, C)[k % 3], B, 0.95, 1 + k % 2, C)
        w.part = "lantern"
        hoop(w, d * (rise(d) + 34) + f * 58, d, f, 9, 6, 24, 4, (C,))
    spread(w, 168, clear, put)


def town(w):
    def paint(d, i, h):
        if d @ UP > 0.50:
            return ("land", A if (i + h) % 4 else W.BLUE, False, 0)
        if d @ F > 0.1:
            return ("land", C, (i + h) % 2 == 0, 0)
        return ("land", B, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    hero(w)
    house(w)
    dinner(w)
    upstairs(w)
    street(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hero(w)
    house(w)
    dinner(w)
    upstairs(w)
    street(w)
    town(w)
    core(w)
    air.fill(w, "feather", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="lantern")
    land.first(w, "paint", "crest", "hand", "face", "hair", "sword", "sash", "sleeve", "robe", "soup", "folk", "rail", "lantern", "scene", "curtain", "road", "stage", "box", "floor", "pillar", "beam", "tile", "banner", "window", "roof", "house", "land", "core", "core")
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
    "whole": look(F * 760 + S * 760 + UP * 1040, UP * 540, 104, UP),
    "him": look(G(90, 130, 120), G(60, 150, -110), 104, UP),
    "stage": look(G(262, 160, 60), G(-280, 120, -10), 104, UP),
    "road": look(G(-104, 128, -52), G(90, 120, -104), 104, UP),
    "up": look(G(-150, 236, -150), G(80, 40, 60), 104, UP),
    "far": look(-F * 860 + S * 700 + UP * 760, UP * 440, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Filmstudio", "cytoplasm": ("Candlelit", "layers"), "sky": "Lanterns"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Charge", 4), ("Hornet", "Space", 4), ("Theraphosa", "Time", 4), ("Centrocercus", "Mass", 4), ("Macrotermes", "Charge", 4))]
HIVES = []
