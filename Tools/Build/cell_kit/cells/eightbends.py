"""One short road with eight bends in it, because straight down was too steep.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "eightbends"
SEED = 4536
NAME = "Second Gear, and Do Not Look at the Flowers"
DESCRIPTION = "The steepest street in the city, laid in red brick and folded eight times down one hill, with banks of hydrangeas in every fold, tall painted houses up both sides, and eleven cars creeping down it nose to tail. Fly down it bend by bend."
ORIGIN = {
    "maker": "a doctor who could not get up it",
    "today": "eight bends, and a great many flowers",
    "needs": "a lower gear than you have got",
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
    return table(d, 440, 0.9)


TILT = 0.52                                                       # one in two, nearly
DOWN = W.unit(F - UP * TILT)
UPP = W.unit(np.cross(S, DOWN)) * (1 if np.cross(S, DOWN) @ UP > 0 else -1)
HEAD = G(-330, 372, 0)


def H_(u, z, y=0.0):
    """u down the hill, z across it, y off it"""
    return HEAD + DOWN * u + S * z + UPP * y


STEP = 82.0


def way(t):
    """where the road is: t in bends"""
    k = min(7, int(t))
    q = t - k
    z = (1 if k % 2 else -1) * 118 * math.cos(math.pi * q)
    return 44 + STEP * (t + 0.12 * math.sin(math.tau * q)), z


def road(w):
    n = 104
    w.part = "road"
    for i in range(n):
        t = 8 * (i + 0.5) / n
        a, b = way(t - 0.04), way(t + 0.04)
        v = W.unit(DOWN * (b[0] - a[0]) + S * (b[1] - a[1]))
        u, z = way(t)
        o = np.cross(UPP, v)
        for e in (-1, 1):
            w.plate(H_(u, z, 9) + o * 13 * e, UPP, v, (23, 8, 27), C)
    w.part = "kerb"
    for i in range(n):
        t = 8 * (i + 0.5) / n
        a, b = way(t - 0.04), way(t + 0.04)
        v = W.unit(DOWN * (b[0] - a[0]) + S * (b[1] - a[1]))
        u, z = way(t)
        o = np.cross(UPP, v)
        for e in (-1, 1):
            w.plate(H_(u, z, 14) + o * 30 * e, UPP, v, (6, 13, 23), W.BLUE)
    w.part = "car"
    for i in range(11):                                           # nobody is overtaking anybody
        t = 0.35 + 0.7 * i
        a, b = way(t - 0.05), way(t + 0.05)
        v = W.unit(DOWN * (b[0] - a[0]) + S * (b[1] - a[1]))
        u, z = way(t)
        w.plate(H_(u, z, 23), UPP, v, (23, 13, 44), (B, A, W.BLUE)[i % 3])
        w.plate(H_(u, z, 37) - v * 3, UPP, v, (20, 12, 22), W.BLUE if i % 3 != 2 else B)
        for e in (-1, 1):
            w.plate(H_(u, z, 23) + v * 25 + np.cross(UPP, v) * 7 * e, v, UPP, (7, 5, 7), C)


def flowers(w):
    w.part = "flower"
    k = 0
    for j in range(17):
        for i in range(22):
            u, z = 30 + 40 * j, -168 + 16 * i
            near = min(math.hypot(u - way(0.05 * m)[0], z - way(0.05 * m)[1]) for m in range(161))
            if near < 43 or u > 700:
                continue
            k += 1
            hue = B if (j // 2) % 2 else A
            w.plate(H_(u, z, 17 + 5 * math.sin(k)), W.unit(UPP + S * 0.4 * math.sin(2.1 * k) + DOWN * 0.4 * math.cos(1.7 * k)), S, (15, 13, 14), hue if k % 4 else W.BLUE)
    w.part = "bank"
    for j in range(16):
        for i in range(9):
            w.plate(H_(24 + 46 * j, -172 + 43 * i, -4), UPP, DOWN, (41, 9, 43), A if (i + j) % 3 else W.BLUE)


def houses(w):
    for e in (-1, 1):                                             # and every one of them has a front step that is not level
        for j in range(8):
            u = 40 + 88 * j
            p = H_(u, 236 * e, 0)
            base = p - UP * 34
            hue = (C, W.BLUE, B, A)[(j + (e > 0)) % 4]
            high = 128 + 16 * ((3 * j) % 4)
            w.part = "window"
            for h in range(3):
                for g in (-1, 1):
                    w.plate(base + UP * (62 + 38 * h) - S * 49 * e + F * 17 * g, S, UP, (16, 6, 24), A if hue is not A else C)
            w.part = "house"
            for h in range(2):
                for g in (-1, 1):
                    w.plate(base + UP * high * (0.25 + 0.5 * h) + S * 40 * g, S, F, (high * 0.47, 9, 68), hue)
                    w.plate(base + UP * high * (0.25 + 0.5 * h) + F * 34 * g, F, S, (high * 0.47, 8, 70), hue)
            w.part = "roof"
            for g in (-1, 1):
                w.plate(base + UP * (high + 20) + F * 20 * g, W.unit(UP + F * 0.95 * g), S, (54, 8, 98), B if hue is not B else W.BLUE)
            w.plate(base + UP * (high + 44) + S * 24, F, UP, (15, 15, 42), W.BLUE)
    for i in range(5):
        u, z = 60 + 140 * i, 171 * (1 if i % 2 else -1)
        person(w, H_(u, z, 6), UP, W.unit(-S * z), (A, C, B)[i % 3], W.BLUE, (0.3, 2.2), 0.72)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.5

    def put(k, d, x, z):
        home(w, d, turned(d, F if k % 2 else UP), (C, W.BLUE, B)[k % 3], (B, C, W.BLUE)[k % 3], 1.25, 1 + k % 3, A)
    spread(w, 138, clear, put)

    def paint(d, i, h):
        return ("pavement", (A if d @ UP > 0.6 else B if d @ S > 0 else C) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(((lat * 5) % 2) - 1 - 0.8 * math.sin(2 * q)) < 0.4 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    road(w)
    flowers(w)
    houses(w)
    town(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="pot")
    land.first(w, "hat", "arm", "man", "car", "kerb", "road", "flower", "bank", "window", "house", "roof", "wall", "pavement", "core", "core")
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
    "whole": look(F * 780 + S * 260 + UP * 1010, UP * 640, 100, UP),
    "down": look(H_(-60, 10, 130), H_(420, 0, 0), 104, UP),
    "bend": look(H_(560, -40, 70), H_(180, 30, 20), 104, UP),
    "bottom": look(G(400, 120, 20), H_(250, 0, 30), 98, UP),
    "side": look(H_(330, 150, 160), H_(330, -160, 20), 106, UP),
    "far": look(-F * 700 + S * 520 + UP * 900, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Trellis", "cytoplasm": ("Petal", "streams"), "sky": "Loweryet"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Mass", 4), ("Hedgehog", "Space", 2), ("Gallus", "Charge", 4), ("Goose", "Time", 4), ("Dryocopus", "Mass", 4))]
HIVES = []
