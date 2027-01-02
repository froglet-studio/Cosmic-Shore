"""A desert has got into the bath.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "desertbath"
SEED = 4712
NAME = "It Has Left a Ring"
DESCRIPTION = "It has never had one. They had to ask it to take its camels off. It went in at one end and the water went out over the other, and there is a beach on the stairs now. All the dunes have gone flat. It wants to know what the duck is for. An oasis has been put on the side with the soap. Eleven men have come out of a caravan with a towel. It says that it can feel its toes, and it did not know. When they pull out the plug there will be nothing in the bath but desert. Fly in over the taps, along between its knees, round the duck, and down over the wet side."
ORIGIN = {
    "maker": "somebody who said that it might like it",
    "today": "a bath, and a whole desert",
    "needs": "somebody to hold the camels",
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
    return table(d, 462, 0.4)


LX, LZ = 330.0, 176.0                                             # half as long, and half as wide


def rim(a, k=1.0):
    e = 0.62
    c, s = math.cos(a), math.sin(a)
    return LX * k * math.copysign(abs(c) ** e, c), LZ * k * math.copysign(abs(s) ** e, s)


def bath(w):
    """there is a beach on the stairs now"""
    for h in range(8):
        q = h / 7
        k = 0.8 + 0.2 * math.sin(1.57 * q)
        n = 62
        for j in range(n):
            a, b = math.tau * j / n, math.tau * (j + 1) / n
            p, r = G(rim(a, k)[0], 62 + 27 * h, rim(a, k)[1]), G(rim(b, k)[0], 62 + 27 * h, rim(b, k)[1])
            v = r - p
            L = float(np.linalg.norm(v))
            v = v / L
            o = W.unit(np.cross(v, UP))
            w.part = "bath"
            w.plate((p + r) / 2, o, UP, (L * 0.95, 13, 26), B if h in (1, 2) or (j + h) % 7 == 0 else W.BLUE)
            if h == 7:
                w.part = "lip"
                w.plate((p + r) / 2 + UP * 21 + o * 13, UP, v, (38, 13, L * 0.95), W.BLUE if j % 6 else B)
    w.part = "claw"
    for x in (-1, 1):
        for z in (-1, 1):
            c = G(222 * x, 0, 128 * z)
            for h in range(2):
                w.plate(c + UP * (30 + 24 * h), F, UP, (30 + 8 * h, 30 + 8 * h, 24), C)
            for g in (-1, 0, 1):
                v = W.unit(F * x + S * (z * 0.6 + 0.6 * g))
                w.plate(c + UP * 9 + v * 24, UP, v, (14, 17, 30), C)
    w.part = "tap"
    for z in (-1, 1):
        c = G(-LX - 6, 262, 58 * z)
        for h in range(3):
            w.plate(c + UP * 26 * h, F, UP, (22, 22, 25), C)
        for i in range(3):
            w.plate(c + UP * 66 + F * (22 + 26 * i), UP, F, (20, 20, 25), C)
        w.plate(c + UP * 42 + F * 78, F, UP, (18, 18, 26), C)
        for g in (0, 1):
            w.plate(c + UP * 96, UP, F if g else S, (15, 11, 56) if g else (15, 11, 20), C)
        for i in range(5):
            w.part = "drop"
            w.plate(c + F * 78 - UP * (6 + 27 * i - 26), F, UP, (10, 10, 21), A)
        w.part = "tap"


WY = 214.0


def dune(w):
    """all of it has gone flat"""
    m = G(-140, WY + 40, 0)

    def body(cx, cy, cz, rx, ry, rz, rows, name):
        for i in range(rows):
            la = -0.2 + 1.65 * i / (rows - 1)
            n = max(4, round(math.tau * rx * math.cos(la) / 34))
            for j in range(n):
                a = math.tau * (j + 0.5 * (i % 2)) / n
                o = F * math.cos(a) * math.cos(la) * rx + S * math.sin(a) * math.cos(la) * rz + UP * math.sin(la) * ry
                nn = W.unit(F * math.cos(a) * math.cos(la) / rx + S * math.sin(a) * math.cos(la) / rz + UP * math.sin(la) / ry)
                w.part = name
                w.plate(G(cx, cy, cz) + o, nn, turned(nn, np.cross(UP, F * math.cos(a) + S * math.sin(a)) + UP * 0.02), (31, 13, math.tau * rx * math.cos(la) / n * 0.93), C if (i + j) % 6 else W.BLUE)
    body(-196, WY + 26, 0, 78, 124, 88, 7, "head")                # leaning back
    body(-66, WY - 4, 0, 74, 62, 104, 5, "belly")                 # its front
    for e in (-1, 1):
        body(62, WY - 8, 62 * e, 44, 116, 40, 6, "knee")
        body(238, WY - 6, 48 * e, 26, 58, 28, 4, "toe")
        for i in range(6):
            q = i / 5
            w.part = "arm"
            w.plate(G(-150 + 118 * q, WY + 62 - 12 * q + 34 * math.sin(math.pi * q), (112 + 52 * math.sin(math.pi * q)) * e), UP, W.unit(F + UP * 0.6 * math.cos(math.pi * q)), (27, 24, 28), C)
    w.part = "eye"
    for e in (-1, 1):                                             # it can feel its toes
        c = G(-124, WY + 92, 30 * e)
        w.plate(c, W.unit(F + UP * 0.3), UP, (23, 13, 27), W.BLUE)
        w.plate(c + F * 9, W.unit(F + UP * 0.3), UP, (11, 9, 13), B)
    w.part = "mouth"
    for i in range(5):
        a = (i - 2) / 2
        w.plate(G(-112, WY + 47 + 11 * a * a, 30 * a), F, W.unit(S + UP * 0.6 * a), (10, 12, 16), B)
    for i in range(-7, 8):
        for j in range(-4, 5):
            x, z = 44 * i, 40 * j
            if (abs(x) / 300) ** 3 + (abs(z) / 158) ** 3 > 1:
                continue
            w.part = "water"
            w.plate(G(x, WY + 5 * math.sin(i + 2 * j), z), W.unit(UP + F * 0.15 * math.cos(i + 2 * j)), F, (38, 9, 42), A if (i * 2 + j) % 7 else W.BLUE)
    c = G(158, WY + 6, -4)                                        # it wants to know what this is for
    w.part = "duck"
    for y, r, k in ((12, 38, 10), (32, 36, 9), (50, 23, 7)):
        hoop(w, c + UP * y, UP, F, r, k, 21, 10, (B,), tilt=0.3 if y > 12 else -0.3)
    for y, r in ((72, 19), (90, 15)):
        hoop(w, c + UP * y - F * 20, UP, F, r, 7, 18, 9, (B,), tilt=0.2)
    w.plate(c + UP * 80 - F * 47, UP, F, (17, 9, 21), W.BLUE)
    w.plate(c + UP * 101 - F * 20, UP, F, (18, 8, 18), B)
    w.part = "foam"
    for k in range(32):
        a = 2.39996 * k
        q = 0.62 + 0.26 * ((k * 0.618) % 1)
        w.plate(G(rim(a, q)[0], WY + 16 + 8 * (k % 3), rim(a, q)[1]), W.unit(UP + F * math.sin(k) * 0.5), S, (21, 15, 21), W.BLUE)


def camels(w):
    """they had to ask it to take them off"""
    for k in range(7):
        a = 0.5 + 0.86 * k
        c = G(math.cos(a) * 442, 0, math.sin(a) * 356)
        d = W.unit(c)
        c = d * rise(d)
        f = W.unit(np.cross(d, W.unit(c)) + turned(d, np.cross(d, W.unit(G(math.cos(a), 0, math.sin(a)) - G(0, 0, 0)))))
        s = np.cross(d, f)
        w.part = "camel"
        for i in range(3):
            w.plate(c + d * (62 + 13 * (i == 1)) + f * 22 * (i - 1), f, d, (29, 31 + 17 * (i == 1), 21), C)
        for i, (x, y) in enumerate(((42, 66), (56, 84), (60, 104))):
            w.plate(c + f * x + d * y, s, W.unit(d + f * 0.4 * (1 - i)), (12, 12, 23), C)
        w.plate(c + f * 74 + d * 117, d, f, (14, 14, 29), C)
        for e in (-1, 1):
            for g in (-1, 1):
                for h in range(2):
                    w.plate(c + f * 21 * g + s * 9 * e + d * (12 + 23 * h), f, d, (8, 8, 22), C if h else W.BLUE)
    for k in range(11):                                           # with a towel
        c = G(388, 0, 27 * (k - 5))
        d = W.unit(c)
        c = d * rise(d)
        w.part = "man"
        person(w, c, d, turned(d, -F), (W.BLUE, B, A)[k % 3], (B, W.BLUE, C)[k % 3], (1.5, 1.5), 1.0)
        w.part = "towel"
        for h in range(3):
            w.plate(c + turned(d, -F) * 41 + d * (76 - 24 * h), F, S, (23, 7, 25), A if k % 2 else B)
    c = G(-250, 276, 186)                                         # an oasis, on the side, with the soap
    w.part = "oasis"
    for h in range(2):
        hoop(w, c + UP * (6 + 13 * h), UP, F, 32 - 9 * h, 9, 13, 15, (C, W.BLUE), tilt=0.4)
    for i in range(3):
        v = W.unit(UP + S * 0.4 * (i - 1) + F * 0.2)
        for h in range(3):
            w.plate(c + UP * 20 + S * 10 * (i - 1) + v * (10 + 19 * h), S, v, (7, 7, 18), C)
        for g in range(5):
            a = math.tau * g / 5 + i
            o = F * math.cos(a) + S * math.sin(a)
            w.plate(c + UP * 20 + S * 10 * (i - 1) + v * 66 + o * 14, W.unit(UP + o * 0.4), W.unit(o - UP * 0.4), (10, 5, 24), A)
    w.part = "soap"
    w.plate(G(-120, 278, 194), UP, F, (38, 22, 62), B)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.55

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:                                            # the stairs, and what was on them
            w.part = "pool"
            hoop(w, c + d * 5, d, f, 32, 9, 7, 27, (A, A, W.BLUE), tilt=0)
        elif k % 3 == 1:
            hs(w, c + d * 3, d, f, (B, W.BLUE, B)[k // 3 % 3], (A, B, C)[k // 3 % 3], 1, 0.95)
        else:
            w.part = "bush"
            for h, r in ((0, 24), (1, 15)):
                hoop(w, c + d * (13 + 20 * h), d, f, r, 7, 21, 9, (A, A, W.BLUE), tilt=0.5)
    spread(w, 170, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.6:
            return ("tile", C if (i + h) % 2 else W.BLUE, False, 0)
        return ("wet", (B, A, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(6 * lat + 1.5 * math.sin(2 * q)) > 0 else (W.BLUE if lat > 0 else A, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    camels(w)
    dune(w)
    bath(w)
    rest(w)
    core(w)
    air.fill(w, "duck", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="cactus")
    land.first(w, "eye", "mouth", "duck", "drop", "oasis", "soap", "man", "towel", "camel", "foam", "head", "belly", "knee", "toe", "arm", "water", "tap", "claw", "lip", "bath", "window", "door", "house", "roof", "bush", "pool", "tile", "wet", "core", "core")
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
    "whole": look(F * 760 + UP * 960 + S * 420, UP * 620, 104, UP),
    "in": look(G(300, 400, 40), G(-150, 260, 0), 106, UP),
    "knees": look(G(196, 352, 0), G(-150, 296, 0), 108, UP),
    "side": look(G(-60, 190, 470), G(0, 190, 0), 104, UP),
    "under": look(G(470, 96, -330), G(0, 130, 0), 106, UP),
    "taps": look(G(-440, 420, -190), G(0, 240, 0), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Tussock", "cytoplasm": ("Puddle", "clumps"), "sky": "Spiral"}
FLORA = [
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "CenturyPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lycosa", "Time", 4), ("Fennec", "Charge", 4), ("FrilledLizard", "Charge", 4), ("Warthog", "Mass", 4), ("Moloch", "Mass", 2))]
HIVES = []
