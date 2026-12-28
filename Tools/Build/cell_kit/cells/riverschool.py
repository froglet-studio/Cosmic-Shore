"""A young river's first day at going round things.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "riverschool"
SEED = 4705
NAME = "And What Do We Do at a Rock"
DESCRIPTION = "There is a line of them on a hillside in little boots. The old river takes the class and has only ever had one idea. Down. A stream has gone up by mistake and is crying. They do bends after dinner. One of them can already do a waterfall and will not stop. There is an oxbow lake sitting on its own outside the door, and it knows why. At four o'clock the sea comes to fetch them. Fly up beside the old river, along the row of little ones, through the bends, and down to the gate."
ORIGIN = {
    "maker": "an old river, with one idea",
    "today": "a hillside, and eleven of them in boots",
    "needs": "nobody to go up",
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
    """a hillside, and it all goes down"""
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 12 + 150 * (1 - smooth(0.1, 1.5, a)) + 6 * math.sin(6 * (d @ X))


def bank_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def water(w, pts, wide, hue, part, step=1):
    for i in range(len(pts) - 1):
        v = pts[i + 1] - pts[i]
        L = float(np.linalg.norm(v))
        v = v / L
        c = (pts[i] + pts[i + 1]) / 2
        d = W.unit(c)
        s = W.unit(np.cross(d, v))
        w.part = part
        k = max(1, round(wide / 26))
        for j in range(k):
            w.plate(c + s * wide * ((j + 0.5) / k - 0.5), W.unit(np.cross(v, s)) if np.cross(v, s) @ d > 0 else W.unit(np.cross(s, v)), v, (wide / k * 0.93, 9, L * 0.93), hue if (i * 2 + j) % 7 else W.BLUE)


def pupil(w, c, d, f, k, hue, boots, wave):
    """the head of it stands up, and has boots on"""
    s = np.cross(d, f)
    w.part = "pupil"
    for h in range(5):
        r = (21 - 1.5 * h) * k
        hoop(w, c + d * (31 + 19 * h) * k + f * 5 * math.sin(h) * k, d, f, r, 7, 19 * k, 8 * k, (hue, hue, W.BLUE) if h % 2 else (hue,), tilt=0.1)
    w.plate(c + d * 125 * k, d, f, (24 * k, 9 * k, 24 * k), hue)
    w.part = "eye"
    for e in (-1, 1):
        w.plate(c + (d * 108 + f * 21 + s * 8 * e) * k, f, d, (7 * k, 5 * k, 9 * k), W.BLUE)
    w.part = "boot"
    for e in (-1, 1):
        w.plate(c + (d * 12 + s * 12 * e) * k, f, d, (15 * k, 17 * k, 21 * k), boots)
        w.plate(c + (d * 5 + s * 12 * e + f * 14) * k, d, f, (14 * k, 9 * k, 12 * k), boots)
    if wave:
        w.part = "hand"
        for i in range(3):
            w.plate(c + (d * (84 + 21 * i) + s * (24 + 4 * i)) * k, f, d, (10 * k, 10 * k, 20 * k), hue)


def school(w):
    for k in range(11):                                           # a line of them, on a hillside
        z = 74 * (k - 5)
        t = 0.3 + 0.05 * math.cos(k)
        c, d, f, s = bank_(t, z)
        hue = A
        pupil(w, c, d, -f, 0.82 + 0.3 * ((k * 0.618) % 1), hue, (C, B, C)[k % 3], k in (2, 6, 7))
        up = k == 3                                               # it has gone up by mistake
        pts = []
        for i in range(9):
            q = i / 8
            pts.append(bank_(t + (-1 if up else 1) * (0.05 + 0.5 * q), z * (1 - 0.35 * q) + (26 * math.sin(6 * q + k) if not up else 9 * math.sin(6 * q)), 6)[0])
        water(w, pts, 24, A, "stream")
    c, d, f, s = bank_(-0.14, 0)                                  # down
    for h in range(9):
        r = 66 - 3.6 * h
        w.part = "old"
        hoop(w, c + d * (18 + 30 * h) + f * 12 * math.sin(0.7 * h), d, f, r, max(9, round(math.tau * r / 30)), 30, 12, (B, B, W.BLUE) if h % 2 else (B,), tilt=0.1)
    m = c + d * 306
    w.plate(m - d * 20, d, f, (64, 13, 64), B)
    w.part = "eye"
    for e in (-1, 1):
        w.plate(m + f * 44 - d * 34 + s * 19 * e, f, d, (17, 9, 17), C)
    w.part = "beard"                                              # weed
    for i in range(7):
        for h in range(3):
            w.plate(m + f * (47 + 3 * h) - d * (76 + 24 * h) + s * 13 * (i - 3), f, W.unit(d + s * 0.1 * (i - 3)), (11, 8, 23 - 3 * abs(i - 3)), C)
    w.part = "pointer"
    v = W.unit(f + d * 0.1 + s * 0.45)
    for i in range(6):
        w.plate(c + d * 210 + s * 48 + f * 38 + v * (18 + 28 * i), d, v, (11 if i > 1 else 26, 11 if i > 1 else 26, 27), B if i < 2 else C)
    pts = [bank_(-0.26 - 0.13 * i, 40 * math.sin(0.9 * i), 7)[0] for i in range(14)]
    water(w, pts, 96, B, "river")
    c, d, f, s = bank_(-0.02, 186)                                # what do we do at a rock
    v = W.unit(d - f * 0.1)
    g = W.unit(f + s * 0.3)
    h_ = W.unit(np.cross(v, g))
    w.part = "board"
    for i in range(-3, 4):
        for h in range(4):
            w.plate(c + h_ * 38 * i + v * (54 + 38 * h), g, v, (36, 11, 36), C if abs(i) == 3 or h in (0, 3) else W.BLUE)
    w.part = "chalk"
    for i in range(9):
        q = i / 8
        for e in (-1, 1):
            w.plate(c + h_ * (158 * q - 79) + v * (111 + e * 22 * math.sin(math.pi * q)) + g * 10, g, W.unit(h_ + v * 0.8 * e * math.cos(math.pi * q)), (6, 5, 17), A)
    w.plate(c + v * 111 + g * 11, g, v, (20, 9, 20), B)


def bends(w):
    """after dinner"""
    for e in (-1, 1):
        pts = [bank_(0.98 + 0.045 * i, e * 150 + 74 * math.sin(0.62 * i + e), 6)[0] for i in range(24)]
        water(w, pts, 30, A, "stream")
        for i in range(6):
            c, d, f, s = bank_(1.03 + 0.18 * i, e * 150 + 74 * math.sin(0.62 * (4 * i + 1.1) + e) + 48 * (-1) ** i)
            w.part = "rock"
            hoop(w, c + d * 12, d, f, 24, 7, 25, 13, (C, W.BLUE, C), tilt=0.5)
            w.plate(c + d * 25, d, f, (30, 9, 30), C)
    c, d, f, s = bank_(1.18, 0)                                   # and will not stop
    w.part = "fall"
    for i in range(5):
        for h in range(5):
            w.plate(c + s * 21 * (i - 2) + d * (12 + 27 * h) - f * 5 * h, W.unit(f + d * 0.2), d, (19, 9, 25), A if (i + h) % 3 else W.BLUE)
    w.part = "rock"
    for h in range(4):
        for e in (-1, 1):
            w.plate(c + s * 74 * e + d * (17 + 32 * h) - f * 6 * h, f, d, (34, 34, 31), C if h % 2 else B)
    n = 15
    c, d, f, s = bank_(0.62, -430)                                # and it knows why
    w.part = "oxbow"
    for i in range(n):
        a = 0.6 + 5.1 * i / n
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(c + o * 58 + d * 7, d, W.unit(np.cross(d, o)), (31, 9, 21), B if i % 4 else W.BLUE)
    for e in (-1, 1):                                             # at four o'clock
        c, d, f, s = bank_(2.24, 92 * e)
        w.part = "gate"
        for h in range(5):
            w.plate(c + d * (17 + 33 * h), f, d, (30, 30, 32), C if h % 2 else W.BLUE)
    c, d, f, s = bank_(2.24, 0)
    w.part = "gate"
    for i in range(7):
        a = (i - 3) / 3
        w.plate(c + s * 92 * a + d * (186 + 26 * (1 - a * a)), W.unit(d + s * 0.5 * a), W.unit(s - d * 0.55 * a), (24, 13, 31), C)


def sea(w):
    """the sea comes to fetch them"""
    for j in range(-6, 7):
        for i in range(7):
            q = i / 6
            c, d, f, s = bank_(2.62 - 0.36 * q ** 2 * 0.5 - 0.03 * abs(j) * 0, 43 * j, 14 + 150 * math.sin(1.45 * q) - 10 * abs(j) * q)
            a = 1.35 - 1.7 * q
            w.part = "sea"
            w.plate(c - f * 40 * q ** 3, W.unit(f * -math.sin(a) + d * -math.cos(a) * -1), W.unit(d * math.sin(a) - f * math.cos(a)), (40, 11, 27), A if i < 5 else W.BLUE)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return abs(z) < 300 and -0.4 < t < 2.9 or abs(z) < 130 or abs(t - 0.62) < 0.25 and z < -330 or d @ UP > 0.72

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 3 % 3], (B, C, C)[k // 3 % 3], 1 + k % 2, 0.92)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (C, C, W.BLUE) if k % 2 else (B, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        if math.atan2(d @ F, d @ UP) > 2.3 or math.atan2(d @ F, d @ UP) < -2.9:
            return ("tide", A if (i + h) % 5 else W.BLUE, (i + h) % 3 == 0, 0)
        return ("grass", W.BLUE if (i + 2 * h) % 5 == 0 else (C if math.atan2(d @ F, d @ UP) > 0.06 else B), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(2 * q + 2.2 * math.sin(4 * lat)) > 0.1 else (W.BLUE if lat > 0 else C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    school(w)
    bends(w)
    sea(w)
    rest(w)
    core(w)
    air.fill(w, "chair", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="book")
    land.first(w, "eye", "boot", "hand", "chalk", "beard", "pointer", "board", "pupil", "old", "oxbow", "fall", "rock", "gate", "stream", "river", "sea", "window", "door", "house", "roof", "tree", "tide", "grass", "core", "core")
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
    "whole": look(S * 700 + UP * 860 + F * 480, UP * 420 + F * 100, 104, UP),
    "class": look(at_(0.86, -90, 330)[0], at_(0.12, 0, 260)[0], 108, at_(0.5)[1]),
    "old": look(at_(0.24, 210, 330)[0], at_(-0.16, 0, 340)[0], 104, at_(0.0)[1]),
    "row": look(at_(0.42, -440, 250)[0], at_(0.24, 60, 200)[0], 106, at_(0.3)[1]),
    "bends": look(at_(0.72, 0, 280)[0], at_(1.5, 0, 60)[0], 106, at_(1.1)[1]),
    "home": look(at_(1.7, 60, 190)[0], at_(2.4, 0, 110)[0], 106, at_(2.0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Ripples", "cytoplasm": ("Puddle", "streams"), "sky": "Tissue"}
FLORA = [
    {"species": "Liverwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GiantPad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triops", "Mass", 4), ("Egret", "Space", 4), ("Symphysodon", "Charge", 4), ("Apalone", "Time", 4), ("Caddis", "Mass", 4))]
HIVES = []
