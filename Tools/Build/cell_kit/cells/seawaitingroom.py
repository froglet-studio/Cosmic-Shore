"""the sea sitting in a doctor's waiting room, making the floor wet
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "seawaitingroom"
SEED = 4801
NAME = "Would You Mind Not Dripping"
DESCRIPTION = "The sea has come about its back. It has been given a chair, and it has had to have all the other chairs as well. The magazines are floating. Would you mind not dripping, says the lady at the desk. A crab has got a ticket with forty-one on it. It is only on nine. It goes in and out."
ORIGIN = {
    "maker": "the sea, about its back",
    "today": "forty-one chairs",
    "needs": "number ten",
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
    return R + 12


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def sea(w):
    """it has been given a chair, and it has had to have all the others as well"""
    KEYS = ((352, -64), (262, -8), (196, 44), (150, 98), (60, 122), (-30, 146), (-92, 214), (-118, 312), (-92, 402), (-10, 448), (70, 430), (112, 372), (96, 330))
    m, n = 25, 17

    def prof(u):
        q = u * (len(KEYS) - 1)
        i = min(int(q), len(KEYS) - 2)
        g = q - i
        k = [KEYS[max(0, min(len(KEYS) - 1, i + a))] for a in (-1, 0, 1, 2)]
        return tuple(0.5 * (2 * k[1][x] + (k[2][x] - k[0][x]) * g + (2 * k[0][x] - 5 * k[1][x] + 4 * k[2][x] - k[3][x]) * g * g + (3 * k[1][x] - k[0][x] - 3 * k[2][x] + k[3][x]) * g ** 3) for x in (0, 1))

    def pt(u, v):
        x, z = prof(u)
        y = (2 * v - 1)
        wide = 330 - 118 * smooth(0.45, 1.0, u)
        high = 1 - 0.30 * abs(y) ** 2.4 * smooth(0.35, 0.8, u)
        return P(x + 36 * y * y * smooth(0.2, 0.6, u) + 9 * math.sin(6 * y + 7 * u), y * wide, z * high + 9 * math.sin(5 * y + 11 * u) - 70 * y * y * (1 - smooth(0.0, 0.3, u)))
    for i in range(m):
        for j in range(n):
            u, v = (i + 0.5) / m, (j + 0.5) / n
            a = pt(min(1, u + 0.4 / m), v) - pt(max(0, u - 0.4 / m), v)
            b = pt(u, v + 0.4 / n) - pt(u, v - 0.4 / n)
            foam = i > m - 3 or i == m - 3 and j % 2 or i == 0 and j % 2
            w.part = "foam" if foam else "sea"
            w.plate(pt(u, v), W.unit(np.cross(a, b)), W.unit(a), (float(np.linalg.norm(b)) * 1.18, 13, float(np.linalg.norm(a)) * 1.18), W.BLUE if foam or (i * 3 + j) % 9 == 0 else A)
    for e in (-1, 1):                                             # it is sorry about the floor
        c = P(24, 62 * e, 330)
        w.part = "eye"
        w.plate(c - F * 82, F, UP, (52, 13, 60), W.BLUE)
        w.plate(c - F * 70 + UP * 8, F, UP, (22, 10, 26), B)
        w.plate(c - F * 74 + UP * 46, F, W.unit(S * e - UP * 0.45), (13, 14, 58), B)
    for k in range(5):
        w.part = "eye"
        w.plate(P(-54, 26 * (k - 2), 246 + 4 * abs(k - 2)), F, W.unit(S + UP * 0.12 * (k - 2)), (12, 13, 24), B)
    for k in range(9):                                            # the magazines are floating
        q = pt(0.07 + 0.045 * (k % 5), 0.12 + 0.76 * ((k * 5) % 9) / 8)
        o = W.unit(q)
        for e in (-1, 1):
            w.part = "mag"
            w.plate(q + o * 20 + W.unit(S + F * math.sin(k)) * 15 * e, W.unit(o + S * 0.25 * e), W.unit(F - S * math.sin(k)), (28, 5, 40), (C, W.BLUE, B)[k % 3])


def chair(w, c, u, f, hue):
    s = np.cross(u, f)
    w.part = "chair"
    w.plate(c + u * 40, u, f, (50, 9, 48), hue)
    w.plate(c + u * 78 - f * 24, f, u, (50, 9, 54), hue)
    for e in (-1, 1):
        w.plate(c + u * 18 + s * 21 * e, s, u, (42, 6, 34), W.BLUE)


def walls(w):
    for j in range(-9, 10):                                       # the wall at the back
        for h in range(-2, 10):
            q = P(-210, 48 * j, 24 + 48 * h)
            if float(np.linalg.norm(q)) < R + 26 or h > 9 - abs(j) * 0.25:
                continue
            w.part = "wall"
            w.plate(q, F, UP, (46, 14, 46), (B if h < 2 else C) if (j + h) % 5 else W.BLUE)
    for j, z, t in ((-6, 268, 0), (6, 268, 1)):                   # posters
        c = P(-196, 48 * j, z)
        w.part = "poster"
        w.plate(c, F, UP, (96, 8, 132), W.BLUE)
        if t:                                                     # an ear
            hoop(w, c + F * 9, F, UP, 30, 8, 8, 9, (B,), tilt=1.57)
            hoop(w, c + F * 9, F, UP, 14, 6, 8, 9, (B,), tilt=1.57)
        else:                                                     # a leg
            for h in range(3):
                w.plate(c + F * 9 + UP * (38 - 32 * h) + S * 5 * h, F, UP, (17, 8, 29), B)
            w.plate(c + F * 9 - UP * 48 + S * 24, F, S, (15, 8, 34), B)
    for i in range(7):                                            # the lights
        for e in (-1, 0, 1):
            x = -130 + 86 * i
            q = P(x, 190 * e, 0)
            c = P(x, 190 * e, 545 - 0.00055 * (x * x + 190 * 190 * e * e))
            w.part = "light"
            w.plate(c, UP, F, (30, 10, 72), C if (i + e) % 2 == 0 else W.BLUE)
            if i % 2 == 0:
                w.part = "beam"
                w.plate(c + UP * 12, UP, S, (12, 9, 180), B)


def desk(w):
    c, d, f, s = at_(0.86, 0, 0)                                  # would you mind
    for j in range(-3, 4):
        for h in range(2):
            w.part = "desk"
            w.plate(c + s * 42 * j + d * (22 + 40 * h) - f * 0.9 * j * j * 4, f, d, (40, 13, 39), B if (j + h) % 3 else W.BLUE)
        w.plate(c + s * 42 * j + d * 86 + f * 12 - f * 3.6 * j * j, d, s, (54, 10, 41), C)
    w.part = "folk"
    person(w, c + f * 62 + d * 22, d, -f, W.BLUE, C, (2.0, 0.6), 1.25)
    w.part = "poster"
    w.plate(c + d * 96 + s * 74 - f * 4, W.unit(-f + d * 0.4), s, (30, 8, 44), W.BLUE)
    for h in range(4):                                            # it is only on nine
        w.part = "beam"
        w.plate(c + d * (22 + 42 * h) + s * 176, f, d, (12, 12, 40), W.BLUE)
    q = c + d * 226 + s * 176
    w.part = "poster"
    w.plate(q, f, d, (92, 12, 104), B)
    g = -f
    x = np.cross(d, g)
    w.part = "digit"
    for a, b, v, L in ((0, 36, x, 34), (0, 2, x, 34), (0, -34, x, 34), (20, 19, d, 26), (-20, 19, d, 26), (-20, -16, d, 26)):
        w.plate(q + g * 12 + x * a + d * b, g, v, (9, 9, L), C)


def crab(w, c, d, g, k):
    s = np.cross(d, g)
    w.part = "crab"
    w.plate(c + d * 24 * k, d, s, (40 * k, 22 * k, 58 * k), C)
    for e in (-1, 1):
        for i in range(3):
            w.plate(c + d * 15 * k + s * 42 * k * e + g * (i - 1) * 15 * k, W.unit(d + s * 0.7 * e), W.unit(s * e - d * 0.7), (7 * k, 7 * k, 27 * k), C)
        w.plate(c + d * 30 * k + s * 38 * k * e + g * 32 * k, d, W.unit(g + s * 0.3 * e), (13 * k, 12 * k, 28 * k), C)
        w.plate(c + d * 34 * k + s * 40 * k * e + g * 56 * k, d, W.unit(g - s * 0.4 * e), (22 * k, 14 * k, 18 * k), C)
        w.plate(c + d * 44 * k + s * 11 * k * e + g * 16 * k, g, d, (6 * k, 6 * k, 17 * k), W.BLUE)


def rest(w):
    walls(w)
    desk(w)
    for e in (-1, 1):                                             # everybody else is standing
        for k in range(6):
            t, y = 0.10 + 0.13 * k, (366 + 9 * math.sin(5 * k)) * e
            c, d, f, s = at_(t, y, 0)
            g = W.unit(turned(d, UP + F * 0.2))
            w.part = "folk"
            person(w, c, d, g, (B, C, W.BLUE)[(k + (e > 0)) % 3], (C, W.BLUE, B)[(k + (e > 0)) % 3], (0.4, 2.2) if k % 3 == 0 else (1.3, 1.3), 1.15)
    for k in range(5):                                            # chairs, going out with it
        c, d, f, s = at_(0.62 + 0.05 * (k % 2), 74 * (k - 2), 22)
        a = 1.7 * k
        u = W.unit(d + f * 0.5 * math.sin(a) + s * 0.6 * math.cos(a))
        chair(w, c, u, W.unit(turned(u, f)), (C, B)[k % 2])
    c, d, f, s = at_(0.60, -248, 0)
    crab(w, c, d, W.unit(turned(d, UP)), 1.5)
    w.part = "poster"
    w.plate(c + d * 92 + W.unit(turned(d, UP)) * 82 - s * 0, W.unit(turned(d, UP)), d, (36, 6, 48), W.BLUE)

    def clear(d, x, z):
        return d @ UP < 0.44

    def put(k, d, x, z):                                          # the chairs from the other rooms
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        c = d * rise(d)
        for m in (-1, 0, 1):
            chair(w, c + s * 54 * m, d, f, (B, C, B)[(k + m) % 3])
        if k % 3 == 0:
            w.part = "folk"
            person(w, c + s * 54 + d * 34 - f * 0, d, f, W.BLUE, A, (0.4, 0.4), 0.8)
    spread(w, 178, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S)))
        if 0.3 < t < 0.80 and abs(y) < 0.72 - 0.55 * abs(t - 0.4) + 0.07 * math.sin(9 * t + 5 * y):
            return ("puddle", A if (i + h) % 5 else W.BLUE, False, 0)
        return ("lino", (B if (i // 2 + h // 2) % 2 else C) if (i + h) % 6 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, 0) if math.sin(lat * 7 + math.sin(3 * q)) > 0 else (W.BLUE if lat > 0 else B, 0)))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sea(w)
    rest(w)
    core(w)
    air.fill(w, "chair", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="book")
    land.first(w, "digit", "eye", "crab", "mag", "folk", "poster", "beam", "light", "chair", "desk", "foam", "sea", "wall", "puddle", "lino", "land", "core", "core")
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
    "whole": look(P(860, 360, 420), P(0, 0, 200), 104, UP),
    "sea": look(P(470, 0, 260), P(-60, 0, 250), 106, UP),
    "desk": look(at_(1.22, -90, 210)[0], P(60, 40, 230), 106, at_(0.9)[1]),
    "under": look(P(106, -92, 285), P(-60, 0, 330), 114, UP),
    "side": look(P(210, 560, 220), P(20, 0, 190), 106, UP),
    "lights": look(P(330, -240, 470), P(0, 60, 230), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Ripples", "cytoplasm": ("Tideline", "layers"), "sky": "Murk"}
FLORA = [
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Guitarfish", "Time", 4), ("Amphiprion", "Charge", 4), ("Shark", "Space", 2), ("BlanketOctopus", "Mass", 4), ("Gurnard", "Space", 4))]
HIVES = []
