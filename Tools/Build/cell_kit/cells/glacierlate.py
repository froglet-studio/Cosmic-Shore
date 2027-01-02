"""A glacier that is late and is running.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "glacierlate"
SEED = 4742
NAME = "It Said Ten Thousand Years, Sharp"
DESCRIPTION = "A glacier is late. It has got its rocks in a bag and toast in its mouth, and it is going as fast as it can, which is a yard a week. The valley is holding the door. A man with a stopwatch was a boy when he started. There is a bus waiting at the bottom with ivy on it."
ORIGIN = {
    "maker": "a glacier, that slept through the alarm",
    "today": "ten thousand years, and it had said sharp",
    "needs": "the valley to hold the door",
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
    t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
    side = smooth(170, 330, abs(z) + 14 * math.sin(4 * t)) * smooth(-2.5, -2.0, t) * smooth(1.05, 0.5, t)
    return R + 12 + side * (150 + 34 * math.sin(6 * t + (z > 0)))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def ice(w):
    """as fast as it can"""
    for i in range(26):
        t = -1.72 + 0.062 * i
        q = i / 25
        wide, tall = 132 + 14 * math.sin(3 * q), 54 + 78 * smooth(0.3, 1, q)
        for j in range(9):
            a = math.pi * (j + 0.5) / 9
            c, d, f, s = at_(t, wide * math.cos(a), 0)
            crack = (i * 3 + (j % 2)) % 4 == 0
            y = 12 + tall * math.sin(a) ** 0.6 - 11 * crack
            w.part = "ice"
            w.plate(c + d * y, W.unit(d * math.sin(a) + s * math.cos(a) * 1.1 + f * 0.25 * (1 if crack else -0.4)), f, (wide * math.pi / 9 * 0.98, 21, 0.062 * (R + 60) * 0.95), W.BLUE if crack else (A if (i + j) % 4 else W.BLUE))
    c, d, f, s = at_(0.03, 0, 0)                                  # and toast in its mouth
    b = c + d * 126
    v = W.unit(d * 0.86 + f * 0.5)
    g = np.cross(s, v)
    g = g if g @ f > 0 else -g
    for h in range(7):
        for i in range(-3, 4):
            for e in (-1, 1):
                w.part = "front"
                r = 1 - 0.05 * max(0, h - 4) ** 2
                w.plate(b + v * (39 * h - 72) + s * 38 * i * r + g * ((46 - 2.6 * i * i) * (e > 0) - 34 * (e < 0)), W.unit(g * e + s * 0.12 * i), v, (37 * r, 19, 38), (W.BLUE if (h + i) % 3 == 0 else A) if h < 6 else W.BLUE)
    w.part = "eye"
    for e in (-1, 1):
        p = b + v * 104 + s * 50 * e + g * 56
        w.plate(p, g, v, (34, 12, 40), W.BLUE)
        w.plate(p + g * 10 + v * 3, g, v, (14, 9, 17), B)
        w.plate(p + g * 8 + v * 34, g, W.unit(s + v * -0.35 * e), (13, 15, 46), B)
    m = b + v * 36 + g * 60
    for i in range(3):
        for j in range(3):
            w.part = "toast"
            w.plate(m + g * 29 * i + s * 30 * (j - 1) - v * 7 * i, W.unit(v + g * 0.24), g, (29, 13, 28), B if i == 2 and j == 0 else C)
    w.part = "crumb"
    for i in range(9):
        c, d, f, s = put_(0.26 + 0.03 * (i % 4), 34 * math.sin(2.4 * i), 24 + 11 * i)
        w.plate(c, d, f, (9, 9, 9), C)
    for e in (-1, 1):                                             # which is a yard a week
        hip, d, f, s = at_(-0.10, 66 * e, 52)
        knee = at_(0.17 if e > 0 else -0.02, 86 * e, 74 if e > 0 else 26)[0]
        foot = at_(0.31 if e > 0 else -0.27, 86 * e, 16)[0]
        for p, q in ((hip, knee), (knee, foot)):
            x = W.unit(q - p)
            L = float(np.linalg.norm(q - p))
            for i in range(3):
                w.part = "limb"
                hoop(w, p + x * L * (i + 0.5) / 3, x, d if abs(x @ d) < 0.85 else f, 28, 7, L / 3 * 0.96, 13, (A, W.BLUE), tilt=0)
        w.part = "boot"
        w.plate(foot + f * 16, d, f, (44, 22, 72), B)
        p = b + v * 34 + s * 128 * e
        x = W.unit(s * e * 0.5 + (f if e < 0 else -f) + d * 0.2)
        for i in range(5):
            w.part = "limb"
            hoop(w, p + x * 25 * i, x, d, 21, 7, 24, 11, (A, W.BLUE), tilt=0)
        if e > 0:                                                 # it has got its rocks in a bag
            q = p + x * 138 - d * 42
            for i in range(4):
                w.part = "bag"
                hoop(w, q - d * 26 * (i - 1), d, f, (24, 45, 52, 40)[i], (7, 10, 11, 9)[i], 27, 12, (C, C, W.BLUE), tilt=0.1)
            for i in range(5):
                w.part = "rock"
                w.plate(q + d * (38 + 8 * (i % 2)) + f * 15 * math.cos(1.3 * i) + s * 15 * math.sin(1.3 * i), W.unit(d + s * math.sin(i)), f, (19, 17, 22), B)


def door(w):
    """the valley is holding it"""
    for e in (-1, 1):
        for h in range(9):
            c, d, f, s = at_(0.62, 158 * e, 20 + 42 * h)
            w.part = "frame"
            w.plate(c, f, d, (34, 32, 40), C if h % 4 else W.BLUE)
    for i in range(9):
        c, d, f, s = at_(0.62, 43 * (i - 4), 398)
        w.part = "frame"
        w.plate(c, f, s, (36, 32, 42), C if i % 4 else W.BLUE)
    c, d, f, s = at_(0.62, 150, 0)
    x = W.unit(f * 0.92 - s * 0.38)
    n = np.cross(x, d)
    for i in range(6):
        for h in range(9):
            w.part = "leaf"
            w.plate(c + x * (22 + 41 * i) + d * (24 + 41 * h), n, d, (39, 14 + 7 * (1 <= i <= 4 and h in (1, 2, 3, 5, 6, 7)), 39), B if 1 <= i <= 4 and h in (1, 2, 3, 5, 6, 7) else (C if (i + h) % 4 else W.BLUE))
    w.part = "knob"
    w.plate(c + x * 236 + d * 182 + n * 18, n, d, (24, 22, 24), W.BLUE)
    p = at_(0.78, 300, 210)[0]                                    # with one arm
    q = c + x * 226 + d * 250 + n * 24
    v = W.unit(q - p)
    L = float(np.linalg.norm(q - p))
    for i in range(6):
        w.part = "arm"
        hoop(w, p + v * L * (i + 0.5) / 6, v, d, 34 - 2 * i, 8, L / 6 * 0.95, 13, (B, B, W.BLUE), tilt=0)


def waiting(w):
    c, d, f, s = put_(0.98, -226)                                 # he was a boy when he started
    w.part = "man"
    person(w, c, d, W.unit(-f + s * 0.3), C, W.BLUE, (0.5, 1.6), 1.1)
    w.part = "beard"
    g = W.unit(-f + s * 0.3)
    for h in range(4):
        w.plate(c + d * (84 - 21 * h) + g * (24 + 3 * h), g, d, (22 - 4 * h, 9, 20), W.BLUE)
    for i in range(17):
        p, d2, f2, s2 = put_(0.98 + 0.012 * i, -226 + 9 * i + 20, 6)
        w.plate(p, d2, W.unit(f2 + s2), (15, 7, 15), W.BLUE)
    c, d, f, s = put_(1.42, 20)                                   # with ivy on it
    x = s
    for i in range(6):
        for h in range(4):
            for e in (-1, 1):
                w.part = "bus"
                win = h in (1, 3)
                w.plate(c + f * 36 * (i - 2.5) + x * 44 * e + d * (30 + 33 * h), x, d, (34, 12, 32), W.BLUE if win else C)
        for h in (0, 1):
            w.plate(c + f * 36 * (i - 2.5) + d * (86 + 76 * h), d, f, (78, 11, 34), C)
    for h in range(4):
        for e in (-1, 1):
            for j in (-1, 1):
                w.plate(c + f * 110 * e + x * 21 * j + d * (30 + 33 * h), f, d, (40, 12, 32), W.BLUE if h in (1, 3) else C)
    for i in (-1, 1):
        for e in (-1, 1):
            w.part = "wheel"
            hoop(w, c + f * 68 * i + x * 58 * e + d * 20, x, d, 15, 7, 12, 10, (B,), tilt=0)
    for k in range(70):
        w.part = "ivy"
        u, h, e = 104 * math.sin(2.4 * k), 14 + 152 * ((k * 0.618) % 1) ** 1.4, (-1) ** k
        w.plate(c + f * u + x * 55 * e + d * h, W.unit(x * e + d * 0.4), W.unit(d + f * math.sin(3 * k)), (15, 6, 17), B if k % 4 else A)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return abs(y) < 190 and -2.0 < t < 1.9 or 0.3 < t < 1.2 and abs(y) < 370

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        t = math.atan2(d @ F, d @ UP)
        if t < 0.5 and k % 3:                                     # what was in the way
            w.part = "tree"
            for h, r in ((0, 24), (1, 18), (2, 11)):
                hoop(w, c + d * (28 + 22 * h), d, f, r, 7 - h, 24, 8, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 10, f, d, (9, 9, 18), C)
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k % 3], (B, C, C)[k % 3], 1 + (k * 5 % 4) // 2, 0.9, A)
    spread(w, 210, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z) < 140 and -1.75 < t < -0.1:
            return None
        if rise(d) > R + 118:
            return ("land", W.BLUE if (i + h) % 3 == 0 else B, (i + h) % 2 == 0, 0)
        return ("land", ((C if t > 0 else B) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if lat > 0.6 + 0.2 * math.sin(4 * q) else ((A if lat > -0.2 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ice(w)
    door(w)
    waiting(w)
    rest(w)
    core(w)
    air.fill(w, "clock", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="case")
    land.first(w, "crumb", "eye", "toast", "rock", "boot", "knob", "beard", "ivy", "man", "wheel", "bag", "limb", "arm", "front", "bus", "frame", "leaf", "ice", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(F * 900 + UP * 820 + S * 360, UP * 500, 104, UP),
    "face": look(at_(0.5, -70, 250)[0], at_(0.05, 0, 170)[0], 108, at_(0.3)[1]),
    "back": look(at_(-1.2, 30, 280)[0], at_(0.1, 0, 230)[0], 106, at_(-0.6)[1]),
    "door": look(at_(1.05, -90, 170)[0], at_(0.55, 0, 190)[0], 108, at_(0.8)[1]),
    "bus": look(at_(1.0, 170, 230)[0], at_(1.42, 20, 80)[0], 106, at_(1.2)[1]),
    "side": look(at_(0.32, -210, 150)[0], at_(-0.06, 0, 110)[0], 106, at_(0.1)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Firstclasspost", "cytoplasm": ("Pinewood", "streams"), "sky": "Beacon"}
FLORA = [
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecobius", "Time", 4), ("Panda", "Space", 2), ("Manis", "Mass", 4), ("Bison", "Charge", 2), ("Tarsier", "Time", 4))]
HIVES = []
