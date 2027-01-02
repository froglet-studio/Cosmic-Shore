"""The kitchen where they make the sun its breakfast before it is let out.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sunbreakfast"
SEED = 4710
NAME = "You Are Not Going Out on Just a Star"
DESCRIPTION = "It says it is not hungry. It has got one boot on. They have done it a hill of porridge and there is a hole in the middle with a lake of honey. A cockerel is stood in the door with a watch. Half the world is waiting in the dark with the kettle on. It has burnt the toast by looking at it. It wants to know if it has got to go behind a cloud again. Its scarf is red. Eat. It is four minutes to. Fly round the bowl, in under its chin, over the burnt end of the table, and out by the door with the cockerel."
ORIGIN = {
    "maker": "whoever is up first",
    "today": "a kitchen, and a hill of porridge",
    "needs": "it to eat something",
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


def sphere(w, c, r, up, look_, rows, fn, thick=12):
    s = W.unit(np.cross(up, look_))
    f = np.cross(s, up)
    for i in range(rows):
        la = -1.38 + 2.76 * i / (rows - 1)
        k = max(4, round(math.tau * r * math.cos(la) / (r * 2.76 / (rows - 1) * 1.1)))
        for j in range(k):
            a = math.tau * (j + 0.5 * (i % 2)) / k
            o = (f * math.cos(a) + s * math.sin(a)) * math.cos(la) + up * math.sin(la)
            got = fn(la, math.remainder(a, math.tau), i, j)
            if got:
                w.part = got[0]
                n = W.unit(o)
                w.plate(c + o * r, n, turned(n, up), (math.tau * r * max(math.cos(la), 0.1) / k * 0.93, thick, r * 2.76 / (rows - 1) * 0.9), got[1])


SC = (-176, 306, 0)                                               # where it is sitting


def sun(w):
    """it says it is not hungry"""
    m = G(*SC)

    def fn(la, a, i, j):
        for e in (-1, 1):
            if math.hypot(a - 0.42 * e, (la - 0.24) * 1.3) < 0.14:
                return ("eye", W.BLUE)
        if abs(a) < 0.36 and abs(la + 0.36 + 0.5 * a * a) < 0.09:  # a face on it
            return ("mouth", B)
        return ("sun", C if (i * 3 + j) % 9 else W.BLUE)
    sphere(w, m, 142, UP, F, 13, fn, 14)
    w.part = "ray"
    for i in range(22):
        a = math.tau * i / 22
        o = S * math.cos(a) + UP * math.sin(a)
        if math.sin(a) < -0.55:
            continue
        for g in range(2 + i % 2):
            w.plate(m - F * 24 + o * (178 + 31 * g), F, W.unit(o + W.unit(np.cross(F, o)) * 0.3 * g), (27 - 8 * g, 11, 29), C)
    w.part = "scarf"                                              # its scarf is red
    for h in range(2):
        r = 112 - 14 * h
        for i in range(20):
            a = math.tau * i / 20
            o = F * math.cos(a) + S * math.sin(a)
            w.plate(m - UP * (112 + 23 * h) + o * r * 0.92, W.unit(o - UP * 0.5), W.unit(np.cross(UP, o)), (22, 15, math.tau * r / 20 * 0.86), B if (i + h) % 4 else W.BLUE)
    for i in range(5):
        w.plate(m - UP * (120 + 27 * i) + F * (118 - 3 * i) + S * 58, W.unit(F + UP * 0.1), UP, (30, 11, 26), B if i % 2 else W.BLUE)
    w.part = "hand"
    for e in (-1, 1):
        for i in range(5):
            q = i / 4
            w.plate(m + S * e * (150 + 34 * math.sin(math.pi * q) - 34 * q) + F * (26 + 132 * q) - UP * (44 + 118 * math.sin(1.5 * q)), UP, W.unit(F + S * e * 0.5 * (0.4 - q) - UP * 0.4 * (1 - q)), (25, 22, 35), C)


def table_top(w):
    TY = 118.0
    for i in range(-3, 6):
        for j in range(-6, 7):
            x, z = 45 * i + 40, 45 * j
            if x < -110:
                continue
            w.part = "table"
            w.plate(G(x, TY, z), UP, F, (43, 13, 43), A if (i + j) % 2 else W.BLUE)
    w.part = "leg"
    for x in (-60, 250):
        for z in (-240, 240):
            for h in range(3):
                w.plate(G(x, 18 + 35 * h, z), F, UP, (21, 21, 34), A)
    w.part = "bowl"                                               # with a lake of honey
    for h in range(4):
        r = 58 + 17 * h
        hoop(w, G(42, TY + 18 + 19 * h, 0), UP, F, r, round(math.tau * r / 30), 20, 11, (B,) if h != 2 else (B, W.BLUE), tilt=-0.75)
    w.part = "porridge"
    for i in range(3):
        r = 88 - 23 * i
        hoop(w, G(42, TY + 88 + 15 * i, 0), UP, F, r, round(math.tau * r / 30), 27, 11, (W.BLUE, W.BLUE, C), tilt=1.1)
    w.part = "honey"
    w.plate(G(42, TY + 112, 0), UP, F, (46, 9, 46), C)
    w.part = "spoon"
    v = W.unit(F * 0.6 + UP * 0.75 + S * 0.5)
    for i in range(5):
        w.plate(G(74, TY + 112, 30) + v * (16 + 28 * i), W.unit(np.cross(v, S)), v, (12, 9, 27), A)
    for z, burnt in ((-172, 1), (172, 0)):                        # by looking at it
        w.part = "rack"
        for k in range(4):
            c = G(20 + 39 * k, TY + 36, z)
            w.part = "toast"
            for g in (-1, 1):
                w.plate(c + S * 17 * g, F, UP, (32, 11, 46), B if burnt else C)
            w.plate(c + UP * 31, F, S, (17, 11, 54), W.BLUE if not burnt else B)
    w.part = "egg"
    c = G(178, TY + 10, 96)
    for h, r in ((0, 15), (1, 21), (2, 26), (3, 22), (4, 13)):
        hoop(w, c + UP * (10 + 16 * h), UP, F, r, 8, 17, 8, (W.BLUE,) if h > 1 else (B,), tilt=(h - 2) * 0.35)
    w.part = "jug"
    c = G(176, TY + 8, -92)
    for h, r in ((0, 25), (1, 31), (2, 29), (3, 21), (4, 24)):
        hoop(w, c + UP * (12 + 22 * h), UP, F, r, 9, 22, 9, (A, W.BLUE) if h == 2 else (A,), tilt=(h - 2) * 0.2)
    w.part = "boot"                                               # it has got one on
    for z, on in ((60, 0), (-300, 1)):
        c = G(-40, 0, -62) if not on else G(300, 0, -292)
        for h in range(3):
            hoop(w, c + UP * (17 + 27 * h), UP, F, 27, 8, 27, 10, (B,), tilt=0)
        w.plate(c + F * 36 + UP * 14, UP, F, (44, 27, 42), B)


def kitchen(w):
    for i in range(-7, 8):
        for h in range(9):
            z = 47 * i
            win = abs(z) < 0 or (abs(abs(z) - 210) < 62 and 3 <= h <= 6)
            if win:
                continue
            w.part = "wall"
            w.plate(G(-362, 24 + 47 * h, z), F, UP, (45, 14, 45), B if (i + h) % 4 else W.BLUE)
    for e in (-1, 1):                                             # shelves down the side
        for h in range(3):
            for i in range(7):
                w.part = "shelf"
                w.plate(G(-300 + 47 * i, 120 + 88 * h, 356 * e), UP, F, (46, 11, 45), C)
                if (i + h) % 2:
                    w.part = "pot"
                    hoop(w, G(-300 + 47 * i, 149 + 88 * h, 356 * e), UP, F, 17, 7, 41, 8, ((A, B, W.BLUE)[(i + 2 * h) % 3],), tilt=0)
        for i in range(8):
            w.part = "wall"
            for h in range(7):
                if h in (3, 4) and i % 3 == 1:
                    continue
                w.plate(G(-324 + 47 * i, 24 + 47 * h, 388 * e), S, UP, (45, 13, 45), B if (i + h) % 5 else W.BLUE)
    for i in range(5):                                            # a stove, and somebody at it
        for h in range(3):
            w.part = "stove"
            w.plate(G(-318, 20 + 38 * h, -58 + 30 * i - 240), F, UP, (28, 40, 36), A if h != 1 else W.BLUE)
    w.part = "cook"
    person(w, G(-60, 0, 306), UP, W.unit(-S * 0.8 - F * 0.3), A, W.BLUE, (1.9, 0.6), 1.45)
    c = G(366, 0, 0)                                              # by the door, with a watch
    w.part = "frame"
    for e in (-1, 1):
        for h in range(8):
            w.plate(c + S * 104 * e + UP * (20 + 40 * h), F, UP, (28, 28, 39), C)
    for i in range(6):
        w.plate(c + UP * 338 + S * 41 * (i - 2.5), F, S, (28, 28, 39), C)
    q = G(330, 0, 44)
    f = -F
    w.part = "cock"
    for la, r, y in ((0, 30, 46), (1, 36, 66), (2, 30, 86), (3, 20, 108), (4, 16, 126)):
        hoop(w, q + UP * y + f * (6 * la - 8), UP, f, r, 8, 21, 9, (C,) if la % 2 else (C, W.BLUE), tilt=(la - 1.5) * 0.25)
    w.plate(q + UP * 143 + f * 16, UP, f, (24, 10, 26), C)
    for i in range(3):
        w.plate(q + UP * (159 + 4 * (i == 1)) + f * (8 + 11 * i), S, UP, (10, 8, 20), B)
    w.plate(q + UP * 128 + f * 39, UP, f, (10, 9, 19), W.BLUE)
    for i in range(5):
        a = 0.5 + 0.32 * i
        v = W.unit(-f * math.cos(a) + UP * math.sin(a))
        w.plate(q + UP * 66 - f * 34 + v * 44, S, v, (15, 10, 56), (A, B, C)[i % 3])
    for e in (-1, 1):
        w.plate(q + UP * 14 + S * 13 * e, f, UP, (8, 8, 28), W.BLUE)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.6

    def put(k, d, x, z):                                          # waiting in the dark, with the kettle on
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (A, W.BLUE, A)[k // 2 % 3], (B, A, W.BLUE)[k // 2 % 3], 1 + k % 3 // 2, 0.95)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE) if k % 4 else (B, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.66:
            return ("floor", (C if (i + h) % 2 else W.BLUE), False, 0)
        return ("night", (C, A, W.BLUE, B)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.cos(5 * q) * math.cos(lat) > 0.3 else (B if lat < 0 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sun(w)
    table_top(w)
    kitchen(w)
    rest(w)
    core(w)
    air.fill(w, "chair", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="spoon")
    land.first(w, "eye", "mouth", "honey", "spoon", "egg", "toast", "boot", "jug", "scarf", "hand", "ray", "sun", "porridge", "bowl", "leg", "table", "cock", "cook", "pot", "frame", "shelf", "stove", "wall", "window", "door", "house", "roof", "tree", "floor", "night", "core", "core")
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
    "whole": look(F * 700 + UP * 1000 + S * 460, UP * 600, 104, UP),
    "face": look(G(250, 330, 60), G(-170, 270, 0), 106, UP),
    "bowl": look(G(120, 300, -230), G(0, 200, 20), 106, UP),
    "door": look(G(-60, 210, -270), G(340, 130, 40), 106, UP),
    "under": look(G(320, 60, -190), G(-60, 130, 20), 106, UP),
    "out": look(G(560, 170, 0), G(100, 230, 0), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Steam", "cytoplasm": ("Kitchen", "layers"), "sky": "Window"}
FLORA = [
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Panda", "Charge", 2), ("Raccoon", "Time", 3), ("Goose", "Mass", 3), ("Porcupine", "Space", 3), ("Ailurus", "Mass", 4))]
HIVES = []
