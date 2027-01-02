"""Somebody has left the wind on all night and it has blown everything into one corner.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "windcorner"
SEED = 4670
NAME = "Try Looking in the Corner"
DESCRIPTION = "It is all here. There are nine thousand hats, and a bandstand with the band. Three kites have made friends. A field has come with the scarecrow still saying no. It has sorted itself out by weight, the way it does, with the feathers on the top. People come on Sundays with a list. A bicycle is going round and round on its own. Somebody's washing has got into a yacht. The corner was only ever a corner and is doing its best. Fly in low where it all comes from, up the drift of hats, and round and round at the top."
ORIGIN = {
    "maker": "somebody who left the wind on",
    "today": "one corner, and everything is in it",
    "needs": "a list, on a Sunday",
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


CO = 330.0                                                        # the corner is at CO, CO


def rise(d):
    return table(d, 560, 0.38)


def heap(x, z):
    """the drift"""
    r = math.hypot(CO - x, CO - z)
    return 10 + 235 * math.exp(-(r / 235) ** 2) + 60 * smooth(420, 120, r) + 7 * math.sin(x / 31) * math.cos(z / 27)


def walls(w):
    """it is only a corner, and it is doing its best"""
    for k, (n, v) in enumerate(((F, S), (S, F))):
        for i in range(14):
            for h in range(9):
                q = CO - 24 - 52 * i
                if h > 8 - max(0, i - 6):
                    continue
                w.part = "wall"
                p = UP * (BASE + 24 + 47 * h) + n * (CO + 12) + v * (q + (26 if h % 2 else 0) - 13)
                w.plate(p, n, v, (45, 12, 50), (B if k else C) if (i + 2 * h) % 5 else W.BLUE)
        for i in range(8):
            w.part = "cap"
            w.plate(UP * (BASE + 24 + 47 * 9) + n * (CO + 12) + v * (CO - 24 - 48 * i), UP, v, (34, 14, 46), W.BLUE)


def hat(w, c, u, f, hue, k, kind):
    w.part = "hat"
    w.plate(c, u, f, (38 * k, 5 * k, 42 * k), hue)
    if kind % 3 == 0:
        w.plate(c + u * 17 * k, f, u, (22 * k, 23 * k, 29 * k), hue)
    elif kind % 3 == 1:
        w.plate(c + u * 9 * k, u, f, (23 * k, 13 * k, 26 * k), W.BLUE)
    else:
        w.plate(c + u * 11 * k, W.unit(u + f * 0.3), f, (24 * k, 9 * k, 24 * k), hue)


def drift(w):
    """nine thousand of these"""
    n = 0
    for i in range(16):
        for j in range(16):
            x, z = CO - 26 - 45 * i + 9 * math.sin(3 * j), CO - 26 - 45 * j + 9 * math.sin(3 * i)
            y = heap(x, z)
            r = math.hypot(CO - x, CO - z)
            if y < 26 and (i + j) % 3:
                continue
            if r > 610 or math.hypot(x - 40, z - 215) < 74 or math.hypot(x - 215, z - 20) < 62:
                continue
            n += 1
            gx, gz = heap(x + 5, z) - heap(x - 5, z), heap(x, z + 5) - heap(x, z - 5)
            u = W.unit(UP * 10 - F * gx - S * gz + (F * math.sin(5 * n) + S * math.cos(3 * n)) * 2.5)
            f = turned(u, F * math.cos(n) + S * math.sin(n))
            hue = (A, C, B, W.BLUE, A)[(n * 3 + i) % 5]
            hat(w, G(x, y + 8, z), u, f, hue, 0.98, n)
            w.part = "under"
            w.plate(G(x, max(4, y - 15), z), u, f, (43, 14, 43), (B, A)[n % 2])


def blown(w):
    w.part = "stand"                                              # with the band
    c = G(40, heap(40, 215) - 6, 215)
    u = W.unit(UP + F * -0.22 - S * 0.16)
    f = turned(u, -F)
    s = np.cross(u, f)
    hoop(w, c, u, f, 40, 8, 34, 14, (W.BLUE, C), tilt=9)
    w.plate(c + u * 4, u, f, (62, 9, 62), C)
    for i in range(6):
        a = math.tau * i / 6
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(c + o * 51 + u * 52, o, u, (7, 7, 92), W.BLUE)
        w.plate(c + o * 32 + u * 117, W.unit(u + o * 0.6), o, (52, 7, 56), B if i % 2 else C)
    w.part = "man"
    for i in range(4):
        a = math.tau * (i + 0.5) / 4
        o = f * math.cos(a) + s * math.sin(a)
        person(w, c + o * 27 + u * 9, u, o, (A, B, W.BLUE, C)[i], C, (1.3, 1.3), 0.62)
    w.part = "yacht"                                              # and it has got somebody's washing
    c = G(215, heap(215, 20) + 24, 20)
    u = W.unit(UP + S * 0.42 - F * 0.1)
    f = turned(u, F + S)
    s = np.cross(u, f)
    for e in (-1, 1):
        for i in range(4):
            w.plate(c + f * (34 * i - 51) + s * (17 - 3 * abs(i - 1)) * e, W.unit(s * e - u * 0.5), f, (30, 7, 33), W.BLUE if i % 2 else C)
    w.plate(c + u * 14, u, f, (30, 6, 122), C)
    for h in range(4):
        w.plate(c + u * (34 + 39 * h), s, u, (7, 7, 37), C)
        w.plate(c + u * (40 + 35 * h) + f * (30 - 5 * h), s, u, (48 - 10 * h, 5, 33), A if h % 2 else W.BLUE)
    for i in range(6):
        w.part = "washing"
        w.plate(c + u * (142 - 18 * i) - f * (14 + 13 * i), s, u, (12, 4, 30 if i % 2 else 21), (B, C, W.BLUE)[i % 3])
    w.part = "crow"                                               # still saying no
    c = G(-120, 14, 130)
    for i in range(4):
        for j in range(4):
            w.plate(c + F * (34 * i - 51) + S * (34 * j - 51) - UP * 2, W.unit(UP + F * 0.12), F, (32, 14, 32), C if (i + j) % 3 else W.BLUE)
    w.plate(c + UP * 50, F, UP, (8, 8, 88), W.BLUE)
    w.plate(c + UP * 72, F, S, (9, 9, 108), W.BLUE)
    w.plate(c + UP * 62, F, UP, (36, 14, 44), B)
    for e in (-1, 1):
        w.plate(c + UP * 66 + S * 34 * e, F, S, (24, 9, 30), B)
    w.plate(c + UP * 101, F, UP, (22, 20, 24), C)
    w.plate(c + UP * 117, UP, F, (38, 6, 38), A)
    w.plate(c + UP * 129, UP, F, (20, 18, 20), A)
    w.part = "bike"                                               # round and round, on its own
    for i in range(3):
        a = 2.1 * i + 0.4
        o = F * math.cos(a) + S * math.sin(a)
        v = -F * math.sin(a) + S * math.cos(a)
        q = G(-190, 18, -130) + o * 88
        if i:
            continue
        for e in (-1, 1):
            hoop(w, q + v * 31 * e + UP * 13, o, UP, 25, 9, 17, 6, (C, W.BLUE), tilt=9)
        w.plate(q + UP * 24, o, v, (6, 6, 44), A)
        w.plate(q + UP * 44 - v * 14, UP, v, (13, 6, 22), B)
        w.plate(q + UP * 50 + v * 22, UP, o, (6, 6, 34), A)


def feathers(w):
    """they go on the top, by weight"""
    w.part = "feather"
    for i in range(150):
        u = i / 150
        a = 0.42 * i
        r = 26 + 150 * u + 12 * math.sin(3 * i)
        y = 262 + 190 * u + 10 * math.cos(2 * i)
        c = G(190 + r * math.cos(a), y, 190 + r * math.sin(a))
        if np.linalg.norm(c) > 1120 or CO - 12 < 190 + r * math.cos(a) or CO - 12 < 190 + r * math.sin(a):
            continue
        v = W.unit(-F * math.sin(a) + S * math.cos(a) + UP * 0.35 * math.sin(i))
        w.plate(c, W.unit(UP + (F * math.cos(a) + S * math.sin(a)) * 0.5), v, (9, 4, 29), (W.BLUE, A, W.BLUE, C)[i % 4])
    for k in range(3):                                            # these have made friends
        w.part = "kite"
        c = G(20 + 74 * k, 330 + 44 * k, 60 - 48 * k)
        n = W.unit(F * 0.6 + S * 0.5 + UP * 0.4)
        u = turned(n, UP + S * 0.3 * (k - 1))
        s = np.cross(n, u)
        for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            w.plate(c + u * 17 * a + s * 15 * b, n, W.unit(u * 1.1 + s * a * b * -0.9), (27, 5, 40), (A, B, C)[k] if a * b > 0 else W.BLUE)
        for h in range(5):
            w.plate(c - u * (46 + 19 * h) + s * 8 * math.sin(1.4 * h + k), n, W.unit(u + s * 0.4 * math.cos(1.4 * h + k)), (8 if h % 2 else 17, 4, 15), C)


def lookers(w):
    w.part = "man"
    for i in range(9):
        x, z = -330 + 60 * i, 92 * math.sin(2.1 * i) - 190
        person(w, G(x, 6, z), UP, W.unit(F * (CO - x) + S * (CO - z)), (A, C, W.BLUE, B)[i % 4], (B, C, A)[i % 3], (0.9, 1.2) if i % 2 else (2.3, 0.4), 0.92)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.6

    def put(k, d, x, z):                                          # and there is nothing left out here
        t = turned(d, F + S)
        s = np.cross(d, t)
        c = d * rise(d)
        if k % 3 == 0:
            w.part = "house"
            for g in (-1, 1):
                w.plate(c + (t * g * 29 + d * 27), t, s, (48, 9, 84), (B, C)[k // 3 % 2])
                w.plate(c + (s * g * 40 + d * 27), s, t, (48, 9, 47), (B, C)[k // 3 % 2])
            w.part = "roof"
            w.plate(c + d * 66 + t * 24, W.unit(d - t * 0.7), s, (56, 9, 100), W.BLUE)
        else:
            w.part = "tree"
            for h in range(4):                                    # it has only ever blown the one way
                q = c + d * (13 + 23 * h) + t * 5 * h * h * 0.6
                w.plate(q, s, W.unit(d + t * 0.27 * h), (10 - h, 10 - h, 26), C)
            for h in range(3):
                w.plate(c + d * (84 + 7 * h) + t * (40 + 24 * h), W.unit(d - t * 0.2), t, (34 - 8 * h, 14, 30), A)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.5 and abs(d @ F) * BASE < 300 * (d @ UP) and abs(d @ S) * BASE < 300 * (d @ UP) and d @ F + d @ S > 0.1:
            return None
        t = d @ W.unit(S - F)
        return ("land", (A, W.BLUE, B, A, C)[int(abs(t * 13 + 0.4 * math.sin(5 * (d @ UP))) + h * 0.3) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, W.BLUE, B, W.BLUE, C)[int((lat * 2.2 + q * 1.6 + 9)) % 5], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    blown(w)
    lookers(w)
    feathers(w)
    walls(w)
    drift(w)
    rest(w)
    core(w)
    land.first(w, "man", "feather", "kite", "washing", "yacht", "stand", "crow", "bike", "hat", "cap", "wall", "under", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(-F * 760 - S * 640 + UP * 1010, UP * 580 + F * 90 + S * 90, 104, UP),
    "in": look(G(-390, 96, -330), G(200, 150, 200), 104, UP),
    "drift": look(G(-60, 150, -40), G(290, 200, 290), 106, UP),
    "band": look(G(-90, 210, 110), G(60, 110, 230), 100, UP),
    "top": look(G(60, 440, 40), G(260, 230, 260), 104, UP),
    "bare": look(-UP * 620 - F * 520 + S * 300, -UP * 430 - F * 200, 104, -UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Swirl", "cytoplasm": ("Feather", "streams"), "sky": "Afterglow"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Butterfly", "Space", 3), ("Hornet", "Mass", 4), ("Lacewing", "Time", 4), ("Draco", "Charge", 4), ("Yi", "Charge", 4))]
HIVES = []
