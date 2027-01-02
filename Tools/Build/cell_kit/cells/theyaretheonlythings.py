"""Below the deck of an old ship in a big sea, with two hundred sailors asleep in hammocks, all of them hanging straight while the ship leans over.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theyaretheonlythings"
SEED = 4492
NAME = "They Are the Only Things That Are Straight"
DESCRIPTION = "There are eighteen inches for each of them, and nobody has ever fallen out. The ship goes right over on one side, and stops, and thinks about it, and comes back. The guns lean, the lamps lean, the buckets run down to one side and then run back again. But the hammocks all hang straight down, two hundred of them, like bats, and it is really the ship that is swinging. Somebody is snoring in the third row and somebody else is answering. The cat walks along the beam. In four hours a man will come down with a whistle, and he will be the least popular person in the world."
ORIGIN = {
    "maker": "a navy that was short of room",
    "today": "string, canvas and eighteen inches each",
    "needs": "a man with a whistle, in four hours",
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


RD = 640.0                                                        # the deck that you are standing on
HIGH = 224.0                                                      # and how far up the next one is
LEAN = 0.30


def rise(d):
    return R + 12 + 22 * math.sin(6 * (d @ F) + 2 * (d @ S)) * math.sin(5 * (d @ S) + 1) * (1 if d @ UP < 0.6 else 0.3)


def at_(t, z=0.0, y=0.0):
    """t along the ship, z across her, y up from the deck. she is leaning over"""
    d = W.unit(UP * math.cos(t) + F * math.sin(t))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    u = W.unit(d + S * LEAN)
    s = W.unit(np.cross(u, f))
    return d * RD + u * y + s * z, u, f, s, d


def half(t):
    """how wide she is"""
    return 262 * (1 - 0.72 * smooth(0.55, 1.02, t)) * (1 - 0.30 * smooth(0.6, 1.0, -t))


def ship(w):
    T0, T1, M = -0.94, 0.98, 27
    for m in range(M):
        t = T0 + (T1 - T0) * (m + 0.5) / M
        c, u, f, s, d = at_(t)
        H = half(t)
        L = RD * (T1 - T0) / M
        w.part = "deck"
        n = max(2, int(2 * H / 62))
        for i in range(n):
            w.plate(c + s * 2 * H * ((i + 0.5) / n - 0.5) - u * 5, u, f, (2 * H / n * 0.95, 9, L * 0.95), W.BLUE if (i + m) % 3 else C)
        w.part = "hull"
        for g in (-1, 1):
            for h in range(4):
                if h == 1 and m % 3 == 1 and abs(t) < 0.72:
                    continue                                      # the gun ports
                hh = HIGH / 4
                bul = (14, 20, 12, 0)[h]
                w.plate(c + s * (H + bul) * g + u * hh * (h + 0.5), W.unit(s * g + u * (0.12, 0, -0.12, -0.2)[h]), f, (hh * 0.95, 11, L * 1.02), (B, C, B, B)[h])
            w.plate(c + s * (H - 14) * g - u * 40, W.unit(s * g - u * 0.7), f, (72, 10, L * 0.98), B)
        w.part = "overhead"                                       # the next deck up. it has holes in it
        for i in range(n):
            if m % 5 == 2 and i in (n // 2, n // 2 - 1):
                continue
            w.plate(c + s * 2 * H * ((i + 0.5) / n - 0.5) + u * (HIGH + 6), u, f, (2 * H / n * 0.95, 9, L * 0.95), B if (i + m) % 5 else W.BLUE)
        if m % 2 == 0:
            w.part = "beam"
            k = max(2, int(2 * H / 90))
            for i in range(k):
                w.plate(c + s * 2 * H * ((i + 0.5) / k - 0.5) + u * (HIGH - 12), u, s, (18, 22, 2 * H / k * 0.96), B)


def sleepers(w):
    n = 0
    for i in range(12):                                           # two hundred of them, like bats
        t = -0.80 + 0.142 * i
        H = half(t) - 44
        k = int(2 * H / 74)
        for j in range(k + 1):
            z = 2 * H * (j / max(1, k) - 0.5)
            c, u, f, s, d = at_(t, z, HIGH - 26)
            if i % 2 == 0 and abs(z) < 26 and i in (4, 8):
                continue
            n += 1
            o = c - d * 74                                        # straight down, whatever she does
            hue = (A, A, W.BLUE)[n % 3]
            w.part = "hammock"
            for m in range(5):
                x = 21 * (m - 2)
                dip = 20 - 5.0 * (m - 2) ** 2
                q = o + f * x - d * dip * 0.55
                e = W.unit(f + d * 0.27 * (m - 2) * 0.55)
                v = W.unit(np.cross(S, e)) if np.cross(S, e) @ d > 0 else -W.unit(np.cross(S, e))
                w.plate(q, v, e, (30, 5, 20.5), hue)
                for g in (-1, 1):
                    w.plate(q + S * 18 * g + d * 7, W.unit(S * g - d * 0.7), e, (17, 5, 20.5), hue)
            w.part = "cord"
            for g in (-1, 1):
                a, b = o + f * 53 * g + d * 6, c + f * 64 * g + d * 2
                stick(w, a, b, 5, 5, C)
            w.part = "sleeper"
            w.plate(o + f * 32 + d * 10, d, f, (15, 14, 17), W.BLUE if hue == A else C)
            for m in range(2):
                w.plate(o + f * (6 - 22 * m) + d * (3 + m), d, f, (22, 14, 20), (B, C, W.BLUE)[n % 3])
            if n % 5 == 0:
                w.plate(o + S * 30 - d * 12 + f * 8, S, d, (9, 7, 34), B)       # an arm


def guns(w):
    for i in range(8):
        t = -0.60 + 0.213 * i
        for g in (-1, 1):
            c, u, f, s, d = at_(t, (half(t) - 64) * g)
            w.part = "gun"
            for m in range(4):
                hoop(w, c + s * g * (26 * m - 20) + u * 38, s * g, u, (16, 14, 12, 14)[m], 9, 25, 7, (W.BLUE, W.BLUE, B))
            w.plate(c + u * 17 - s * 8 * g, u, s, (28, 10, 62), C)
            for e in (-1, 1):
                w.plate(c + u * 8 + f * 19 * e - s * 24 * g, f, s, (17, 7, 17), C)
    for i in range(5):
        c, u, f, s, d = at_(-0.66 + 0.33 * i, 0, HIGH - 30)
        w.part = "lantern"
        w.plate(c - d * 20, f, d, (4, 4, 36), W.BLUE)
        hoop(w, c - d * 52, d, f, 13, 7, 24, 5, (C,))
        w.plate(c - d * 52, d, f, (11, 16, 11), A)
        w.plate(c - d * 37, d, f, (24, 5, 24), B)
    for i in range(7):                                            # the buckets have all run down to one side
        c, u, f, s, d = at_(-0.5 + 0.16 * i, -(half(0) - 118) * 1.0 + 13 * (i % 2))
        w.part = "bucket"
        hoop(w, c + u * 14, W.unit(u + f * 0.3 * (-1) ** i), f, 12, 8, 21, 5, (C, W.BLUE), tilt=-0.12)
    c, u, f, s, d = at_(0.26, 40, HIGH - 0)
    w.part = "mast"
    for t in (-0.40, 0.36):
        c, u, f, s, d = at_(t)
        for m in range(9):
            hoop(w, c + u * (18 + 40 * m), u, f, 21, 9, 38, 8, (C, C, W.BLUE) if m % 3 == 1 else (C,), off=0.5 * (m % 2))


def sea(w):
    for m in range(16):                                           # a big sea
        a = math.tau * m / 16
        t0 = -0.9 + 0.36 * (m // 3)
        z = (330 + 40 * (m % 2)) * (1 if m % 3 == 1 else -1)
        if m % 3 == 2:
            z *= 1.25
        d0 = W.unit(UP * math.cos(t0) + F * math.sin(t0) + S * z / RD)
        s0 = turned(d0, S)
        f0 = np.cross(d0, s0)
        w.part = "wave"
        for i in range(5):
            for j in range(3):
                h = 88 * math.cos((i - 2) * 0.5) * (0.35 + 0.32 * j)
                w.plate(d0 * (rise(d0) + h) + f0 * 46 * (i - 2) - s0 * 15 * j * math.copysign(1, z), W.unit(d0 * 0.5 + s0 * math.copysign(1, z)), f0, (34, 10, 44), A if j < 2 else W.BLUE)

    def paint(d, i, h):
        return ("sea", (A if (i // 2 + h) % 3 else C) if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 24)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(4 * lat + q) > -0.4 else (B, 0))


def build(w):
    sleepers(w)
    guns(w)
    ship(w)
    sea(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sleepers(w)
    guns(w)
    ship(w)
    sea(w)
    core(w)
    air.fill(w, "barrel", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="lamp")
    land.first(w, "cord", "sleeper", "lantern", "bucket", "hammock", "gun", "mast", "beam", "deck", "hull", "overhead", "wave", "sea", "core", "core")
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
    "whole": look(S * 960 + F * 300 + UP * 900, UP * 640, 104, UP),
    "row": look(at_(-0.72, 10, 74)[0], at_(-0.1, 10, 96)[0], 108, at_(-0.4)[1]),
    "under": look(at_(0.70, -60, 46)[0], at_(0.1, 10, 104)[0], 110, at_(0.4)[1]),
    "across": look(at_(0.05, -150, 70)[0], at_(-0.10, 160, 110)[0], 110, at_(0)[1]),
    "out": look(at_(0.86, 470, 160)[0], at_(0.0, 60, 90)[0], 104, UP),
    "far": look(-S * 900 - F * 420 + UP * 860, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Oceanliner", "cytoplasm": ("Treasurefleet", "layers"), "sky": "Edge"}
FLORA = [
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaHolly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "SeaLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Haliclystus", "Charge", 4), ("BoxJelly", "Time", 4), ("HorseshoeCrab", "Mass", 4), ("Balistoides", "Space", 4), ("MantisShrimp", "Space", 4))]
HIVES = []
