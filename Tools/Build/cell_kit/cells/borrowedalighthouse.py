"""Everybody in the street has borrowed something from next door, and by now it is all in the wrong house.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "borrowedalighthouse"
SEED = 4645
NAME = "I Only Want It for the Weekend"
DESCRIPTION = "It began with a ladder. Now the church has a chimney, and there is a pier in a back garden. The man at number nine has a lighthouse and cannot sleep. The lady at number four has got his bed. A bridge has gone to somebody without a river. Nobody wants to be the first to ask. On Fridays they all walk up and down the road carrying things and look the other way. Fly down the middle of the street, under the bridge and round the lighthouse, and see if you can find whose the elephant is."
ORIGIN = {
    "maker": "everybody, and it was only a ladder",
    "today": "one street, in the wrong order",
    "needs": "somebody to be the first to ask",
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
    return R + 9 + 4 * math.sin(8 * (d @ X)) * math.cos(8 * (d @ Z))


def lamp_(w, c, d, f, s):
    """he cannot sleep"""
    w.part = "lighthouse"
    for h in range(9):
        hoop(w, c + d * (20 + 38 * h), d, f, 43 - 2.3 * h, 9, 36, 9, (C,) if h % 2 else (W.BLUE,), tilt=0.06)
    for j in range(9):
        q = math.tau * j / 9
        o = f * math.cos(q) + s * math.sin(q)
        w.plate(c + d * 350 + o * 34, d, o, (28, 8, 25), B)
        if j % 3 == 0:
            w.plate(c + d * 378 + o * 21, o, d, (8, 8, 46), W.BLUE)
    for h in range(2):
        hoop(w, c + d * (412 + 21 * h), d, f, 26 - 13 * h, 7, 25, 8, (B,), tilt=0.7)
    w.part = "beam"
    for e in (-1, 1):
        for h in range(5):
            v = W.unit(f + s * 0.35)
            w.plate(c + d * 378 + v * e * (54 + 46 * h), s, v, (15 + 13 * h, 7, 42), C if h % 2 == 0 else W.BLUE)


def pier_(w, c, d, f, s):
    """in a back garden, and there is no water in it"""
    w.part = "pier"
    for i in range(6):
        for j in (-1, 1):
            w.plate(c + f * (42 * i - 105) + s * 22 * j + d * 74, d, s, (40, 8, 42), C if (i + j) % 2 else W.BLUE)
        if i % 2 == 0:
            for j in (-1, 1):
                w.plate(c + f * (42 * i - 105) + s * 34 * j + d * 36, f, d, (10, 10, 66), B)
    for h in range(2):
        hoop(w, c + f * 105 + d * (96 + 27 * h), d, f, 38 - 14 * h, 8, 30, 8, (B, W.BLUE, C), tilt=0.7 * h)


def bridge_(w, c, d, f, s):
    """and he has not got a river"""
    w.part = "bridge"
    n = 13
    for i in range(n):
        q = math.pi * (i + 0.5) / n
        o = -s * math.cos(q) + d * math.sin(q)
        for j in (-1, 1):
            w.plate(c + (-s * math.cos(q) * 172 + d * math.sin(q) * 168) + f * 26 * j, W.unit(o), f, (43, 12, 50), (B, W.BLUE)[(i + j) % 2])
            w.plate(c + (-s * math.cos(q) * 172 + d * math.sin(q) * 168) + f * 48 * j + o * 24, f, W.unit(s * math.sin(q) + d * math.cos(q)), (30, 8, 42), C)


def elephant_(w, c, d, f, s):
    """nobody has asked"""
    w.part = "elephant"
    for h, r in enumerate((40, 50, 50, 41)):
        hoop(w, c + d * 104 + f * (38 * h - 62), f, d, r, 9, 37, 11, (A, A, W.BLUE))
    for x in (-52, 40):
        for e in (-1, 1):
            for h in range(2):
                w.plate(c + f * x + s * 28 * e + d * (17 + 33 * h), f, d, (24, 24, 32), A if h else B)
    for h in (-1, 0, 1):
        hoop(w, c + d * (136 + 23 * h) + f * 96, d, f, 27 - 8 * abs(h), 7, 24, 9, (A, W.BLUE, A), tilt=0.6 * h)
    for e in (-1, 1):
        w.plate(c + d * 134 + f * 80 + s * 51 * e, W.unit(f + s * 0.5 * e), d, (48, 7, 60), B)
        w.plate(c + d * 100 + f * 129 + s * 14 * e, s, W.unit(f + d * 0.4), (8, 8, 34), W.BLUE)
    for h in range(5):
        w.plate(c + d * (112 - 21 * h) + f * (127 + 8 * h * (1 - h * 0.12)), s, W.unit(-d + f * 0.2), (15 - h, 15 - h, 22), A if h % 2 else W.BLUE)


def ship_(w, c, d, f, s):
    w.part = "ship"
    for h in range(7):
        x = -96 + 32 * h
        half = 31 * (1 - (abs(x + 8) / 128) ** 2.4)
        w.plate(c + f * x + d * 46, d, f, (max(12, half), 8, 31), W.BLUE)
        for z in (-1, 1):
            for a in range(2):
                w.plate(c + f * x + s * z * half * (0.7 + 0.35 * a) + d * (57 + 23 * a), W.unit(s * z - d * (0.8 - 0.5 * a)), f, (25, 8, 31), C if a else B)
    for x in (-40, 40):
        for h in range(4):
            w.plate(c + f * x + d * (70 + 41 * h), f, d, (9, 9, 40), C)
        for h in range(3):
            w.plate(c + f * (x + 9) + d * (106 + 40 * h), f, s, (36, 6, 92 - 21 * h), W.BLUE if h % 2 else A)
    for x in (-50, 50):
        for z in (-1, 1):
            w.plate(c + f * x + s * 22 * z + d * 21, f, d, (11, 11, 40), C)


def wheel_(w, c, d, f, s):
    w.part = "ship"
    o0 = c + d * 160
    hoop(w, o0, f, d, 128, 20, 38, 11, (C, B, W.BLUE))
    for i in range(10):
        q = math.tau * i / 10
        o = d * math.cos(q) + s * math.sin(q)
        for h in range(2):
            w.plate(o0 + o * (38 + 45 * h), f, o, (8, 8, 43), W.BLUE)
        w.plate(o0 + o * 128 + f * 25 - d * 8, f, d, (26, 19, 25), (A, B, C)[i % 3])
    for e in (-1, 1):
        for h in range(4):
            w.plate(c + f * -26 + s * (15 + 17 * (3 - h)) * e + d * (22 + 41 * h), f, W.unit(d - s * 0.42 * e), (11, 11, 42), C)


def bed_(w, c, d, f, s):
    w.part = "pier"
    for i in range(4):
        w.plate(c + f * (34 * i - 51) + d * 32, d, s, (32, 13, 76), C if i else W.BLUE)
    for x, h in ((-72, 74), (72, 50)):
        w.plate(c + f * x + d * h / 2, f, s, (h, 8, 84), B)
    w.part = "borrower"
    person(w, c - f * 0 + d * 46, W.unit(-f), d, W.BLUE, A, (0.2, 0.2), 0.9)


GOT = (lamp_, bridge_, pier_, elephant_, ship_, bed_, wheel_)


def street(w):
    n = 0
    for i in range(30):
        t = -math.pi + math.tau * i / 30
        for e in (-1, 1):
            p, d, f, s = at_(t, 146 * e, 0)
            c = d * (rise(d) + 2)
            n += 1
            k = (i * 2 + (e > 0)) % 60
            if k in (4, 13, 21, 32, 38, 47, 55) or (e < 0 and i == 6) or i in (8,):
                continue
            hs(w, c, d, -s * e, (B, W.BLUE, A, C)[n % 4], (C, B, C, B)[n % 4], 1 + (n * 5) % 3, 0.98)
            if n % 5 == 2:                                        # it began with one of these
                w.part = "ladder"
                a, v = c - s * e * 66 + f * 22, W.unit(d + s * e * 0.3)
                for h in range(5):
                    w.plate(a + v * (16 + 21 * h), turned(v, s), f, (6, 6, 24), W.BLUE)
                for z in (-1, 1):
                    for h in range(3):
                        w.plate(a + f * 15 * z + v * (20 + 40 * h), f, v, (6, 6, 39), C)
    for (i, e, g) in ((2, -1, 0), (6, 1, 3), (10, 1, 2), (16, -1, 6), (19, -1, 4), (23, 1, 5), (27, 1, 0)):
        t = -math.pi + math.tau * i / 30
        p, d, f, s = at_(t, (172 if g != 5 else 142) * e, 0)
        GOT[g](w, d * rise(d), d, f if g != 6 else W.unit(f), s)
    p, d, f, s = at_(-math.pi + math.tau * 8 / 30, 0, 0)
    bridge_(w, d * rise(d), d, f, s)
    w.part = "borrower"
    for i in range(34):                                           # and they look the other way
        t = -math.pi + math.tau * (i + 0.5) / 34
        e = 1 if i % 2 else -1
        p, d, f, s = at_(t, 34 * e, 0)
        c = d * (rise(d) + 5)
        g = W.unit(f * e + s * 0.4 * e)
        person(w, c, d, g, (A, C, B)[i % 3], (C, B, A)[i % 3], (1.6, 1.6), 0.95)
        q = c + d * 61 + g * 38
        w.part = "thing"
        if i % 4 == 0:                                            # a clock
            hoop(w, q + d * 8, g, d, 15, 7, 15, 9, (C, W.BLUE))
        elif i % 4 == 1:                                          # a chair
            w.plate(q, d, g, (24, 6, 24), C)
            w.plate(q + d * 18 + g * 11, g, d, (24, 5, 32), B)
        elif i % 4 == 2:                                          # somebody's door
            w.plate(q + d * 6, g, d, (38, 6, 76), A)
        else:
            for h in range(3):
                w.plate(q + d * (17 * h - 9), d, g, (26 - 6 * h, 15, 26 - 6 * h), (B, W.BLUE, C)[h])
        w.part = "borrower"


def rest(w):
    def clear(d, x, z):
        return abs(z) < 262

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 25), (1, 32), (2, 20)):
            hoop(w, c + d * (39 + 24 * h), d, f, r, 7, 26, 8, (A, B, W.BLUE) if k % 3 == 0 else (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 95, clear, put)

    def paint(d, i, h):
        z = math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z) < 74:
            return ("road", W.BLUE if (i + h) % 3 else B, False, 0)
        if abs(z) < 90:
            return ("road", C, False, 0)
        return ("land", (A, B, A, C, W.BLUE)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C, A, B)[int(q * 9 / math.tau) % 3] if int((lat + 2) * 4) % 2 else (B, C, W.BLUE)[int(q * 9 / math.tau) % 3], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    street(w)
    rest(w)
    core(w)
    air.fill(w, "cup", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="chair")
    land.first(w, "borrower", "thing", "ladder", "beam", "lighthouse", "elephant", "ship", "bridge", "pier", "window", "door", "house", "roof", "tree", "road", "land", "core", "core")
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
    "whole": look(S * 980 + UP * 460 - F * 260, UP * 100, 104, UP),
    "street": look(at_(-0.35, 0, 110)[0], at_(0.45, 0, 60)[0], 106, at_(0)[1]),
    "bridge": look(at_(-1.85, 10, 100)[0], at_(-1.2, 0, 90)[0], 106, at_(-1.5)[1]),
    "lighthouse": look(at_(2.05, 40, 230)[0], at_(2.55, 150, 250)[0], 104, at_(2.3)[1]),
    "elephant": look(at_(-2.25, 10, 130)[0], at_(-1.88, 172, 100)[0], 104, at_(-2.0)[1]),
    "ship": look(at_(0.45, -20, 150)[0], at_(0.86, -180, 100)[0], 104, at_(0.6)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Heisstandingin", "cytoplasm": ("Pockets", "clumps"), "sky": "Gauze"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Amblyrhynchus", "Space", 4), ("Triops", "Mass", 4), ("Thunnus", "Charge", 4), ("Porpita", "Time", 4), ("Macrochelys", "Time", 4))]
HIVES = []
