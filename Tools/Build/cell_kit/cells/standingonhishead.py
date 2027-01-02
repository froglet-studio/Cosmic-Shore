"""A house where the family on the ceiling and the family on the floor share one lamp.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "standingonhishead"
SEED = 4633
NAME = "Could You Pass That Up, Please"
DESCRIPTION = "They have never been introduced. The two tables are one above the other, and the lamp goes from the one to the other, and both of them say it is theirs. When a spoon is dropped it goes to the neighbours. The cat lives half way up the wall and is fed twice. There are nine rooms like that in a row, with the doors at both ends of the wall. On Sundays they all jump at once and change over. Fly down the middle of the rooms with a dinner above you and a dinner below."
ORIGIN = {
    "maker": "two families, who have not met",
    "today": "one house, with a floor at each end",
    "needs": "somebody to hold the lamp",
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
    return table(d, 385, 1.1) + smooth(0.75, 0.45, d @ UP) * 8 * math.sin(9 * (d @ X)) * math.cos(8 * (d @ Z))


NR, LONG, HALF, TOP = 8, 88, 108, 290
X0 = -NR * LONG / 2


def side(i, e, x, y, z):
    """in room i, standing on the floor (1) or on the ceiling (-1)"""
    return G(X0 + LONG * (i + 0.5) + x, 8 + y if e > 0 else TOP - 8 - y, z * e)


def table_(w, i, e, hue):
    U = UP * e
    w.part = "table"
    for j in range(3):
        w.plate(side(i, e, 0, 42, 34 * j - 34), U, S, (40, 7, 32), hue)
    for j in (-1, 1):
        w.plate(side(i, e, 0, 20, 38 * j), S, UP, (8, 8, 36), W.BLUE)
    w.part = "cup"
    for j in range(4):
        w.plate(side(i, e, 10 * (-1) ** j, 50, 25 * j - 38), U, F, (11, 7, 11), W.BLUE if j % 2 else (B if hue == C else C))
    for j in (-1, 1):
        w.part = "family"
        person(w, side(i, e, 0, 1, 78 * j), U, -S * j * e, (A, B, C)[(i + j) % 3], (B, C, A)[(i + e) % 3], (1.3, 0.6) if j > 0 else (0.7, 2.6), 0.78)


def bed(w, i, e, hue):
    U = UP * e
    w.part = "bed"
    for j in range(4):
        w.plate(side(i, e, 0, 20, 27 * j - 74), U, S, (50, 10, 26), hue if j else W.BLUE)
    w.plate(side(i, e, 0, 30, -91), S, UP, (52, 8, 48), C)
    w.part = "family"
    person(w, side(i, e, 0, 31, 18), W.unit(-S * e), U, W.BLUE, hue, (0.2, 0.2), 0.7)
    person(w, side(i, e, 14, 1, 72), U, -S * e, (C, A)[i % 2], B, (2.8, 0.4), 0.75)


def bath(w, i, e, hue):
    U = UP * e
    w.part = "bath"
    for a, b, l in ((S, F, 24), (F, S, 48)):
        for j in (-1, 1):
            n = 2 if l == 24 else 1
            if n == 2:
                for m in (-1, 1):
                    w.plate(side(i, e, l * j, 23, 24 * m - 26), F, S, (34, 8, 46), W.BLUE)
            else:
                w.plate(side(i, e, 0, 23, 52 * j - 26), S, F, (34, 8, 40), W.BLUE)
    w.part = "water"
    for m in (-1, 1):
        w.plate(side(i, e, 0, 31, 20 * m - 26), U, S, (30, 6, 36), A)
    w.part = "family"
    person(w, side(i, e, 0, 17, -40), U, S * e, C, B, (2.7, 2.7), 0.6)
    w.part = "cup"
    w.plate(side(i, e, 8, 40, 0), U, S, (12, 11, 15), C)          # it is a duck
    w.part = "family"
    person(w, side(i, e, 0, 1, 72), U, -S * e, B, C, (1.5, 1.5), 0.78)


def dresser(w, i, e, hue):
    U = UP * e
    w.part = "bed"
    for h in range(3):
        for j in range(2):
            w.plate(side(i, e, 38 * j - 19, 19 + 32 * h, -86), S, F, (30, 16, 36), hue if (h + j) % 2 else W.BLUE)
    w.part = "cup"
    for j in range(4):
        w.plate(side(i, e, 19 * j - 28, 115 - 6, -86), U, F, (10, 13, 10), C if hue != C else A)
    w.part = "family"
    person(w, side(i, e, -10, 1, -28), U, -S * e, (B, C)[i % 2], A, (2.5, 2.5), 0.85)
    person(w, side(i, e, 14, 1, 58), U, W.unit(-S * e + F * 0.4), (A, B)[i % 2], C, (0.5, 2.9), 0.55)


def rooms(w):
    kinds = (table_, bed, table_, bath, table_, dresser, bed, table_)
    for i in range(NR):
        kinds[i](w, i, 1, (C, A, B, C, C, A, B, C)[i])
        kinds[(i * 3 + 2) % NR if i % 2 else i](w, i, -1, (B, C, A, B, B, C, A, B)[i])
        w.part = "lamp"                                           # both of them say it is theirs
        x = X0 + LONG * (i + 0.5)
        for h in range(2):
            hoop(w, G(x, TOP / 2 - 9 + 18 * h, 0), UP, F, 15, 7, 17, 6, (C, C, W.BLUE), tilt=0.5 if h else -0.5)
        for a, b in ((8, TOP / 2 - 28), (TOP / 2 + 28, TOP - 8)):
            if kinds[i] is table_:
                a = max(a, 58) if a < 50 else a
                b = min(b, TOP - 58) if b > 200 else b
            w.plate(G(x, (a + b) / 2, 0), F, UP, (5, 5, b - a - 6), W.BLUE)
        if i % 3 == 1:                                            # the cat has two dinners
            w.part = "cat"
            c = G(x + 10, TOP / 2, -HALF + 14)
            w.plate(c, S, F, (15, 14, 32), C)
            w.plate(c + F * 22 + UP * 9, S, F, (13, 13, 13), C)
            w.plate(c - F * 24 + UP * 11, S, W.unit(UP - F * 0.5), (5, 5, 24), C)


def house(w):
    for i in range(NR + 1):                                       # a way through at both ends of the wall
        x = X0 + LONG * i
        w.part = "wall"
        for h in range(7):
            y = TOP * (h + 0.5) / 7
            for j in range(5):
                z = -HALF + 2 * HALF * (j + 0.5) / 5
                if abs(z) < 60 and 0 < h < 6:
                    continue
                if abs(z) < 30 and h in (0, 6) and 0 < i < NR:
                    continue
                w.plate(G(x, y, z), F, UP, (41, 8, 39), (B, W.BLUE, A)[(i + h + j) % 3] if i % NR else W.BLUE if (h + j) % 2 else B)
        w.part = "frame"
        for e in (-1, 1):
            for h in range(5):
                w.plate(G(x, TOP * (h + 1.5) / 7, 64 * e), S, UP, (15, 7, 39), C)
    for i in range(NR):
        x = X0 + LONG * (i + 0.5)
        for e in (-1, 1):
            w.part = "floor"
            for j in range(4):
                z = -HALF + 2 * HALF * (j + 0.5) / 4
                w.plate(G(x, 0 if e > 0 else TOP, z), UP, F, (51, 9, 80), ((A, W.BLUE) if e > 0 else (B, W.BLUE))[(i + j) % 2])
            for h in range(7):
                y = TOP * (h + 0.5) / 7
                hole = h in (2, 4)
                w.part = "wall"
                for j in (-1, 1):
                    if not (hole and j == (1 if h == 2 else -1)):
                        w.plate(G(x + 21 * j, y, (HALF + 6) * e), S, F, (39, 8, 39), (W.BLUE, B, B, W.BLUE)[(i + h) % 4] if h < 3 else ((A, W.BLUE)[(i + h) % 2] if h == 3 else (C, W.BLUE, C)[(i + h) % 3]))
    for i in range(11):                                           # a roof on the top, and one on the bottom
        x = X0 - 24 + (NR * LONG + 48) * (i + 0.5) / 11
        w.part = "tile"
        for e in (-1, 1):
            for h in range(3):
                w.plate(G(x, TOP + 22 + 34 * h, (HALF + 6 - 42 * h) * e), W.unit(UP + S * e * 0.8), F, (50, 10, 65), C if (i + h) % 3 else B)
    for x in (-240, 30, 250):
        w.part = "chimney"
        for h in range(3):
            hoop(w, G(x, TOP + 118 + 27 * h, 0), UP, F, 21, 6, 25, 9, (B, W.BLUE))
    for e in (-1, 1):                                             # you come in by whichever you like
        w.part = "path"
        for j in range(4):
            w.plate(G((X0 - 30 - 25 * j) * e, 5, 0), UP, S, (23, 9, 76), C if j % 2 else W.BLUE)


def garden(w):
    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 4 == 0:                                            # next door is the same
            home(w, d, f, (W.BLUE, B)[k // 4 % 2], C, 1.0, 1 + k // 4 % 2, A)
        elif k % 4 == 2:                                          # half of them have the roots up
            w.part = "tree"
            for h in range(3):
                w.plate(c + d * (44 + 31 * h), f, d, (11, 11, 30), C)
            hoop(w, c + d * 18, d, f, 27, 8, 27, 8, (A, W.BLUE), tilt=-0.3)
            for j in range(5):
                a = math.tau * j / 5
                o = f * math.cos(a) + s * math.sin(a)
                w.plate(c + d * 132 + o * 17, W.unit(d + o * 0.2), W.unit(o + d * 0.7), (7, 7, 31), C)
        else:
            w.part = "tree"
            for h in range(2):
                w.plate(c + d * (16 + 31 * h), f, d, (11, 11, 30), C)
            for h, r in ((0, 26), (1, 24)):
                hoop(w, c + d * (78 + 26 * h), d, f, r, 8, 26, 8, (A, A, W.BLUE), tilt=0.7 * h)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        return ("land", (A, C, B, W.BLUE)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C if abs(lat) < 0.16 else ((A if int(q * 6) % 2 else W.BLUE) if lat > 0 else (B if int(q * 6) % 2 else W.BLUE)), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rooms(w)
    house(w)
    garden(w)
    core(w)
    air.fill(w, "cup", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bed")
    land.first(w, "cat", "water", "cup", "lamp", "family", "table", "bed", "bath", "frame", "path", "floor", "wall", "chimney", "tile", "window", "door", "roof", "tree", "land", "core", "core")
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
    "whole": look(-F * 560 + S * 800 + UP * 900, UP * 610, 104, UP),
    "rooms": look(G(-440, 145, 0), G(200, 145, 0), 100, UP),
    "above": look(G(-90, 175, -30), G(150, 215, 30), 108, UP),
    "below": look(G(210, 118, 40), G(80, 50, -40), 108, UP),
    "wrong": look(G(442, 145, 0), G(-100, 145, 0), 100, -UP),
    "far": look(F * 720 - S * 700 + UP * 640, UP * 590, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Lampions", "cytoplasm": ("Kitchen", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "Pineapple", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecobius", "Charge", 4), ("Panda", "Time", 2), ("Raccoon", "Mass", 3), ("Babirusa", "Space", 4), ("Mouse", "Mass", 3))]
HIVES = []
