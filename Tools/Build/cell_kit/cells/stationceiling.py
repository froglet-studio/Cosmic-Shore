"""a railway station the wrong way up on the underside of a cloud, with trains hanging by their wheels
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stationceiling"
SEED = 4807
NAME = "Change Here for Down"
DESCRIPTION = "This one is for the people who live up. It is on the bottom of a cloud. The trains hang on by their wheels and you get in by the roof. Change here for down, says the man, and he is holding his hat on with both hands. Do not let go of the pram. The tea has been a problem from the start."
ORIGIN = {
    "maker": "the people who live up",
    "today": "the bottom of a cloud, and some trains",
    "needs": "a better lid for the tea",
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


LID = 968                                                         # where they walk


def up_(t, y, z=0):
    """on the bottom of the cloud: z is how far down it hangs"""
    d = W.unit(UP * math.cos(t) * math.cos(y / LID) + F * math.sin(t) * math.cos(y / LID) + S * math.sin(y / LID))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (LID - z), -d, f, np.cross(-d, f)


def cloud(w):
    n = 17
    for ring in range(n):
        q = 0.024 + 0.0475 * ring
        r = LID * math.sin(q)
        m = max(3, round(math.tau * r / 48))
        for i in range(m):
            a = math.tau * (i + 0.5 * (ring % 2)) / m
            o = F * math.cos(a) + S * math.sin(a)
            d = W.unit(UP * math.cos(q) + o * math.sin(q))
            y = float(d @ S) * LID
            if q < 0.07:                                          # the way down
                continue
            hue = C if abs(y) < 62 else (W.BLUE if (i * 3 + ring) % 6 == 0 else A)
            w.part = "lid"
            w.plate(d * (LID + 8), d, W.unit(np.cross(o, UP)), (46, 14, math.tau * r / m * 0.95), hue)
    for k in range(17):                                           # and the top of it
        a = 2.39996 * k
        q = 0.16 * math.sqrt(k + 0.4)
        o = F * math.cos(a) + S * math.sin(a)
        d = W.unit(UP * math.cos(q) + o * math.sin(q))
        r = 100 - 26 * (k / 17)
        for h in range(3):
            la = 0.25 + 0.44 * h
            rr = r * math.cos(la)
            w.part = "cloud"
            hoop(w, d * (LID + 12 + r * math.sin(la)), d, o, rr, max(5, round(math.tau * rr / 45)), 0.44 * r * 0.97, 12, (W.BLUE, A, A) if h % 2 else (A,), tilt=math.tan(la) if la < 0.9 else 1.6)


def coach(w, t, y, eng, hue, g=1):
    c, u, f, s = up_(t, y, 14)
    for i in range(3):
        for e in (-1, 1):
            w.part = "coach"
            w.plate(c + f * 40 * (i - 1) + s * 31 * e + u * 36, s, u, (39, 11, 34), hue)
            w.plate(c + f * 40 * (i - 1) + s * 31 * e + u * 70, s, u, (39 if i % 2 else 25, 11, 30), W.BLUE if hue != W.BLUE else C)
            if i != 1:
                w.part = "wheel"
                hoop(w, c + f * 40 * (i - 1) + s * 35 * e + u * 12, s, u, 12, 6, 9, 9, (B, W.BLUE), tilt=0)
        w.part = "coach"
        w.plate(c + f * 40 * (i - 1) + u * 91, u, f, (70, 11, 39), hue)
    for e in (-1, 1):
        w.plate(c + f * 62 * e + u * 54, f, u, (54, 9, 64), hue)
    if eng:
        g = f * g
        for h in range(3):
            hoop(w, c + g * (86 + 35 * h) + u * 48, g, u, 31, 8, 34, 12, (B, B, W.BLUE) if h != 1 else (C,), tilt=0)
        w.plate(c + g * 192 + u * 48, g, u, (42, 12, 42), W.BLUE)
        for h in range(2):
            hoop(w, c + g * 166 + u * (88 + 25 * h), u, f, 11 + 4 * h, 6, 24, 8, (C, W.BLUE), tilt=0)
        for m in range(5):                                        # the smoke does not know which way to go
            p = c + g * 166 + u * (142 + 9 * m) - g * 34 * m - u * 5 * m * m
            w.part = "smoke"
            hoop(w, p, W.unit(-g + u * (0.3 - 0.2 * m)), s, 14 + 5 * m, 7, 19, 8, (W.BLUE, A), tilt=0.3)


def hang(w):
    for e in (-1, 1):                                             # the lines
        for i in range(44):
            t = -0.70 + 1.40 * (i + 0.5) / 44
            c, u, f, s = up_(t, 118 * e, 3)
            w.part = "rail"
            w.plate(c, u, s, (13, 8, 88), C if i % 2 else W.BLUE)
            for m in (-1, 1):
                w.plate(c + u * 9 + s * 27 * m, u, f, (7, 8, 1.40 * LID / 44 * 0.97), B)
    for k in range(3):
        coach(w, -0.42 + 0.146 * k, -118, k == 2, B if k % 2 else C)
        coach(w, 0.46 - 0.146 * k, 118, k == 2, C if k % 2 else B, -1)
    for i in range(7):                                            # the roof of the station, which is underneath
        t = -0.46 + 0.92 * (i + 0.5) / 7
        for e in (-1, 1):
            if abs(t) < 0.1:
                continue
            for h in range(4):
                c, u, f, s = up_(t, 48 * e, 22 + 41 * h)
                w.part = "post"
                w.plate(c, f, u, (10, 10, 40), W.BLUE if h % 2 else C)
        for j in range(-2, 3):
            if abs(t) < 0.1:
                continue
            for m in (-1, 1):
                c, u, f, s = up_(t + 0.032 * m, 38 * j, 196 - 8 * j * j)
                w.part = "canopy"
                w.plate(c, W.unit(u + s * 0.24 * j), f, (36, 9, 52), A if (i + j) % 2 else W.BLUE)
    c, u, f, s = up_(0.20, 0, 122)                                # a clock, for people who live up
    w.part = "clock"
    hoop(w, c, f, u, 26, 8, 13, 19, (C, W.BLUE), tilt=0)
    for m in (-1, 1):
        w.plate(c + f * 3 * m, f, u, (38, 6, 38), W.BLUE)
        w.plate(c + f * 11 * m + u * 9, f, u, (5, 6, 18), B)
        w.plate(c + f * 11 * m + s * 9, f, s, (5, 6, 14), B)
    for k in range(22):                                           # everybody
        t = -0.60 + 1.2 * (k + 0.5) / 22
        y = (-30, 26, 0, 34, -14)[k % 5]
        if abs(t) < 0.11:
            y = 74 if k % 2 else -74
        if abs(t - 0.20) < 0.035:
            continue
        c, u, f, s = up_(t, y, 2)
        w.part = "folk"
        person(w, c, u, W.unit(f * (1 if k % 3 else -1) + s * 0.6 * math.sin(k)), (B, A, W.BLUE)[k % 3], (W.BLUE, B, B)[k % 3], (2.7, 2.7) if k % 2 else (2.5, 0.6), 0.95)
        if k % 5 == 2:                                            # do not let go of the pram
            q = c + f * 46
            w.part = "pram"
            for e in (-1, 1):
                w.plate(q + s * 14 * e + u * 32, W.unit(s * e - u * 0.3), f, (24, 6, 38), C)
                hoop(w, q + s * 16 * e + u * 9, s, u, 9, 6, 7, 6, (W.BLUE,), tilt=0)
            w.plate(q + u * 21, u, f, (26, 6, 38), C)
    for k in range(44):                                           # the tea has been a problem
        t = (-0.52, -0.2, 0.36, 0.55)[k % 4]
        y = (22, -34, 30, -20)[k % 4]
        c, u, f, s = up_(t, y, 130 + 36 * (k // 4) * 0.9)
        w.part = "tea"
        w.plate(c + f * 4 * math.sin(k), f, u, (7, 7, 22), C if k % 3 else W.BLUE)


def stairs(w):
    """change here for down"""
    n = 62
    for i in range(n):
        q = (i + 0.5) / n
        a = 15.5 * q
        r = 47
        z = R + 26 + (LID - R - 30) * q
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "stair"
        w.plate(UP * z + o * r * 0.92, UP, o, (22, 8, 50), C if i % 2 else W.BLUE)
        w.part = "rail"
        w.plate(UP * (z + 30) + o * 74, o, W.unit(np.cross(UP, o) * 74 * 15.5 / (LID - R - 30) + UP), (8, 8, 21), B)
    for h in range(11):
        w.part = "post"
        hoop(w, UP * (R + 30 + 42 * h), UP, F, 14, 6, 41, 8, (B, W.BLUE), tilt=0)
    for k in range(6):
        q = (k + 0.7) / 6.6
        i = int(q * n)
        q = (i + 0.5) / n
        a = 15.5 * q
        o = F * math.cos(a) + S * math.sin(a)
        p = UP * (R + 31 + (LID - R - 30) * q) + o * 50
        w.part = "folk"
        turnover = q > 0.5
        person(w, p + (UP * 0 if not turnover else UP * -9), UP if not turnover else -UP, W.unit(np.cross(UP, o)), (A, W.BLUE, B)[k % 3], B if k % 3 != 2 else C, (2.7, 0.6), 0.6)


def rest(w):
    stairs(w)
    for k in range(17):                                           # the people who live down, with a cup
        a = 2.39996 * k
        q = 0.24 + 0.036 * k
        d = W.unit(UP * math.cos(q) + (F * math.cos(a) + S * math.sin(a)) * math.sin(q))
        w.part = "folk"
        c = d * rise(d)
        g = W.unit(turned(d, UP))
        person(w, c, d, g, (B, C, W.BLUE)[k % 3], (W.BLUE, B, C)[k % 3], (2.9, 0.5), 1.1)
        w.part = "tea"
        hoop(w, c + d * 142 + np.cross(d, g) * 24, d, g, 14, 6, 17, 7, (C, W.BLUE), tilt=-0.2)

    def clear(d, x, z):
        return d @ UP > 0.66

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            for h, r in ((0, 32), (1, 25), (2, 15)):
                w.part = "tree"
                hoop(w, c + d * (38 + 30 * h), d, f, r, 7 - h, 32, 10, (A, A, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k % 3], (B, C, C)[k % 3], 1 + k % 3, 1.0, A)
    spread(w, 168, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", ((B if d @ UP > 0.1 else C if d @ UP > -0.5 else B) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if lat > 0 else A) if int(q * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hang(w)
    cloud(w)
    rest(w)
    core(w)
    air.fill(w, "cloud", "train", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, 18, 4, second="case")
    land.first(w, "clock", "pram", "folk", "tea", "smoke", "wheel", "stair", "rail", "post", "canopy", "coach", "lid", "cloud", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(F * 1010 + UP * 560 + S * 260, UP * 700, 106, UP),
    "platform": look(up_(-0.62, -8, 120)[0], up_(0.1, 4, 90)[0], 110, UP),
    "over": look(up_(0.66, 20, 90)[0], up_(-0.1, 0, 90)[0], 110, -UP),
    "train": look(up_(-0.34, -330, 190)[0], up_(-0.12, -110, 60)[0], 106, UP),
    "between": look(at_(0.86, 60, 190)[0], UP * 740, 112, UP),
    "stairs": look(UP * (R + 60) + F * 130 - S * 60, UP * 900, 112, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Mindthecarpet", "cytoplasm": ("Pockets", "layers"), "sky": "Veil"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Buceros", "Charge", 4), ("Rhamphorhynchus", "Mass", 4), ("Poodle", "Time", 4), ("Dryocopus", "Space", 4), ("Tapejara", "Space", 2))]
HIVES = []
