"""A clock as high as a town hall with rings inside rings, and a crowd in the square waiting for it to strike.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theyonlycomefortheskeleton"
SEED = 4417
NAME = "It Is the Skeleton They Come For"
DESCRIPTION = "It tells you the hour, and the day, and where the moon is, and which saint it is, and hardly anybody can read it. They come to see the skeleton. On the hour he rings a small bell and turns his glass over, and two doors open, and twelve people go round and look at everybody. Then a gold cockerel crows, not very well, and they all go to lunch."
ORIGIN = {
    "maker": "a clockmaker they never let make another one",
    "today": "wheels inside wheels, and a cockerel",
    "needs": "somebody to wind it up on Mondays",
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
    return table(d, 380, 1.0)


HALF_ = 142.0
FACE = 62.0                                                        # how far out the front is
DIAL = 316.0


def turn(q):
    """round the dial, from the top, the way a clock goes, for somebody in the square"""
    return UP * math.cos(q) - S * math.sin(q) * -1.0


def dials(w):
    c = G(FACE, DIAL, 0)
    w.part = "hand"
    for q, r, hue in ((0.03, 104, C), (2.2, 82, A)):
        v = turn(q)
        for h in range(4):
            w.plate(c + F * 34 + v * (r * (h + 0.4) / 4), F, v, (9 - h, 6, r / 4 * 0.95), hue)
        if hue == C:
            hoop(w, c + F * 34 + v * 116, F, UP, 11, 8, 6, 5, (C,))
            for k in range(8):
                e = turn(q + 0.02) * 0 + UP * math.cos(math.tau * k / 8) + S * math.sin(math.tau * k / 8)
                w.plate(c + F * 34 + v * 116 + e * 20, F, e, (5, 4, 9), C)
        else:
            w.plate(c + F * 34 + v * 92, F, v, (17, 8, 17), W.BLUE)
            w.plate(c + F * 40 + v * 92 + S * 5, F, v, (9, 4, 16), B)
    w.part = "zodiac"                                             # this one goes round the wrong middle
    o = c + UP * 23
    hoop(w, o + F * 22, F, UP, 62, 24, 7, 11, (C, B), off=0.5)
    hoop(w, o + F * 22, F, UP, 47, 12, 6, 6, (W.BLUE,))
    for k in range(4):
        v = turn(math.pi * k / 4 + 0.3)
        w.plate(o + F * 20, F, v, (4, 4, 92), C)
    w.part = "number"
    for k in range(24):
        v = turn(math.tau * k / 24)
        w.plate(c + F * 15 + v * 107, F, v, (5 if k % 2 else 9, 5, 17), C)
        w.plate(c + F * 13 + turn(math.tau * (k + 0.5) / 24) * 107, F, v, (4, 4, 8), W.BLUE)
    w.part = "dial"
    for r, n, hue in ((124, 30, C), (107, 26, B), (86, 22, A), (64, 16, A), (41, 11, W.BLUE), (17, 5, B)):
        for k in range(n):
            q = math.tau * (k + 0.5) / n
            v = turn(q)
            w.plate(c + F * 5 + v * r, F, v, (math.tau * r / n * 0.93, 7, 15 if r > 100 else 20), hue if (r != 86 or v @ UP > -0.2) else B)
    # and underneath, which saint it is
    c = G(FACE, 112, 0)
    w.part = "saint"
    for k in range(12):
        v = turn(math.tau * k / 12)
        hoop(w, c + F * 15 + v * 52, F, UP, 11, 7, 5, 4, (C, W.BLUE))
    for r, n, hue in ((76, 24, C), (52, 16, B), (29, 9, A), (9, 3, C)):
        for k in range(n):
            v = turn(math.tau * (k + 0.5) / n)
            w.plate(c + F * 5 + v * r, F, v, (math.tau * r / n * 0.92, 7, 20 if r < 70 else 14), hue)


def skeleton(w):
    z = 134.0
    c = G(FACE + 28, 232, z)
    P = lambda y, b, a=0.0: c + UP * y + S * b + F * a
    w.part = "bones"
    w.plate(P(-6, 0), UP, S, (44, 9, 56), C)
    for g in (-1, 1):
        stick(w, P(2, 10 * g), P(33, 9 * g), 5, 5, W.BLUE)
        stick(w, P(35, 9 * g), P(62, 7 * g), 6, 6, W.BLUE)
        w.plate(P(2, 11 * g, 7), UP, F, (7, 4, 15), W.BLUE)
    w.plate(P(65, 0), UP, S, (11, 8, 23), W.BLUE)
    for h in range(4):
        w.plate(P(73 + 9 * h, 0), UP, S, (6, 6, 6), W.BLUE)
        for g in (-1, 1):
            w.plate(P(76 + 9 * h, 12 * g, 4), W.unit(S * g + F * 0.5), F, (4, 3, 19), W.BLUE)
    w.plate(P(116, 0), UP, S, (6, 5, 32), W.BLUE)
    w.part = "skull"
    w.plate(P(136, 0), F, UP, (23, 20, 22), W.BLUE)
    w.plate(P(122, 0, 3), F, S, (7, 15, 16), W.BLUE)
    for g in (-1, 1):
        w.plate(P(137, 6 * g, 11), F, UP, (6, 4, 7), B)
    w.part = "bones"
    stick(w, P(115, 17), P(100, 40, 9), 5, 5, W.BLUE)             # the bell
    stick(w, P(100, 41, 9), P(128, 53, 14), 5, 5, W.BLUE)
    w.part = "bell"
    for h in range(3):
        hoop(w, P(176 - 11 * h, 56, 14), UP, F, 8 + 5 * h, 8, 12, 4, (C,), tilt=-0.5)
    stick(w, P(131, 54, 14), P(152, 56, 14), 4, 4, W.BLUE)
    w.part = "glass_"
    stick(w, P(115, -17), P(97, -33, 12), 5, 5, W.BLUE)
    for h, t in ((0, 0.8), (1, -0.8)):
        hoop(w, P(104 + 15 * h, -40, 16), UP, F, 8, 7, 14, 3, (A,), tilt=t)
    # on the other side is somebody with a mirror, who has not noticed
    person(w, G(FACE + 28, 238, -z), UP, F, B, C, (0.6, 2.5), 1.25)
    w.part = "bones"
    w.plate(G(FACE + 28, 226, -z), UP, S, (44, 9, 56), C)
    w.part = "bell"
    w.plate(G(FACE + 44, 372, -z - 46), F + S * 0.4, UP, (24, 4, 28), A)


def saints(w):
    y = 478.0
    w.part = "door"
    for g in (-1, 1):
        for m in (-1, 1):
            w.plate(G(FACE + 16, y + 34, 74 * g + 23 * m), W.unit(F * 0.5 + S * m), UP, (22, 5, 66), A)
        for m in range(4):
            q = math.pi * (m + 0.5) / 4
            w.plate(G(FACE + 5, y + 70 + 21 * math.sin(q), 74 * g + 25 * math.cos(q)), -UP * math.sin(q) - S * math.cos(q), F, (19, 7, 14), C)
    for k in range(9):                                            # out of one and in at the other
        t = (k + 0.5) / 9
        z = -92 + 184 * t
        x = FACE + 10 + 54 * math.sin(math.pi * t)
        w.part = "halo"
        hoop(w, G(x, y + 73, z), UP, F, 10, 7, 4, 3, (C,))
        person(w, G(x, y + 6, z), UP, F + S * 0.3, (B, C, A)[k % 3], W.BLUE, ((1.6, 0.4), (0.4, 1.6))[k % 2], 0.64)
    w.part = "ledge"
    for k in range(8):
        z = -112 + 224 * (k + 0.5) / 8
        w.plate(G(FACE + 26 + 16 * math.sin(math.pi * (k + 0.5) / 8), y - 1, z), UP, S, (84, 8, 27), C if k % 2 else B)
    w.part = "cockerel"
    c = G(FACE - 6, 594, 0)
    for h, (a, yy, r) in enumerate(((-15, 14, 9), (-3, 13, 15), (10, 20, 13), (17, 34, 9))):
        hoop(w, c + S * a + UP * yy, W.unit(S + UP * 0.4 * h), UP, r, 8, 13, 5, (C,), off=0.5 * (h % 2))
    w.plate(c + S * 23 + UP * 47, S, UP, (13, 12, 13), C)
    w.plate(c + S * 34 + UP * 48, UP, S, (6, 4, 11), A)
    w.plate(c + S * 21 + UP * 59, F, UP, (4, 14, 11), B)
    for m in range(5):
        v = W.unit(-S * (1 - 0.18 * m) + UP * (0.3 + 0.3 * m))
        w.plate(c - S * 19 + UP * 17 + v * 24, F, v, (7, 4, 34), C if m % 2 else B)


def tower(w):
    w.part = "front"
    for i in range(8):
        for j in range(15):
            y, z = 20 + 40 * j, HALF_ * (2 * (i + 0.5) / 8 - 1)
            if math.hypot(y - DIAL, z) < 118 or math.hypot(y - 112, z) < 74 or 474 < y < 566 and 50 < abs(z) < 100:
                continue
            if y > 520 and abs(z) > 70:
                continue
            w.plate(G(FACE - 6, y, z), F, UP, (34, 10, 38), W.BLUE if (i * 3 + j) % 5 else C)
    w.part = "side"
    for g in (-1, 1):
        for i in range(4):
            for j in range(12):
                if j % 3 == 1 and i in (1, 2):
                    continue                                      # windows, so you can see it go
                w.plate(G(FACE - 28 - 42 * i, 21 + 43 * j, HALF_ * g), S * g, UP, (40, 10, 41), B if j % 2 else W.BLUE)
    w.part = "turret"
    for g in (-1, 1):
        for x in (FACE - 6, FACE - 172):
            for h in range(4):
                hoop(w, G(x, 390 + 44 * h, (HALF_ + 8) * g), UP, F, 23, 8, 42, 7, (C,) if h % 2 else (W.BLUE,), off=0.5 * (h % 2))
            for h in range(3):
                hoop(w, G(x, 566 + 32 * h, (HALF_ + 8) * g), UP, F, 24 - 8.5 * h, 7, 33, 5, (A,), tilt=0.26)
    w.part = "roof_"
    for g in (-1, 1):
        for i in range(4):
            for h in range(3):
                t = (h + 0.5) / 3
                w.plate(G(FACE - 32 - 40 * i, 526 + 74 * t, 128 * g * (1 - t)), W.unit(UP + S * g * 0.58), F, (47, 9, 38), A if (i + h) % 4 else W.BLUE)


def works(w):
    """the other side of it"""
    w.part = "gear"
    for x, y, z, r, hue in ((-8, DIAL, 0, 92, C), (-32, DIAL - 118, 48, 44, B), (-32, DIAL + 74, -84, 50, B), (-56, DIAL - 28, -72, 58, A), (-56, DIAL + 62, 56, 55, C), (-82, DIAL - 116, -40, 62, C), (-82, DIAL + 34, 22, 42, B), (-20, 112, 0, 60, B), (-50, 150, 62, 38, A)):
        c = G(FACE + x, y, z)
        hoop(w, c, F, UP, r * 0.82, max(10, int(r / 4)), 11, r * 0.17, (hue,))
        n = max(12, int(r / 3.4))
        for k in range(n):
            v = UP * math.cos(math.tau * k / n) + S * math.sin(math.tau * k / n)
            w.plate(c + v * r * 0.99, F, v, (r * 0.13, 10, r * 0.12), hue if k % 2 else W.BLUE)
        for k in range(5):
            v = UP * math.cos(math.tau * k / 5) + S * math.sin(math.tau * k / 5)
            w.plate(c + v * r * 0.42, F, v, (9, 7, r * 0.56), hue)
        w.plate(c, F, UP, (r * 0.2, 20, r * 0.2), W.BLUE)
    w.part = "pendulum"
    p, q = G(FACE - 124, 486, 0), G(FACE - 124, 116, 84)
    for h in range(6):
        stick(w, p + (q - p) * h / 6, p + (q - p) * (h + 0.95) / 6, 8, 8, A)
    hoop(w, q - UP * 4, F, UP, 26, 12, 16, 12, (C,))
    hoop(w, q - UP * 4, F, UP, 9, 6, 18, 9, (C,))
    w.part = "weight"
    for g in (-1, 1):
        for h in range(4):
            stick(w, G(FACE - 140, 480 - 60 * h, 96 * g), G(FACE - 140, 424 - 60 * h, 96 * g), 4, 4, W.BLUE)
        for h in range(3):
            hoop(w, G(FACE - 140, 218 - 30 * h - 40 * g, 96 * g), UP, F, 17, 8, 29, 7, (B,))
    person(w, G(FACE - 132, 4, -58), UP, F, A, W.BLUE, (1.8, 0.4), 0.86)      # it must be Monday


def square(w):
    n = 0
    for h in range(6):
        for k in range(7 + 2 * h):
            n += 1
            q = 0.96 * (2 * (k + 0.5) / (7 + 2 * h) - 1) + 0.06 * math.sin(4 * n)
            c = G(0, 3, 0) + (F * math.cos(q) + S * math.sin(q)) * (156 + 33 * h)
            person(w, c, UP, W.unit(G(FACE, 0, 0) - c), (A, C, B)[n % 3], (W.BLUE, B, C)[n % 3], ((0.4, 0.4), (2.5, 0.4), (0.4, 2.7), (1.9, 1.9))[n % 4], 0.66)

    def clear(d, x, z):
        return d @ UP > 0.52

    def put(k, d, x, z):
        f = turned(d, UP)
        home(w, d, f, (W.BLUE, C, A)[k % 3], (B, B, C)[k % 3], 1.1, 2 + k % 3, (C, A, B)[k % 3])
    spread(w, 122, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.52:
            return ("land", B if (i + h) % 4 else W.BLUE, False, 0)
        if d @ F > 0:
            return ("land", C, (i + h) % 2 == 0, 0)
        return ("land", A if d @ S > 0 else C, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    dials(w)
    skeleton(w)
    saints(w)
    works(w)
    tower(w)
    square(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dials(w)
    skeleton(w)
    saints(w)
    works(w)
    tower(w)
    square(w)
    core(w)
    air.fill(w, "clock", "trail", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="star")
    land.first(w, "skull", "bones", "bell", "glass_", "hat", "arm", "man", "halo", "hand", "zodiac", "number", "saint", "dial", "door", "ledge", "cockerel", "pendulum", "weight", "gear", "front", "turret", "side", "roof_", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 1010 + S * 260 + UP * 900, UP * 700, 104, UP),
    "face": look(G(330, 270, 60), G(FACE, 316, 0), 104, UP),
    "skeleton": look(G(210, 330, 170), G(FACE, 330, 70), 104, UP),
    "works": look(G(-210, 330, 30), G(0, 290, 0), 104, UP),
    "saints": look(G(200, 540, -120), G(FACE, 520, 10), 104, UP),
    "far": look(-F * 960 - S * 560 + UP * 860, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Clockwork", "cytoplasm": ("Overthebar", "clumps"), "sky": "Neighbour"}
FLORA = [
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phoenicopterus", "Mass", 4), ("Musca", "Time", 4), ("Pipa", "Space", 4), ("Panda", "Charge", 2), ("Tarsier", "Space", 4))]
HIVES = []
