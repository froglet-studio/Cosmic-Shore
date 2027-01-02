"""A river that is too old for the waterfall and goes down it in a chair.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "riverstairlift"
SEED = 4837
NAME = "It Takes the Chair Down Now"
DESCRIPTION = "The river is not as young as it was, and it takes the chair down now. It has got a rug over its knees and it waves. The fish go down the old way and wait for it at the bottom. There is a button for stop."
ORIGIN = {
    "maker": "a river, after the doctor had a word",
    "today": "a chair on a rail",
    "needs": "somebody to press the button",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)



def bed(t):
    return 96 * math.sin(2.3 * t) * smooth(0.75, 1.3, t)


def rise(d):
    t, y = math.atan2(d @ F, d @ UP) % math.tau, (d @ S) * R
    q = abs(y - bed(t))
    return R + 34 + 12 * math.sin(5 * float(d @ S) + 3 * t) - (22 * (1 - smooth(50, 100, q)) if 0.6 < t < 5.6 else 0)


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


N = 13


def step(k):
    """how far out, and how high"""
    return -150 + 41 * k, 452 - 38 * k


def rest(w):
    for k in range(N):                                            # the waterfall, with steps
        x, z = step(k)
        for j in range(5):
            w.part = "step"
            w.plate(P(x, 46 * (j - 2) - 60, z), UP, F, (44, 14, 42), W.BLUE if (j + k) % 5 == 0 else B)
            w.plate(P(x + 21, 46 * (j - 2) - 60, z - 21), F, UP, (44, 12, 30), B)
        for h in range(int((z + 60) / 48)):                       # the side of it
            for e in (0, 1):
                w.part = "cliff"
                w.plate(P(x, (-186, 192)[e], z - 30 - 48 * h), S, UP, (40, 15, 46), (B if (k + h) % 5 else W.BLUE) if h else C)
    for j in range(8):                                            # and the top of the hill
        for i in range(5):
            w.part = "cliff"
            w.plate(P(-192 - 47 * i, 47 * (j - 3.5), 464 - 5 * i * i), W.unit(UP - F * 0.06 * i), F, (45, 16, 45), C if (i + j) % 6 else W.BLUE)
        for h in range(10):
            w.part = "cliff"
            w.plate(P(-428 - 5 * math.sin(h), 47 * (j - 3.5), 356 - 48 * h), F, UP, (45, 16, 46), B if (h + j) % 5 else W.BLUE)
    for i in range(5):
        for h in range(9):
            for e in (-1, 1):
                w.part = "cliff"
                w.plate(P(-198 - 47 * i, 190 * e, 410 - 48 * h), S, UP, (45, 15, 46), B if (h + i) % 5 else W.BLUE)
    a0, a1 = step(0), step(N - 1)
    v = W.unit(F * (a1[0] - a0[0]) + UP * (a1[1] - a0[1]))
    o = np.cross(S, v)
    if o @ UP < 0:
        o = -o
    for i in range(14):                                           # the rail
        q = (i + 0.5) / 14
        p = P(a0[0] + (a1[0] - a0[0]) * q, -150, a0[1] + (a1[1] - a0[1]) * q)
        w.part = "rail"
        w.plate(p + o * 48, o, v, (24, 17, 46), A if i % 3 else W.BLUE)
        if i % 2:
            w.plate(p + o * 22, S, o, (11, 11, 36), W.BLUE)
    for k in range(N):                                            # the old way: fish
        x, z = step(k)
        for j in range(3):
            w.part = "fall"
            w.plate(P(x + 6, 74 + 38 * j, z + 24), o, v, (35, 12, 53), A if (j + k) % 4 else W.BLUE)
        w.part = "fall"
        w.plate(P(x + 6, -8, z + 15), UP, F, (30, 8, 34), A) if k % 2 else None
    for k in range(8):
        x, z = step(1.4 + 1.4 * k)
        at = P(x, 74 + 38 * (k % 3), z + 72 + 26 * (k % 2))
        g = W.unit(F * (1 - 0.1 * k) + UP * (0.6 - 0.32 * (k % 4)))
        for m in range(4):
            w.part = "fish"
            w.plate(at + g * 23 * (1.5 - m), S, g, (11 + 12 * (m in (1, 2)) + 13 * (m == 3), 13, 22), C if m != 1 else W.BLUE)

    x, z = step(5.6)                                              # it takes the chair down now
    c = P(x, -150, z + 78)
    g = W.unit(F + S * 0.35)
    s = np.cross(UP, g)
    for i in range(2):
        for j in range(2):
            w.part = "chair"
            w.plate(c + g * 52 * (i - 0.5) + s * 56 * (j - 0.5), UP, g, (54, 18, 50), C)
    for j in range(2):
        for h in range(3):
            w.part = "chair"
            w.plate(c - g * (62 + 6 * h) + s * 56 * (j - 0.5) + UP * (34 + 48 * h), W.unit(g + UP * 0.13), W.unit(UP - g * 0.13), (54, 17, 46), C if h != 1 else W.BLUE)
    for e in (-1, 1):
        w.part = "chair"
        w.plate(c + s * 70 * e + UP * 50, UP, g, (20, 14, 100), C)
        w.plate(c + s * 70 * e + UP * 24 + g * 40, g, UP, (18, 14, 44), C)
    for h in range(5):                                            # the river itself
        r = (54, 52, 48, 42, 26)[h]
        w.part = "river"
        hoop(w, c + UP * (30 + 34 * h) - g * 12, UP, g, r, 10, 33, 13, (A, A, W.BLUE) if h % 2 else (A,), tilt=(0, 0, -0.1, -0.2, -0.6)[h], off=h % 2)
    hd = c + UP * 246 - g * 6
    orb(w, hd, UP, g, 58, ((A,), (A, W.BLUE)), "river", 0, 30)
    for e in (-1, 1):
        w.part = "face"
        w.plate(hd + g * 64 + s * 23 * e + UP * 8, g, UP, (17, 11, 21), C)
        w.plate(hd + g * 66 + s * 25 * e + UP * 29, g, W.unit(s * e - UP * 0.3), (9, 12, 32), W.BLUE)
        w.plate(hd + g * 68 + s * 16 * e - UP * 25, g, W.unit(s * e + UP * 0.3), (10, 11, 28), B)
    for m in range(9):                                            # its hair has gone white
        a = math.tau * m / 9
        q = g * math.cos(a) + s * math.sin(a)
        w.part = "face"
        w.plate(hd + UP * 52 + q * 30, W.unit(UP + q * 0.7), W.unit(q - UP * 0.7), (20, 14, 42), W.BLUE)
    for j in range(3):                                            # a rug over its knees
        for h in range(3):
            w.part = "rug"
            w.plate(c + g * (64 + 14 * h) + s * 42 * (j - 1) + UP * (34 - 38 * h), W.unit(g + UP * (1.4 - h) * 0.6), W.unit(UP - g * (1.4 - h) * 0.6), (40, 12, 38), B if (j + h) % 2 else W.BLUE)
    for m in range(5):                                            # and it waves
        w.part = "arm"
        w.plate(c + UP * (146 + 30 * m) + s * (58 + 14 * m) + g * 10, g, W.unit(UP + s * 0.45), (27, 24, 32), A)
    for m in range(4):
        w.plate(c + UP * 296 + s * (106 + 17 * (m - 1.5)) + g * 10, g, W.unit(UP + s * 0.3 * (m - 1.5)), (12, 14, 34), W.BLUE)
    for m in range(6):                                            # the rest of it is still coming
        xx, zz = step(4.0 - 0.95 * m)
        w.part = "river"
        for j in (-1, 1):
            w.plate(P(xx, -150 + 24 * j + 11 * math.sin(m), zz + 88), o, v, (45, 13, 41), A if (m + j) % 3 else W.BLUE)
    p = P(step(N - 1)[0] + 74, -196, 24)                          # there is a button for stop
    for h in range(3):
        w.part = "stop"
        w.plate(p + UP * (-18 + 38 * h), F, UP, (13, 13, 37), W.BLUE)
    w.plate(p + UP * 104, F, UP, (46, 16, 46), W.BLUE)
    hoop(w, p + UP * 104 + F * 15, F, UP, 13, 6, 13, 13, (C,), tilt=0)
    w.part = "folk"
    person(w, p + F * 44 - UP * 40, UP, -F, C, B, (1.6, 0.6), 1.0)

    for i in range(74):                                           # it is all right on the flat
        t = 0.82 + 4.4 * i / 73
        c, d, f, s = at_(t, bed(t), 0)
        g = W.unit(at_(t + 0.02, bed(t + 0.02), 0)[0] - c)
        q = np.cross(d, g)
        for j in range(3):
            w.part = "stream"
            w.plate(d * (rise(d) + 12) + q * 31 * (j - 1), d, g, (29, 9, 30), A if (i + j) % 5 else W.BLUE)
        if i % 9 == 4:
            for m in range(4):
                w.part = "fish"
                w.plate(d * (rise(d) + 40) + g * 21 * (1.5 - m), q, g, (10 + 11 * (m in (1, 2)) + 12 * (m == 3), 12, 20), C)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP) % math.tau, (d @ S) * R
        return d @ UP > 0.50 or abs(y - bed(t)) < 104 and 0.6 < t < 5.6

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 2, d, f, (C, W.BLUE)[k % 2], B, 1 + k % 2, 0.95, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((C, C, W.BLUE), (B, B, W.BLUE))[k % 3 == 1], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", ((C if (h // 3) % 2 else (A if d @ UP < -0.1 else C)) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if math.sin(6 * lat + math.sin(2 * q)) > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "chair", "steps", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="boat")
    land.first(w, "face", "stop", "rug", "arm", "fish", "chair", "river", "folk", "window", "door", "house", "roof", "rail", "fall", "step", "stream", "cliff", "tree", "land", "core", "core")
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
    "whole": look(P(720, -520, 440), P(0, 0, 230), 104, UP),
    "chair": look(P(370, -110, 330), P(70, -150, 340), 102, UP),
    "down": look(P(-190, -40, 640), P(260, -90, 130), 108, UP),
    "fish": look(P(420, 170, 150), P(90, 90, 260), 108, UP),
    "up": look(P(640, -30, 20), P(60, -60, 240), 104, UP),
    "flat": look(at_(1.5, 270, 260)[0], at_(2.1, 0, 20)[0], 108, at_(1.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Oneofyoumustgetout", "cytoplasm": ("Pond", "streams"), "sky": "Colony"}
FLORA = [
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chelodina", "Mass", 4), ("Platypus", "Charge", 3), ("Jacana", "Time", 4), ("TreeFrog", "Space", 4), ("WaterStrider", "Space", 4))]
HIVES = []
