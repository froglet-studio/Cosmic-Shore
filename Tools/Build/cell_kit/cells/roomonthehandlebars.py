"""One motorbike with forty people on it, in a pyramid, going round and round a square in front of a king.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "roomonthehandlebars"
SEED = 4509
NAME = "There Is Room for One More on the Handlebars"
DESCRIPTION = "The man at the bottom is called Prakash and he cannot see anything. There are two in front of him and four behind, and there are people standing on those, with their arms out, and people on those, and right up on the top there is a very small one with a flag. It is all on one motorbike. It is quite an ordinary motorbike. They have practised since the spring in the car park, and they have only fallen off the way you fall off a wall, which is all at once. You must not slow down. The king is just there. They have a turn coming up, and it is a left."
ORIGIN = {
    "maker": "a car park and a whole spring",
    "today": "one ordinary motorbike and forty friends",
    "needs": "a turn, and it is a left",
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
    return table(d, 470, 1.0)


def bike(w):
    w.part = "tyre"
    for x in (-104, 104):
        hoop(w, G(x, 44, 0), S, UP, 38, 14, 22, 15, (W.BLUE,))
        w.part = "spoke"
        for m in range(7):
            a = math.tau * m / 7
            o = F * math.cos(a) + UP * math.sin(a)
            w.plate(G(x, 44, 0) + o * 19, S, o, (5, 5, 23), C)
        w.part = "tyre"
    w.part = "bike"
    stick(w, G(-104, 44, 14), G(0, 58, 14), 10, 10, W.BLUE)
    stick(w, G(-104, 44, -14), G(0, 58, -14), 10, 10, W.BLUE)
    for g in (-1, 1):
        stick(w, G(104, 44, 15 * g), G(74, 128, 13 * g), 9, 9, W.BLUE)
    for m in range(4):
        w.plate(G(0, 34 + 15 * m, 0), UP, F, (46 + 6 * (m % 2), 11, 62 - 5 * m), W.BLUE if m % 2 else C)
    w.plate(G(32, 104, 0), UP, F, (34, 28, 62), B)
    w.plate(G(-48, 100, 0), UP, F, (30, 14, 88), B)
    w.plate(G(94, 118, 0), F, UP, (28, 18, 28), C)
    for g in (-1, 1):
        stick(w, G(70, 134, 6 * g), G(52, 142, 52 * g), 7, 7, W.BLUE)
        for m in range(3):
            w.plate(G(-30 - 34 * m, 30, 26 * g), UP, F, (13, 13, 32), C)
    w.part = "mud"
    for x in (-104, 104):
        for m in range(5):
            a = 0.5 + 0.52 * m
            w.plate(G(x + 60 * math.cos(a), 44 + 60 * math.sin(a), 0), F * math.cos(a) + UP * math.sin(a), W.unit(-F * math.sin(a) + UP * math.cos(a)), (28, 6, 32), B)


def friends(w):
    n = 0
    # he is called Prakash, and he cannot see anything
    rows = (
        (112, [(10, 0), (-34, 0), (-78, 0), (54, -26), (54, 26), (-10, -40), (-10, 40), (-58, -40), (-58, 40), (92, 0), (-118, 0)]),
        (194, [(34, 0), (-14, 0), (-62, 0), (8, -46), (8, 46), (-44, -46), (-44, 46), (78, 0), (-106, 0)]),
        (276, [(20, -24), (20, 24), (-28, -28), (-28, 28), (-74, 0), (62, 0)]),
        (358, [(14, 0), (-30, -22), (-30, 22), (50, 0)]),
        (440, [(8, -20), (8, 20)]),
        (520, [(8, 0)]))
    for lay, (y, ps) in enumerate(rows):
        for m, (x, z) in enumerate(ps):
            n += 1
            g = 1 if z > 0 else (-1 if z < 0 else 0)
            hue = (B, C, A, C, B, C)[lay]
            u = W.unit(UP + S * 0.10 * g * (1 + lay * 0.2))
            person(w, G(x, y - (22 if lay == 0 else 0), z * 1.0), u, W.unit(F + S * 0.7 * g), hue, W.BLUE, (1.6, 1.6) if lay < 5 else (2.8, 2.8), 0.86)
    for g in (-1, 1):                                             # and with their arms out
        for lay, (y, x) in enumerate(((150, -10), (232, -20), (312, -28))):
            c = G(x, y, (92 - 6 * lay) * g)
            w.part = "friend"
            v = W.unit(S * g + UP * 0.35)
            hue = (B, C, A)[lay]
            for m in range(3):
                w.plate(c + v * 24 * m, F, v, (24 - 3 * m, 17, 23), hue if m else W.BLUE)
            w.plate(c + v * 74, F, v, (17, 17, 17), W.BLUE)
            w.plate(c + v * 86, F, v, (23, 23, 7), hue)
            for e in (-1, 1):
                w.plate(c + v * 52 + UP * 22 * e, F, W.unit(UP * e + v * 0.5), (8, 8, 32), hue)
    w.part = "flag"                                               # a very small one with a flag
    for m in range(4):
        w.plate(G(8, 610 + 26 * m, 16), F, UP, (5, 5, 25), W.BLUE)
    for i in range(4):
        for j in range(3):
            w.plate(G(-6 - 23 * i, 690 - 17 * j + 6 * math.sin(1.1 * i), 16 + 5 * math.sin(i)), S, F, (16, 4, 22), (C, W.BLUE, A)[j])
    w.part = "dust"
    for m in range(9):
        hoop(w, G(-190 - 23 * m, 18 + 5 * m, 12 * math.sin(2 * m)), W.unit(F + UP * 0.3), UP, 14 + 3 * m, 6, 20, 6, (W.BLUE,), tilt=0.2)


def parade(w):
    w.part = "stand"                                              # the king is just there
    c = G(40, 0, 340)
    for h in range(4):
        w.plate(c + UP * (10 + 18 * h) + S * 14 * h, UP, F, (120 - 28 * h, 17, 210), B if h % 2 else W.BLUE)
    for x in (-94, 94):
        for z in (-20, 64):
            w.plate(c + F * x + S * z + UP * 128, F, UP, (9, 9, 132), C)
    for i in range(5):
        w.plate(c + F * 46 * (i - 2) + S * 22 + UP * (204 + 8 * (2 - abs(i - 2))), UP, S, (44, 8, 128), C if i % 2 else A)
        w.plate(c + F * 46 * (i - 2) - S * 44 + UP * 186, S, F, (28, 5, 42), A if i % 2 else C)
    for i in range(5):
        person(w, c + F * 38 * (i - 2) + S * 24 + UP * 74, UP, -S, C if i == 2 else W.BLUE, C if i == 2 else A, (0.5, 2.5) if i == 2 else (0.5, 0.5), 0.9 if i != 2 else 1.12)
    n = 0
    for m in range(64):
        a = math.tau * m / 64
        r = 392 + 32 * (m % 2)
        x, z = r * math.cos(a), r * math.sin(a)
        if z > 200 and abs(x - 40) < 170:
            continue
        n += 1
        person(w, G(x, 3, z), UP, W.unit(-F * math.cos(a) - S * math.sin(a)), (A, W.BLUE, B)[n % 3], (C, A, W.BLUE)[n % 3], (2.5, 2.5) if n % 4 == 0 else (0.5, 0.5), 0.76)
    w.part = "pennant"
    for m in range(16):
        a = math.tau * (m + 0.5) / 16
        c = G(338 * math.cos(a), 0, 338 * math.sin(a))
        if math.sin(a) > 0.6 and abs(math.cos(a) - 0.12) < 0.5:
            continue
        for h in range(3):
            w.plate(c + UP * (30 + 58 * h), F, UP, (7, 7, 56), W.BLUE)
        t = -F * math.sin(a) + S * math.cos(a)
        for i in range(3):
            w.plate(c + UP * (160 - 5 * i) + t * (16 + 24 * i), np.cross(t, UP), t, (34 - 9 * i, 4, 23), (C, A, B)[m % 3])


def city(w):
    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        f = turned(d, UP)
        if k % 4 == 0:                                            # a palace has a dome on it
            c = d * (rise(d) + 4)
            w.part = "dome"
            hoop(w, c + d * 24, d, f, 38, 10, 44, 8, (W.BLUE, C))
            hoop(w, c + d * 62, d, f, 40, 10, 28, 8, (C,), tilt=0.35)
            hoop(w, c + d * 86, d, f, 25, 8, 26, 8, (C,), tilt=0.9)
            w.plate(c + d * 112, f, d, (7, 7, 32), W.BLUE)
            return
        home(w, d, f, (W.BLUE, B)[k % 2], (B, A)[k % 2], 1.2, 1 + k % 2, C)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("square", W.BLUE if (i + h) % 4 else C, False, 0)
        return ("land", (C if d @ F > -0.25 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(6 * lat + q) > 0.3 else (W.BLUE, 0))


def build(w):
    friends(w)
    bike(w)
    parade(w)
    city(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    friends(w)
    bike(w)
    parade(w)
    city(w)
    core(w)
    air.fill(w, "wheel", "flags", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="star")
    land.first(w, "flag", "hat", "arm", "man", "friend", "spoke", "bike", "tyre", "mud", "dust", "pennant", "stand", "dome", "window", "house", "wall", "roof", "square", "land", "core", "core")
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
    "whole": look(F * 780 + S * 460 + UP * 1060, UP * 740, 104, UP),
    "front": look(G(300, 190, 110), G(-20, 280, 0), 106, UP),
    "up": look(G(130, 40, 100), G(-10, 400, 0), 108, UP),
    "king": look(G(70, 150, 300), G(-10, 290, 0), 104, UP),
    "top": look(G(150, 640, 110), G(-10, 440, 0), 106, UP),
    "far": look(-F * 800 - S * 420 + UP * 1000, UP * 720, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Oneofyoumustgetout", "cytoplasm": ("Parade", "streams"), "sky": "Veryloud"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MoleCricket", "Charge", 4), ("Dynastes", "Time", 4), ("LeafInsect", "Mass", 4), ("Spirobranchus", "Space", 4), ("StagBeetle", "Mass", 4))]
HIVES = []
