"""A small iron pot on a stove that will not stop, and the porridge has come out of the door and is going down the street.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "littlepotstop"
SEED = 4465
NAME = "She Has Forgotten the Word"
DESCRIPTION = "There is a word that makes it start and there is a word that makes it stop, and the girl knows both of them, and the girl has gone out. It was very nice to begin with. Then it was over the edge of the stove, and then it was up to the table, and then the front door came open on its own. Now it has got to the baker's. It is warm and it is as deep as a horse. People are sitting on their roofs with spoons. If anybody wants to come home tonight then they are going to have to eat their way in."
ORIGIN = {
    "maker": "a girl who has gone out",
    "today": "one small iron pot and a word",
    "needs": "somebody who can remember the other word",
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


def side(x):
    """how far out it has got, to each side of the street"""
    return 74 + 10 * math.sin(x * 0.021) + 6 * math.sin(x * 0.05 + 1)


def deep(x):
    return 64 - 34 * smooth(-160, 420, x) + 5 * math.sin(x * 0.03)


def porridge(w):
    w.part = "porridge"
    for i in range(19):
        x = -170 + 32 * i
        n = 5
        for j in range(n):
            e = (j + 0.5) / n * 2 - 1
            z = side(x) * e
            y = deep(x) * (1 - 0.35 * e * e) + 4 * math.sin(2.1 * i + 1.7 * j)
            t = W.unit(UP + S * 0.5 * e * abs(e) + F * 0.10 * math.sin(i + j))
            w.plate(G(x, y - 7, z), t, F, (side(x) * 2 / n * 0.96, 15, 30.5), C)
        for g in (-1, 1):                                         # the lip of it
            z = (side(x) + 9) * g
            w.plate(G(x, deep(x) * 0.33, z), W.unit(S * g + UP * 0.45), F, (deep(x) * 0.60, 12, 30.5), C)
    for j in range(7):                                            # and the front of it, which is still coming
        a = math.pi * (j + 0.5) / 7 - math.pi / 2
        v = F * math.cos(a) + S * math.sin(a)
        w.plate(G(428, 13, 0) + v * 64, W.unit(v + UP * 0.7), W.unit(np.cross(UP, v)), (30, 13, 32), C)
        w.plate(G(428, 26, 0) + v * 32, W.unit(v * 0.3 + UP), W.unit(np.cross(UP, v)), (34, 13, 15), C)
    w.part = "bubble"
    for k in range(17):
        x = -140 + 33 * k
        z = side(x) * 0.62 * math.sin(2.4 * k)
        hoop(w, G(x, deep(x) + 6, z), UP, F, 10 + 4 * (k % 3), 6, 8, 5, (W.BLUE if k % 3 else B,), tilt=0.6)


def cottage(w):
    """you can see right in, because the front has gone down the street"""
    w.part = "wall"
    for g in (-1, 1):
        for i in range(4):
            for h in range(3):
                w.plate(G(-420 + 62 * i, 32 + 62 * h, 150 * g), S, UP, (59, 12, 59), W.BLUE if h < 2 else B)
    for j in range(5):
        for h in range(3):
            if h == 1 and j in (1, 3):
                w.part = "pane"
                w.plate(G(-452, 32 + 62 * h, 60 * (j - 2)), F, UP, (46, 5, 50), A)
                w.part = "wall"
                continue
            w.plate(G(-452, 32 + 62 * h, 60 * (j - 2)), F, UP, (57, 12, 59), W.BLUE if h < 2 else B)
    for g in (-1, 1):
        for h in range(3):
            w.plate(G(-196, 32 + 62 * h, 126 * g), F, UP, (46, 12, 59), B)
    w.part = "thatch"
    for g in (-1, 1):
        for i in range(5):
            for m in range(4):
                w.plate(G(-438 + 62 * i, 206 + 36 * m, (150 - 40 * m) * g), W.unit(UP + S * g * 0.9), F, (52, 12, 60), B if (i + m) % 4 else W.BLUE)
    w.part = "beam"
    for i in range(4):
        w.plate(G(-420 + 62 * i, 190, 0), UP, S, (11, 12, 280), A)
    w.part = "door"                                               # it opened on its own
    w.plate(G(-150, 60, 128), W.unit(S + F * 0.5), UP, (54, 8, 108), A)


def pot(w):
    c = G(-350, 0, 0)
    w.part = "stove"
    for v, t in ((F, S), (-F, S), (S, F), (-S, F)):
        w.plate(c + v * 58 + UP * 26, v, UP, (112, 10, 50), A)
    for m in range(3):
        w.plate(c + F * 65 + UP * 24 + S * 26 * (m - 1), F, UP, (18, 6, 30), C if m == 1 else W.BLUE)
    w.part = "pot"
    for h, r in enumerate((44, 58, 63, 58)):
        hoop(w, c + UP * (62 + 21 * h), UP, F, r, 11, 21, 8, (W.BLUE if h == 3 else B,), tilt=(-0.4, -0.15, 0.1, 0.25)[h])
    for m in range(5):
        a = math.pi * (m + 0.5) / 5
        w.plate(c + UP * (138 + 48 * math.sin(a)) + S * 60 * math.cos(a), F, S * -math.sin(a) + UP * math.cos(a), (7, 7, 34), W.BLUE)
    w.part = "boil"
    for h, r in enumerate((48, 33, 14)):
        hoop(w, c + UP * (142 + 12 * h), UP, F, r, 9 - 2 * h, 19, 9, (C,), tilt=0.9)
    for m in range(9):                                            # down the side of the stove and out
        x = 62 + 13 * m
        y = 134 - 9 * m
        for j in range(3):
            w.plate(c + F * x + UP * y + S * 34 * (j - 1), W.unit(UP + F * 0.75), S, (15, 11, 32), C)
    w.part = "steam"
    for m in range(12):
        a = 2.1 * m
        w.plate(c + UP * (270 + 26 * m) + (F * math.cos(a) + S * math.sin(a)) * (14 + 3 * m), W.unit(UP + F * math.cos(a)), S, (22, 5, 28), W.BLUE)


def spoon(w, p, v, k):
    w.part = "spoon"
    stick(w, p, p + v * 44 * k, 5 * k, 5 * k, C)
    w.plate(p + v * 54 * k, np.cross(v, W.unit(np.cross(v, UP) + v * 0.001)), v, (17 * k, 5 * k, 20 * k), C)


def street(w):
    n = 0
    for i in range(6):
        for g in (-1, 1):
            x = -88 + 92 * i
            z = 172 * g
            deepz = 34
            f = S * -g
            hue, tile = ((W.BLUE, B), (B, A), (A, B), (W.BLUE, A))[(i * 2 + (g > 0)) % 4]
            fl = 2 + (i * 3 + (g > 0)) % 2
            w.part = "front"
            for h in range(fl):
                for e in (-1, 0, 1):
                    if e == 0:
                        w.plate(G(x, 14 + 58 * h, z - 0 * g), S, F, (18, 10, 24), hue)
                        w.plate(G(x, 50 + 58 * h, z), S, F, (10, 10, 24), hue)
                        w.part = "pane"
                        w.plate(G(x, 34 + 58 * h, z + 2 * g), S, UP, (22, 5, 20), C if (i + h) % 2 else A if hue != A else B)
                        w.part = "front"
                    else:
                        w.plate(G(x + 27 * e, 29 + 58 * h, z), S, UP, (27, 10, 55), hue)
            w.part = "slope"
            top = 58 * fl
            for m in range(3):
                w.plate(G(x, top + 12 + 24 * m, z + (8 + 24 * m) * g), W.unit(UP + S * -g * 0.95), F, (33, 9, 84), tile)
            w.part = "flue"
            w.plate(G(x + 30, top + 80, z + 74 * g), S, UP, (17, 17, 44), W.BLUE)
            for e in (-1, 1):
                if (i + e + (g > 0)) % 3 == 0:
                    continue
                n += 1
                p = G(x + 17 * e, top + 32, z + 14 * g)
                person(w, p, UP, W.unit(f + F * 0.3 * e), (A, C, B, W.BLUE)[n % 4], (C, B, W.BLUE)[n % 3], (1.5, 2.2) if n % 2 else (2.4, 0.5), 0.56)
                spoon(w, p + UP * 34 + f * 18 + F * 8 * e, W.unit(UP + f * 0.8), 0.7)


def eaters(w):
    """the only way home"""
    for k in range(13):
        x = -60 + 42 * k
        z = side(x) * 0.5 * math.sin(2.0 * k + 1)
        p = G(x, deep(x) - 24, z)
        person(w, p, UP, W.unit(-F + S * 0.4 * math.sin(3 * k)), (A, B, W.BLUE)[k % 3], (B, W.BLUE, A)[k % 3], (2.4, 2.4) if k % 3 == 0 else (1.3, 2.0), 0.78)
        if k % 3 != 0:
            spoon(w, p + UP * 62 - F * 22, W.unit(UP - F * 0.5), 0.9)
    w.part = "float"                                              # a table, with a cat on it
    for x, z in ((250, -14), (110, 20)):
        c = G(x, deep(x) + 12, z)
        w.plate(c, W.unit(UP + F * 0.15), F, (40, 6, 56), B)
        w.plate(c + UP * 13, UP, F, (13, 14, 24), W.BLUE)
        w.plate(c + UP * 25 + F * 14, F, UP, (12, 12, 13), W.BLUE)
        w.plate(c + UP * 24 - F * 14, F, UP, (4, 4, 26), W.BLUE)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.60 or (d @ F > 0 and abs(d @ S) < 0.24)

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, B, A)[k % 3], (B, A, B)[k % 3], 1.15, 1 + k % 3, C)
    spread(w, 124, clear, put)

    def paint(d, i, h):
        if d @ F > 0 and abs(d @ S) < 0.15 + 0.03 * math.sin(9 * (d @ UP)) and d @ UP < 0.72 and d @ UP > -0.75:
            return ("flood", C, False, 0)                         # there is a good deal of it down there already
        if d @ UP > 0.70:
            return ("square", A if (i + h) % 3 else W.BLUE, False, 0)
        return ("land", (B if d @ S > 0 else C) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if lat < 0.3 else (C, 0))


def build(w):
    eaters(w)
    street(w)
    pot(w)
    porridge(w)
    cottage(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    eaters(w)
    street(w)
    pot(w)
    porridge(w)
    cottage(w)
    town(w)
    core(w)
    air.fill(w, "pot", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="spoon")
    land.first(w, "spoon", "hat", "arm", "man", "bubble", "float", "pane", "flue", "boil", "steam", "pot", "stove", "door", "beam", "porridge", "slope", "front", "thatch", "wall", "window", "house", "roof", "flood", "square", "land", "core", "core")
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
    "whole": look(F * 700 - S * 640 + UP * 1080, UP * 540, 104, UP),
    "street": look(G(440, 120, 30), G(-200, 90, 0), 104, UP),
    "pot": look(G(-215, 168, 40), G(-370, 110, -10), 108, UP),
    "out": look(G(-215, 168, 0), G(200, 60, 0), 104, UP),
    "roofs": look(G(-120, 330, 250), G(140, 60, -40), 104, UP),
    "far": look(F * 900 + S * 560 + UP * 700, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Thisoneisoverdue", "cytoplasm": ("Kitchen", "clumps"), "sky": "Notontheboilnow"}
FLORA = [
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hollyhock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Panda", "Time", 2), ("Tapirus", "Space", 2), ("Musca", "Mass", 4), ("Gallus", "Charge", 4), ("Harvestman", "Charge", 4))]
HIVES = []
