"""The place where the maps are drawn first and the country is made to match afterwards.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thelastinchisours"
SEED = 4636
NAME = "It Has Got to Go Where the River Is Blue"
DESCRIPTION = "He puts it all on a table as big as a field, with a pen as long as a bus, and then the men have to go out and do it. He sneezed once and that is a lake. They want him to stop putting a compass in the corner, because it is brass and it took forty horses. There is a fold across the middle that nobody can plough. A cat has walked over the north, and they built it anyway, all five of the hills. Fly along the line behind the pen, and then over the edge of the paper to where it is real."
ORIGIN = {
    "maker": "a man with a very long pen",
    "today": "one map, and a country to go with it",
    "needs": "somebody to take the cat out",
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
    base = table(d, 372, 1.05)
    if d @ UP > 0.6:
        return base
    a, b = d @ F, d @ S                                           # he has put it all down on the other side
    return base + 74 * math.exp(-(a / 0.09) ** 2) * smooth(0.5, 0.2, d @ UP) + sum(k * math.exp(-((a - x) ** 2 + (b - z) ** 2) / 0.016) for x, z, k in PAWS) * smooth(0.35, 0.1, d @ UP)


PAWS = [(0.52, 0.0, 96), (0.70, -0.27, 60), (0.77, -0.09, 60), (0.77, 0.09, 60), (0.70, 0.27, 60)]


def ink(x, z):
    """what he has put where"""
    river = z - 120 * math.sin(x / 105) - 14
    if abs(river) < 26:
        return "river"
    if (x + 190) ** 2 + (z + 150) ** 2 < 74 ** 2:
        return "lake"
    if abs(x) < 15:
        return "fold"
    for a, b, r in ((230, -20, 52), (300, -98, 25), (322, -38, 25), (322, 22, 25), (296, 78, 25)):
        if (x - a) ** 2 + (z - b) ** 2 < r * r:
            return "paw"
    if abs(z - x * 0.5 + 170) < 15 or abs(z + x * 0.8 - 210) < 15:
        return "road"
    return "paper"


def sheet(w):
    n = 23
    k = 2 * 352 / n
    for i in range(n):
        for j in range(n):
            x, z = -352 + k * (i + 0.5), -352 + k * (j + 0.5)
            if math.hypot(x, z) > 372:
                continue
            what = ink(x, z)
            w.part = "ink" if what != "paper" else "sheet"
            y = 9 + (15 * (1 - abs(x) / 16) if what == "fold" else 0)
            w.plate(G(x, y, z), UP, F, (k * 0.95, 8, k * 0.95), {"river": A, "lake": A, "fold": B, "paw": B, "road": C, "paper": W.BLUE}[what])


def pen(w):
    """it is as long as a bus, and he has got two of them"""
    tip = G(-88, 16, -120)
    v = W.unit(UP * 1.25 + F * 0.36 - S * 0.62)
    e = turned(v, F)
    g = np.cross(v, e)
    w.part = "nib"
    for h in range(4):
        r = 6 + 10 * h
        for j in range(5):
            q = math.tau * j / 5
            o = e * math.cos(q) + g * math.sin(q)
            w.plate(tip + v * (17 + 29 * h) + o * r, W.unit(o - v * 0.33), v, (max(9, r * 1.12), 7, 29), C if (h + j) % 4 else W.BLUE)
    w.part = "pen"
    for h in range(11):
        r = 43 if h else 47
        hoop(w, tip + v * (146 + 33 * h), v, e, r, 8, 31, 10, (B, B, B, W.BLUE) if h not in (0, 3) else (C,), off=0.0)
    for j in range(8):
        q = math.tau * (j + 0.5) / 8
        w.plate(tip + v * 520 + (e * math.cos(q) + g * math.sin(q)) * 25, v, e * math.cos(q) + g * math.sin(q), (20, 10, 34), C)
    w.part = "rope"                                               # and it takes nine of them to do a full stop
    for i in range(9):
        q = 2.0 + 0.62 * i
        o = F * math.cos(q) + S * math.sin(q)
        r = 172 + 26 * (i % 2)
        c = G(-60, 14, -160) + o * r
        if math.hypot((c - G(0, 14, 0)) @ F, (c - G(0, 14, 0)) @ S) > 355:
            continue
        w.part = "man"
        person(w, c, W.unit(UP + o * 0.3), -o, (A, C, B)[i % 3], (B, A, C)[i % 3], (1.6, 1.6), 0.95)
        w.part = "rope"
        a, b = c + UP * 66 - o * 28, tip + v * 215 + o * 47
        for k in range(3):
            stick(w, a + (b - a) * k / 3, a + (b - a) * (k + 1) / 3, 5, 5, W.BLUE if k % 2 else C)


def desk(w):
    c = G(-268, 14, 196)                                          # they want him to leave this off
    w.part = "rose"
    for j in range(8):
        q = math.tau * j / 8
        o = F * math.cos(q) + S * math.sin(q)
        t = np.cross(UP, o)
        for h in range(3 if j % 2 == 0 else 2):
            w.plate(c + o * (18 + 23 * h) + UP * 7, W.unit(UP + t * 0.25), o, (19 - 6 * h, 9, 23), C if j % 2 == 0 else B)
    for h in range(3):
        w.plate(c + F * 88 + UP * (13 + 21 * h), F, UP, (12, 9, 20), C)
    c = G(224, 14, 236)                                           # and that is the sneeze
    w.part = "pot"
    for h in range(4):
        hoop(w, c + UP * (18 + 31 * h), UP, F, (58, 60, 46, 31)[h], 9, 31, 10, (W.BLUE, A), tilt=(0, 0, 0.6, 0)[h])
    hoop(w, c + UP * 140, UP, F, 37, 8, 14, 12, (C,))
    w.part = "ruler"
    for i in range(11):
        w.plate(G(-300 + 33 * i, 20, -282 + 7 * i), UP, W.unit(F + S * 0.21), (44, 8, 32), C if i % 2 else W.BLUE)
    w.part = "man"
    for i, (x, z, a) in enumerate(((90, -210, 0.4), (150, 120, 2.0), (-20, 210, 3.0), (-240, 40, 5.0), (60, 40, 1.2))):
        person(w, G(x, 14, z), UP, F * math.cos(a) + S * math.sin(a), (B, C, A)[i % 3], (C, A, B)[i % 3], (1.3, 2.8) if i % 2 else (0.8, 0.8), 1.0)


def cat(w):
    """across the north, and nobody liked to say"""
    c = G(262, 14, -170)
    f = W.unit(-S * 0.5 + F * 0.86)
    s = np.cross(UP, f)
    w.part = "cat"
    for h in range(4):
        r = (30, 34, 31, 22)[h]
        hoop(w, c + f * (31 * h - 46) + UP * 74, f, UP, r, 8, 31, 9, (C, C, W.BLUE) if h % 2 else (C,))
    for x in (-44, 42):
        for e in (-1, 1):
            for h in range(2):
                w.plate(c + f * (x + 5 * e) + s * 19 * e + UP * (11 + 24 * h), f, UP, (13, 13, 23), C if h else W.BLUE)
    q = c + f * 78 + UP * 106
    for y, r in ((-15, 18), (3, 24), (20, 15)):
        hoop(w, q + UP * y, UP, f, r, 7, 18, 8, (C, W.BLUE, C), tilt=0.4 * (y > 10) - 0.4 * (y < -10))
    for e in (-1, 1):
        w.plate(q + UP * 39 + s * 13 * e, f, W.unit(UP + s * 0.3 * e), (15, 6, 21), C)
    for h in range(5):
        w.plate(c - f * (72 + 17 * h) + UP * (92 + 25 * h - 2 * h * h), s, W.unit(UP - f * (0.9 - 0.2 * h)), (10, 10, 27), C if h % 2 else W.BLUE)


def real(w):
    """and this is where they have to go out and do it"""
    def what(d):
        return ink(d @ F * 420, d @ S * 420)

    def clear(d, x, z):
        return d @ UP > 0.55 or d @ UP < 0.45 and what(d) != "paper" or d @ UP > 0.35

    def put(k, d, x, z):
        f = turned(d, F + S * 0.2)
        c = d * rise(d)
        if k % 5 == 1:
            home(w, d, f, (W.BLUE, C, B)[k % 3], (C, B, C)[k % 3], 0.95, 1 + k % 2, C if k % 3 != 1 else A)
        elif k % 5 == 3:                                          # move it left a bit
            w.part = "man"
            person(w, c + d * 3, d, f, (B, C)[k % 2], C if k % 2 == 0 else A, (1.5, 1.5), 0.95)
            w.part = "spade"
            w.plate(c + f * 24 + d * 34, f, W.unit(d + f * 0.3), (6, 6, 56), W.BLUE)
            w.plate(c + f * 17 + d * 6, f, d, (17, 6, 18), C)
        else:
            w.part = "tree"
            w.plate(c + d * 14, f, d, (10, 10, 26), C)
            for h, r in ((0, 23), (1, 29), (2, 18)):
                hoop(w, c + d * (37 + 23 * h), d, f, r, 7, 24, 8, (A, B, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 210, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.7:
            return ("desk", (B, C)[(i // 2) % 2], (i + h) % 3 == 0, 0)
        if d @ UP > 0.42:
            return ("desk", (B, B, W.BLUE)[(h + i // 3) % 3], (i + h) % 3 == 0, 0)
        k = what(d)
        return ("real", {"river": A, "lake": A, "fold": C, "paw": B, "road": C}.get(k, W.BLUE if (i + h) % 3 == 0 else B if (i // 4 + h // 2) % 3 == 0 else A), k == "paper" and (i + h) % 2 == 0, 0)
    ground(w, rise, 40, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE if int((lat + 2) * 6) % 2 or int(q * 12 / math.tau) % 2 else B, 0) if abs(math.sin(q + lat * 2)) > 0.24 else (A, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    cat(w)
    desk(w)
    pen(w)
    sheet(w)
    real(w)
    core(w)
    air.fill(w, "page", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "man", "spade", "cat", "rose", "nib", "ruler", "pot", "pen", "rope", "ink", "sheet", "window", "door", "house", "roof", "tree", "desk", "real", "core", "core")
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
    "whole": look(-F * 640 + S * 420 + UP * 1090, UP * 560, 104, UP),
    "pen": look(G(130, 130, 110), G(-110, 170, -150), 106, UP),
    "cat": look(G(30, 90, -20), G(290, 90, -190), 104, UP),
    "line": look(G(-330, 70, 60), G(-20, 60, -90), 106, UP),
    "real": look(-UP * 960 + F * 330 + S * 160, -UP * 420, 104, F),
    "edge": look(G(420, 190, 330), G(260, -120, 100), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Contours", "cytoplasm": ("Splinter", "layers"), "sky": "Veil"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sunbittern", "Time", 4), ("Triturus", "Space", 4), ("Calopteryx", "Mass", 4), ("Badger", "Charge", 4), ("Catfish", "Time", 4))]
HIVES = []
