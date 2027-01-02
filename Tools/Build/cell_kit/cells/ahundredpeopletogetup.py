"""A very long room with seventeen windows down one side and seventeen mirrors down the other, and a king at the end of it, getting dressed.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "ahundredpeopletogetup"
SEED = 4382
NAME = "A Hundred People Are Here to Watch Him Get Up"
DESCRIPTION = "There is one for the left sleeve and one for the right sleeve. There is one who hands over the shirt, and it is his whole job, and his father had it. Behind the mirrors there are two thousand rooms and no lavatory. Outside, the fountains only go when he walks past them, and a boy whistles."
ORIGIN = {
    "maker": "a king who did not like his father's house",
    "today": "seventeen windows and seventeen mirrors",
    "needs": "somebody to hand him the shirt",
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


LONG, WIDE, SPRING = 306.0, 88.0, 142.0


def rise(d):
    return table(d, 320, 0.90)


def hall(w):
    n = 17
    step = 2 * LONG / n
    for j in range(n):
        z = -LONG + step * (j + 0.5)
        for g in (-1, 1):
            w.part = "glass"                                      # windows on this side, and mirrors on that
            w.plate(G(WIDE * g, 62, z), F, UP, (step * 0.62, 5, 108), A if g > 0 else W.BLUE)
            for m in (-1, 1):
                w.part = "arch"
                w.plate(G(WIDE * g, 124, z + 7 * m), F, W.unit(S * m - UP * 0.9), (9, 9, 19), C)
            w.part = "post"
            w.plate(G((WIDE - 3) * g, 66, z + step / 2), F, UP, (10, 13, 132), B if j % 2 else C)
        w.part = "cornice"
        for g in (-1, 1):
            w.plate(G((WIDE - 4) * g, 139, z), F, S, (10, 16, step * 0.97), C)
        w.part = "vault"
        for m in range(7):
            q = math.pi * (m + 0.5) / 7
            o = F * math.cos(q) + UP * math.sin(q)
            w.plate(G(0, SPRING + 4, z) + F * WIDE * math.cos(q) + UP * 62 * math.sin(q), W.unit(F * math.cos(q) * 0.7 + UP * math.sin(q)), S, (34, 6, step * 0.95), C if j % 4 == 0 else (B if (m + j) % 3 else W.BLUE))
    w.part = "tile"
    for j in range(15):
        for i in range(4):
            if i in (1, 2):
                continue
            w.plate(G(44 * (i - 1.5), 5, -286 + 41 * j), UP, S, (42, 5, 39), W.BLUE if (i + j) % 2 else B)
        w.plate(G(0, 6, -286 + 41 * j), UP, S, (44, 5, 40), A)     # nobody else walks on this
    for j in range(6):                                            # and candles. It is the morning
        for g in (-1, 1):
            c = G(36 * g, 128, -230 + 78 * j)
            w.part = "wire"
            stick(w, c + UP * 20, c + UP * 64, 2.5, 2.5, C)
            w.part = "lamp"
            hoop(w, c, UP, F, 17, 8, 6, 5, (C,))
            hoop(w, c + UP * 14, UP, F, 9, 6, 6, 4, (C,))
            w.part = "drop"
            for m in range(8):
                q = math.tau * m / 8
                w.plate(c + (F * math.cos(q) + S * math.sin(q)) * 17 - UP * 11, F * math.cos(q) + S * math.sin(q), UP, (4, 4, 11), W.BLUE)


def court(w):
    n = 0
    for j in range(20):                                           # they have been here since six
        for g in (-1, 1):
            n += 1
            z = -186 + 24.5 * j
            person(w, G((56 + 8 * (n % 2)) * g, 8, z), UP, W.unit(-F * g - S * 0.7), (A, B, C, W.BLUE)[n % 4], W.BLUE if n % 4 != 3 else B, (0.4, 1.0 + (n % 3) * 0.5), 0.50)
    z = -262
    b = Bigger(w, G(0, 14, z), 1.25)
    c = G(0, 14, z)
    person(b, c, UP, S, W.BLUE, B, (1.6, 2.4), 1.0)               # him. He has not got it on yet
    w.part = "wig"
    for g in (-1, 1):
        for m in range(3):
            b.plate(c + F * 13 * g + UP * (92 - 13 * m), F, UP, (13, 12, 12), B)
    w.part = "shirt"
    b.plate(c + S * 41 + UP * 62, S, UP, (31, 5, 38), C)
    for g in (-1, 1):
        b.plate(c + S * 41 + UP * 71 + F * 26 * g, S, W.unit(F * g + UP * 0.2), (11, 5, 25), C)
        person(w, G(37 * g, 8, z + 44), UP, W.unit(-F * g), (A, B)[g > 0], C, (1.8, 1.8), 0.62)
    w.part = "bed"
    w.plate(G(0, 24, z - 42), UP, F, (62, 24, 78), B)
    w.plate(G(0, 62, z - 72), S, F, (76, 7, 82), C)
    for g in (-1, 1):
        w.plate(G(41 * g, 66, z - 14), F, UP, (7, 7, 104), C)
        w.part = "curtain"
        for m in range(2):
            w.plate(G(47 * g, 74, z - 34 - 22 * m), W.unit(F * g + S * 0.3 * (-1) ** m), UP, (20, 6, 92), A)
        w.part = "bed"
    w.plate(G(0, 124, z - 42), UP, F, (72, 9, 96), C)


def fountains(w):
    # they stop when he has gone by
    for k in range(10):
        q = math.tau * k / 10 + 0.31
        a = 1.12 + 0.62 * (k % 2)
        d = UP * math.cos(a) + (F * math.cos(q) + S * math.sin(q)) * math.sin(a)
        f = W.tangent_pair(d)[0]
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        w.part = "basin"
        hoop(w, c + d * 10, d, f, 72, 14, 22, 8, (W.BLUE, C))
        w.part = "pool"
        for m in range(5):
            o = f * math.cos(math.tau * m / 5) + s * math.sin(math.tau * m / 5)
            w.plate(c + d * 12 + o * 39, d, o, (42, 5, 44), A)
        w.part = "jet"
        for m in range(5):
            w.plate(c + d * (32 + 33 * m), f, d, (13 - 1.6 * m, 13 - 1.6 * m, 32), W.BLUE if m % 2 else A)
        for m in range(7):
            q2 = math.tau * m / 7
            o = f * math.cos(q2) + s * math.sin(q2)
            p, vy, vo = c + d * 20 + o * 52, 1.4, -0.25
            for j in range(4):
                v = W.unit(d * vy + o * vo)
                w.plate(p + v * 12, W.unit(np.cross(v, np.cross(d, o))), v, (6, 6, 22), A)
                p, vy = p + v * 24, vy - 0.62


def garden(w):
    G0_ = [UP * math.cos(1.12 + 0.62 * (k % 2)) + (F * math.cos(math.tau * k / 10 + 0.31) + S * math.sin(math.tau * k / 10 + 0.31)) * math.sin(1.12 + 0.62 * (k % 2)) for k in range(10)]

    def clear(d, x, z):
        return d @ UP > math.cos(0.80) or max(d @ e for e in G0_) > math.cos(0.23)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.02)
        c = d * (rise(d) + 4)
        if k % 5 == 3:
            person(w, c, d, f, C, A, (2.9, 0.4), 0.8)             # with the whistle
            return
        w.part = "tub"
        hoop(w, c + d * 12, d, f, 15, 7, 24, 5, (C,), tilt=-0.2)
        w.part = "cone"
        if k % 2:
            for h in range(4):
                hoop(w, c + d * (36 + 26 * h), d, f, 27 - 6.5 * h, 8, 27, 7, (A, W.BLUE) if h % 2 else (A,), tilt=0.30, off=0.5 * (h % 2))
        else:
            for h, r in ((0, 26), (1, 18)):
                w.part = "cone"
                for m, (y, a, t) in enumerate(((0, 0.75, -0.7), (17, 1.0, 0.0), (34, 0.75, 0.7))):
                    hoop(w, c + d * (36 + y * r / 26 + 58 * h), d, f, r * a, 8, 18 * r / 26, 6, (A,), tilt=t)
                w.part = "stem"
                stick(w, c + d * (22 + 58 * h), c + d * (36 + 58 * h), 6, 6, C)
    spread(w, 128, clear, put)


def beds(w):
    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        a = math.atan2(d @ S, d @ F)
        if t < 0.56:
            return ("land", W.BLUE if (i + h) % 3 else C, False, 0)
        curl = math.sin(5 * a + 3.2 * math.sin(4 * t)) * math.sin(7 * t)
        if curl > 0.42:
            return ("land", C if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        if curl < -0.42:
            return ("land", B if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("path", W.BLUE if (i + h) % 3 else A, (i + h) % 3 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    court(w)
    hall(w)
    fountains(w)
    garden(w)
    beds(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    court(w)
    hall(w)
    fountains(w)
    garden(w)
    beds(w)
    core(w)
    air.fill(w, "candle", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="palm")
    land.first(w, "hat", "head", "arm", "man", "wig", "shirt", "curtain", "bed", "drop", "lamp", "wire", "arch", "glass", "post", "cornice", "vault", "tile", "jet", "pool", "basin", "stem", "cone", "tub", "path", "land", "core", "core")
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
    "whole": look(F * 760 + S * 860 + UP * 860, UP * 560, 104, UP),
    "hall": look(G(0, 92, 285), G(0, 96, -260), 104, UP),
    "king": look(G(8, 112, -110), G(0, 74, -290), 104, UP),
    "mirrors": look(G(66, 116, 180), G(-88, 70, -10), 104, UP),
    "garden": look(W.unit(UP * 0.30 + F * 0.95 - S * 0.2) * (R + 290), W.unit(UP * -0.15 + F + S * 0.25) * (R + 30), 104, UP),
    "far": look(-F * 860 - S * 640 + UP * 560, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Upforthewedding", "cytoplasm": ("Redskirts", "layers"), "sky": "Veryloud"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Frond", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Fuchsia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Quetzal", "Space", 4), ("Argusianus", "Charge", 4), ("Ailurus", "Time", 4), ("Casuarius", "Mass", 2), ("Aphrodita", "Mass", 4))]
HIVES = []
