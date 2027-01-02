"""Somebody has to go and buy some more dark.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "darkcupboard"
SEED = 4716
NAME = "We Only Had a Bit Left"
DESCRIPTION = "They ran out in June. It is sold in a shop at the end of the world with one bulb in it, and that is off. It comes on a roll or in lumps, and there is a barrel of it that you do yourself with a jug. The deep sort is behind the counter, you have to ask. An owl has got a list. There is a man who wants just enough for under a bed. The bats are only looking. You carry it home in a sack and it always leaks and that is what evening is. Fly in under the bell, along between the rolls, down round the barrel, and out by the sack with the hole."
ORIGIN = {
    "maker": "nobody, they ran out in June",
    "today": "a shop, and a light that is off",
    "needs": "enough of it to go under a bed",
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
    return table(d, 460, 0.42)


def roll(w, c, ax, r, L, hue):
    """it comes on a roll"""
    n = max(8, round(math.tau * r / 23))
    o = turned(ax, UP) if abs(ax @ UP) < 0.9 else F
    k = max(1, round(L / 52))
    for i in range(k):
        w.part = "roll"
        hoop(w, c + ax * L * ((i + 0.5) / k - 0.5), ax, o, r, n, L / k * 0.95, 11, (hue,), tilt=0)
    q = np.cross(ax, o)
    for e in (-1, 1):
        w.part = "end"
        for i in range(9):
            a = 1.2 * i
            w.plate(c + ax * (L / 2 + 3) * e + (o * math.cos(a) + q * math.sin(a)) * r * (0.12 + 0.075 * i), ax, W.unit(-o * math.sin(a) + q * math.cos(a)), (7, 6, r * (0.16 + 0.07 * i)), W.BLUE)


def rolls(w):
    for e in (-1, 1):
        for x in range(5):
            for h in range(4 - (x == 2) * 0):
                if (x, h, e) in ((2, 3, 1), (4, 3, -1), (0, 3, 1)):
                    continue
                r = 37
                roll(w, G(-196 + 104 * x, 52 + 86 * h, 268 * e), S, r, 156, (B, B, A)[(x + h) % 3])
            w.part = "post"
            for h in range(8):
                w.plate(G(-248 + 104 * x, 22 + 44 * h, 196 * e), F, UP, (13, 15, 42), C)
        for h in range(5):
            for i in range(10):
                w.part = "shelf"
                w.plate(G(-236 + 52 * i, 8 + 86 * h, 268 * e), UP, F, (150, 8, 50), C if (i + h) % 4 else W.BLUE)
    for i in range(26):                                           # and one has been pulled out to look at
        q = i / 25
        for g in range(3):
            w.part = "cloth"
            y = 214 - 196 * smooth(0, 0.55, q) + 15 * math.sin(8 * q) * q
            w.plate(G(12 + 14 * math.sin(4 * q), y, 190 - 330 * q) + F * 43 * (g - 1), W.unit(UP + S * (0.95 * smooth(0.6, 0, q) - 0.3 * math.cos(8 * q) * q)), W.unit(S * -1 - UP * (0.95 * smooth(0.6, 0, q))), (41, 8, 17), B if (i // 3) % 4 else A)


def counter(w):
    """the deep sort is behind, you have to ask"""
    for i in range(-4, 5):
        for h in range(3):
            w.part = "counter"
            w.plate(G(-300, 20 + 37 * h, 43 * i), F, S, (35, 15, 41), A if (i + h) % 4 else W.BLUE)
        w.part = "top"
        w.plate(G(-310, 118, 43 * i), UP, S, (62, 12, 42), C)
    w.part = "keeper"
    person(w, G(-366, 14, 40), UP, F, W.BLUE, C, (1.1, 0.7), 1.35)
    for k in range(3):                                            # it comes in lumps
        c = G(-306, 146, -118 + 50 * k)
        w.part = "lump"
        w.plate(c, W.unit(UP + F * 0.3 * (k - 1)), W.unit(S + F * 0.5 * k), (34, 36, 32), B)
        w.plate(c + UP * 26, W.unit(UP - F * 0.3), W.unit(F + S * 0.4 * k), (22, 20, 23), B)
    for j in range(-4, 5):
        for h in range(6):
            w.part = "drawer"
            w.plate(G(-414, 28 + 52 * h, 48 * j), F, UP, (45, 19, 48), B if (j + h) % 3 else W.BLUE)
            w.part = "knob"
            w.plate(G(-400, 28 + 52 * h, 48 * j), F, UP, (10, 10, 10), C)
    c = G(-40, 0, 40)                                             # that you do yourself, with a jug
    w.part = "barrel"
    for h, r in ((0, 57), (1, 66), (2, 69), (3, 66), (4, 57)):
        hoop(w, c + UP * (18 + 30 * h), UP, F, r, 15, 30, 12, (C, C, W.BLUE) if h != 2 else (A,), tilt=(h - 2) * 0.14)
    w.part = "pool"
    for i in range(7):
        a = math.tau * i / 6
        o = (F * math.cos(a) + S * math.sin(a)) * (0 if i == 6 else 34)
        w.plate(c + UP * 142 + o, UP, F, (30, 8, 30), B)
    w.part = "jug"
    for h in range(3):
        hoop(w, c + UP * (156 + 17 * h) + F * 78, UP, F, 17 + 2 * h, 7, 17, 7, (A,), tilt=0)


def customers(w):
    q = G(138, 0, -52)                                            # an owl has got a list
    w.part = "owl"
    f = -F
    for h, r in ((0, 29), (1, 36), (2, 37), (3, 34), (4, 32)):
        hoop(w, q + UP * (18 + 25 * h), UP, f, r, 9, 25, 10, (C, C, W.BLUE) if h < 3 else (C,), tilt=(h - 1.5) * 0.1)
    for e in (-1, 1):
        hoop(w, q + UP * 116 + f * 34 + S * 16 * e, f, UP, 12, 7, 7, 8, (A,), tilt=0)
        w.plate(q + UP * 146 + S * 22 * e, f, W.unit(UP + S * 0.5 * e), (11, 8, 25), C)
        w.plate(q + UP * 62 + S * 42 * e, S, UP, (38, 9, 66), B)
    w.plate(q + UP * 101 + f * 40, f, UP, (8, 10, 15), W.BLUE)
    w.part = "list"
    for i in range(4):
        w.plate(q + f * 62 + UP * (77 - 23 * i) + S * 20, W.unit(f + UP * 0.2), UP, (26, 5, 22), W.BLUE)
    w.part = "man"
    person(w, G(214, 0, 74), UP, W.unit(-F - S * 0.2), A, B, (1.2, 0.5), 1.05)            # enough for under a bed
    for k in range(9):                                            # are only looking
        a = 0.7 * k
        c = G(-120 + 60 * k, 330 + 30 * math.sin(2 * k), 90 * math.sin(1.7 * k))
        w.part = "bat"
        w.plate(c, F, UP, (13, 13, 25), B)
        for e in (-1, 1):
            for i in range(2):
                w.plate(c + S * e * (21 + 25 * i) + UP * (7 - 13 * i), W.unit(F + UP * 0.3), W.unit(S * e + UP * (0.35 - 0.8 * i)), (25 - 8 * i, 5, 24), B if i else A)
    w.part = "bulb"                                               # and that is off
    for i in range(5):
        w.plate(G(60, 470 - 26 * i, 0), F, UP, (5, 5, 25), W.BLUE)
    for la, r in ((-1.0, 16), (-0.3, 28), (0.4, 30), (1.0, 18)):
        hoop(w, G(60, 324 + 20 * la * 1.2, 0), UP, F, r, 8, 20, 7, (W.BLUE,) if la < 0.9 else (C,), tilt=-la * 0.7)


def front(w):
    for h in range(9):
        for i in range(-7, 8):
            if abs(i) < 2 and h < 6 or abs(abs(i) - 4.5) < 2 and 2 <= h < 6:
                continue
            w.part = "front"
            w.plate(G(330, 24 + 47 * h, 47 * i), F, UP, (45, 14, 45), A if (i + h) % 4 else W.BLUE)
    w.part = "awning"
    for i in range(-7, 8):
        for g in range(2):
            w.plate(G(358 + 38 * g, 322 - 21 * g, 47 * i), W.unit(UP + F * 0.5), W.unit(F - UP * 0.5), (45, 8, 42), B if i % 2 else C)
    w.part = "bell"
    hoop(w, G(312, 278, 44), UP, F, 15, 8, 23, 7, (C,), tilt=-0.4)
    for k in range(3):                                            # and that is what evening is
        t = (0.86, 1.28, 1.74)[k]
        p, d, f, s = at_(t, 24 * (-1) ** k, 0)
        c = d * (rise(d) + 1)
        w.part = "man"
        person(w, c, W.unit(d + f * 0.2), turned(W.unit(d + f * 0.2), f), (A, C, W.BLUE)[k], (C, B, C)[k], (1.6, 1.6), 1.1)
        w.part = "sack"
        for h, r in ((0, 27), (1, 40), (2, 41), (3, 27), (4, 13)):
            hoop(w, c - f * 60 + d * (42 + 25 * h), d, f, r, 9, 25, 10, (B,) if h < 4 else (C,), tilt=(h - 1.5) * 0.3)
    for i in range(34):
        t = 0.74 + 0.05 * i
        for g in range(1 + i // 9):
            p, d, f, s = at_(t, 24 * math.sin(3 * i) + 26 * (g - i // 18), 0)
            w.part = "leak"
            w.plate(d * (rise(d) + 6 + 5 * g), W.unit(d + s * 0.2 * (-1) ** i), f, (23, 7, 22), B)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return d @ UP > 0.55 or abs(z) < 120 and 0 < t < 2.6

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        t = math.atan2(d @ F, d @ UP)
        late = t > 1.4 or t < -1.7                                # it has got here already
        if k % 2:
            hs(w, c + d * 3, d, f, B if late else (C, W.BLUE, A)[k // 2 % 3], (A, W.BLUE)[k % 4 // 2] if late else (A, C, C)[k // 2 % 3], 1 + k % 3 // 2, 0.95, C)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (B, W.BLUE) if late else (A, A, C), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        if d @ UP > 0.68:
            return ("floor", W.BLUE if (i + h) % 2 else C, False, 0)
        if t > 1.55 or t < -1.9:
            return ("evening", B if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (C, A, W.BLUE, A)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (B, 0) if lat < 0.5 + 0.3 * math.sin(3 * q) else (C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    customers(w)
    counter(w)
    rolls(w)
    front(w)
    rest(w)
    core(w)
    air.fill(w, "lamp", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="moon")
    land.first(w, "list", "bulb", "bat", "owl", "jug", "pool", "lump", "knob", "keeper", "man", "bell", "leak", "sack", "barrel", "end", "cloth", "roll", "post", "shelf", "top", "counter", "drawer", "awning", "front", "window", "door", "house", "roof", "tree", "floor", "evening", "land", "core", "core")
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
    "whole": look(F * 780 + UP * 940 + S * 420, UP * 600, 104, UP),
    "in": look(G(296, 190, -20), G(-300, 150, 0), 108, UP),
    "rolls": look(G(290, 250, -110), G(-100, 170, -262), 106, UP),
    "owl": look(G(-210, 190, 70), G(140, 90, -20), 106, UP),
    "up": look(G(-180, 60, -130), G(40, 330, 30), 108, UP),
    "out": look(at_(2.0, 0, 340)[0], at_(1.1, 0, 90)[0], 106, at_(1.6)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Bats", "cytoplasm": ("Midnight", "clumps"), "sky": "Well"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("VampireSquid", "Time", 4), ("Orthocone", "Charge", 4), ("BarnOwl", "Mass", 4), ("Deinopis", "Space", 4), ("Wolf", "Charge", 2))]
HIVES = []
