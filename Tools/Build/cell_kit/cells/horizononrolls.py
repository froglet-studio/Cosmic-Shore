"""The yard where the horizon is kept in rolls, and cut to length for whoever needs one.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "horizononrolls"
SEED = 4638
NAME = "How Much Do You Need, and Is It for the Sea"
DESCRIPTION = "They come in two sorts, flat and hilly. A man unrolls it along the floor with his foot, and there is a brass ruler on the edge of the world. The sea sort is the most popular and a bit dearer. An artist wants one with nothing on it. There is an end of a mountain one going cheap, but it has a train on it. You have to carry it level or it all runs down to one side. Fly between the rolls, stood up on end like a wood, and out along the one that is being cut."
ORIGIN = {
    "maker": "a firm that has always done it",
    "today": "a great many horizons, by the yard",
    "needs": "a man with one foot to spare",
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
    return table(d, 392, 1.1) + smooth(0.75, 0.45, d @ UP) * 8 * math.sin(9 * (d @ X)) * math.cos(8 * (d @ Z))


def roll(w, c, v, r, long_, hue, edge_, k):
    """there is a good deal on one of these"""
    e = turned(v, F + S * 0.3)
    g = np.cross(v, e)
    m = max(6, int(math.tau * r / 31))
    n = max(2, int(long_ / 45))
    for h in range(n):
        for j in range(m):
            q = math.tau * (j + 0.5 * (h % 2)) / m
            o = e * math.cos(q) + g * math.sin(q)
            w.part = "roll"
            w.plate(c + v * long_ * (h + 0.5) / n + o * r, o, v, (math.tau * r / m * 0.92, 9, long_ / n * 0.95), hue if h < n - 1 or j % 2 else edge_)
    w.part = "end"                                                # you can count the turns
    for ring in range(1, max(2, int(r / 15))):
        rr = r - 14 * ring
        if rr > 7:
            hoop(w, c + v * (long_ - 5 + 6 * ring), v, e, rr, max(5, int(math.tau * rr / 22)), 10, 7, (edge_, W.BLUE) if ring % 2 else (hue,))


def hills(x, k=0.0):
    return 34 + 22 * math.sin(x / 41 + k) + 13 * math.sin(x / 19 + 2 * k)


def counter(w):
    """the hilly sort. He does it with his foot"""
    n = 13
    for i in range(n):
        x = -372 + 40 * i
        for j in range(3):
            w.part = "strip"
            w.plate(G(x, 9, 38 * j - 38), UP, F, (36, 6, 38), (A, W.BLUE, A)[j] if i % 2 else (W.BLUE, A, A)[j])
        w.part = "skyline"
        for q, z in ((0.0, -40), (1.7, 0)):
            h = hills(x, q)
            v = W.unit(F * 40 + UP * (hills(x + 20, q) - hills(x - 20, q)))
            w.plate(G(x, 12 + h / 2, z), S, UP, (36, 7, h - 6), (C, W.BLUE)[i % 2] if q else (B if i % 2 else C))
            w.plate(G(x, 17 + h, z), np.cross(v, S), v, (17, 7, 41), A)
        if i % 3 == 1:
            w.part = "hut"
            c = G(x, 21 + hills(x, 1.7), 0)
            w.plate(c + UP * 10, F, UP, (19, 19, 18), W.BLUE)
            for e in (-1, 1):
                w.plate(c + UP * 25 + F * 6 * e, W.unit(UP + F * e), S, (17, 5, 24), C)
    r = 47
    c = G(186, 9 + r, -72)                                        # and the rest of it is on here
    roll(w, c, S, r, 144, C, B, 0)
    w.part = "man"
    person(w, G(132, 14, 92), UP, W.unit(F - S * 0.3), B, C, (1.0, 1.0), 1.15)
    w.plate(G(152, 32, 77), W.unit(UP - F), W.unit(F + UP * 0.4), (15, 13, 44), B)
    w.part = "shears"                                             # as long as that, please
    for e in (-1, 1):
        a = G(-150, 30, 118)
        v = W.unit(-S + F * 0.33 * e)
        for h in range(4):
            w.plate(a + v * (40 * h - 26), W.unit(UP + F * 0.2 * e), v, (15 - 2.5 * h, 6, 38), W.BLUE if h % 2 else C)
        hoop(w, a - v * 66, UP, v, 18, 7, 17, 8, (B,), tilt=0)
    person(w, G(-140, 8, 205), UP, W.unit(-S), C, A, (1.3, 1.3), 1.15)


def wood(w):
    """stood up on end, or the sea sort all runs down to one side"""
    k = 0
    for ring, (rad, m) in enumerate(((352, 19), (268, 13), (190, 9))):
        for j in range(m):
            q = math.tau * (j + 0.5 * ring) / m + 0.12
            x, z = rad * math.cos(q), rad * math.sin(q)
            if abs(z) < 108 or (abs(x + 140) < 74 and 90 < z < 250):
                continue
            k += 1
            r = 25 + 5 * ((k * 5) % 4)
            tall = 150 + 46 * ((k * 7) % 5) - 22 * ring
            v = W.unit(UP + (F * math.sin(2.1 * k) + S * math.cos(1.7 * k)) * 0.07)
            roll(w, G(x, 5, z), v, r, tall, (A, C, B, W.BLUE, A)[k % 5], (B, W.BLUE, C, A, C)[k % 5], k)
            w.part = "label"
            o = -(F * math.cos(q) + S * math.sin(q))
            w.plate(G(x, 108, z) + o * (r + 15), o, UP, (17, 5, 27), C if k % 5 not in (1,) else B)
    w.part = "man"                                                # one with nothing on it
    person(w, G(-318, 8, -84), UP, F, W.BLUE, A, (0.7, 2.5), 1.1)
    for i, (x, z) in enumerate(((60, 118), (92, 134), (30, -112), (300, 30), (322, -36))):
        person(w, G(x, 8, z), UP, W.unit(-F * (1 if x > 200 else 0.2) - S * (0.4 if z > 0 else -0.8)), (C, A, B)[i % 3], (B, C, A)[i % 3], (2.4, 0.5) if i % 2 else (0.7, 0.7), 1.0)


def offcut(w):
    """an end of a mountain, going cheap, but it has a train on it"""
    d = W.unit(UP * 0.12 + F * 0.93 + S * 0.35)
    f = turned(d, S)
    s = np.cross(d, f)
    c = d * rise(d)
    w.part = "mountain"
    for i in range(9):
        x = 42 * i - 168
        h = 236 - abs(x) * 1.05 + 17 * math.sin(2.2 * i)
        m = max(1, int(h / 45))
        for j in range(m):
            for e in (-1, 1):
                w.plate(c + f * x + d * h * (j + 0.5) / m + s * e * (46 - 34 * (j + 0.5) / m), W.unit(s * e + d * 0.35), d, (40, 9, h / m * 0.94), W.BLUE if j == m - 1 and h > 140 else (B, C)[(i + j) % 2] if e < 0 else (B, A)[(i + j) % 2])
    w.part = "train"
    for i in range(5):
        x = 50 * i - 100
        p = c + f * x + s * 78 + d * (88 + 0.17 * x)
        v = W.unit(f + d * 0.17)
        n = np.cross(s, v)
        n = n if n @ d > 0 else -n
        w.plate(p, n, v, (22, 21, 39), C if i % 2 == 0 else A)
        w.plate(p + n * 17, n, v, (27, 6, 43), W.BLUE)
        w.plate(p - n * 17, n, v, (30, 6, 49), B)


def yard(w):
    m0 = W.unit(UP * 0.12 + F * 0.93 + S * 0.35)

    def clear(d, x, z):
        return d @ UP > 0.42 or d @ m0 > 0.86

    def put(k, d, x, z):
        f = turned(d, UP * math.cos(k) + (F + S * 0.4) * math.sin(k))
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 5 == 4:
            home(w, d, f, (W.BLUE, B)[k % 2], C, 1.0, 1 + k % 2, A)
            return
        r = 21
        hue = (A, B, C)[k % 3]
        for a, b in ((-1, 0), (1, 0), (0, 1.75)):                 # these are waiting for the van
            roll(w, c + d * (r + 6 + b * 23) + s * 27 * a - f * 58, f, r, 116, hue, W.BLUE if a else C if hue != C else B, k)
    spread(w, 82, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.72:
            a = d @ F
            return ("floor", (B if (i + h) % 2 else W.BLUE), False, 0)
        if d @ UP > 0.66:
            return ("floor", C if i % 2 else W.BLUE, False, 0)    # the brass ruler
        return ("floor", (B, A, W.BLUE, B, C)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat - 0.08 * math.sin(4 * q)) < 0.12 else ((A if int(q * 6) % 2 else W.BLUE) if lat < 0 else (B if int(q * 6) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    counter(w)
    wood(w)
    offcut(w)
    yard(w)
    core(w)
    air.fill(w, "scissors", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="parcel")
    land.first(w, "man", "hut", "shears", "label", "train", "skyline", "strip", "end", "roll", "mountain", "window", "door", "house", "roof", "floor", "core", "core")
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
    "whole": look(-F * 720 + S * 540 + UP * 900, UP * 610, 104, UP),
    "strip": look(G(-410, 130, 40), G(120, 40, -10), 104, UP),
    "wood": look(G(-134, 110, 148), G(300, 110, 60), 106, UP),
    "man": look(G(20, 140, -50), G(190, 50, 10), 104, UP),
    "mountain": look(F * 880 + S * 80 + UP * 260, W.unit(UP * 0.12 + F * 0.93 + S * 0.35) * 560, 104, UP),
    "down": look(G(60, 430, -60), G(-60, 0, 20), 106, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Itwaslikethat", "cytoplasm": ("Workbench", "clumps"), "sky": "Thatsnotoneofus"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "RockJasmine", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.2},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wobbegong", "Time", 4), ("Uca", "Space", 4), ("Zalophus", "Charge", 2), ("EagleRay", "Mass", 2), ("Tursiops", "Time", 2))]
HIVES = []
