"""two tides that arrived at once from both sides and are embarrassed
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "twotides"
SEED = 4791
NAME = "After You, No, I Was Early"
DESCRIPTION = "Two tides have come in at the same time, one from each side. There is only the one beach. They have stopped nose to nose with nine feet of sand between them, and a man on it in a deck chair. After you, says the left one. No, it says, I was early. The man has not turned over his page."
ORIGIN = {
    "maker": "two tides, and a mistake with the time",
    "today": "one beach",
    "needs": "somebody to go first",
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


def hs(w, c, u, f, hue, tile, fl=1, k=1.0, glass=None):
    """a house that can stand on anything"""
    s = np.cross(u, f)
    glass = glass if glass is not None else (C if hue != C else A)
    w.part = "roof"
    for e in (-1, 1):
        w.plate(c + (u * (48 * fl + 22) + s * 21 * e) * k, W.unit(u + s * 0.75 * e), f, (54 * k, 8 * k, 92 * k), tile)
    w.part = "door"
    w.plate(c + (f * 45 + u * 20) * k, f, u, (19 * k, 6 * k, 38 * k), tile)
    w.part = "window"
    for h in range(fl):
        for e in (-1, 1):
            for x in (-22, 22):
                w.plate(c + (s * 38 * e + f * x + u * (27 + 48 * h)) * k, s, u, (17 * k, 6 * k, 22 * k), glass)
            if h or e:
                w.plate(c + (f * 45 + s * 21 * e + u * (28 + 48 * h)) * k, f, u, (12 * k, 6 * k, 20 * k), glass)
    w.part = "house"
    for h in range(fl):
        for e in (-1, 1):
            w.plate(c + (s * 30 * e + u * (24 + 48 * h)) * k, s, f, (45 * k, 8 * k, 78 * k), hue)
            w.plate(c + (f * 37 * e + u * (24 + 48 * h)) * k, f, s, (45 * k, 8 * k, 50 * k), hue)


def rise(d):
    return R + 12


GAP = 84


def tide(w, e, hue):
    """leaning over, and stopped"""
    KEYS = ((470, 8), (400, 52), (330, 120), (262, 208), (198, 290), (138, 330), (86, 318), (58, 270), (70, 222))
    m, n = 17, 33

    def prof(u):
        q = u * (len(KEYS) - 1)
        i = min(int(q), len(KEYS) - 2)
        g = q - i
        k = [KEYS[max(0, min(len(KEYS) - 1, i + a))] for a in (-1, 0, 1, 2)]
        return tuple(0.5 * (2 * k[1][x] + (k[2][x] - k[0][x]) * g + (2 * k[0][x] - 5 * k[1][x] + 4 * k[2][x] - k[3][x]) * g * g + (3 * k[1][x] - k[0][x] - 3 * k[2][x] + k[3][x]) * g ** 3) for x in (0, 1))

    def pt(u, t):
        y, z = prof(u)
        k = 1 - 0.42 * (abs(t) / 1.35) ** 2.2 + 0.05 * math.sin(4 * t + e)
        return at_(t, e * (y + 30 * (abs(t) / 1.35) ** 2), z * k)[0]
    for i in range(m):
        u = (i + 0.5) / m
        for j in range(n):
            t = -1.35 + 2.7 * (j + 0.5) / n
            p = pt(u, t)
            a = pt(min(1, u + 0.5 / m), t) - pt(max(0, u - 0.5 / m), t)
            b = pt(u, t + 1.35 / n) - pt(u, t - 1.35 / n)
            nn = W.unit(np.cross(a, b))
            foam = i >= m - 2 or i == m - 3 and j % 2
            w.part = "foam" if foam else "tide"
            w.plate(p, nn, W.unit(a), (float(np.linalg.norm(b)) * 0.96, 13, float(np.linalg.norm(a)) * 0.96), W.BLUE if foam or (i * 3 + j) % 7 == 0 else hue)
    c, d, f, s = at_(0, 0, 0)                                     # nose to nose
    for k in (-1, 1):
        p = pt(0.80, 0.13 * k)
        w.part = "eye"
        g = W.unit(-s * e)
        w.plate(p + g * 28 + d * 6, g, d, (38, 12, 44), W.BLUE)
        w.plate(p + g * 37 + d * (2 if e > 0 else -4) + f * 6 * k, g, d, (15, 10, 19), C)
        w.plate(p + g * 26 + d * 42, g, W.unit(f * k + d * 0.4), (11, 13, 40), C)
    return pt


def beach(w):
    c, d, f, s = at_(0, 0, 0)                                     # the man, in a deck chair
    for i in range(5):
        q = i / 4
        w.part = "deckchair"
        w.plate(c + f * (52 - 104 * q) + d * (24 + 92 * q * q), W.unit(d + f * (0.1 + 0.9 * q)), W.unit(-f + d * (0.2 + 1.3 * q)), (72, 9, 33), C if i % 2 == 0 else W.BLUE)
    for e in (-1, 1):
        w.plate(c + s * 42 * e + d * 46, s, W.unit(f + d * 0.9), (10, 9, 112), W.BLUE)
    p = c + d * 58 - f * 16
    u = W.unit(d - f * 0.55)
    g = W.unit(f + d * 0.55)
    w.part = "man"
    for h in range(2):
        w.plate(p + u * (20 + 36 * h), g, u, (46, 26, 35), A if h else B)
    w.plate(p + u * 88, g, u, (28, 28, 30), C)
    w.plate(p + u * 108, u, g, (50, 7, 50), W.BLUE)
    w.plate(p + u * 118, u, g, (28, 15, 28), W.BLUE)
    for e in (-1, 1):
        w.plate(p + f * 46 + d * 4 + s * 13 * e, d, f, (17, 16, 62), B)
        w.plate(p + f * 84 - d * 16 + s * 13 * e, f, d, (17, 14, 38), C)
        w.plate(p + u * 48 + g * 32 + s * 28 * e, g, W.unit(g - s * 0.4 * e), (12, 12, 40), A)
        w.part = "book"
        w.plate(p + u * 58 + g * 62 + s * 19 * e, W.unit(g + s * 0.35 * e), u, (36, 7, 46), W.BLUE)
        w.part = "man"
    for k in range(18):                                           # everything else has run up the beach
        t = (0.42 + 0.115 * (k // 2)) * (1 if k % 2 else -1)
        c, d, f, s = at_(t, 26 * math.sin(2.7 * k), 0)
        g = f * (1 if k % 2 else -1)
        if k % 3 == 0:                                            # a crab
            w.part = "crab"
            w.plate(c + d * 17, d, s, (24, 14, 34), C)
            for e in (-1, 1):
                w.plate(c + d * 24 + s * 30 * e + g * 12, d, W.unit(g + s * 0.4 * e), (13, 9, 22), C)
                for i in (-1, 0, 1):
                    w.plate(c + d * 11 + s * 26 * e + f * 11 * i, W.unit(d + s * 0.8 * e), W.unit(s * e - d * 0.6), (5, 5, 18), C)
        elif k % 3 == 1:
            w.part = "man"
            person(w, c, d, g, (B, W.BLUE, A)[k // 3 % 3], C, (2.4, 1.0), 1.1)
        else:                                                     # and a castle, which has had it
            for i in range(4):
                a = math.tau * (i + 0.5) / 4
                q = c + (f * math.cos(a) + s * math.sin(a)) * 24
                w.part = "castle"
                hoop(w, q + d * 14, d, f, 11, 6, 26, 7, (C, C, W.BLUE), tilt=0)
            w.plate(c + d * 40, f, d, (4, 4, 40), W.BLUE)
            w.plate(c + d * 54 + s * 10, f, s, (12, 5, 17), B)


def rest(w):
    tide(w, -1, A)
    tide(w, 1, B)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return abs(t) < 1.62 and abs(y) < 540

    def put(k, d, x, z):                                          # what they each brought with them
        f = turned(d, S + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        hue = C if k % 2 else W.BLUE
        for i in range(4):
            q = (i - 1.5) / 1.5
            wide = 48 * (1 - 0.55 * max(0, q) ** 2)
            for e in (-1, 1):
                w.part = "boat"
                w.plate(c + f * 34 * (i - 1.5) + s * wide * 0.52 * e + d * 18, W.unit(s * e - d * 0.4 + f * 0.4 * max(0, q)), f, (34, 10, 33), hue)
        for h in range(4):
            w.part = "sail"
            w.plate(c + d * (52 + 33 * h) - f * 6, s, f, (31, 8, 86 - 20 * h), W.BLUE if hue != W.BLUE else C)
    spread(w, 182, clear, put)

    def paint(d, i, h):
        y = math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(y) < GAP + 12 and d @ UP > -0.4:
            return ("sand", C, False, 0)
        return ("sea", (A if y < 0 else B) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 48, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if lat < -0.1 else ((C if lat < 0.1 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    beach(w)
    rest(w)
    core(w)
    air.fill(w, "shell", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "eye", "book", "man", "crab", "deckchair", "castle", "foam", "tide", "sail", "boat", "sand", "sea", "land", "core", "core")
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
    "whole": look(F * 960 + UP * 780, UP * 500, 108, UP),
    "between": look(at_(1.02, 6, 150)[0], at_(0.1, 0, 130)[0], 110, at_(0.6)[1]),
    "man": look(at_(0.31, -30, 190)[0], at_(0, 0, 90)[0], 108, at_(0.2)[1]),
    "left": look(at_(0.34, 30, 330)[0], at_(-0.05, -60, 250)[0], 104, at_(0.2)[1]),
    "above": look(UP * 1080 + F * 160, UP * 480, 104, F),
    "out": look(at_(-1.62, 60, 230)[0], at_(-0.7, 0, 150)[0], 106, at_(-1.1)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Orbits", "cytoplasm": ("Seafront", "layers"), "sky": "Barometer"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpinyLobster", "Time", 4), ("CoconutCrab", "Mass", 4), ("Torpedo", "Space", 4), ("EagleRay", "Charge", 2), ("Puffer", "Space", 4))]
HIVES = []
