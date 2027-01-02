"""Enormous white letters standing on a hillside above a town, with one of them blown over.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theohasfallenover"
SEED = 4487
NAME = "The Second O Has Fallen Over Again"
DESCRIPTION = "They were only meant to stay up for a year and a half. They are as high as five floors, and behind, where nobody looks, they are all telegraph poles and tin and string. From down in the town it says something splendid. From up here it is a row of sheds. Last night it blew, and the second O went over on its back, and now it looks as if the hill is surprised. A lorry has come up the track with ropes. Two of them are pulling, one is pushing, and somebody down in the town is holding a telephone and saying left a bit."
ORIGIN = {
    "maker": "somebody who was selling the houses underneath",
    "today": "tin, telegraph poles and a great deal of string",
    "needs": "a man with a telephone, saying left a bit",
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
    t = math.atan2(d @ F, d @ UP)
    z = d @ S
    if abs(t) > 2.2:
        return R + 8
    ridge = 150 * math.exp(-((t - 0.05) / 0.36) ** 2) * (1 - 0.35 * z * z)      # the hill goes from one side to the other
    return R + 10 + ridge + 10 * math.sin(9 * z + 3 * t) * math.exp(-(t / 0.6) ** 2)


def at_(t, z, h=0.0):
    q = z / (R + 60)
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    f = W.unit(f - d * (f @ d))
    return d * (rise(d) + h), d, f


# each one is made of straight bits on a grid, 4 wide and 6 high
GL = {"B": ((0, 0, 0, 6), (0, 6, 3, 6), (3, 6, 3.4, 3.2), (0, 3, 3.2, 3), (3.4, 3, 3.6, 0.2), (0, 0, 3.4, 0)),
      "O": ((0, 0.6, 0, 5.4), (0.4, 6, 3.6, 6), (4, 5.4, 4, 0.6), (3.6, 0, 0.4, 0)),
      "M": ((0, 0, 0, 6), (0.2, 5.8, 2, 2.6), (2, 2.6, 3.8, 5.8), (4, 6, 4, 0)),
      "L": ((0, 0, 0, 6), (0.3, 0, 3.8, 0))}
SC = 33.0


def letter(w, c, u, r, ch, hue):
    """u is up the letter, r is the way that you read it"""
    n = W.unit(np.cross(u, r))
    w.part = "letter"
    for x0, y0, x1, y1 in GL[ch]:
        a, b = c + r * (x0 - 2) * SC + u * (y0 * SC + 8), c + r * (x1 - 2) * SC + u * (y1 * SC + 8)
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        k = max(1, round(L / 44))
        for m in range(k):
            w.plate(a + v * L * (m + 0.5) / k, n, v, (37, 10, L / k * 0.96), hue)


def sign(w):
    """up here it is a row of sheds"""
    for m, ch in enumerate("BLOOM"):
        z = 172 * (m - 2)
        g0, d, f = at_(0.26, -z)                                  # from in front of it, the first one is on the left
        d, f, r = UP, F, -S                                       # and they are all in one line, or nobody could read it
        c = UP * (R + 128) + F * (g0 @ F) - S * z * 1.0
        if m == 3:                                                # and this one went over on its back
            u = W.unit(-f + d * 0.34)
            letter(w, c + d * 26 + f * 60, u, r, ch, C)
            w.part = "rope"
            for g in (-1, 1):
                a = c + d * 26 + f * 60 + u * 6 * SC + r * 1.4 * SC * g
                b = c + d * 150 + f * 170 + r * 60 * g
                for i in range(4):
                    stick(w, a + (b - a) * (i + 0.05) / 4, a + (b - a) * (i + 0.95) / 4, 4, 4, C)
            for g in (-1, 1):
                p, dp, fp = at_(0.52, -z + 62 * g)
                person(w, p, dp, fp, C, B, (1.7, 1.7), 0.9)
            p, dp, fp = at_(-0.10, -z)
            person(w, p, dp, fp, C, B, (1.9, 1.9), 0.9)
            continue
        u = d
        letter(w, c, u, r, ch, C)
        w.part = "prop"                                           # behind, where nobody looks
        for g in (-1, 1):
            x = r * 44 * g
            y0 = c @ UP - math.sqrt(max(1.0, (R + 60) ** 2 - (c + x) @ F * ((c + x) @ F) - (c + x) @ S * ((c + x) @ S)))
            for i in range(2):                                    # the hill goes down at the ends, so they are on legs
                if y0 > 30:
                    stick(w, c + x - u * y0 * (i + 0.04) / 2, c + x - u * y0 * (i + 0.96) / 2, 10, 10, B)
            for h, back in ((168, 120), (92, 70)):
                a = c + x + u * h - f * 8
                b, _, _ = at_(0.30 - back / (R + 150), -z - 44 * g)
                L = float(np.linalg.norm(b - a))
                for i in range(2):
                    stick(w, a + (b - a) * (i + 0.04) / 2, a + (b - a) * (i + 0.96) / 2, 8, 8, A)
        for h in (52, 122):
            w.plate(c + u * h - f * 13, f, r, (9, 7, 104), B)
        w.part = "tin"
        w.plate(c + u * 12 - f * 46, u, r, (40, 5, 70), B)


def hill(w):
    w.part = "scrub"
    for m in range(46):
        z = 460 * math.sin(2.4 * m)
        t = (-0.62 + 0.56 * ((m * 7) % 10) / 10) if m % 2 else (0.55 + 0.26 * ((m * 3) % 10) / 10)
        c, d, f = at_(t, z)
        for i in range(2):
            hoop(w, c + d * (13 + 17 * i), d, f, (19, 13)[i], (7, 6)[i], 16, 8, (B if m % 3 else C,), tilt=(0.1, 0.6)[i])
    w.part = "lorry"
    c, d, f = at_(0.70, -110)
    s = np.cross(d, f)
    w.plate(c + d * 27, d, f, (54, 8, 100), W.BLUE)
    w.plate(c + d * 48 - f * 66, f, d, (54, 34, 52), C)
    for e in (-1, 1):
        for g in (-1, 1):
            hoop(w, c + f * 44 * e + s * 28 * g + d * 14, s, d, 13, 9, 10, 6, (B,))
            w.part = "lorry"


def town(w):
    w.part = "palm"
    for m in range(18):
        t = 1.06 + 0.34 * (m // 6)
        z = -330 + 132 * (m % 6)
        c, d, f = at_(t, z)
        s = np.cross(d, f)
        for i in range(4):
            w.plate(c + d * (24 + 43 * i) + f * 3 * i, f, d, (12, 12, 41), C)
        for i in range(6):
            a = math.tau * i / 6
            v = f * math.cos(a) + s * math.sin(a)
            w.plate(c + d * 184 + v * 32, W.unit(d + v * 0.3), W.unit(v - d * 0.3), (17, 5, 50), A)
            w.plate(c + d * 166 + v * 72, W.unit(d + v * 1.1), W.unit(v - d * 1.1), (14, 5, 36), A)
    c, d, f = at_(1.24, 40, 4)                                    # left a bit
    person(w, c, d, W.unit(-f), B, C, (0.4, 2.2), 1.4)
    w.part = "booth"
    s = np.cross(d, f)
    c = c + s * 72
    for m in (-1, 1):
        w.plate(c + s * 24 * m + d * 62, s, d, (46, 5, 116), C)
    w.plate(c + f * 24 + d * 62, f, d, (42, 5, 116), A)
    w.plate(c + d * 126, d, f, (60, 10, 60), C)
    n = 0
    for m in range(20):
        c, d, f = at_(1.16 + 0.10 * (m % 4), -300 + 66 * (m % 10), 4)
        n += 1
        person(w, c, d, W.unit(-f), (A, W.BLUE, C, B)[n % 4], (C, B, W.BLUE)[n % 3], ((0.4, 0.4), (0.4, 2.7), (2.4, 0.5))[n % 3], 0.8)

    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return -1.0 < t < 1.02 and abs(d @ S) < 0.97

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, B, W.BLUE)[k % 3], (C, C, B)[k % 3], 1.2, 1 + (k % 5 == 0), A)
    spread(w, 124, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        if 1.10 < t < 1.22:
            return ("road", W.BLUE, False, 0)
        if -0.95 < t < 0.95:
            return ("hill", B if (i + h) % 5 else W.BLUE, (i + h) % 3 == 0, 0)
        return ("land", (A if t > 0 else C) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 62, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(6 * q) > -0.3 else (B, 0))


def build(w):
    sign(w)
    hill(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sign(w)
    hill(w)
    town(w)
    core(w)
    air.fill(w, "letter", "trail", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="car")
    land.first(w, "rope", "hat", "arm", "man", "letter", "prop", "tin", "lorry", "scrub", "palm", "booth", "window", "wall", "house", "roof", "road", "hill", "land", "core", "core")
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
    "whole": look(F * 900 + UP * 1010 + S * 120, UP * 640 + F * 160, 104, UP),
    "read": look(F * 720 + UP * 760 - S * 40, F * 180 + UP * 660, 112, UP),
    "behind": look(-F * 160 + UP * 820 - S * 330, F * 150 + UP * 690 + S * 60, 108, UP),
    "over": look(F * 470 + UP * 790 - S * 20, F * 190 + UP * 640 - S * 150, 108, UP),
    "town": look(at_(1.52, 90, 130)[0], at_(0.6, 0, 160)[0], 108, at_(1.4, 0)[1]),
    "far": look(-F * 640 + UP * 1080 + S * 520, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Kaijuday", "cytoplasm": ("Burr", "even"), "sky": "Twilight"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Greyhound", "Mass", 4), ("Badger", "Time", 4), ("Dryocopus", "Charge", 4), ("Styracosaurus", "Space", 2), ("Ankylosaur", "Space", 2))]
HIVES = []
