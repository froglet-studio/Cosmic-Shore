"""A town square at three in the afternoon with four thousand pillows in it, and all of the feathers.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "threeoclockwhistle"
SEED = 4454
NAME = "Glasses Off, and Wait for the Whistle"
DESCRIPTION = "Nobody is in charge. It just says three o'clock, bring a pillow, take your glasses off, and do not hit anybody who has not got one. At one minute to three there were four thousand people standing about in a square looking as if they were waiting for a bus. Then somebody blew a whistle. Now you cannot see the other side for feathers, the statue is wearing a pillowcase, and a man in a very good suit is losing to somebody who is seven. You fly through the middle of it, and it is quite soft."
ORIGIN = {
    "maker": "nobody in particular",
    "today": "four thousand pillows and one whistle",
    "needs": "an ordinary Saturday",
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


def block(w, c, d, f, wide, deep, floors, hue, trim, glass=C):
    s = np.cross(d, f)
    nx, nz = max(2, round(wide / 46)), max(2, round(deep / 46))
    for h in range(floors):
        y = 28 + 56 * h
        for v, t, half, other, n in ((f, s, wide / 2, deep / 2, nx), (-f, s, wide / 2, deep / 2, nx), (s, f, deep / 2, wide / 2, nz), (-s, f, deep / 2, wide / 2, nz)):
            for k in range(n):
                x = 2 * half * ((k + 0.5) / n - 0.5)
                w.part = "wall"
                w.plate(c + v * other + t * x + d * y, v, d, (2 * half / n * 0.93, 9, 53), hue if (h + k) % 5 else W.BLUE)
                w.part = "pane"
                w.plate(c + v * (other + 7) + t * x + d * (y + 2), v, d, (20, 5, 32), glass if (h * 3 + k) % 4 else W.BLUE)
        if h == 0:
            w.part = "wall"
    w.part = "roof_"
    y = 56 * floors + 6
    for i in range(nx):
        for k in range(nz):
            w.plate(c + s * wide * ((i + 0.5) / nx - 0.5) + f * deep * ((k + 0.5) / nz - 0.5) + d * y, d, s, (deep / nz * 0.94, 9, wide / nx * 0.94), trim if (i + k) % 3 else W.BLUE)
    w.part = "edge"
    for v, t, half, other in ((f, s, wide / 2, deep / 2), (-f, s, wide / 2, deep / 2), (s, f, deep / 2, wide / 2), (-s, f, deep / 2, wide / 2)):
        w.plate(c + v * (other - 1) + d * (y + 14), v, t, (15, 7, 2 * half * 0.93), trim)
    return y


def rise(d):
    return table(d, 470, 1.0)


def way(q):
    return F * math.cos(q) + S * math.sin(q)


def pillow(w, c, n, along, k, hue):
    """fat in the middle and pointed at the corners"""
    n, along = W.unit(n), W.unit(along)
    side = np.cross(n, along)
    w.part = "pillow"
    w.plate(c, n, along, (32 * k, 17 * k, 44 * k), hue)
    for e in (-1, 1):
        for g in (-1, 1):
            w.plate(c + along * 25 * k * e + side * 18 * k * g, n, W.unit(along * e + side * g), (7 * k, 5 * k, 13 * k), hue)


def fight(w):
    n = 0
    for k in range(128):
        q, r = 2.39996 * k, 25.2 * math.sqrt(k + 9)
        if r > 286:
            continue
        n += 1
        c = G(r * math.cos(q), 1, r * math.sin(q))
        f = way(q + (2.2 if n % 2 else -0.94) + 0.5 * math.sin(3 * n))
        lean = W.unit(UP + f * 0.22 * math.sin(2.2 * n))
        up_ = n % 3 == 0
        person(w, c, lean, W.unit(f - lean * (f @ lean)), (A, C, B, W.BLUE)[n % 4], (B, W.BLUE, C)[n % 3], (2.8, 2.8) if up_ else ((1.9, 1.3), (1.2, 2.4))[n % 2], 0.76)
        if n % 2:
            p = c + lean * (112 if up_ else 66) + f * (-6 if up_ else 40)
            pillow(w, p, W.unit(lean + f * (0.2 if up_ else 1.2)), W.unit(f + np.cross(UP, f) * math.sin(n)), 0.72, (W.BLUE, C, W.BLUE, B)[(n // 2) % 4])


def flying(w):
    for k in range(46):                                           # and these have got away
        q, r = 2.39996 * k + 0.6, 46 * math.sqrt(k + 1)
        h = 170 + 210 * ((k * 0.618) % 1)
        n = W.unit(UP + way(3 * k) * 0.9)
        pillow(w, G(r * math.cos(q), h, r * math.sin(q)), n, turned(n, way(5 * k)), 0.95, (C, W.BLUE, B, W.BLUE)[k % 4])
    w.part = "feather"
    for k in range(1500):
        q = 2.39996 * k
        t = (k * 0.7549) % 1
        r = 325 * math.sqrt((k * 0.56984) % 1)
        h = 20 + 440 * t ** 1.25
        n = W.unit(UP + way(1.7 * k) * 0.8)
        w.plate(G(r * math.cos(q), h, r * math.sin(q)), n, turned(n, way(2.9 * k)), (6, 2.4, 19), W.BLUE if k % 5 else C)


def hero(w):
    """he won something, and now he has got a pillowcase on"""
    w.part = "column"
    for h in range(3):
        w.plate(G(0, 9 + 17 * h, 0), UP, F, (104 - 24 * h, 16, 104 - 24 * h), W.BLUE if h % 2 else C)
    for h in range(6):
        hoop(w, G(0, 74 + 38 * h, 0), UP, F, 19, 9, 37, 8, (B,), off=0.5 * (h % 2))
    w.plate(G(0, 294, 0), UP, F, (54, 13, 54), C)
    w.part = "hero"
    p = G(0, 301, 0)
    for e in (-1, 1):
        stick(w, p + S * 11 * e, p + S * 9 * e + UP * 48, 14, 14, C)
    w.plate(p + UP * 72, F, UP, (38, 22, 46), C)
    stick(w, p + UP * 88 + S * 20, p + UP * 140 + S * 46 + F * 14, 11, 11, C)
    stick(w, p + UP * 88 - S * 20, p + UP * 46 - S * 34, 11, 11, C)
    stick(w, p + UP * 120 + S * 36 + F * 12, p + UP * 214 + S * 62 + F * 18, 6, 6, B)
    w.plate(p + UP * 114, F, W.unit(UP + S * 0.15), (30, 26, 42), W.BLUE)


def palaces(w):
    n = 0
    for g in range(4):
        v = way(g * math.pi / 2)
        t = np.cross(UP, v)
        for k in range(2):
            n += 1
            hue, trim = ((B, C), (W.BLUE, A), (C, B), (A, C))[(g * 2 + k) % 4]
            y = block(w, G(0, 0, 0) + v * 372 + t * 118 * (2 * k - 1), UP, -v, 214, 92, 4 + (n % 2), hue, trim, C if hue != C else A)
            for m in range(4):
                n += 1
                person(w, G(0, y + 5, 0) + v * 344 + t * (118 * (2 * k - 1) + 46 * (m - 1.5)), UP, -v, (A, W.BLUE, B)[n % 3], C, ((2.7, 2.7), (0.4, 2.6))[n % 2], 0.7)
    w.part = "square"
    for i in range(20):
        for k in range(20):
            x, z = 46 * (i - 9.5), 46 * (k - 9.5)
            if math.hypot(x, z) < 452:
                w.plate(G(x, -4, z), UP, F, (43, 7, 43), A if (i + k) % 2 else W.BLUE)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.38

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, B, C)[k % 3], (C, A, B)[k % 3], 1.15, 2 + k % 3, C)
    spread(w, 104, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.42:
            return ("land", W.BLUE, False, 0)
        return ("land", B if d @ (F + S) > 0 else A, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    hero(w)
    fight(w)
    palaces(w)
    flying(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hero(w)
    fight(w)
    palaces(w)
    flying(w)
    town(w)
    core(w)
    air.fill(w, "gulls", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "hero", "hat", "arm", "man", "column", "pillow", "pane", "edge", "wall", "roof_", "feather", "square", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 560 + S * 560 + UP * 1090, UP * 680, 104, UP),
    "in": look(G(-230, 120, 70), G(60, 130, 0), 108, UP),
    "crowd": look(G(150, 190, -160), G(-60, 40, 40), 104, UP),
    "up": look(G(96, 160, 84), G(-20, 420, -10), 112, F),
    "roof": look(G(250, 400, 250), G(-40, 140, -40), 104, UP),
    "far": look(-F * 860 + S * 460 + UP * 860, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Chesswar", "cytoplasm": ("Showingoff", "clumps"), "sky": "Gauze"}
FLORA = [
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Time", 4), ("Lemur", "Mass", 3), ("Olm", "Space", 4), ("Chauliodus", "Charge", 4), ("Actias", "Mass", 4))]
HIVES = []
