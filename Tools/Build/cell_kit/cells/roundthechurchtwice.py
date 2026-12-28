"""A village where the steam comes up out of the ground, and everybody lowers the dinner down a hole in a basket.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "roundthechurchtwice"
SEED = 4497
NAME = "It Is Twice Round the Church for an Egg"
DESCRIPTION = "Nobody here has ever bought a stove. There is a hole outside every door, with steam coming out of it, and it has been there longer than the door has. You put the dinner in a basket and you let it down on a string, and then you go for a walk. An egg is twice round the church. A cabbage is as far as the bridge and back, and a goose is Sunday. All the washing dries in ten minutes and smells of somebody's soup. In winter the cows come and stand in the main street. The ground hums, very low, about the same as a person does who is thinking."
ORIGIN = {
    "maker": "a volcano that never got round to it",
    "today": "a basket, some string and a walk",
    "needs": "people who like their cabbage soft",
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
    return table(d, 470, 1.0) if d @ UP > 0.4 else R + 10 + 26 * math.sin(4 * (d @ F) + 1) * math.sin(5 * (d @ S))


HOLES = ((60, 150), (190, 60), (170, -130), (-30, -210), (-200, -190), (-280, 20), (-190, 190), (30, 320), (330, 150), (300, -270), (60, -370), (-370, -130))


def church(w):
    w.part = "nave"
    for x in range(5):
        for g in (-1, 1):
            for h in range(3):
                if h == 1 and x in (1, 3):
                    w.plate(G(-150 + 34 * x, 48, 38 * g), S, UP, (14, 6, 27), C)
                    continue
                w.plate(G(-150 + 34 * x, 18 + 30 * h, 40 * g), S, F, (28, 8, 32), W.BLUE)
    for e in (-172, 6):
        for z in (-1, 0, 1):
            for h in range(4 if z == 0 else 3):
                if e > 0 and z == 0 and h == 0:
                    continue
                w.plate(G(e, 18 + 30 * h, 26 * z), F, S, (28, 8, 25), W.BLUE)
    w.part = "roof_"
    for x in range(5):
        for g in (-1, 1):
            for h in range(2):
                w.plate(G(-150 + 34 * x, 106 + 26 * h, (37 - 23 * h) * g), W.unit(UP * 0.7 + S * g), F, (33, 8, 32), B)
    w.part = "tower"
    for m in range(6):
        for v in (F, S, -F, -S):
            t = np.cross(UP, v)
            for g in (-1, 1):
                w.plate(G(-206, 18 + 34 * m, 0) + v * 30 + t * 15 * g, v, UP, (28, 9, 32), W.BLUE if m != 4 else A)
    for m in range(5):
        hoop(w, G(-206, 222 + 27 * m, 0), UP, F, 36 - 7.5 * m, 4 if m > 2 else 8, 30, 8, (B,), tilt=0.28)


def ovens(w):
    n = 0
    for k, (x, z) in enumerate(HOLES):
        c = G(x, 2, z)
        w.part = "hole"                                           # a hole outside every door
        hoop(w, c + UP * 9, UP, F, 25, 10, 20, 12, (B, W.BLUE))
        w.part = "steam"
        for m in range(8):                                        # and it goes straight up
            r = 13 + 7.5 * m
            o = c + UP * (54 + 43 * m) + F * 7 * math.sin(m + k) + S * 7 * math.cos(1.3 * m + k)
            hoop(w, o, UP, F, r, 6 + m, 28, 6, (A if m < 5 else W.BLUE,), tilt=-0.16, off=0.37 * m)
        a = 1.3 * k
        v = F * math.cos(a) + S * math.sin(a)
        person(w, c + v * 62, UP, -v, (C, B, C, W.BLUE)[k % 4], (A, C, B)[k % 3], (1.5, 1.5), 1.05)
        w.part = "string"
        stick(w, c + v * 28 + UP * 78, c + v * 3 + UP * 84, 5, 5, W.BLUE)
        stick(w, c + UP * 82, c + UP * 50, 4, 4, W.BLUE)
        w.part = "basket"
        hoop(w, c + UP * 38, UP, F, 11, 7, 17, 5, (C,), tilt=-0.15)
        w.plate(c + UP * 50, UP, F, (13, 11, 13), W.BLUE if k % 2 else C)
        v2 = F * math.cos(a + 2.2) + S * math.sin(a + 2.2)
        if k % 2 == 0:                                            # the cows come and stand in it
            cow(w, c + v2 * 66, W.unit(np.cross(UP, v2)), 0.85, W.BLUE if k % 4 else B)


def cow(w, c, f, k, hue):
    s = np.cross(UP, f)
    q = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * k
    w.part = "cow"
    for m in range(3):
        w.plate(q(-28 + 28 * m, 52), UP, f, (38 * k, 36 * k, 27 * k), hue if m != 1 else W.BLUE)
    for x in (-32, 32):
        for z in (-12, 12):
            w.plate(q(x, 17, z), f, UP, (10 * k, 10 * k, 32 * k), hue)
    w.plate(q(56, 66), UP, f, (22 * k, 24 * k, 27 * k), hue)
    w.plate(q(76, 60), UP, f, (16 * k, 16 * k, 12 * k), C)
    for z in (-1, 1):
        w.plate(q(52, 82, 13 * z), f, W.unit(s * z + UP * 0.6), (6 * k, 6 * k, 18 * k), C)


def walkers(w):
    for m in range(13):                                           # twice round the church, for an egg
        a = math.tau * m / 13
        x, z = -95 + 176 * math.cos(a), 96 * math.sin(a)
        if any(math.hypot(x - p, z - q) < 46 for p, q in HOLES):
            continue
        f = W.unit(-F * math.sin(a) * 176 + S * math.cos(a) * 96)
        person(w, G(x, 3, z), UP, f, (C, A, B)[m % 3], (B, W.BLUE, A)[m % 3], (0.8, -0.4), 0.86)


def village(w):
    w.part = "washing"                                            # it all dries in ten minutes
    for (x0, z0, x1, z1) in ((236, 96, 330, 60), (-120, -270, -10, -300), (-60, 250, -160, 270), (240, -190, 180, -260)):
        a, b = G(x0, 0, z0), G(x1, 0, z1)
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        for e in (a, b):
            w.plate(e + UP * 52, v, UP, (6, 6, 98), W.BLUE)
        for m in range(3):
            w.plate(a + v * L * (m + 0.8) / 3.6 + UP * 76, np.cross(UP, v), UP, (L / 3.6 * 0.8, 4, 40), (C, B, A)[m])

    def clear(d, x, z):
        if d @ UP > 0.35 and (math.hypot(x + 95, z) < 180 or any(math.hypot(x - p, z - q) < 88 for p, q in HOLES)):
            return True
        return False

    def put(k, d, x, z):
        f = turned(d, UP if d @ UP < 0.8 else F)
        if k % 5 == 4 and d @ UP < 0.4:                           # and in the hills as well
            c = d * (rise(d) + 4)
            w.part = "steam"
            for m in range(5):
                hoop(w, c + d * (22 + 42 * m), d, f, 12 + 9 * m, 6 + m, 30, 6, (A if m < 3 else W.BLUE,), tilt=-0.18, off=0.4 * m)
            return
        home(w, d, f, (C, W.BLUE, C)[k % 3], B, 1.3, 1, A)
    spread(w, 122, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("street", W.BLUE if (i + h) % 3 else C, False, 0)
        return ("land", (B if d @ F > -0.5 else A) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(5 * lat + 3 * math.sin(2 * q)) > 0.3 else (W.BLUE, 0))


def build(w):
    church(w)
    ovens(w)
    walkers(w)
    village(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    church(w)
    ovens(w)
    walkers(w)
    village(w)
    core(w)
    air.fill(w, "barrel", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="sheep")
    land.first(w, "string", "basket", "hat", "arm", "man", "cow", "hole", "nave", "tower", "roof_", "washing", "steam", "window", "house", "wall", "roof", "street", "land", "core", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 1080, UP * 660, 104, UP),
    "street": look(G(300, 120, -40), G(-120, 120, 0), 106, UP),
    "hole": look(G(150, 90, 240), G(40, 70, 130), 104, UP),
    "steam": look(G(120, 40, 60), G(120, 420, 90), 110, F),
    "round": look(G(-330, 210, 170), G(-80, 60, -20), 106, UP),
    "far": look(-F * 760 - S * 460 + UP * 960, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Itisthatway", "cytoplasm": ("Drop", "streams"), "sky": "Sayinggrace"}
FLORA = [
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Time", 4), ("Raphus", "Space", 4), ("Cockroach", "Time", 3), ("Gallus", "Charge", 4), ("Goose", "Mass", 3))]
HIVES = []
