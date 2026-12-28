"""A field where they are making six funny films at once, and the front of a house is falling on a man in a flat hat.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "donottakeawaythenail"
SEED = 4460
NAME = "He Is Standing Exactly Where the Window Is"
DESCRIPTION = "The whole front of the house is coming down, and it weighs two tons. The man in the flat hat has not noticed. There is a small open window at the top, and he is going to be standing exactly in it, with two inches to spare at each shoulder. They put a nail in the ground to show him where. Half of the people working the camera are looking at the sky instead. Next door there is a custard fight going on, and next to that a man is hanging off a clock over a street that is really only six feet down."
ORIGIN = {
    "maker": "a man who will not use a double",
    "today": "canvas, plaster, two tons of wall and a nail",
    "needs": "a very exact window",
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


def way(q):
    return F * math.cos(q) + S * math.sin(q)


def spotat(q, r):
    """where a set stands, the way it faces, and what is to its side"""
    v = way(q)
    return G(0, 0, 0) + v * r, -v, np.cross(UP, -v)


def wall_(w, c, right, up, nn, wide, high, nx, ny, hue, hole=None, trim=None):
    for i in range(nx):
        for j in range(ny):
            if hole and (i, j) in hole:
                continue
            w.plate(c + right * wide * ((i + 0.5) / nx - 0.5) + up * high * (j + 0.5) / ny, nn, up, (wide / nx * 0.94, 9, high / ny * 0.94), trim if trim and (i in (0, nx - 1) or j == ny - 1) else hue)


def house_(w):
    """two inches at each shoulder"""
    c, f, s = spotat(0.0, 268)
    w.part = "house_"
    for g in (-1, 1):
        wall_(w, c + s * 112 * g - f * 62, f, UP, s, 122, 230, 3, 4, B)
    wall_(w, c - f * 124, s, UP, f, 224, 230, 4, 4, W.BLUE)
    for g in (-1, 1):
        for m in range(3):
            w.plate(c + s * 60 * g - f * (22 + 41 * m) + UP * 266, W.unit(UP + s * g * 0.62), f, (138, 8, 39), C)
    a = 0.80                                                      # it is on its way
    u = W.unit(UP * math.cos(a) + f * math.sin(a))
    n = W.unit(f * math.cos(a) - UP * math.sin(a))
    w.part = "front"
    b = c + f * 14 + UP * 8
    wall_(w, b, s, u, n, 230, 236, 5, 6, C, {(2, 4), (1, 1), (3, 1), (1, 2), (3, 2), (2, 0), (2, 1)}, W.BLUE)
    for m in range(4):
        x = 92 - 61 * m
        w.plate(b + s * x * 0.97 + u * 264, n, u, (55, 9, 50 if abs(x) < 40 else 24), C)
    w.part = "nail"
    p = b + u * (236 * 4.5 / 6)
    p = p - UP * (float(p @ UP) - BASE)
    person(w, p, UP, f, B, A, (0.4, 0.4), 1.0)                    # he has not noticed
    w.part = "nail"
    w.plate(p + f * 26 + UP * 5, UP, f, (4, 9, 4), C)
    hoop(w, p + UP * 3, UP, f, 42, 12, 5, 4, (A,))


def kitchen(w):
    c, f, s = spotat(1.05, 300)
    w.part = "set"
    wall_(w, c - f * 50, s, UP, f, 220, 150, 5, 3, A)
    for g in (-1, 1):
        wall_(w, c + s * 112 * g - f * 14, f, UP, s, 74, 150, 2, 3, W.BLUE)
    w.plate(c + UP * 34, UP, s, (36, 7, 150), W.BLUE)
    for g in (-1, 1):
        w.plate(c + s * 58 * g + UP * 16, s, UP, (26, 7, 28), W.BLUE)
    w.part = "custard"
    for k in range(34):
        a = 2.4 * k
        h = 40 + 110 * ((k * 0.618) % 1)
        p = c + s * 100 * math.sin(a) + f * (10 + 54 * math.cos(1.7 * a)) + UP * h
        if k % 3 == 0:
            hoop(w, p, W.unit(UP + s * math.sin(k) + f * math.cos(k)), f, 10, 7, 6, 4, (C,))
        else:
            w.plate(p, W.unit(UP + s * math.sin(3 * k)), W.unit(f + s * math.cos(2 * k)), (13, 6, 17), C)
    for k in range(6):
        person(w, c + s * 38 * (k - 2.5) + f * (46 if k % 2 else -26), UP, W.unit(s * (-1) ** k + f * 0.2), (W.BLUE, B, A)[k % 3], C, ((2.4, 1.2), (1.8, 2.8))[k % 2], 0.8)


def clock_(w):
    """it is only six feet, but do not tell anybody"""
    c, f, s = spotat(2.1, 312)
    w.part = "set"
    wall_(w, c - f * 8, s, UP, f, 190, 330, 4, 6, B, None, W.BLUE)
    for m in range(6):
        w.plate(c + f * 1 + UP * (40 + 55 * m) + s * 66 * (-1) ** m, f, UP, (24, 5, 34), C)
    w.part = "clock"
    o = c + UP * 236 + f * 8
    hoop(w, o, f, UP, 58, 16, 13, 9, (C,))
    w.plate(o - f * 1, f, UP, (76, 5, 76), W.BLUE)
    rt = np.cross(UP, -f)
    e = W.unit(-UP * 0.5 + rt)
    stick(w, o + f * 7, o + f * 9 + e * 50, 9, 6, A)
    stick(w, o + f * 7, o + f * 8 + UP * 34, 9, 6, A)
    person(w, o + f * 25 + e * 50 - UP * 112, UP, -f, A, W.BLUE, (2.8, 2.8), 0.96)
    w.part = "bed"
    for m in range(3):
        w.plate(c + f * 46 + UP * (8 + 13 * m) + s * 6 * (-1) ** m, UP, s, (72, 11, 112), (C, W.BLUE, A)[m])


def engine(w):
    """it stops. it has always stopped before"""
    c, f, s = spotat(3.14, 300)
    w.part = "rail"
    for g in (-1, 1):
        w.plate(c + s * 26 * g + f * 40 + UP * 6, UP, f, (7, 7, 260), C)
    for m in range(8):
        w.plate(c + f * (-70 + 32 * m) + UP * 1, UP, s, (14, 5, 84), W.BLUE)
    w.part = "engine"
    for m in range(4):
        hoop(w, c - f * (68 - 28 * m) + UP * 62, f, UP, 31, 11, 27, 7, (A, A, A, C) if m < 3 else (C,))
    w.plate(c + f * 32 + UP * 62, f, UP, (44, 6, 44), W.BLUE)
    hoop(w, c + f * 8 + UP * 110, UP, f, 11, 7, 30, 5, (C,))
    hoop(w, c + f * 8 + UP * 132, UP, f, 16, 8, 13, 5, (C,), tilt=-0.5)
    hoop(w, c - f * 30 + UP * 104, UP, f, 14, 8, 20, 5, (C,))
    for m in range(5):
        w.plate(c + f * 50 + s * 13 * (m - 2) + UP * 20, W.unit(f + UP * 0.8), W.unit(UP - f * 0.8 + s * 0.12 * (m - 2)), (9, 6, 42), C)
    for g in (-1, 1):
        for m in range(3):
            hoop(w, c - f * (62 - 42 * m) + s * 34 * g + UP * 27, s, UP, 17, 9, 8, 6, (B,))
    w.part = "smoke"
    for k in range(9):
        w.plate(c - f * 12 * k + f * 8 + UP * (156 + 21 * k) + s * 14 * math.sin(k), W.unit(UP + s * math.sin(2 * k)), W.unit(f + s * math.cos(k)), (22 + 4 * k, 12, 24 + 4 * k), W.BLUE)
    p = c + f * 122 + UP * 16                                     # somebody has tied her up very badly
    w.part = "arm"
    w.plate(p, UP, s, (24, 17, 48), C)
    w.plate(p - s * 38, UP, s, (17, 17, 19), W.BLUE)
    w.plate(p + s * 42, UP, s, (17, 12, 40), B)
    for m in range(3):
        w.plate(p + s * 18 * (m - 1) + UP * 10, UP, f, (5, 5, 34), W.BLUE)


def boat_(w):
    c, f, s = spotat(-2.1, 300)
    w.part = "rocker"                                             # it has got rockers on, and two men who are laughing
    for g in (-1, 1):
        for m in range(7):
            a = -0.9 + 0.3 * m
            v = s * math.sin(a) - UP * math.cos(a)
            w.plate(c + UP * 122 + v * 112 + f * 46 * g, v, np.cross(v, f), (13, 12, 36), C)
    r = W.unit(UP + s * 0.24)
    ss = W.unit(s - r * (s @ r))
    w.part = "set"
    for m in range(5):
        w.plate(c + UP * 46 + ss * 40 * (m - 2), r, f, (37, 7, 108), W.BLUE)
    wall_(w, c + UP * 46 - f * 50, ss, r, f, 200, 120, 5, 3, B, {(1, 1), (3, 1)}, C)
    for g in (-1, 1):
        wall_(w, c + UP * 46 + ss * 102 * g - f * 14, f, r, ss, 72, 120, 2, 3, A)
    for k in range(3):
        person(w, c + UP * 50 + ss * (30 * k - 44) + f * 8, W.unit(UP - s * 0.34), f, (C, B, A)[k], W.BLUE, (2.3, 1.7), 0.76)
    for g in (-1, 1):
        person(w, c + s * 146 * g + f * 6, UP, -s * g, W.BLUE, C, (1.5, 1.5), 0.86)


def saloon(w):
    c, f, s = spotat(-1.05, 300)
    w.part = "set"
    wall_(w, c, s, UP, f, 230, 170, 5, 4, C, {(2, 0), (2, 1)}, B)
    for m in range(5):
        w.plate(c + f * 28 + s * 46 * (m - 2) + UP * 112, W.unit(UP + f * 0.3), s, (58, 7, 43), W.BLUE)
        stick(w, c + f * 54 + s * 46 * (m - 2), c + f * 54 + s * 46 * (m - 2) + UP * 100, 7, 7, B)
    w.part = "chair"
    for k in range(9):                                            # all made of balsa wood
        p = c + f * (76 + 16 * (k % 3)) + s * 30 * (k - 4) + UP * (40 + 66 * ((k * 0.618) % 1))
        e = W.unit(UP + s * math.sin(2 * k) + f * math.cos(3 * k))
        t = turned(e, s)
        w.plate(p, e, t, (18, 4, 18), W.BLUE)
        w.plate(p + e * 13 - t * 9, t, e, (17, 4, 20), W.BLUE)
        for g in (-1, 1):
            stick(w, p - e * 3 + t * 7 * g, p - e * 19 + t * 8 * g, 3, 3, W.BLUE)
    for k in range(5):
        person(w, c + s * 44 * (k - 2) + f * (86 + 12 * (k % 2)), W.unit(UP + s * 0.2 * (-1) ** k), W.unit(s * (-1) ** k + f * 0.4), (A, B, W.BLUE)[k % 3], (B, A)[k % 2], ((1.5, 2.6), (2.8, 2.4))[k % 2], 0.84)


def crews(w):
    n = 0
    for q in (0.0, 1.05, 2.1, 3.14, -2.1, -1.05):
        c, f, s = spotat(q, 108)
        f = -f
        for g in (-1, 1):
            n += 1
            p = c + s * (34 * g) * (1.3 if q == 0 else 1)
            w.part = "camera"
            for m in range(3):
                a = 2.094 * m
                v = f * math.cos(a) + s * math.sin(a)
                stick(w, p + v * 21, p + v * 3 + UP * 58, 5, 5, W.BLUE)
            w.plate(p + UP * 72, UP, f, (17, 24, 28), A if n % 2 else B)
            hoop(w, p + UP * 73 + f * 21, f, UP, 7, 7, 10, 4, (C,))
            for m in range(2):
                hoop(w, p + UP * 96 - f * (7 - 17 * m), s, UP, 9, 8, 6, 5, (C,))
            person(w, p - f * 34, UP, f, (W.BLUE, C, A)[n % 3], (C, B)[n % 2], (1.5, 1.4), 0.8)
        person(w, c + f * 16, UP, f, B, C, (2.0, 0.6), 0.86)      # him with the big cardboard cone
        w.part = "camera"
        hoop(w, c + f * 48 + UP * 78, f, UP, 9, 7, 22, 4, (C,), tilt=-0.35)
    w.part = "sheet"                                              # to keep the sun soft
    for k in range(12):
        q = math.tau * k / 12
        for r in (196, 262):
            for g in (-1, 1):
                a = q + g * 0.115
                if min(abs((a - b + math.pi) % math.tau - math.pi) for b in (0.0, 2.1)) < 0.36:
                    continue
                w.plate(G(0, 372 + 9 * math.sin(3 * a) + 0.12 * (r - 196), 0) + way(a) * r, W.unit(UP + way(a) * 0.12 * math.sin(5 * a)), way(a), (r * 0.215, 4, 61), W.BLUE if (k + (r > 200)) % 3 else A)


def field(w):
    w.part = "floor"
    for i in range(20):
        for k in range(20):
            x, z = 47 * (i - 9.5), 47 * (k - 9.5)
            if math.hypot(x, z) < 452:
                w.plate(G(x, -4, z), UP, F, (44, 7, 44), A if (i // 2 + k // 2) % 2 else W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.38

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        if k % 2:
            home(w, d, f, W.BLUE, (C, B)[k % 4 // 2], 1.1, 1, A)
            return
        w.part = "orange"                                         # it was all orange trees here, before
        for g in (-1, 1):
            for e in (-1, 1):
                c = d * (rise(d) + 3) + s * 33 * g + f * 30 * e
                stick(w, c, c + d * 26, 8, 8, W.BLUE)
                hoop(w, c + d * 40, d, f, 17, 7, 28, 9, (B, B, C))
                w.plate(c + d * 57, d, f, (24, 8, 24), B)
    spread(w, 104, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.42:
            return ("land", W.BLUE, False, 0)
        return ("land", C if d @ (F - S) > 0 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    house_(w)
    kitchen(w)
    clock_(w)
    engine(w)
    boat_(w)
    saloon(w)
    crews(w)
    field(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    house_(w)
    kitchen(w)
    clock_(w)
    engine(w)
    boat_(w)
    saloon(w)
    crews(w)
    field(w)
    core(w)
    air.fill(w, "house", "trail", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "nail", "custard", "hat", "arm", "man", "clock", "chair", "camera", "front", "rocker", "rail", "engine", "smoke", "bed", "house_", "set", "sheet", "orange", "floor", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(-F * 760 + S * 460 + UP * 1060, UP * 660, 104, UP),
    "front": look(G(-20, 150, 130), G(200, 110, 0), 104, UP),
    "custard": look(G(30, 130, 70), G(140, 90, 260), 104, UP),
    "clock": look(G(0, 230, 110), G(-160, 190, 280), 104, UP),
    "engine": look(G(-120, 150, -110), G(-290, 80, 10), 104, UP),
    "far": look(F * 800 - S * 700 + UP * 800, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Telegraph", "cytoplasm": ("Workbench", "even"), "sky": "Borrowedcow"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Space", 4), ("Draco", "Charge", 4), ("Snakefly", "Time", 4), ("Starling", "Charge", 4), ("Butterfly", "Time", 3))]
HIVES = []
