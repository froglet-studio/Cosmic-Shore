"""A crooked old street where nobody can read, so that every shop hangs out a giant one of whatever it sells.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theboottotheleft"
SEED = 4424
NAME = "It Is Past the Boot and Under the Fish"
DESCRIPTION = "There are no numbers in this street and nobody can read, so everybody has hung out what they sell. There is a boot as big as a cart, and a key, and a pair of scissors, and a fish, and a tooth with three roots that puts people off. They squeak all night when it is windy. The hat maker made his bigger than the glove maker's. You can guess what the glove maker is doing now."
ORIGIN = {
    "maker": "a street where nobody went to school",
    "today": "one of each, and a blacksmith",
    "needs": "a windy night",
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


def lane(t, z=0.0, h=0.0):
    """the street goes right round, and not very straight"""
    u = UP * math.cos(t) + F * math.sin(t)
    b = 34 * math.sin(3 * t)
    f = W.unit(F * math.cos(t) - UP * math.sin(t) + S * 34 * 3 * math.cos(3 * t) / (R + 16))
    s = np.cross(u, f)
    return u * (R + 16 + h) + S * b + s * z, u, f, s


HALF_ = 122.0


def rise(d):
    return R + 6 + 26 * smooth(0.30, 0.7, abs(d @ S)) * (0.6 + 0.4 * math.sin(6 * (d @ F) + 4 * (d @ UP)))


def shop(w, t, g, k):
    c, u, f, s = lane(t, HALF_ * g)
    v = -s * g
    fl = 3 + (k * 3) % 2
    hue = (W.BLUE, C, W.BLUE, B, A)[k % 5]
    trim = (B, W.BLUE, A, W.BLUE, C)[k % 5]
    wide = 84
    for h in range(fl):
        out = 9 * h                                               # every floor leans over a bit more
        o = c + v * out + u * (25 + 48 * h)
        w.part = "plaster"
        for m in (-1, 0, 1):
            if m == 0 and (h or k % 2):
                w.part = "pane"
                w.plate(o + v * 1, v, f, (28, 6, 25), C if (k + h) % 3 and hue != C else A)
                w.part = "plaster"
                continue
            w.plate(o + f * 28 * m, v, f, (43, 8, 26), hue)
        w.part = "timber"
        w.plate(o + u * 25 + v * 7, u, f, (17, 6, wide), trim)
        for m in (-1, 1):
            w.plate(o + f * 43 * m + v * 3, v, u, (6, 9, 44), trim)
            w.plate(o - v * 40 + f * 43 * m, f * m, v, (46, 7, 66), hue)
    y = 48 * fl + 3
    w.part = "roof"
    for m in (-1, 1):
        for h in range(2):
            a = (h + 0.5) / 2
            w.plate(c + v * (9 * fl - 36) + u * (y + 56 * a) + f * 48 * m * (1 - a), W.unit(f * m * 1.15 + u), v, (36, 8, 92), trim if trim != W.BLUE else B)
    w.part = "plaster"
    w.plate(c + v * (9 * fl - 1) + u * (y + 14), v, f, (25, 6, 50), hue)
    w.plate(c + v * (9 * fl - 1) + u * (y + 34), v, f, (14, 6, 20), hue)


def sign(w, t, g, what, hue, K=1.0, y=112.0):
    c, u, f, s = lane(t, (HALF_ - 74) * g, y)
    w.part = "bracket"
    a = c + s * g * 34 + u * (54 + 0 * K)
    stick(w, a + s * g * 0, a - s * g * 66, 6, 6, W.BLUE)
    stick(w, a - u * 22, a - s * g * 26, 5, 5, W.BLUE)
    for m in (-1, 1):
        stick(w, c + s * 12 * m + u * 50, c + s * 12 * m + u * 34 * K, 3, 3, W.BLUE)
    w.part = "sign"
    X, Y = s * -g * K, u * K                                      # it is seen coming along the street
    def bar(x0, y0, x1, y1, r, col=hue):
        stick(w, c + X * x0 + Y * y0, c + X * x1 + Y * y1, r * K, r * K, col)
    def ring(x, y_, r, n, r2=6.0, col=hue):
        hoop(w, c + X * x + Y * y_, f, u, r * K, n, 8, r2 * K, (col,))
    if what == "boot":
        for h in range(4):
            hoop(w, c + X * (-9 + 0 * h) + Y * (26 - 15 * h), u, f, (14, 12.5, 12, 13)[h] * K, 8, 14 * K, 6, (hue,) if h else (W.BLUE,))
        w.plate(c + X * 4 + Y * -34, u, s, (24 * K, 14 * K, 46 * K), hue)
        w.plate(c + X * 26 + Y * -36, u, s, (20 * K, 11 * K, 14 * K), hue)
        w.plate(c + X * 6 + Y * -45, u, s, (25 * K, 5 * K, 52 * K), W.BLUE)
        w.plate(c + X * -14 + Y * -52, u, s, (20 * K, 9 * K, 14 * K), W.BLUE)
    elif what == "key":
        ring(0, 20, 17, 11, 8)
        bar(0, 2, 0, -48, 9)
        bar(2, -44, 20, -44, 8)
        bar(2, -30, 15, -30, 8)
    elif what == "scissors":
        ring(-14, -30, 12, 9)
        ring(14, -30, 12, 9)
        bar(-10, -18, 13, 32, 8)
        w.plate(c + X * -1 + Y * 6 + f * 9, f, W.unit(X * -23 + Y * 50), (8 * K, 6, 54 * K), hue)
        ring(0, 5, 4, 5, 6, W.BLUE)
    elif what == "fish":
        for h in range(6):
            hoop(w, c + X * (-22 + 11 * h), s, u, (7, 14, 18, 17, 12, 6)[h] * K, 8, 10.5 * K, 6, (hue, hue, W.BLUE) if h % 2 else (hue,), off=0.5 * (h % 2))
        for m in (-1, 1):
            w.plate(c + X * -38 + Y * 10 * m, f, W.unit(X * -1 + Y * 0.8 * m), (11 * K, 6, 25 * K), hue)
        w.plate(c + X * 25 + Y * 5 + f * 13 * K, f, u, (6 * K, 4, 6 * K), W.BLUE)
    elif what == "tooth":
        for h in range(2):
            hoop(w, c + Y * (18 - 17 * h), u, f, (20, 21)[h] * K, 9, 16 * K, 8, (hue,))
        w.plate(c + Y * 28, u, f, (30 * K, 8 * K, 30 * K), hue)
        for m in range(3):
            q = math.tau * m / 3 + 0.5
            v = f * math.cos(q) + s * math.sin(q)
            stick(w, c + (v * 14 - u * 9) * K, c + (v * 21 - u * 45) * K, 13 * K, 9 * K, hue)
    elif what == "hat":
        hoop(w, c + Y * 14, u, f, 19 * K, 10, 40 * K, 6, (hue,))
        hoop(w, c + Y * -6, u, f, 20 * K, 10, 9 * K, 6, (W.BLUE,))
        hoop(w, c + Y * -14, u, f, 31 * K, 13, 13 * K, 5, (hue,), tilt=1.2)
        w.plate(c + Y * 34, u, f, (30 * K, 5, 30 * K), hue)
    elif what == "glove":
        w.plate(c + Y * -8, f, u, (31 * K, 13 * K, 34 * K), hue)
        for m in range(4):
            bar(-12 + 8 * m, 11, -16 + 10.5 * m, 34 + 5 * math.sin(1 + m), 7.5)
        bar(-19, -14, -33, 5, 8)
        w.plate(c + Y * -31, f, s, (10 * K, 17 * K, 34 * K), W.BLUE)
    elif what == "pretzel":
        ring(-13, 7, 14, 10, 8)
        ring(13, 7, 14, 10, 8)
        bar(-19, -9, 5, -30, 8)
        bar(19, -9, 9, -16, 8)
        bar(-24, -8, -8, -32, 8)
    elif what == "teapot":
        for h in range(3):
            hoop(w, c + Y * (12 - 14 * h), u, f, (16, 23, 18)[h] * K, 10, 14 * K, 7, (hue,), off=0.5 * (h % 2), tilt=(0.7, 0, -0.6)[h])
        w.plate(c + Y * 25, u, f, (10 * K, 8 * K, 10 * K), W.BLUE)
        bar(23, -6, 40, 14, 8)
        ring(-30, 0, 11, 8, 6)
    elif what == "violin":
        ring(0, 6, 13, 9, 8)
        ring(0, -20, 17, 11, 9)
        w.plate(c + Y * -8, f, u, (14 * K, 8 * K, 34 * K), hue)
        bar(0, 20, 0, 50, 7, W.BLUE)
    elif what == "spectacles":
        ring(-19, 0, 16, 11, 7)
        ring(19, 0, 16, 11, 7)
        bar(-4, 4, 4, 4, 6)
        for m in (-1, 1):
            stick(w, c + X * 36 * m + Y * 5, c + X * 36 * m + Y * 5 - f * 32 * K, 5, 5, hue)
    elif what == "candle":
        for h in range(3):
            hoop(w, c + Y * (8 - 19 * h), u, f, 11 * K, 7, 18 * K, 6, (hue,) if h != 1 else (W.BLUE,))
        w.plate(c + Y * 28, f, u, (10 * K, 8, 19 * K), C)
        w.plate(c + Y * 42, f, u, (5 * K, 5, 10 * K), C)


def signs(w):
    kinds = ("boot", "key", "fish", "scissors", "tooth", "hat", "pretzel", "teapot", "violin", "spectacles", "candle", "glove")
    hues = (C, A, A, C, W.BLUE, B, C, A, C, B, B, C)
    n = 18
    for k in range(n):
        t = 0.10 + math.tau * k / n
        i = k % 12
        big = {5: 1.95, 4: 1.75, 0: 1.8}.get(i, 1.5)
        sign(w, t, 1 if k % 2 else -1, kinds[i], hues[i], big, 140 + 12 * (k % 3))
    # you can guess what the glove maker is doing now
    c, u, f, s = lane(0.10 + math.tau * 5.5 / n, 0, 96)
    for m in range(5):
        a = (-34 + 17 * m)
        w.part = "sign"
        w.plate(c + s * a + u * (96 + 5 * math.sin(1 + m)), f, u, (15, 15, 60 if m else 34), C)
    w.plate(c + u * 34 + s * 4, f, u, (84, 26, 60), C)
    stick(w, c + s * 50 + u * 26, c + s * 76 + u * 66, 16, 15, C)
    w.part = "scaffold"
    for m in (-1, 1):
        for e in (-1, 1):
            stick(w, c + s * 48 * m + f * 40 * e - u * 96, c + s * 48 * m + f * 40 * e + u * 4, 6, 6, A)
        w.plate(c + s * 24 * m - u * 2, u, f, (46, 5, 92), W.BLUE)
    person(w, c - f * 34 - s * 26 + u * 2, u, f, B, C, (2.7, 1.0), 0.72)


def street(w):
    n = 30
    for k in range(n):
        for g in (-1, 1):
            shop(w, math.tau * (k + 0.5 * (g > 0)) / n, g, k * 2 + (g > 0))
    w.part = "cobble"
    m = 62
    for k in range(m):
        t = math.tau * k / m
        for j in range(6):
            c, u, f, s = lane(t, 41 * (j - 2.5), -5)
            w.plate(c, u, f, (38, 8, 47), B if (k + j) % 4 else W.BLUE)
    for k in range(34):                                           # they are all looking up
        t = math.tau * (k + 0.3 * math.sin(4 * k)) / 34
        c, u, f, s = lane(t, 34 * math.sin(2.3 * k), 0)
        person(w, c, u, f * (-1) ** k, (A, C, W.BLUE)[k % 3], (C, W.BLUE, B)[k % 3], ((0.4, 2.2), (0.4, 0.4), (1.7, 0.4))[k % 3], 0.62)


def country(w):
    def clear(d, x, z):
        return abs(d @ S) < 0.58

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        w.part = "tree"
        for h in range(3):
            hoop(w, c + d * (54 + 25 * h), d, f, (25, 33, 20)[h], 8, 26, 7, (A,) if d @ S > 0 else (C,), tilt=(-0.4, 0.1, 0.8)[h], off=0.5 * (h % 2))
        stick(w, c, c + d * 45, 10, 10, B)
    spread(w, 132, clear, put)

    def paint(d, i, h):
        if abs(d @ S) < 0.31:
            return None
        return ("land", B if d @ S > 0 else C, (i + h) % 2 == 0 and abs(d @ S) > 0.45, 0)
    ground(w, rise, 56, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    signs(w)
    street(w)
    country(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    signs(w)
    street(w)
    country(w)
    core(w)
    air.fill(w, "fish", "rope", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="boot")
    land.first(w, "sign", "bracket", "hat", "arm", "man", "scaffold", "pane", "timber", "plaster", "roof", "cobble", "tree", "land", "core", "core")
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
    "whole": look(S * 760 + F * 460 + UP * 860, UP * 340, 104, UP),
    "street": look(lane(-0.06, 0, 130)[0], lane(0.6, 0, 130)[0], 104, lane(0.1)[1]),
    "low": look(lane(0.98, 16, 70)[0], lane(1.62, 0, 150)[0], 104, lane(1.4)[1]),
    "glove": look(lane(1.56, 0, 92)[0], lane(2.02, 0, 150)[0], 104, lane(1.2)[1]),
    "back": look(lane(3.86, 0, 130)[0], lane(3.2, 0, 130)[0], 104, lane(3.1)[1]),
    "far": look(-S * 860 - F * 560 + UP * 460, UP * 100, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Kaijuday", "cytoplasm": ("Pockets", "even"), "sky": "Lanterns"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Charge", 4), ("Caprella", "Time", 4), ("Aurelia", "Space", 4), ("Hymenocera", "Mass", 4), ("SeaDragon", "Space", 4))]
HIVES = []
