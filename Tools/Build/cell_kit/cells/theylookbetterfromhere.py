"""Fireworks being grown in a greenhouse, in pots, until they are ready to go off.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theylookbetterfromhere"
SEED = 4620
NAME = "Do Not Water the Red Ones"
DESCRIPTION = "They start off as a stick. You want a warm spot, and no smoking, and you turn them every day or they go off towards the window. The white ones like a lot of room. There is a rocket at the back that was put in for the old king, and nobody has dared to move it, and it has gone up through the roof. On the fifth they are all carried out very slowly by people who do not talk. Fly down the middle with the pots on both sides, and up through the hole in the glass."
ORIGIN = {
    "maker": "a lady who does not like a noise",
    "today": "one greenhouse, and no smoking",
    "needs": "the fifth of November",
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
    return table(d, 440, 1.1)


LONG, WIDE, WALL = 378, 176, 176                                  # half as long, half as wide, and how high the side is


def arch(q):
    """over the top, q from one side of the roof to the other"""
    a = math.pi * q
    return WALL + 158 * math.sin(a), -WIDE * math.cos(a), W.unit(UP * math.sin(a) * WIDE + S * -math.cos(a) * 158)


def glass(w):
    n = 13
    w.part = "rib"
    for i in range(n):
        x = -LONG + 2 * LONG * i / (n - 1)
        for e in (-1, 1):
            for h in range(4):
                w.plate(G(x, 24 + 43 * h, e * WIDE), F, UP, (9, 11, 41), W.BLUE if i % 3 else C)
        for j in range(10):
            y, z, o = arch((j + 0.5) / 10)
            if 9 <= i <= 11 and 3 <= j <= 6:
                continue                                          # it has gone up through here
            w.plate(G(x, y, z), F, np.cross(F, o), (9, 11, 48), W.BLUE if i % 3 else C)
    w.part = "bar"
    for i in range(n - 1):
        x = -LONG + 2 * LONG * (i + 0.5) / (n - 1)
        for j in range(9):
            y, z, o = arch((j + 1) / 10)
            if 9 <= i <= 10 and 2 <= j <= 6:
                continue
            w.plate(G(x, y, z), o, F, (7, 7, 58), W.BLUE if j != 4 else C)
        for e in (-1, 1):
            for y in (92, WALL):
                w.plate(G(x, y, e * WIDE), S, F, (7, 7, 58), C)
    w.part = "pane"                                               # there are a few of them left
    for i in range(n - 1):
        x = -LONG + 2 * LONG * (i + 0.5) / (n - 1)
        for j in range(10):
            if (i * 3 + j * 5) % 7 in (0, 4) and not (8 <= i <= 11 and 2 <= j <= 7):
                y, z, o = arch((j + 0.5) / 10)
                w.plate(G(x, y, z), o, F, (38, 4, 50), A if (i + j) % 2 else B)
    w.part = "wall"
    for i in range(n - 1):
        x = -LONG + 2 * LONG * (i + 0.5) / (n - 1)
        for e in (-1, 1):
            for h in range(2):
                w.plate(G(x, 22 + 32 * h, e * (WIDE + 10)), S, F, (30, 12, 60), (B, C)[(i + h) % 2])


def burst(w, c, u, r, open_, hue, seed):
    """one of them, and how far it has got"""
    f = turned(u, F + S * 0.3)
    s = np.cross(u, f)
    w.part = "bloom"
    m = 13 if open_ > 0.6 else 8
    for i in range(m):
        y = 1 - (1 + open_) * (i + 0.5) / m
        q = 2.4 * i + seed
        o = u * y + (f * math.cos(q) + s * math.sin(q)) * math.sqrt(max(0, 1 - y * y))
        a = W.unit(np.cross(o, u + f * 0.31))
        w.plate(c + o * r * 0.55, a, o, (6, 5, r * 0.62), hue)
        w.plate(c + o * r * 1.02, a, o, (10, 6, r * 0.22 + 3), W.BLUE if hue == C and i % 2 else C)


def pots(w):
    n = 0
    for e in (-1, 1):
        w.part = "bench"
        for i in range(12):
            for j in (0, 1):
                w.plate(G(-LONG + 33 + 63 * i, 62, e * (108 + 34 * j)), UP, F, (31, 8, 60), C if (i + j) % 2 else W.BLUE)
            for h in range(2):
                w.plate(G(-LONG + 33 + 63 * i, 16 + 28 * h, e * 94), F, UP, (8, 8, 26), B)
        for i in range(8):
            x = -LONG + 52 + 88 * i
            if i == 6 and e > 0:
                continue
            g = i / 7                                             # they start off as a stick
            c = G(x, 68, e * 124)
            n += 1
            hue = (B, A, C)[n % 3]
            w.part = "pot"
            hoop(w, c + UP * 17, UP, F, 20, 9, 27, 7, (C, C, B), tilt=-0.22)
            w.plate(c + UP * 26, UP, F, (22, 6, 22), B)
            w.part = "stem"
            tall = 22 + 72 * g
            for h in range(2):
                w.plate(c + UP * (30 + tall * (h + 0.5) / 2), F, UP, (6, 6, tall / 2), A)
            if g > 0.1:
                for h in (-1, 1):
                    w.plate(c + UP * (38 + tall * 0.3) + F * 14 * h, W.unit(UP - F * h * 0.6), W.unit(F * h + UP * 0.6), (10, 4, 26), A)
            if g > 0.25:
                burst(w, c + UP * (34 + tall), W.unit(UP - S * e * 0.3), 16 + 34 * g, (g - 0.25) * 1.25, hue, n)
            w.part = "notice"
            w.plate(c + UP * 9 - S * e * 24, W.unit(-S * e + UP * 0.4), F, (15, 4, 19), W.BLUE)


def rocket(w):
    """that was put in for the old king"""
    c = G(222, 0, 26)
    w.part = "tub"
    for h in range(2):
        hoop(w, c + UP * (18 + 32 * h), UP, F, 52 + 5 * h, 11, 31, 10, (C, B))
    w.part = "stick"
    for h in range(9):
        w.plate(c + UP * (30 + 42 * h) + S * 30, F, UP, (10, 10, 40), W.BLUE)
    w.part = "rocket"
    for h in range(6):
        for j in range(10):
            q = math.tau * (j + 0.5 * (h % 2)) / 10
            o = F * math.cos(q) + S * math.sin(q)
            w.plate(c + UP * (186 + 46 * h) + o * 38, o, UP, (23, 9, 44), (B if (j + h) % 5 < 3 else C) if h % 3 else C)
    for h in range(4):
        hoop(w, c + UP * (464 + 27 * h), UP, F, 47 - 13 * h, (10, 8, 6, 4)[h], 29, 9, (C, C, W.BLUE), tilt=0.5)
    w.part = "fuse"                                               # nobody has dared to
    for h in range(6):
        w.plate(c + UP * (150 - 15 * h) - F * (4 + 13 * h) + S * 7 * math.sin(h), S, W.unit(UP - F * 0.8), (6, 6, 17), W.BLUE if h % 2 else C)


def people(w):
    w.part = "grower"
    for i, (x, z, q) in enumerate(((-270, 30, 1.2), (-150, -40, -1.4), (-20, 34, 1.7), (96, -36, -1.5), (170, 60, 0.3))):
        g = F * math.cos(q) + S * math.sin(q)
        person(w, G(x, 5, z), UP, g, (A, B, C)[i % 3], C, (1.1, 1.5) if i % 2 else (0.5, 2.0), 0.95)
    for k in range(5):                                            # they are carried out very slowly
        a = 0.9 + 0.95 * k
        o = F * math.cos(a + 1.2) + S * math.sin(a + 1.2)
        d = W.unit(UP * 0.62 + o * 0.78)
        f = turned(d, np.cross(d, o))
        c = d * rise(d)
        s = np.cross(d, f)
        for x in (-46, 46):
            for e in (-1, 1):
                w.part = "grower"
                person(w, c + f * x + s * 24 * e, d, f, (B, A, C)[k % 3], (C, W.BLUE)[e > 0], (1.2, 1.2), 0.85)
        w.part = "tray"
        for i in range(4):
            w.plate(c + d * 62 + f * (32 * i - 48), d, f, (32, 7, 30), C if i % 2 else W.BLUE)
        w.part = "pot"
        hoop(w, c + d * 80, d, f, 17, 8, 24, 7, (C, B), tilt=-0.2)
        w.part = "stem"
        w.plate(c + d * 106, f, d, (6, 6, 36), A)
        burst(w, c + d * 142, d, 48, 0.9, (A, C, B)[k % 3], k)


def garden(w):
    def clear(d, x, z):
        return d @ UP > 0.52

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:                                            # these were let go to seed
            w.part = "stem"
            for h in range(3):
                w.plate(c + d * (20 + 36 * h), f, d, (7, 7, 34), A)
            burst(w, c + d * 128, d, 46, 1.0, (B, C, A)[k // 3 % 3], k)
        elif k % 3 == 1:
            home(w, d, f, (B, C, W.BLUE)[k // 3 % 3], (C, A, C)[k // 3 % 3], 0.95, 1, C if k // 3 % 3 != 1 else A)
        else:
            w.part = "tree"
            w.plate(c + d * 14, f, d, (10, 10, 26), C)
            for h, r in ((0, 24), (1, 32), (2, 20)):
                hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (B, B, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.7:
            z = (d @ S) / (d @ UP)
            return ("floor", (C if (i + h) % 2 else W.BLUE) if abs(z) < 0.17 else (B if (i + h) % 3 else W.BLUE), False, 0)
        return ("land", (A, W.BLUE, A, B, C)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C, A, B)[int(q * 3 / math.tau * 2) % 3] if int((lat + 2) * 6) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rocket(w)
    pots(w)
    people(w)
    glass(w)
    garden(w)
    core(w)
    air.fill(w, "flower", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "grower", "notice", "fuse", "stick", "pot", "stem", "bloom", "tray", "rocket", "tub", "bench", "rib", "bar", "pane", "wall", "window", "door", "house", "roof", "tree", "floor", "land", "core", "core")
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
    "whole": look(-F * 760 + S * 700 + UP * 880, UP * 620, 104, UP),
    "down": look(G(-340, 150, -10), G(200, 130, 10), 108, UP),
    "rocket": look(G(60, 90, -40), G(222, 330, 26), 106, UP),
    "bench": look(G(20, 170, -60), G(150, 130, 130), 104, UP),
    "hole": look(G(60, 520, -150), G(230, 330, 20), 104, UP),
    "far": look(F * 940 + S * 420 + UP * 760, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Pinwheels", "cytoplasm": ("Spark", "streams"), "sky": "Firstprizeagain"}
FLORA = [
    {"species": "PampasGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hedgehog", "Charge", 3), ("Colugo", "Mass", 4), ("Yi", "Time", 4), ("Rhamphorhynchus", "Space", 4), ("Quetzalcoatlus", "Mass", 2))]
HIVES = []
