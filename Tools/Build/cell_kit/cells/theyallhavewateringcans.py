"""The people who do the rain, on a platform over the clouds, with a hundred watering cans and a conductor.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theyallhavewateringcans"
SEED = 4596
NAME = "And the Thunder Comes In on Four"
DESCRIPTION = "It is harder than it looks. The small cans do the drizzle and they are at the front, and the big ones at the back have to be tipped by two people, and there is a man at the side with a sheet of tin. The conductor puts one finger up, and that is only spitting. Then both hands. Down below there is a cricket match. Fly along underneath the front row, just when they all lean over together."
ORIGIN = {
    "maker": "a man with a very small stick",
    "today": "a hundred watering cans, in four sizes",
    "needs": "somebody to go down and fill them",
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
    return table(d, 330, 1.0) + smooth(0.8, 0.55, d @ UP) * 15 * math.sin(6 * (d @ X)) * math.cos(5 * (d @ Z))


ROWS = ((178, 330, 14, 0.62), (262, 366, 18, 0.74), (350, 408, 21, 0.9))   # how far out, how high, how many, how big


def can(w, p, u, f, k, hue):
    """held out over the edge, and tipped"""
    s = np.cross(u, f)
    v = W.unit(u - f * 0.75)                                      # the top of it goes back
    g = W.unit(f + u * 0.75 - v * (W.unit(f + u * 0.75) @ v))
    for h in range(2):
        hoop(w, p + v * (h - 0.5) * 22 * k, v, s, 19 * k, 8, 21 * k, 6, (hue, W.BLUE) if h else (hue,))
    a, b = p - v * 14 * k + f * 17 * k, p + f * 62 * k - u * 12 * k
    stick(w, a, b, 8 * k, 8 * k, hue)
    hoop(w, b + W.unit(b - a) * 7 * k, W.unit(b - a), s, 12 * k, 7, 9 * k, 6, (W.BLUE,), tilt=-0.9)
    for i in range(3):                                            # the handle
        t = math.pi * (i + 0.5) / 3
        w.plate(p + v * (17 + 13 * math.sin(t)) * k - g * 0 + s * 0 - f * 21 * k * math.cos(t), s, W.unit(f * math.sin(t) + v * math.cos(t)), (6 * k, 6 * k, 21 * k), hue)
    return b


def orchestra(w):
    n = 0
    for row, (r, y, m, k) in enumerate(ROWS):
        for j in range(m):
            q = math.tau * (j + 0.5 * (row % 2)) / m
            o = F * math.cos(q) + S * math.sin(q)
            if row and abs(((q - 2.2) + math.pi) % math.tau - math.pi) < 0.2:
                continue                                          # the way in
            n += 1
            c = G(0, y, 0) + o * r
            w.part = "player"
            person(w, c + UP * 5 + o * 6, UP, -o, (B, W.BLUE, B)[n % 3], (A, B)[n % 2], (1.5, 1.5), k)
            w.part = "can"
            b = can(w, c + UP * 62 * k - o * 42 * k, UP, -o, k * 0.9, C if row != 1 else A)
            w.part = "water"                                      # and it goes down in between the rows
            for h in range(4 + row):
                g = (j * 0.37 + h * 0.618) % 1
                fall = 24 + (58 + 5 * row) * h + 20 * g
                for e in (-1, 1):
                    w.plate(b - UP * fall + np.cross(UP, o) * e * (5 + 0.05 * fall) - o * 0.09 * fall, o, UP, (4.5, 4.5, 31), A if (h + j) % 3 else W.BLUE)
        w.part = "stage"
        for j in range(int(math.tau * r / 42)):
            q = math.tau * j / int(math.tau * r / 42)
            o = F * math.cos(q) + S * math.sin(q)
            w.plate(G(0, y - 5, 0) + o * (r + 9), UP, o, (39, 11, 44), C if j % 4 == 0 else B)
            if j % 3 == 0:
                w.part = "strut"
                if row < 2:
                    a = G(0, y - 14, 0) + o * (r + 26)
                    r2, y2 = ROWS[row + 1][:2]
                    stick(w, a, G(0, y2 - 16, 0) + o * (r2 - 8), 8, 8, C)
                w.part = "stage"
    w.part = "stand"                                              # with the music on
    for j in range(14):
        q = math.tau * (j + 0.5) / 14
        o = F * math.cos(q) + S * math.sin(q)
        w.plate(G(0, 368, 0) + o * 205, W.unit(UP + o * 1.2), np.cross(UP, o), (17, 4, 25), W.BLUE)


def conductor(w):
    w.part = "box"
    for h in range(3):
        hoop(w, G(0, 318 + 15 * h, 0), UP, F, 47 - 9 * h, 12, 14, 15, (C, W.BLUE) if h == 1 else (C,))
    for k in range(4):                                            # he stands on a plank, right across
        q = math.pi / 2 * k + 0.5
        o = F * math.cos(q) + S * math.sin(q)
        for i in range(3):
            w.plate(G(0, 312, 0) + o * (62 + 34 * i), UP, o, (17, 8, 32), W.BLUE)
    w.part = "conductor"
    person(w, G(0, 356, 0), UP, F, B, B, (2.5, 2.0), 1.05)
    w.plate(G(26, 470, -34), S, W.unit(UP + F * 0.5), (4, 4, 52), W.BLUE)
    for e in (-1, 1):                                             # tails
        w.plate(G(-15, 382, 8 * e), F, UP, (12, 5, 42), B)


def tin(w):
    """and the thunder"""
    q = 2.2
    o = F * math.cos(q) + S * math.sin(q)
    t = np.cross(UP, o)
    c = G(0, 412, 0) + o * 398
    w.part = "tinman"
    person(w, c, UP, -o, C, A, (2.7, 2.7), 1.1)
    w.part = "tin"
    for i in range(4):
        for j in range(5):
            w.plate(c + UP * (196 - 38 * j) + t * (i - 1.5) * 37 - o * (34 + 13 * math.sin(1.3 * j + 0.4)), W.unit(o + UP * 0.45 * math.cos(1.3 * j)), UP, (35, 5, 36), W.BLUE if (i + j) % 2 else A)
    w.part = "cloud"                                              # it all stands on these
    for i in range(12):
        q = math.tau * i / 12
        o = F * math.cos(q) + S * math.sin(q)
        g = 66 + 17 * math.sin(4 * i)
        p = G(0, 338 + 9 * math.sin(3 * i), 0) + o * 408
        for h in (-1, 0, 1):
            hoop(w, p + UP * g * 0.45 * h - UP * 20, UP, o, g * (0.95 if h == 0 else 0.62), 10, g * 0.55, 9, (W.BLUE, W.BLUE, B) if h < 1 else (W.BLUE,), tilt=0.85 * h)


def match(w):
    """down below there is a cricket match"""
    w.part = "pitch"
    for i in range(5):
        w.plate(G(-80 + 40 * i, 6, 0), UP, F, (46, 7, 38), W.BLUE if i % 2 else C)
    w.part = "wicket"
    for x in (-92, 92):
        for z in (-9, 0, 9):
            w.plate(G(x, 26, z), F, UP, (5, 5, 36), C)
        w.plate(G(x, 47, 0), UP, S, (5, 4, 26), A)
    w.part = "cricketer"
    for i, (x, z, q, a) in enumerate(((-70, 16, 0, 1.0), (72, -16, 3.1, 0.7), (134, 0, 3.1, 2.9), (-150, 0, 0, 1.4), (-128, 60, 0.3, 0.6), (30, 110, 4.4, 0.4), (-60, -120, 1.3, 0.4), (150, 110, 3.8, 0.4), (-10, 190, 4.7, 0.3), (190, -90, 2.7, 0.3), (90, -160, 2.0, 0.3))):
        person(w, G(x, 5, z), UP, F * math.cos(q) + S * math.sin(q), W.BLUE, C if i % 2 else A, (a, a), 0.68)
    w.part = "umbrella"
    for i in range(22):                                           # the ones who are staying
        q = math.tau * i / 22
        o = F * math.cos(q) + S * math.sin(q)
        d = W.unit(G(0, 0, 0) + o * (262 + 22 * (i % 2)))
        c = d * rise(d)
        person(w, c, d, -o, (B, C)[i % 2], A, (1.7, 0.5), 0.72)
        w.plate(c + d * 84 - o * 18, o, d, (5, 5, 62), W.BLUE)
        hoop(w, c + d * 112 - o * 18, d, o, 23, 8, 37, 5, ((A, W.BLUE), (C, W.BLUE), (B, C))[i % 3], tilt=1.8)

    def clear(d, x, z):
        return d @ UP > 0.8

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            home(w, d, f, (B, C, W.BLUE)[k // 3 % 3], (C, A, C)[k // 3 % 3], 1.1, 1 + k % 2, A if k % 2 else C)
            return
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 24), (1, 32), (2, 20)):
            hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.8:
            return ("grass", A if h % 2 else W.BLUE, (i + h) % 3 == 0, 0)
        return ("land", (B, W.BLUE, C, B, A)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(math.sin(6 * q + 2 * lat)) < 0.2 else (B if int((lat + 2) * 3) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    orchestra(w)
    conductor(w)
    tin(w)
    match(w)
    core(w)
    air.fill(w, "drop", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "conductor", "player", "can", "tinman", "wicket", "cricketer", "umbrella", "water", "stand", "box", "stage", "strut", "tin", "cloud", "pitch", "window", "house", "roof", "tree", "grass", "land", "core", "core")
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
    "whole": look(F * 800 + S * 500 + UP * 1010, UP * 780, 104, UP),
    "front": look(G(-112, 440, 90), G(200, 350, -120), 106, UP),
    "under": look(G(150, 120, 120), G(-20, 390, -20), 110, UP),
    "match": look(G(-176, 104, 96), G(40, 40, -30), 106, UP),
    "above": look(G(-330, 640, 60), G(40, 340, 0), 104, UP),
    "far": look(-F * 820 - S * 520 + UP * 840, UP * 700, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Cloudrepairs", "cytoplasm": ("Greenfingers", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Birch", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Drongo", "Mass", 4), ("Macroglossum", "Charge", 4), ("SugarGlider", "Space", 3), ("Merops", "Time", 4), ("Owlfly", "Mass", 4))]
HIVES = []
