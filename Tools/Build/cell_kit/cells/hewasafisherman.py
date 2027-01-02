"""A funeral with a brass band, going down a sandy street behind a coffin made in the shape of an enormous fish.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hewasafisherman"
SEED = 4472
NAME = "He Always Did Want to Go in an Aeroplane"
DESCRIPTION = "Uncle was a fisherman, so he is going in a fish. It is twice as long as a boat and it has got every one of its scales painted. The lady behind him sold shoes, and hers is a shoe. In the workshop there is a fizzy drink bottle nearly done, and an onion, and a very good aeroplane for a man who never went in one and always said that he would. Everybody is dancing. The six who are carrying the fish keep going back a bit and round in a ring, to muddle him up, so that he will not know the way home and come and complain about the band."
ORIGIN = {
    "maker": "a carpenter who never says that it cannot be done",
    "today": "one good tree, eleven tins of paint and a band",
    "needs": "somebody who will not muddle his way home",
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


def fish(w):
    """twice as long as his boat"""
    y = 122
    path = [(-150, 14, 10), (-118, 26, 22), (-84, 36, 33), (-48, 43, 42), (-10, 46, 47), (28, 45, 47), (66, 41, 42), (102, 32, 32)]
    w.part = "scale"
    for m, (x, hz, hy) in enumerate(path):
        n = 10
        for j in range(n):
            a = 2 * math.pi * (j + 0.5 * (m % 2)) / n
            v = S * math.cos(a) * hz * 0.72 + UP * math.sin(a) * hy
            t = W.unit(-S * math.sin(a) * hz * 0.72 + UP * math.cos(a) * hy)
            nn = W.unit(np.cross(F, t))
            nn = nn if nn @ v > 0 else -nn
            hue = B if math.sin(a) > 0.55 else W.BLUE if math.sin(a) < -0.6 else (C if (m + j) % 2 else A)
            w.plate(G(x, y, -40) + v, W.unit(nn - F * 0.16), F, (2 * math.pi * (hz * 0.72 + hy) / 2 / n * 0.9, 7, 34), hue)
    w.part = "fin"
    for m in range(6):
        w.plate(G(-70 + 24 * m, y + 58 + 7 * math.sin(m * 0.6), -40), S, W.unit(UP - F * 0.5), (20, 5, 34), C)
    for g in (-1, 1):
        for m in range(4):
            v = W.unit(-F + UP * g * (0.35 + 0.22 * m))
            w.plate(G(-172, y + 4 * g, -40) + v * 34 + UP * g * 4 * m, S, v, (13, 6, 58), C)
        for m in range(3):
            w.plate(G(48 - 15 * m, y - 8, -40 + (44 + 9 * m) * g), W.unit(S * g + F * 0.8), W.unit(-F + S * g * 0.8 - UP * 0.4), (14, 4, 36), C)
    w.part = "eye"
    for g in (-1, 1):
        hoop(w, G(96, y + 13, -40 + 29 * g), S, UP, 9, 7, 7, 6, (W.BLUE,))
        w.plate(G(96, y + 13, -40 + 32 * g), S, UP, (8, 5, 8), B)
    w.part = "mouth"
    hoop(w, G(126, y, -40), F, UP, 19, 9, 15, 8, (C,), tilt=-0.3)
    w.part = "pole"
    for g in (-1, 1):
        for m in range(6):
            w.plate(G(-130 + 48 * m, 68, -40 + 30 * g), UP, F, (9, 9, 46), W.BLUE)
    for m in range(5):
        w.plate(G(-110 + 50 * m, 60, -40), UP, S, (8, 6, 70), W.BLUE)
    for m in range(3):
        for g in (-1, 1):
            person(w, G(-100 + 92 * m, 2, -40 + 48 * g), UP, F, W.BLUE if m % 2 else A, B, (1.6, 2.4) if g < 0 else (2.4, 1.6), 0.72)


def shoe(w, x, z):
    """hers has a heel on it"""
    y = 62
    w.part = "shoe"
    pts = [(-62, 54), (-38, 44), (-12, 26), (14, 13), (40, 9), (66, 9)]
    for m in range(5):
        a, b = G(x + pts[m][0], y + pts[m][1], z), G(x + pts[m + 1][0], y + pts[m + 1][1], z)
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        w.plate((a + b) / 2, np.cross(S, v), v, (42, 8, L * 0.95), C)
        for g in (-1, 1):
            h = (44, 26, 16, 20, 22)[m]
            w.plate((a + b) / 2 + S * 23 * g + UP * (h / 2 + 5), S, F, (h, 6, L * 0.86), C if m else B)
    for m in range(3):
        w.plate(G(x + 40 + 16 * m, y + 36 - 5 * m, z), W.unit(UP + F * 0.35), F, (40, 6, 17), B)
    w.plate(G(x + 92, y + 20, z), W.unit(F + UP * 0.3), S, (22, 8, 36), C)
    w.plate(G(x - 70, y + 78, z), F, UP, (40, 7, 38), C)
    for m in range(2):
        w.plate(G(x - 58, y + 34 - 24 * m, z), F, UP, (20 - 5 * m, 20 - 5 * m, 22), B)
    w.part = "pole"
    for g in (-1, 1):
        for m in range(4):
            w.plate(G(x - 72 + 48 * m, y - 9, z + 32 * g), UP, F, (8, 8, 45), W.BLUE)
    for m in range(2):
        for g in (-1, 1):
            person(w, G(x - 52 + 104 * m, 2, z + 46 * g), UP, F, C if g > 0 else W.BLUE, B, (1.7, 2.5) if g < 0 else (2.5, 1.7), 0.66)


def workshop(w):
    """and here are the next ones"""
    z0 = 262
    w.part = "shed"
    for m in range(9):
        x = -290 + 72 * m
        for h in range(2):
            w.plate(G(x, 34 + 66 * h, z0 + 104), S, UP, (68, 9, 62), A if (m + h) % 3 else W.BLUE)
        w.part = "tin"
        for j in range(3):
            w.plate(G(x, 172 - 9 * j, z0 + 86 - 62 * j), W.unit(UP - S * 0.15), S, (68, 7, 59), C if (m + j) % 2 else W.BLUE)
        w.part = "shed"
        if m % 2 == 0:
            w.plate(G(x, 72, z0 - 56), F, UP, (12, 12, 138), B)
    w.part = "bottle"
    for m, (y, r) in enumerate(((16, 24), (38, 27), (60, 25), (80, 27), (100, 20), (118, 11), (134, 10))):
        hoop(w, G(-240, y + 4, z0 + 20), UP, F, r, 8, 20, 7, ((C if m == 2 else B) if m < 6 else W.BLUE,), tilt=(0, -0.1, 0, 0.2, 0.5, 0.2, 0)[m])
    w.part = "onion"
    for m, (y, r) in enumerate(((10, 18), (26, 34), (44, 39), (62, 32), (78, 17), (94, 7))):
        hoop(w, G(-124, y + 4, z0 + 20), UP, F, r, 9, 19, 7, (C, W.BLUE), tilt=(-0.8, -0.4, 0.1, 0.5, 0.9, 0.2)[m])
    w.part = "plane"                                              # he always said that he would
    c = G(60, 66, z0 + 18)
    for m in range(6):
        hoop(w, c + F * (-72 + 29 * m), F, UP, (12, 18, 22, 22, 20, 12)[m], 8, 28, 7, (W.BLUE if m % 5 else C,), tilt=(-0.2, -0.15, 0, 0, 0.1, 0.4)[m])
    for g in (-1, 1):
        for m in range(3):
            w.plate(c + S * (34 + 21 * m) * g * 0.95 + F * (6 - 13 * m), UP, W.unit(S * g - F * 0.6), (34 - 6 * m, 6, 23), B)
        w.plate(c - F * 84 + S * 24 * g + UP * 6, UP, W.unit(S * g - F * 0.5), (18, 5, 30), B)
    w.plate(c - F * 88 + UP * 34, S, W.unit(UP - F * 0.5), (22, 5, 44), C)
    for m in range(4):
        w.part = "trestle_"
        w.plate(c + F * (-54 + 36 * m) - UP * 46, F, S, (8, 8, 52), C)
        for g in (-1, 1):
            w.plate(c + F * (-54 + 36 * m) + S * 22 * g - UP * 56, F, UP, (7, 7, 15), C)
    w.part = "cocoa"                                              # that is a cocoa pod. he grew them
    for m, (x, r) in enumerate(((-52, 13), (-28, 24), (-2, 28), (24, 24), (48, 12))):
        hoop(w, G(230 + x, 46, z0 + 20), F, UP, r, 8, 25, 7, (C, B), tilt=(-0.5, -0.25, 0, 0.25, 0.5)[m])
    for x, hue in ((-180, C), (-40, A), (150, B), (296, C)):
        person(w, G(x, 2, z0 - 26), UP, S, hue, W.BLUE, (2.2, 1.4), 0.8)


def band(w):
    n = 0
    for m in range(4):
        for j in range(4):
            x, z = 196 + 48 * m, -112 + 48 * j
            n += 1
            person(w, G(x, 2, z), UP, F, B, C, (1.5, 1.5), 0.72)
            p = G(x + 20, 56, z)
            if j in (0, 3):
                w.part = "drum"
                for h in range(2):
                    hoop(w, p - UP * (20 - 12 * h), UP, F, 13, 7, 11, 5, (C if h else A,))
            else:
                w.part = "horn"
                for i in range(4):
                    hoop(w, p + F * 12 * i + UP * 5 * i, W.unit(F + UP * 0.4), UP, 4 + i + (8 if i == 3 else 0), 6, 11, 4, (C,), tilt=-0.5 if i == 3 else 0)


def dancers(w):
    n = 0
    for k in range(70):
        x = -420 + 850 * ((k * 29) % 70) / 70
        z = -150 - 17 * (k % 4) if k % 2 else 78 + 17 * (k % 5)
        if math.hypot(x, z) > 445:
            continue
        n += 1
        f = W.unit(F + S * 1.3 * math.sin(2.7 * n))
        u = W.unit(UP + S * 0.2 * math.sin(n) + F * 0.15 * math.cos(3 * n))
        person(w, G(x, 3 + 7 * (n % 3 == 0), z), u, W.unit(f - u * (f @ u)), (C, B, A, W.BLUE)[n % 4], (W.BLUE, A, C)[n % 3], ((2.6, 1.0), (1.0, 2.6), (2.5, 2.5))[n % 3], 0.76)
    w.part = "parasol"
    for m in range(6):
        c = G(-400 + 150 * m, 0, -152 - 20 * (m % 2))
        if math.hypot(c @ F, c @ S) > 440:
            continue
        w.plate(c + UP * 76, F, UP, (5, 5, 150), W.BLUE)
        for h in range(2):
            hoop(w, c + UP * (142 + 13 * h), UP, F, 36 - 19 * h, 8, 22, 5, ((C, B) if m % 2 else (A, W.BLUE)), tilt=0.95)


def sea(d):
    return d @ S < -0.70


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.60 or d @ S < -0.58

    def put(k, d, x, z):
        if k % 5 == 0:
            w.part = "palm"
            c = d * rise(d)
            f = turned(d, F)
            s = np.cross(d, f)
            for m in range(4):
                w.plate(c + d * (14 + 26 * m) + f * 2 * m * m, W.unit(f - d * 0.1 * m), W.unit(d + f * 0.16 * m), (9, 9, 25), C)
            for j in range(7):
                a = 2 * math.pi * j / 7
                v = f * math.cos(a) + s * math.sin(a)
                for m in range(2):
                    w.plate(c + d * (112 - 13 * m) + f * 20 + v * (18 + 27 * m), W.unit(d + v * (0.2 + 0.7 * m)), W.unit(v - d * (0.2 + 0.7 * m)), (13, 4, 28), A)
            return
        home(w, d, turned(d, UP), (C, W.BLUE, B, A)[k % 4], (W.BLUE, C, C, B)[k % 4], 1.15, 1, B if k % 4 != 2 else A)
    spread(w, 140, clear, put)
    w.part = "canoe"                                              # and his boat is down there
    for k in range(9):
        d = W.unit(-S + F * (0.62 * math.cos(2.4 * k) * (0.4 + 0.07 * k)) + UP * (0.62 * math.sin(2.4 * k) * (0.4 + 0.07 * k)))
        f = turned(d, F)
        for m in range(3):
            w.plate(d * (rise(d) + 12 + 5 * (m != 1)) + f * 34 * (m - 1), W.unit(d - f * 0.25 * (m - 1)), f, (24 if m == 1 else 15, 9, 32), (C, W.BLUE, B)[k % 3])

    def paint(d, i, h):
        if sea(d):
            return ("sea", A if (i + h) % 4 else W.BLUE, (i + h) % 3 == 0, 12)
        if d @ UP > 0.68:
            return ("street", B if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", (C if d @ F > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat) > -0.2 else (A, 0))


def build(w):
    fish(w)
    shoe(w, -300, -40)
    band(w)
    workshop(w)
    dancers(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    fish(w)
    band(w)
    workshop(w)
    dancers(w)
    town(w)
    core(w)
    air.fill(w, "trumpet", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="drum")
    land.first(w, "eye", "mouth", "fin", "scale", "shoe", "pole", "hat", "arm", "man", "horn", "drum", "plane", "onion", "bottle", "cocoa", "trestle_", "parasol", "shed", "tin", "canoe", "palm", "window", "house", "roof", "street", "sea", "land", "core", "core")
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
    "whole": look(-S * 760 + F * 420 + UP * 1060, UP * 540, 104, UP),
    "fish": look(G(250, 190, -250), G(-20, 100, -30), 104, UP),
    "front": look(G(440, 130, -34), G(0, 100, -36), 104, UP),
    "shop": look(G(-40, 96, 128), G(-60, 70, 300), 108, UP),
    "under": look(G(-250, 40, -40), G(60, 110, -40), 108, UP),
    "far": look(S * 700 + F * 660 + UP * 900, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Nolongertired", "cytoplasm": ("Tideline", "streams"), "sky": "Mermaids"}
FLORA = [
    {"species": "SeaGrapes", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "SeaLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FanWorm", "Mass", 4), ("Lybia", "Space", 4), ("Shark", "Charge", 2), ("HorseshoeCrab", "Time", 4), ("Remora", "Time", 4))]
HIVES = []
