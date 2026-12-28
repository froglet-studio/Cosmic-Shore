"""the wind's laundry of kites; the four winds have a flat share
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "windsflat"
SEED = 4761
NAME = "Whose Turn Is It to Do the Bins"
DESCRIPTION = "The four winds share a flat. North wants the window open. South has left a towel on everything. East has written its name on the milk, and West came in at five in the morning with leaves on its shoes. All of the doors slam. The lady downstairs has been up about it."
ORIGIN = {
    "maker": "four brothers and sisters, who all go out a lot",
    "today": "one flat, and the one milk",
    "needs": "somebody to do the bins",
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


DIRS = (F, S, -F, -S)
HUE = (A, C, B, W.BLUE)


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)


def q_(k, a, b, y=0.0):
    """in room k, a along its own middle and b to the side"""
    m = W.unit(DIRS[k] + DIRS[(k + 1) % 4])
    x = np.cross(UP, m)
    d = W.unit(UP * math.cos(a) + (m * math.cos(b) + x * math.sin(b)) * math.sin(a))
    f = turned(d, -UP) if a > 0.05 else m
    return d * (R + 12 + y), d, f, np.cross(d, f)


def wall(w):
    """everything can be heard through them"""
    for k in range(4):
        v = DIRS[k]
        for i in range(15):
            a = 0.30 + 0.088 * i
            for h in range(5):
                if 3 <= i <= 4 and h < 4 or 3 <= i <= 4 and h == 3:   # all of the doors
                    continue
                d = W.unit(UP * math.cos(a) + v * math.sin(a))
                g = turned(d, v)
                y = 24 + 42 * h
                w.part = "wall"
                w.plate(d * (R + 12 + y), np.cross(d, g), g, (40, 14, 0.088 * (R + y) * 0.96), (B if k % 2 else C) if (i + h) % 4 else W.BLUE)
        a = 0.30 + 0.088 * 2.6                                    # slam
        d = W.unit(UP * math.cos(a) + v * math.sin(a))
        g = turned(d, v)
        n = np.cross(d, g)
        x = W.unit(g * 0.62 + n * 0.78 * (-1) ** k)
        for i in range(2):
            for h in range(4):
                w.part = "door"
                w.plate(d * (R + 12) + d * (24 + 41 * h) + x * (24 + 40 * i), np.cross(x, d), d, (39, 13, 40), A if h != 2 else W.BLUE)
        for i in range(3):
            w.part = "slam"
            o = W.unit(g * math.cos(0.5 * i - 0.5) + d * math.sin(0.5 * i - 0.5))
            w.plate(d * (R + 12) + g * 96 + d * 120 + o * 26 + n * 26, n, o, (8, 7, 28), W.BLUE)


def wind(w, c, u, g, hue, k, tall=1.0):
    """it does not sit still, not even sitting"""
    s = np.cross(u, g)
    for i in range(9):
        q = i / 8
        r = 14 + 62 * q ** 1.2
        w.part = "wind"
        hoop(w, c + u * (14 + 25 * i) * tall + (g * math.cos(1.1 * i + k) + s * math.sin(1.1 * i + k)) * 15 * (1 - q), W.unit(u + (g * math.cos(1.9 * i) + s * math.sin(1.9 * i)) * 0.16), g, r, max(6, round(math.tau * r / 34)), 22, 11, (hue, hue, W.BLUE if hue != W.BLUE else A), tilt=0.35)
    p = c + u * (246 * tall)
    orb(w, p, u, g, 52, ((hue,), (hue, W.BLUE if hue != W.BLUE else A)), "head", 6, 34)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(p + g * 58 + s * 19 * e + u * 8, g, u, (17, 11, 20), W.BLUE if hue != W.BLUE else B)
        w.plate(p + g * 65 + s * 19 * e + u * 6, g, u, (8, 8, 9), B if hue not in (B, W.BLUE) else C)
        w.plate(p + g * 56 + s * 21 * e + u * 27, g, W.unit(s * e + u * 0.4 * (-1) ** k), (7, 11, 23), B if hue != B else C)
        for i in range(4):                                        # waving its arms about
            v = W.unit(s * e + u * (0.6 - 0.35 * i) + g * 0.35)
            w.part = "arm"
            w.plate(c + u * 178 * tall + s * (74 + 25 * i) * e + u * (9 * i - 3 * i * i) + g * 9 * i, W.unit(np.cross(v, g)), v, (17, 15, 25), hue)
    w.part = "eye"
    hoop(w, p + g * 57 - u * 21, g, u, 9, 5, 9, 8, (B if hue != B else C,), tilt=0)


def bed_(w, c, d, f, s, hue):
    for i in range(4):
        for j in (-1, 0, 1):
            w.part = "bed"
            w.plate(c + f * (39 * i - 58) + s * 37 * j + d * 36, d, f, (36, 17, 38), W.BLUE if i == 3 else hue)
    for x, h in ((-82, 62), (102, 96)):
        for j in (-1, 0, 1):
            w.part = "frame"
            w.plate(c + f * x + s * 37 * j + d * h * 0.5, f, d, (36, 12, h), C if hue != C else B)
    w.part = "pillow"
    w.plate(c + f * 64 + d * 54, W.unit(d - f * 0.2), s, (34, 17, 82), W.BLUE)


def rooms(w):
    for k in range(4):
        c, d, f, s = q_(k, 0.98, 0.0, 2)
        wind(w, c, d, f, HUE[k], k, 0.86)
        c, d, f, s = q_(k, 1.24, 0.42, 2)
        bed_(w, c, d, W.unit(-f), np.cross(d, W.unit(-f)), HUE[k])
        c, d, f, s = q_(k, 0.78, -0.42, 2)
        for i in range(2):                                        # somewhere to put things
            for h in range(3):
                w.part = "chest"
                w.plate(c + s * (41 * i - 20) + d * (20 + 35 * h) + f * 22, f, d, (39, 12, 33), HUE[k] if h % 2 else W.BLUE)
        w.plate(c + d * 122, d, s, (54, 12, 90), B if HUE[k] != B else A)
    for j in range(4):                                            # north wants it open
        for h in range(4):
            c, d, f, s = q_(0, 1.46, 0.11 * (j - 1.5), 30 + 50 * h)
            w.part = "frame"
            if j in (0, 3) or h in (0, 3):
                w.plate(c, f, d, (50, 16, 49), W.BLUE if (j + h) % 2 else A)
    for m in range(3):                                            # and the curtains straight out
        for h in range(3):
            c, d, f, s = q_(0, 1.40 - 0.07 * m, -0.235, 66 + 40 * h + 9 * math.sin(2 * m + h))
            w.part = "towel"
            w.plate(c, s, f, (38, 7, 34), C)
    for m in range(7):                                            # south has left a towel on everything
        c, d, f, s = q_(1, 0.62 + 0.14 * (m % 4), 0.30 * (-1) ** m - 0.08 * (m // 3), 12 if m % 2 else 5)
        for i in range(3):
            w.part = "towel"
            w.plate(c + f * 25 * (i - 1) + d * (6 + 5 * math.sin(2 * i + m)), W.unit(d + f * 0.2 * math.sin(2 * i + m)), f, (52, 8, 24), (B, W.BLUE)[(i + m) % 2])
    for m in range(26):                                           # with leaves on its shoes
        a = 0.45 + 0.036 * m
        c, d, f, s = q_(3, a, 0.42 * math.sin(2.4 * m), 6 + 5 * (m % 3))
        w.part = "leaf"
        w.plate(c, W.unit(d + s * 0.4 * math.sin(m)), W.unit(f * math.cos(m) + s * math.sin(m)), (17, 6, 26), (C, B, A)[m % 3])


def kitchen(w):
    c = UP * (R + 14)
    for i in range(9):
        a = math.tau * i / 9
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "table"
        w.plate(c + o * 41 + UP * 72, UP, o, (31, 13, 46), C if i % 3 else W.BLUE)
    for h in range(2):
        w.part = "table"
        hoop(w, c + UP * (18 + 32 * h), UP, F, 17, 7, 31, 11, (C,), tilt=0)
    for i in range(3):                                            # east has written its name on the milk
        w.part = "milk"
        hoop(w, c + UP * (92 + 22 * i), UP, F, 15 - 4 * (i == 2), 6, 21, 9, (W.BLUE,) if i != 1 else (B, W.BLUE), tilt=0)
    for k in range(4):
        o = W.unit(DIRS[k] + DIRS[(k + 1) % 4])
        x = np.cross(UP, o)
        for h in range(3):
            w.part = "chair"
            w.plate(c + o * 112 + UP * (58 + 24 * h), o, UP, (44, 10, 22), HUE[k])
        w.plate(c + o * 92 + UP * 40, UP, o, (44, 10, 40), HUE[k])
    for k in range(7):                                            # and nobody has done the bins
        a = 0.24 + 0.02 * (k % 3)
        b = 0.35 * k + 0.4
        d = W.unit(UP * math.cos(a) + (F * math.cos(b * 2) + S * math.sin(b * 2)) * math.sin(a))
        g = turned(d, UP)
        if k % 2:
            for h in range(2):
                w.part = "bin"
                hoop(w, d * (R + 30 + 27 * h), d, g, 20 + 2 * h, 7, 26, 10, (B, W.BLUE), tilt=0)


def rest(w):
    d = W.unit(-UP + F * 0.25)                                    # she has got the broom
    g = turned(d, F)
    c = d * (R + 14)
    w.part = "lady"
    person(w, c, d, g, A, W.BLUE, (0.8, 2.6), 1.7)
    s = np.cross(d, g)
    for h in range(6):
        w.part = "broom"
        w.plate(c + s * 52 + d * (96 + 38 * h), g, d, (11, 11, 37), C)
    w.plate(c + s * 52 + d * 332, d, s, (30, 34, 78), B)

    def clear(e, x, z):
        return e @ UP > -0.12 or e @ d > 0.92

    def put(k, e, x, z):
        f = turned(e, UP + F * 0.2)
        c = e * rise(e)
        hs(w, c + e * 3, e, f, (C, W.BLUE, A)[k % 3], (B, C, B)[k % 3], 1 + k % 3, 0.95, B)
    spread(w, 190, clear, put)

    def paint(e, i, h):
        if e @ UP < -0.05:
            return ("land", ((A if e @ F < 0.2 else C) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
        if e @ UP > 0.955:
            return ("lino", C if (i // 2 + h) % 2 else W.BLUE, False, 0)
        a, b = e @ F, e @ S
        k = 0 if a > 0 and b > 0 else 1 if a <= 0 and b > 0 else 2 if a <= 0 else 3
        return ("boards", ((A, C, B, A)[k] if k < 3 else W.BLUE) if (i + 2 * h) % 5 else (W.BLUE if k < 3 else B), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, C, B, W.BLUE)[int((q + 7) / (math.pi / 2)) % 4], 0) if abs(lat) < 1.0 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    wall(w)
    rooms(w)
    kitchen(w)
    rest(w)
    core(w)
    air.fill(w, "kite", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="chair")
    land.first(w, "eye", "slam", "milk", "leaf", "arm", "broom", "lady", "towel", "pillow", "chair", "bin", "chest", "table", "bed", "frame", "head", "wind", "door", "wall", "window", "house", "roof", "tree", "lino", "boards", "land", "core", "core")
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
    "whole": look(F * 640 + S * 420 + UP * 1010, UP * 420, 106, F),
    "north": look(q_(0, 0.42, -0.2, 200)[0], q_(0, 1.1, 0.0, 120)[0], 106, q_(0, 0.8, 0)[1]),
    "south": look(q_(1, 0.44, 0.3, 210)[0], q_(1, 1.05, 0.0, 120)[0], 106, q_(1, 0.8, 0)[1]),
    "kitchen": look(q_(2, 0.62, 0.2, 230)[0], UP * (R + 80), 106, UP),
    "west": look(q_(3, 1.42, -0.3, 180)[0], q_(3, 0.8, 0.0, 130)[0], 106, q_(3, 1.1, 0)[1]),
    "lady": look(W.unit(-UP + F * 0.75) * (R + 230), W.unit(-UP + F * 0.22) * (R + 130), 104, W.unit(-UP + F * 0.5)),
}
PARTS = {"nucleus": "Peel", "membrane": "Dryingweather", "cytoplasm": ("Oakfall", "streams"), "sky": "Drifters"}
FLORA = [
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Birch", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owlfly", "Charge", 4), ("Microraptor", "Time", 4), ("Spoonwing", "Mass", 4), ("Tapejara", "Space", 2), ("Tipula", "Space", 4))]
HIVES = []
