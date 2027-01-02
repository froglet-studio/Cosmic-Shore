"""A sky that is too small for the world this year.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "skyzip"
SEED = 4732
NAME = "Up to Here and No Further"
DESCRIPTION = "The sky has not been worn since last summer and it does not do up any more. Six people are pulling on the two sides and a man is sitting on the horizon. It has gone at the seam over the sea, and some of the night is showing through."
ORIGIN = {
    "maker": "a sky, not worn since last summer",
    "today": "six people, and a man to sit on the horizon",
    "needs": "it to breathe in",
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


TOP = 1010


def rise(d):
    return R + 12 + 6 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def gap(t):
    """it does not do up any more"""
    return 0.02 + 0.40 * smooth(-0.32, 1.15, t)


def shell(t, a, r=TOP):
    """a is how far round to the side"""
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(a) + S * math.sin(a))
    return d * r, d


def sky(w):
    n = 46
    for i in range(n):
        t = -1.42 + 2.84 * (i + 0.5) / n
        for e in (-1, 1):
            for j in range(9):
                a = e * (gap(t) + 0.062 * (j + 0.5))
                bulge = 14 * math.sin(4 * t + j) + 26 * math.exp(-j / 1.4)
                p, d = shell(t, a, TOP - 6 + min(24, bulge))
                split = e > 0 and math.hypot((t - 0.72) / 0.24, (j - 5.2) / 2.1)
                if e > 0 and split < 1:                           # it has gone at the seam, over the sea
                    if split > 0.62 and (i + j) % 2:
                        w.part = "thread"
                        w.plate(p, d, S, (9, 8, 58), C)
                    elif (i * 3 + j * 5) % 4 == 0:
                        w.part = "star"
                        w.plate(p + d * 48, d, F, (17, 9, 17), W.BLUE)
                    continue
                f = W.unit(-UP * math.sin(t) + F * math.cos(t))
                cloud = math.sin(3.1 * t + 0.9 * j * e) * math.cos(2.2 * t - 0.5 * j) > 0.42
                w.part = "sky"
                w.plate(p, d, f, (0.062 * TOP * 0.95, 13, 2.84 / n * TOP * math.cos(a) * 0.96), W.BLUE if cloud else (A if j < 7 else B))
    for i in range(62):                                           # the teeth
        t = -1.36 + 2.7 * i / 61
        for e in (-1, 1):
            if t < -0.36 and (i + (e > 0)) % 2:
                continue
            p, d = shell(t, e * (gap(t) - 0.016 * (t > -0.36)), TOP - 14)
            w.part = "tooth"
            w.plate(p, d, S, (18, 17, 34), C if t > -0.36 else (C if e > 0 else W.BLUE))


def pull(w):
    """breathe in"""
    p, d = shell(-0.28, 0.0, TOP - 42)
    f = W.unit(-UP * math.sin(-0.28) + F * math.cos(-0.28))
    w.part = "slider"
    for i in range(4):
        for j in (-1, 1):
            w.plate(p - f * 27 * i + S * (34 - 5 * i) * j, d, f, (46 - 5 * i, 19, 26), C)
    v = W.unit(-d + f * 0.55)
    for i in range(7):                                            # a tab about as long as the high street
        q = p + v * (32 + 28 * i)
        for j in (-1, 1):
            w.part = "tab"
            w.plate(q + S * 21 * j, W.unit(np.cross(S, v)), v, (17 if i < 6 else 38, 13, 27), W.BLUE if i % 3 == 1 else C)
    end = p + v * 232
    for k in range(3):                                            # and three on the rope
        c, g, f2, s2 = put_(0.42 + 0.17 * k, 34 * (k - 1))
        hand = c + g * 66
        m = 9
        for i in range(m):
            q = (i + 0.5) / m
            w.part = "rope"
            w.plate(end + (hand - end) * q, W.unit(np.cross(hand - end, S)), W.unit(hand - end), (7, 7, float(np.linalg.norm(hand - end)) / m * 0.94), W.BLUE)
        w.part = "folk"
        person(w, c, W.unit(g + f2 * 0.35), -f2, (B, C, A)[k], (W.BLUE, B, C)[k], (1.9, 1.9), 1.0)
    for e in (-1, 1):                                             # six people are pulling on the two sides
        for k in range(3):
            t = 0.12 + 0.34 * k
            top, d = shell(t, e * (gap(t) + 0.05), TOP - 26)
            c, g, f2, s2 = put_(t, e * (172 + 20 * k))
            hand = c + g * 96
            m = 10
            for i in range(m):
                q = (i + 0.5) / m
                w.part = "rope"
                w.plate(top + (hand - top) * q, f2, W.unit(hand - top), (8, 8, float(np.linalg.norm(hand - top)) / m * 0.94), W.BLUE if i % 2 else C)
            w.part = "folk"
            person(w, c, W.unit(g - s2 * 0.3 * e), W.unit(-s2 * e), (C, B, A)[k], (B, W.BLUE, C)[k], (2.7, 2.7), 1.25)
    c, d, f, s = put_(-1.36, 0)                                   # and a man is sitting on the horizon
    b = c + d * 26
    w.part = "man"
    for i in range(4):
        hoop(w, b + d * (18 + 32 * i), d, f, (74, 70, 58, 42)[i], (13, 12, 10, 8)[i], 33, 13, (B, B, B, W.BLUE) if i < 3 else (W.BLUE,), tilt=0.1)
    for i in range(3):
        a = -0.9 + 0.9 * i
        hoop(w, b + d * (172 + 34 * math.sin(a)), d, f, 37 * math.cos(a) + 3, 8, 27, 11, (C,), tilt=-a * 0.8)
    for e in (-1, 1):
        for i in range(4):
            w.part = "man"
            w.plate(b + s * 42 * e + f * (66 + 29 * i) + d * (12 - 3 * i), d, f, (37, 32, 28), C)
        w.plate(b + s * 42 * e + f * 184 + d * 16, f, d, (40, 24, 50), W.BLUE)
        w.part = "eye"
        w.plate(b + d * 178 + f * 42 + s * 15 * e, f, d, (10, 8, 13), B)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -0.1 < t < 1.05 and abs(y) < 262 or -1.8 < t < -0.95 and abs(y) < 130

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if d @ S > 0.72:
            w.part = "wave"
            for i in range(3):
                w.plate(c + f * (22 * i - 22) + d * (8 + 17 * (i == 1)), W.unit(d + f * 0.5 * (i - 1)), np.cross(d, f), (24, 8, 58), A if i else W.BLUE)
        elif k % 3:
            hs(w, c + d * 3, d, f, (B, W.BLUE, C)[k % 3], (C, B, B)[k % 3], 1 + (k * 5 % 4) // 2, 0.97, A)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (B, B, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        if d @ S > 0.7:
            return ("sea", A if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", ((B if d @ F > 0 else C) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(q)) < 0.16 else ((A if lat > -0.2 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sky(w)
    pull(w)
    rest(w)
    core(w)
    air.fill(w, "button", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "eye", "thread", "star", "tooth", "slider", "tab", "man", "folk", "rope", "sky", "wave", "window", "door", "house", "roof", "tree", "sea", "land", "core", "core")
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
    "whole": look(F * 1000 + UP * 480 + S * 300, UP * 560, 108, UP),
    "zip": look(at_(0.95, 60, 210)[0], shell(-0.3, 0.0, 900)[0], 112, F),
    "street": look(at_(1.05, -120, 130)[0], at_(-0.2, 30, 330)[0], 110, at_(0.5)[1]),
    "tab": look(at_(0.12, 160, 330)[0], shell(-0.2, 0.0, 880)[0], 106, at_(0.0)[1]),
    "split": look(at_(0.3, 170, 210)[0], shell(0.72, 0.62, 1000)[0], 108, F),
    "man": look(at_(-0.72, -80, 260)[0], at_(-1.4, 0, 90)[0], 106, at_(-1.0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Stitches", "cytoplasm": ("Meadow", "layers"), "sky": "River"}
FLORA = [
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Space", 4), ("Haliclystus", "Charge", 4), ("AntLion", "Time", 4), ("Porpita", "Mass", 4), ("Mola", "Charge", 2))]
HIVES = []
