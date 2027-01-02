"""the moon is being weighed on a kitchen scale with towns as weights
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "moonweighed"
SEED = 4755
NAME = "Try It Without the Church"
DESCRIPTION = "They are weighing the moon. It is in one side of the scales, and on the other side they are putting towns until it balances. Three towns was not enough, and four was too many. Somebody has said try it without the church. The people in the church have come out to see."
ORIGIN = {
    "maker": "somebody, who would like to know what it comes to",
    "today": "scales, and as many towns as it takes",
    "needs": "them to try it without the church",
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


H = 520
TILT = 0.13


def P(x, y, z):
    return UP * (R + 14 + z) + F * x + S * y


def arm(q):
    """along the beam"""
    return P(0, 0, H) + (S * math.cos(TILT) + UP * math.sin(TILT)) * q


def pan(w, c, r, hue):
    for i, (q, y, m) in enumerate(((0.22, 0, 5), (0.52, 6, 10), (0.80, 20, 15), (1.0, 46, 18))):
        w.part = "pan"
        hoop(w, c + UP * y, UP, F, r * q, m, 13, r * 0.30, (hue, hue, W.BLUE), tilt=(0, 0.12, 0.35, 0.9)[i])


def scales(w):
    for i in range(12):
        r = 30 if i > 1 else 58 - 14 * i
        w.part = "stand"
        hoop(w, P(0, 0, 16 + 42 * i), UP, F, r, 8 + 3 * (i < 2), 41, 15, (C, C, W.BLUE) if i % 3 else (B,), tilt=0.3 * (i < 2))
    for i in range(-8, 9):
        w.part = "beam"
        n = W.unit(-S * math.sin(TILT) + UP * math.cos(TILT))
        w.plate(arm(38 * i) + n * (20 - 0.9 * abs(i)), n, S, (30, 15, 37), C if i % 3 else W.BLUE)
        w.plate(arm(38 * i) - n * (20 - 0.9 * abs(i)), n, S, (30, 15, 37), C if i % 3 else W.BLUE)
    hoop(w, P(0, 0, H + 58), F, UP, 34, 9, 24, 14, (B,), tilt=0)
    for i in range(5):                                            # and a little pointer
        w.part = "pointer"
        w.plate(P(26, 0, H) + (UP * math.cos(TILT) - S * math.sin(TILT)) * -(20 + 27 * i), F, W.unit(UP * math.cos(TILT) - S * math.sin(TILT)), (20 - 3.4 * i, 9, 26), A)
    for i in range(-4, 5):
        a = 0.13 * i
        w.plate(P(30, 0, H) + (UP * -math.cos(a) + S * math.sin(a)) * 172, F, W.unit(S * math.cos(a) + UP * math.sin(a)), (12 + 9 * (i % 2 == 0), 9, 9), W.BLUE if i else C)
    for e in (-1, 1):
        q = arm(306 * e)
        c = q - UP * (238 if e > 0 else 258)
        r = 148 if e > 0 else 168
        pan(w, c, r, B)
        for k in range(4):
            a = math.pi / 4 + math.pi / 2 * k
            z = c + UP * 52 + (F * math.cos(a) + S * math.sin(a)) * r * 1.0
            v = W.unit(z - q)
            L = float(np.linalg.norm(z - q))
            for i in range(6):
                w.part = "chain"
                w.plate(q + v * L * (i + 0.5) / 6, np.cross(v, F) if i % 2 else np.cross(np.cross(v, F), v), v, (11, 7, L / 6 * 0.8), W.BLUE)


def moon(w):
    """it has breathed in"""
    c = arm(-306) - UP * 258 + UP * 122
    r = 104
    for i in range(9):
        a = -1.38 + 2.76 * i / 8
        rr = r * math.cos(a)
        w.part = "moon"
        hoop(w, c + UP * r * math.sin(a), UP, F, max(16, rr), max(5, round(math.tau * rr / 36)), 34, 14, (A, A, A, W.BLUE, A) if i % 2 else (A,), tilt=-a * 0.92)
    w.part = "eye"
    for e in (-1, 1):
        p = c + F * 108 + S * 34 * e + UP * 18
        w.plate(p, F, UP, (25, 13, 30), W.BLUE)
        w.plate(p + F * 10 + S * 6, F, UP, (10, 9, 13), B)
    for e in (-1, 1):                                             # and is holding it
        w.plate(c + F * 104 + S * 54 * e - UP * 16, W.unit(F + S * 0.5 * e), UP, (26, 16, 26), C)
    w.plate(c + F * 111 - UP * 22, F, UP, (11, 11, 11), B)


def town(w, c, u, f, k, r, church=False):
    """on a plate, so as not to lose anybody"""
    s = np.cross(u, f)
    for i, (q, m) in enumerate(((0.26, 5), (0.62, 10), (0.95, 15))):
        w.part = "plate"
        hoop(w, c + u * 5, u, f, r * q, m, 13, r * 0.33, ((A, W.BLUE), (A,), (W.BLUE, A))[i], tilt=0.05)
    for i in range(6 if not church else 4):
        a = math.tau * i / 6 + 0.4 * k
        q = 0.62 * r
        o = f * math.cos(a) + s * math.sin(a)
        hs(w, c + u * 14 + o * q, u, o, (C, W.BLUE, B)[(i + k) % 3], (B, C, C)[(i + k) % 3], 1 + (i + k) % 2, 0.62 * r / 92, A)
    if not church:
        hs(w, c + u * 14, u, f, (B, C, W.BLUE)[k % 3], (C, B, B)[k % 3], 2, 0.62 * r / 92, A)


def church(w, c, u, f, k):
    s = np.cross(u, f)
    for h in range(3):
        for e in (-1, 1):
            for i in range(4):
                w.part = "church"
                w.plate(c + s * 42 * e + f * (39 * i - 96) + u * (18 + 38 * h), s, u, (37, 13, 37), C if (h + i) % 3 else W.BLUE)
        for e in (-1, 0, 1):
            w.plate(c - f * 118 + s * 30 * e + u * (18 + 38 * h), f, u, (29, 13, 37), C)
    for e in (-1, 1):
        for i in range(4):
            w.part = "roof"
            w.plate(c + s * 26 * e + f * (39 * i - 96) + u * 138, W.unit(u + s * 0.9 * e), W.unit(s * e - u * 0.9), (38, 12, 74), B)
    for h in range(6):
        for n_, x in ((f, s), (s, f), (-f, s), (-s, f)):
            for j in (-1, 1):
                w.part = "church"
                w.plate(c + f * 86 + n_ * 38 + x * 19 * j + u * (18 + 38 * h), n_, u, (37, 12, 37), C if (h + j) % 3 else W.BLUE)
    for h in range(4):
        w.part = "roof"
        hoop(w, c + f * 86 + u * (246 + 29 * h), u, f, 45 - 11.5 * h, max(4, 8 - h), 32, 12, (B, B, W.BLUE), tilt=0.36)


def weights(w):
    c = arm(306) - UP * 238 + UP * 24
    for k in range(3):                                            # three was not enough
        a = 2.1 * k + 0.5
        town(w, c + (F * math.cos(a) + S * math.sin(a)) * 74 + UP * (14 + 64 * (k == 2)), UP, turned(UP, F * math.cos(k) + S * math.sin(k)), k, 66 if k < 2 else 60)
    c, d, f, s = at_(0.50, 170, 4)                                # four was too many
    town(w, c, d, f, 1, 98, church=True)
    church(w, c + d * 14 - f * 6, d, f, 0)
    for k in range(9):                                            # and they have come out to see
        a = 0.35 * k - 1.4
        c2, d2, f2, s2 = at_(0.83 + 0.05 * math.cos(3 * k), 170 + 40 * (k - 4), 2)
        w.part = "folk"
        person(w, c2, d2, W.unit(-f2), (A, C, B)[k % 3], (C, B, W.BLUE)[k % 3], (0.4, 0.4) if k % 3 else (2.2, 0.5), 0.85)
    for k in range(4):                                            # still in the box
        t, z = ((-0.5, -150), (-0.62, 150), (-0.95, 0), (0.55, -240))[k]
        c, d, f, s = at_(t, z, 4)
        town(w, c, d, f, k + 3, 112)
    c, d, f, s = at_(0.52, -60, 2)                                # she is writing it down
    w.part = "folk"
    person(w, c, d, W.unit(-f), C, W.BLUE, (1.0, 1.2), 1.6)
    w.part = "paper"
    w.plate(c - f * 46 + d * 104, W.unit(f + d * 0.8), d, (52, 7, 62), W.BLUE)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -1.25 < t < 1.05 and abs(y) < 390

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 2 % 3], (B, B, C)[k // 2 % 3], 1 + k % 3, 0.95, A)
        else:                                                     # ordinary weights
            r = (46, 36, 28)[k // 2 % 3]
            for h in range(3):
                w.part = "iron"
                hoop(w, c + d * (18 + r * 0.72 * h), d, f, r * (1 - 0.12 * h), 9, r * 0.68, 14, ((A, C, B)[k // 2 % 3],), tilt=0.12)
            hoop(w, c + d * (r * 2.5 + 12), f, d, r * 0.5, 7, 13, 12, (W.BLUE,), tilt=0)
    spread(w, 195, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        if clear(d, 0, 0):
            return ("table", B if h % 3 else W.BLUE, False, 0)
        return ("land", ((C if d @ S > 0 else A) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(lat) < 0.15 or abs(math.sin(2 * q)) < 0.12 else ((A if lat > 0 else C), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    scales(w)
    moon(w)
    weights(w)
    rest(w)
    core(w)
    air.fill(w, "house", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="parcel")
    land.first(w, "eye", "pointer", "paper", "chain", "folk", "church", "iron", "plate", "beam", "stand", "moon", "pan", "window", "door", "house", "roof", "tree", "table", "land", "core", "core")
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
    "whole": look(F * 950 + UP * 880 + S * 120, UP * 680, 106, UP),
    "moon": look(P(330, -190, 400), P(0, -290, 330), 100, UP),
    "beam": look(arm(-300) + UP * 120 + F * 60, arm(250) - UP * 40, 106, UP),
    "towns": look(P(290, 420, 520), P(0, 290, 370), 104, UP),
    "church": look(at_(1.02, 90, 230)[0], at_(0.48, 160, 130)[0], 106, at_(0.8)[1]),
    "under": look(at_(0.62, -330, 130)[0], P(0, 0, 330), 108, at_(0.4, -200)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Fairsfair", "cytoplasm": ("Kitchen", "even"), "sky": "Dontreaditout"}
FLORA = [
    {"species": "Cherry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cockroach", "Time", 4), ("Orthocone", "Mass", 4), ("Raccoon", "Charge", 2), ("MoonMoth", "Space", 4), ("Squirrel", "Space", 2))]
HIVES = []
