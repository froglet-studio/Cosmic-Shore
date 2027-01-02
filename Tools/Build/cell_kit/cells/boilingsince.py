"""A tea urn as tall as a church on a station platform in the snow, with the whole train out queueing at the taps.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "boilingsince"
SEED = 4499
NAME = "The Train Will Wait, but Not for Sugar"
DESCRIPTION = "It stops here for eleven minutes, and it has done since there was a train. Everybody gets down in slippers, with a glass, and runs. The urn is brass, and it has been boiling since before anybody's grandmother, and nobody has ever seen who lights it. There are nine taps. There is a little pot sitting on the top, keeping warm, which is as big as a house. It is thirty below, and your tea has a skin of ice on it by the time you get back to your door. The guard has a whistle in his mouth. He is having one as well."
ORIGIN = {
    "maker": "a very cold country with a very long railway",
    "today": "brass, a small fire and nine taps",
    "needs": "a glass, and slippers",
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


def urn(w):
    """a brass urn, and it has been boiling since before anybody's grandmother"""
    w.part = "brass"
    y = 8.0
    for r, h, n, t in ((112, 20, 20, 0.0), (96, 18, 18, 0.5), (66, 34, 13, 0.2), (58, 34, 12, 0.0), (72, 30, 14, -0.5), (104, 30, 19, -0.7), (130, 36, 24, -0.35), (142, 38, 26, -0.1), (144, 38, 26, 0.05), (136, 36, 25, 0.25), (118, 32, 22, 0.5), (94, 26, 17, 0.8)):
        for m in (0,):
            hoop(w, G(0, y + h / 2, 0), UP, F, r, n, h * 0.98, 13, (C, C, C, W.BLUE) if h == 38 else (C,), tilt=t, off=0.5 * (int(y) % 2))
        y += h * 0.93
    w.part = "band"
    for yy, r in ((262, 156), (300, 154)):
        hoop(w, G(0, yy, 0), UP, F, r, 30, 9, 9, (B,))
    w.part = "chimney"
    for m in range(4):
        hoop(w, G(0, y + 14 + 27 * m, 0), UP, F, 46 - 3 * (m % 2), 11, 26, 12, (B, W.BLUE))
    y += 118
    w.part = "pot"                                                # a little pot on the top, as big as a house
    for i, (r, t) in enumerate(((48, -0.6), (60, -0.2), (58, 0.3), (40, 0.8))):
        hoop(w, G(0, y + 12 + 23 * i, 0), UP, F, r, 14, 24, 10, (A, A, W.BLUE) if i == 1 else (A,), tilt=t, off=0.5 * (i % 2))
    w.plate(G(0, y + 104, 0), UP, F, (50, 9, 50), A)
    w.plate(G(0, y + 120, 0), UP, F, (20, 20, 20), C)
    for m in range(4):
        w.plate(G(64 + 16 * m, y + 34 + 17 * m, 0), W.unit(UP - F), W.unit(F + UP), (17, 15, 23), A)
    for m in range(6):
        a = -1.2 + 0.48 * m
        w.plate(G(-58 - 38 * math.cos(a), y + 46 + 36 * math.sin(a), 0), S, W.unit(F * math.sin(a) + UP * math.cos(a)), (12, 14, 19), A)
    w.part = "steam"
    for m in range(4):
        hoop(w, G(118 + 12 * m, y + 112 + 22 * m, 5 * m), UP, F, 12 + 8 * m, 6 + m, 20, 6, (W.BLUE,), tilt=-0.2)
    w.part = "handle"
    for g in (-1, 1):
        for m in range(7):
            a = -1.35 + 0.45 * m
            w.plate(G(0, 282 + 62 * math.sin(a), (146 + 58 * math.cos(a)) * g), F, W.unit(-S * g * math.sin(a) + UP * math.cos(a)), (15, 18, 29), B)


def taps(w):
    for k in range(9):                                            # nine taps
        a = math.tau * (k + 0.5) / 9
        v = F * math.cos(a) + S * math.sin(a)
        s = np.cross(UP, v)
        o = G(0, 0, 0)
        w.part = "tap"
        for m in range(3):
            w.plate(o + v * (150 + 24 * m) + UP * 192, UP, v, (17, 17, 23), C)
        w.plate(o + v * 210 + UP * 174, v, UP, (15, 15, 30), C)
        w.plate(o + v * 182 + UP * 214, v, UP, (7, 7, 24), B)
        w.plate(o + v * 182 + UP * 229, v, s, (8, 8, 42), B)
        w.part = "tea"
        for m in range(2):
            w.plate(o + v * 210 + UP * (142 - 30 * m), v, UP, (7, 7, 28), A)
        w.part = "glass"
        c = o + v * 210 + UP * 82
        hoop(w, c, UP, v, 13, 7, 25, 4, (W.BLUE,))
        w.plate(c - UP * 4, UP, v, (15, 14, 15), A)
        for m in range(6):                                        # everybody gets down in slippers, and runs
            x = 246 + 38 * m
            bend = 0.05 * m * m * (1 if k % 2 else -1) * 7
            if x > 440:
                continue
            p = o + v * x + s * bend + UP * 3
            person(w, p, W.unit(UP - v * (0.18 if m > 3 else 0)), -v, (B, A, W.BLUE, C)[(k + m) % 4], (C, W.BLUE, B)[(k * 2 + m) % 3], (1.4, 0.4) if m else (1.5, 1.5), 0.84)


def train(w):
    # it goes round the edge of the world, and it is waiting
    for m in range(13):
        a = math.tau * m / 16 - 0.6
        q = 1.03
        d = W.unit(UP * math.cos(q) + (F * math.cos(a) + S * math.sin(a)) * math.sin(q))
        f = W.unit(-F * math.sin(a) + S * math.cos(a))
        s = np.cross(d, f)
        c = d * (rise(d) + 6)
        L = (R + 30) * math.sin(q) * math.tau / 16
        if m == 12:
            w.part = "engine"
            for i in range(5):
                hoop(w, c + d * 62 + f * (26 * i - 34), f, d, 31, 10, 25, 9, (B, B, C) if i == 2 else (B,))
            for i in range(3):
                hoop(w, c + d * (102 + 20 * i) + f * 48, d, f, 11 + 4 * (i == 2), 6, 19, 6, (B,))
            w.plate(c + d * 78 - f * 64, d, f, (68, 66, 40), B)
            w.plate(c + d * 118 - f * 64, d, f, (80, 8, 56), C)
            for i in range(4):
                hoop(w, c + d * (184 + 34 * i) + f * (48 - 16 * i), d, f, 17 + 8 * i, 6 + i, 28, 6, (W.BLUE,), tilt=-0.2)
        else:
            w.part = "coach"
            for g in (-1, 1):
                for h in range(3):
                    for i in range(4):
                        if h == 1:
                            w.plate(c + s * 32 * g + d * (24 + 27 * h) + f * L * 0.9 * ((i + 0.5) / 4 - 0.5), s, f, (15, 6, L * 0.9 / 4 * 0.6), W.BLUE)
                            continue
                        w.plate(c + s * 33 * g + d * (24 + 27 * h) + f * L * 0.9 * ((i + 0.5) / 4 - 0.5), s, f, (25, 9, L * 0.9 / 4 * 0.96), A if h else B)
                w.plate(c + s * 21 * g + d * 100, W.unit(d + s * g * 0.5), f, (43, 7, L * 0.92), W.BLUE)
        w.part = "wheel"
        for i in (-1, 1):
            for g in (-1, 1):
                hoop(w, c + f * L * 0.3 * i + s * 26 * g + d * 6, s, f, 9, 6, 6, 6, (C,))


def country(w):
    def clear(d, x, z):
        return d @ UP > 0.30

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (rise(d) + 4)
        if k % 4 == 0:
            home(w, d, f, C, W.BLUE, 1.2, 1, A)
            return
        w.part = "fir"
        for m in range(4):
            hoop(w, c + d * (26 + 27 * m), d, f, 36 - 8.4 * m, 8 - m, 30, 9, (B, B, W.BLUE), tilt=0.75, off=0.5 * (m % 2))
    spread(w, 108, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("platform", W.BLUE if (i + h) % 4 else B, False, 0)
        return ("snow", (A if d @ F > 0.25 else C) if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(6 * q + 4 * lat) > 0.5 else (W.BLUE, 0))


def build(w):
    urn(w)
    taps(w)
    train(w)
    country(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    urn(w)
    taps(w)
    train(w)
    country(w)
    core(w)
    air.fill(w, "teapot", "train", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="cup")
    land.first(w, "glass", "tea", "tap", "hat", "arm", "man", "handle", "steam", "pot", "band", "chimney", "brass", "wheel", "engine", "coach", "fir", "window", "house", "wall", "roof", "platform", "snow", "core", "core")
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
    "whole": look(F * 760 + S * 460 + UP * 1130, UP * 700, 104, UP),
    "up": look(G(330, 60, 60), G(0, 300, 0), 108, UP),
    "tap": look(G(290, 190, 160), G(150, 120, 40), 104, UP),
    "pot": look(G(150, 420, 220), G(0, 500, 0), 104, UP),
    "train": look(G(330, 200, 330), G(300, 0, 480), 108, UP),
    "far": look(-F * 800 - S * 420 + UP * 1000, UP * 680, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Exactchange", "cytoplasm": ("Snowflake", "layers"), "sky": "Notgettingup"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Mass", 3), ("Musca", "Charge", 4), ("Myrmecobius", "Time", 4), ("Tapirus", "Space", 2), ("Gallus", "Time", 4))]
HIVES = []
