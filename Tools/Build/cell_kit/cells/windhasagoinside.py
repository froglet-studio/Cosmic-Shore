"""A house where the wind lives when it is not working, and you have to hold on to your hat in the hall.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "windhasagoinside"
SEED = 4651
NAME = "He Is Home, You Can Hear the Curtains"
DESCRIPTION = "Nothing in it is on the floor. The table is going round and so is the dinner. The wind takes its boots off on Sunday and then there is only a draught. It has a very small aunt who comes to stay and whistles under the doors. All the pictures are of flags. It cannot keep a candle. It would like to have a pack of cards. In the garden the trees all lean away from the door. The postman leaves the letters a mile off and they are fetched. Fly in at the front door, round with the furniture, and out up the chimney."
ORIGIN = {
    "maker": "it was empty, and there was a draught",
    "today": "the house of the wind",
    "needs": "somebody to hold the table down",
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
    return table(d, 345, 0.95) + smooth(0.8, 0.5, d @ UP) * 12 * math.sin(7 * (d @ X)) * math.cos(6 * (d @ Z))


LX, LZ, WALL = 268, 190, 262


def curl(u):
    """round and round, and up the chimney"""
    a = 2.6 + 15.5 * u
    y = 30 + 210 * smooth(0.0, 0.62, u) + 520 * max(0.0, u - 0.6) ** 1.0
    k = 1 - smooth(0.5, 0.66, u)
    return G(26 + (200 * k + 14) * math.cos(a), y, (138 * k + 14) * math.sin(a)), a


def house(w):
    for e in (-1, 1):
        for i in range(12):
            x = -LX + 2 * LX * (i + 0.5) / 12
            for h in range(6):
                hole = h in (2, 3) and i in (2, 3, 8, 9) or h < 4 and i in (5, 6) and e > 0
                if hole:
                    continue
                w.part = "wall"
                w.plate(G(x, WALL * (h + 0.5) / 6, LZ * e), S, UP, (2 * LX / 12 * 0.95, 10, WALL / 6 * 0.95), (W.BLUE, B)[(i + h) % 2] if h else B)
        for j in range(8):
            z = -LZ + 2 * LZ * (j + 0.5) / 8
            for h in range(6):
                if e < 0 and j in (3, 4) and h < 4 or e > 0 and h in (2, 3) and j in (1, 2, 5, 6):
                    continue
                w.part = "wall"
                w.plate(G(LX * e, WALL * (h + 0.5) / 6, z), F, UP, (2 * LZ / 8 * 0.95, 10, WALL / 6 * 0.95), (W.BLUE, B)[(j + h) % 2] if h else B)
            for h in range(5):                                    # and the gable
                y = WALL + 26 + 30 * h
                if abs(z) < LZ - 38 * (h + 0.6):
                    w.part = "wall"
                    w.plate(G(LX * e, y, z), F, UP, (2 * LZ / 8 * 0.95, 10, 29), W.BLUE if (j + h) % 3 else C)
        for i in range(13):
            x = -LX - 22 + (2 * LX + 44) * (i + 0.5) / 13
            for h in range(5):
                if i in (6, 7) and h == 4:
                    continue
                if (i * 5 + h * 3) % 17 == 4:                     # some of these have gone
                    continue
                w.part = "tile"
                w.plate(G(x, WALL + 12 + 34 * h, (LZ + 12 - 41 * h) * e), W.unit(UP + S * e * 0.83), F, (51, 11, (2 * LX + 44) / 13 * 0.95), C if (i + h) % 5 else B)
    w.part = "chimney"
    for h in range(4):
        hoop(w, G(26, WALL + 186 + 34 * h, 0), UP, F, 44 if h < 3 else 51, 9, 33, 10, (B, W.BLUE) if h < 3 else (C,))
    w.part = "floor"
    for i in range(12):
        for j in range(8):
            w.plate(G(-LX + 2 * LX * (i + 0.5) / 12, 2, -LZ + 2 * LZ * (j + 0.5) / 8), UP, F, (2 * LZ / 8 * 0.95, 9, 2 * LX / 12 * 0.95), W.BLUE if (i + j) % 2 else C)
    w.part = "curtain"                                            # you can hear them
    for e in (-1, 1):
        for x in (-2, 1.6):
            for k in range(6):
                for v in (-1, 1):
                    w.plate(G(x * 66 + 21 * v + 7 * math.sin(1.1 * k), 130 + 26 * v + 9 * math.sin(1.3 * k + v), (LZ + 26 + 25 * k) * e), W.unit(UP + S * e * 0.4 * math.cos(1.3 * k + v)), S, (24, 6, 24), A if (k + (v > 0)) % 2 else W.BLUE)
    w.part = "door"
    for h in range(4):
        w.plate(G(-LX - 40, 22 + 43 * h, -72), W.unit(S + F * 0.3), UP, (76, 9, 41), A if h % 2 else C)


def dinner(w):
    """nothing in it is on the floor"""
    n = 84
    for i in range(n):
        u = (i + 0.5) / n
        c, a = curl(u)
        c2, _ = curl(min(1, u + 0.004))
        v = W.unit(c2 - c) if np.linalg.norm(c2 - c) > 0.1 else UP
        o = W.unit(F * math.cos(a) + S * math.sin(a) + UP * 0.5 * math.sin(1.7 * i))
        g = turned(W.unit(o + v * 0.4 * math.cos(2 * i)), v)
        nn = W.unit(o + v * 0.4 * math.cos(2 * i))
        s = np.cross(nn, g)
        kind = (i * 7) % 10 if u < 0.62 else (3, 4, 9)[i % 3]
        if i == 34 or i == 61:                                    # the table
            w.part = "table"
            for e in (-1, 1):
                w.plate(c + s * 23 * e, nn, g, (44, 8, 96), C)
                for q in (-1, 1):
                    w.plate(c - nn * 27 + s * 34 * e + g * 38 * q, g, nn, (8, 8, 42), W.BLUE)
        elif kind in (0, 5):                                      # a chair
            w.part = "chair"
            w.plate(c, nn, g, (30, 7, 30), (C, B)[i % 2])
            w.plate(c + nn * 23 + g * 14, g, nn, (30, 6, 38), (C, B)[i % 2])
            for e in (-1, 1):
                w.plate(c - nn * 16 + s * 11 * e, g, nn, (6, 24, 24), W.BLUE)
        elif kind in (1, 6, 8):                                   # a plate, and what was on it
            w.part = "plate_"
            hoop(w, c, nn, g, 13, 7, 13, 5, (W.BLUE,), tilt=9)
            w.plate(c + nn * 13, nn, g, (11, 8, 11), (C, A, B)[i % 3])
        elif kind in (2, 7):                                      # they are all of flags
            w.part = "picture"
            for e in (-1, 1):
                w.plate(c + g * 27 * e, nn, s, (7, 8, 44), C)
                w.plate(c + s * 22 * e, nn, g, (7, 8, 47), C)
            for e in (-1, 0, 1):
                w.plate(c + s * 13 * e, nn, g, (12, 5, 45), (A, W.BLUE, B)[e + 1])
        elif kind == 3:                                           # it would like a pack of these
            w.part = "card"
            for e in range(4):
                w.plate(c + g * 21 * e - g * 30 + nn * 9 * math.sin(2 * e + i), W.unit(nn + g * 0.6 * math.sin(e + i)), s, (17, 4, 25), W.BLUE if e % 2 else C)
        elif kind == 4:
            w.part = "hat"
            hoop(w, c, nn, g, 16, 7, 15, 6, (B,), tilt=9)
            w.plate(c + nn * 13, nn, g, (20, 20, 20), B if i % 2 else A)
        else:                                                     # and it cannot keep one of these
            w.part = "candle"
            w.plate(c, g, nn, (9, 9, 32), W.BLUE)
            w.plate(c - nn * 19, nn, g, (25, 6, 25), C)
    w.part = "guest"                                              # hold on to your hat in the hall
    for x, z, e in ((-LX - 2, 58, 1), (-120, -LZ + 22, 1), (110, LZ - 22, -1), (LX - 20, -60, -1)):
        d = W.unit(F * 0.9 * (1 if x < 0 else -0.6) + UP * 0.35 + S * 0.3 * e)
        person(w, G(x, 112, z) - d * 6, -d, UP, (C, A, B, W.BLUE)[int(abs(x)) % 4], B if int(abs(x)) % 4 != 2 else C, (3.0, 3.0), 0.8)
    person(w, G(-LX - 118, 8, 60), UP, F, B, C, (2.9, 0.4), 0.95)


def garden(w):
    """the trees all lean away from the door"""
    def clear(d, x, z):
        return d @ UP > 0.7

    def put(k, d, x, z):
        lean = turned(d, -UP if d @ UP > -0.9 else F)
        s = np.cross(d, lean)
        c = d * rise(d)
        if k % 6 == 0:
            home(w, d, turned(d, UP + F * 0.2), (W.BLUE, B)[k // 6 % 2], C, 0.95, 1, C)
            return
        n = 3 + k % 2
        w.part = "trunk"
        p = c
        for h in range(n):
            v = W.unit(d + lean * (0.25 + 0.42 * h))
            w.plate(p + v * 17, s, v, (11, 11, 34), C if h % 2 else B)
            p = p + v * 34
        w.part = "leaves"
        for h in range(4):                                        # and it is all on the one side
            v = W.unit(lean + d * (0.55 - 0.3 * h))
            w.plate(p + v * 32 + d * (15 - 15 * h) + s * 15 * (-1) ** h, W.unit(d + s * 0.4 * (-1) ** h), v, (31, 11, 58), A if h % 3 else W.BLUE)
    spread(w, 150, clear, put)
    w.part = "letter"                                             # they are fetched
    for i in range(44):
        u = i / 43
        t, z = -2.2 + 1.55 * u, 74 * math.sin(7 * u)
        p, d, f, s = at_(t, z, 90 + 66 * math.sin(11 * u))
        w.plate(p, W.unit(d + f * math.sin(1.3 * i)), W.unit(f * math.cos(1.3 * i) + s), (22, 5, 32), W.BLUE if i % 4 else C)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        if t < -0.6 and abs(d @ S) < 0.09:
            return ("path", C if (i + h) % 2 else W.BLUE, False, 0)
        return ("land", (A, C, A, W.BLUE, B)[(i // 3 + h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((W.BLUE, A, W.BLUE, B)[int(((q / math.tau * 3 + lat * 0.9) % 1) * 4)], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dinner(w)
    house(w)
    garden(w)
    core(w)
    air.fill(w, "feather", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "guest", "candle", "hat", "card", "plate_", "picture", "chair", "table", "letter", "curtain", "door", "chimney", "wall", "tile", "floor", "window", "roof", "leaves", "trunk", "path", "land", "core", "core")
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
    "whole": look(-F * 760 + S * 560 + UP * 900, UP * 660, 104, UP),
    "door": look(G(-430, 110, 20), G(60, 120, 0), 104, UP),
    "inside": look(G(-118, 219, -38), G(90, 80, -10), 110, UP),
    "up": look(G(60, 60, 30), G(20, 420, -5), 112, F),
    "curtains": look(G(150, 200, 420), G(-120, 130, 200), 104, UP),
    "chimney": look(G(260, 640, 230), G(26, 420, 0), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Swirl", "cytoplasm": ("Leaf", "streams"), "sky": "Notrealatall"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Time", 4), ("Musca", "Space", 4), ("Archaeopteryx", "Charge", 4), ("Poodle", "Mass", 4), ("Colugo", "Space", 4))]
HIVES = []
