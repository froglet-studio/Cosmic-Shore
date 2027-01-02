"""the painter of the evening has knocked over the orange
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "spiltevening"
SEED = 4788
NAME = "It Has Gone All Over the Hills"
DESCRIPTION = "They have to paint the evening every day by about seven. Today somebody knocked over the orange. It has gone all over the hills and into a village and down the side of a cow. The man who does the purple says that it is not his fault. They are putting it back with spoons."
ORIGIN = {
    "maker": "the men who do the evening",
    "today": "a pot of orange, with the lid off",
    "needs": "it to be done by seven",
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
    q = math.acos(max(-1.0, min(1.0, float(d @ UP))))
    return R + 12 + 26 * smooth(0.55, 0.2, q)


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)


def P(x, y, z):
    return UP * (R + 40 + z) + F * x + S * y


FINGERS = [(-300, 1.10, 40), (-196, 1.72, 58), (-84, 1.36, 50), (20, 2.06, 66), (128, 1.52, 54), (232, 1.88, 60), (318, 1.02, 38)]


def spilt(d):
    """how far inside the orange a place is"""
    t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
    if t < 0.12:
        return -1
    if t < 0.62:
        return 1 if abs(y) < 60 + 520 * (t - 0.12) else -1
    for y0, t1, half in FINGERS:
        if abs(y - y0 - 14 * math.sin(3 * t + y0)) < half and t < t1:
            return 1
    return 1 if t < 0.86 and abs(y) < 330 else -1


def pot(w):
    """knocked over"""
    c = P(-110, 0, 128)
    v = W.unit(F - UP * 0.10)
    for k in range(6):
        w.part = "pot"
        hoop(w, c + v * (-20 + 43 * k), v, UP, 122, 17, 42, 16, (W.BLUE, A) if k in (0, 5) else ((A, A, W.BLUE) if k % 2 else (A,)), tilt=0, off=0.5 * (k % 2))
    for r, n in ((98, 14), (56, 8), (15, 3)):
        for i in range(n):
            a = math.tau * i / n
            o = UP * math.cos(a) + S * math.sin(a)
            w.part = "pot"
            w.plate(c - v * 44 + o * r, v, o, (math.tau * r / n * 0.92, 13, 40), W.BLUE if i % 3 == 0 else A)
    for i in range(11):                                           # its handle
        a = math.pi * i / 10
        w.part = "handle"
        w.plate(c + v * 210 + S * 128 * math.cos(a) + W.unit(UP + v * 0.8) * 118 * math.sin(a), W.unit(np.cross(S, UP + v * 0.8)), W.unit(-S * math.sin(a) + W.unit(UP + v * 0.8) * math.cos(a)), (11, 11, 38), W.BLUE)
    for i in range(6):                                            # and out it comes
        for j in range(-2, 3):
            q = i / 5
            z = -52 - 60 * q ** 1.4 + 9 * math.cos(2 * j)
            w.part = "pour"
            w.plate(c + F * (150 + 47 * i) + S * 40 * j * (1 + 0.5 * q) + UP * z, W.unit(UP + F * (0.2 + 0.5 * q)), F, (39 * (1 + 0.5 * q), 13, 48), C if (i + j) % 6 else W.BLUE)


def runs(w):
    for y0, t1, half in FINGERS:                                  # each with a fat end
        t0 = t1 - half / R
        y = y0 + 14 * math.sin(3 * t0 + y0)
        c, d, f, s = at_(t0, y, 0)
        for i in range(8):
            a = -1.75 + 3.5 * i / 7
            o = f * math.cos(a) + s * math.sin(a)
            for h in range(2):
                w.part = "drip"
                w.plate(c + o * (half + 2 - 11 * h) + d * (12 + 15 * h), W.unit(o * (1.1 - 0.6 * h) + d * (0.5 + 0.7 * h)), np.cross(d, o), (23, 13, 3.5 / 7 * half * 0.9), C if (i + h) % 4 else W.BLUE)
    for k, t in enumerate((0.98, 1.18, 1.38, 1.58)):              # with spoons
        for e in (-1, 1):
            c, d, f, s = at_(t + 0.05 * e, 74 * e + 20, 0)
            g = W.unit(-s * e)
            w.part = "folk"
            person(w, c + d * 6, d, g, (A, B, W.BLUE)[(k + e) % 3], B, (1.0, 1.4), 1.35)
            q = c + d * 72 + g * 34
            v = W.unit(g - d * 0.8)
            w.part = "spoon"
            w.plate(q + v * 14, W.unit(np.cross(v, f)), v, (7, 7, 64), W.BLUE)
            w.plate(q + v * 56, W.unit(d + g * 0.4), v, (24, 9, 30), W.BLUE)
            w.plate(q + v * 56 + d * 10, W.unit(d + g * 0.4), v, (17, 9, 21), C)
    c, d, f, s = at_(1.06, -150, 0)                               # down the side of a cow
    c = c + d * 6
    w.part = "cow"
    for i in range(4):
        for e in (-1, 1):
            w.plate(c + s * (34 * i - 52) + f * 25 * e + d * 62, f, s, (50, 13, 33), C if e < 0 else (W.BLUE, A)[i % 2])
        w.plate(c + s * (34 * i - 52) + d * 91, d, s, (46, 12, 33), C if i in (1, 2) else W.BLUE)
    w.plate(c + s * 92 + d * 84, s, d, (36, 34, 36), C)
    w.plate(c + s * 116 + d * 76, s, d, (28, 16, 20), W.BLUE)
    for e in (-1, 1):
        w.plate(c + s * 90 + f * 27 * e + d * 100, W.unit(d + f * e), f, (13, 7, 23), A)
        for i in (-1, 1):
            w.plate(c + s * 48 * i + f * 17 * e + d * 19, f, d, (13, 13, 38), W.BLUE)


def evening(w):
    """as far as they had got"""
    n = 21
    for h in range(11):
        z = 24 + 46 * h
        r = 384
        for i in range(n):
            a = math.pi + (i - (n - 1) / 2) * 0.108
            top = 11 - 0.045 * (i - (n - 1) / 2) ** 2
            if h > top:
                continue
            o = F * math.cos(a) + S * math.sin(a)
            v = W.unit(UP - o * 0.12 * (h / 6))
            p = P(0, 0, z - 60) + o * (r - 1.4 * h * h)
            bare = h < 4 - (1 if (i * 7) % 5 == 0 else 0)
            if bare:                                              # this is where the orange goes
                if i % 2 == 0:
                    w.part = "frame"
                    w.plate(p, o, UP, (11, 11, 45), W.BLUE)
                if h % 2 == 0:
                    w.part = "frame"
                    w.plate(p + o * 11, o, np.cross(UP, o), (9, 9, 41), W.BLUE)
                continue
            w.part = "evening"
            w.plate(p, W.unit(o - v * (o @ v)), v, (0.108 * (r - 1.4 * h * h) * 0.98, 13, 45), W.BLUE if (i * 3 + h) % 7 == 0 else (B if h < 8 else A))
    w.part = "star"
    for k in range(7):
        a = math.pi + (k - 3) * 0.29
        o = F * math.cos(a) + S * math.sin(a)
        p = P(0, 0, 398 - 9 * (k - 3) ** 2) + o * (384 - 1.4 * 100 - 22)
        for m in range(4):
            q = UP * math.cos(m * math.pi / 2) + np.cross(UP, o) * math.sin(m * math.pi / 2)
            w.plate(p + q * 14, o, q, (8, 8, 20), C)
    for e in (-1, 1):                                             # ladders, and the man who does the purple
        a = math.pi + 0.62 * e
        o = F * math.cos(a) + S * math.sin(a)
        x = np.cross(UP, o)
        for h in range(8):
            for m in (-1, 1):
                w.part = "ladder"
                w.plate(P(0, 0, 40 * h - 38) + o * (258 + 9 * h) + x * 25 * m, o, UP, (9, 9, 39), C)
            w.plate(P(0, 0, 40 * h - 30) + o * (258 + 9 * h), o, x, (8, 8, 42), W.BLUE)
        w.part = "folk"
        person(w, P(0, 0, 178) + o * 282, UP, o if e > 0 else -o, B if e > 0 else W.BLUE, C, (2.5, 0.8), 1.45)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return d @ UP > 0.52 or 0.8 < t < 1.75 and -240 < y < 130

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        wet = spilt(d) > 0
        if k % 5 < 3:
            hs(w, c + d * 3, d, f, (A, W.BLUE, B)[k % 3], C if wet else (B, B, A)[k % 3], 1 + k % 3, 0.95, C)
        else:
            for h in range(3):
                w.part = "tree"
                hoop(w, c + d * (58 + 27 * h), d, f, (24, 33, 21)[h], (6, 8, 6)[h], 27, 12, (C,) if wet and h else (B, B, W.BLUE), tilt=0.2 * (h - 1))
            w.plate(c + d * 23, f, d, (12, 12, 44), W.BLUE)
    spread(w, 178, clear, put)

    def paint(d, i, h):
        if spilt(d) > 0:
            return ("orange", C, False, 0)
        return ("land", ((A if d @ F > -0.2 else B) if (i + 2 * h) % 2 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (B, 0) if lat > 0.3 else ((C if lat > -0.3 else A), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    runs(w)
    pot(w)
    evening(w)
    rest(w)
    core(w)
    air.fill(w, "bucket", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="star")
    land.first(w, "eye", "star", "spoon", "folk", "cow", "handle", "drip", "pour", "ladder", "frame", "pot", "evening", "window", "door", "house", "roof", "tree", "orange", "land", "core", "core")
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
    "whole": look(F * 960 + UP * 800 + S * 220, UP * 520, 106, UP),
    "pot": look(P(470, -110, 190), P(-60, 0, 130), 106, UP),
    "down": look(at_(0.30, 40, 330)[0], at_(1.25, 0, 20)[0], 108, at_(0.7)[1]),
    "cow": look(at_(1.50, -40, 170)[0], at_(1.04, -140, 60)[0], 104, at_(1.2)[1]),
    "evening": look(P(150, 240, 230), P(-330, 0, 230), 108, UP),
    "behind": look(at_(-1.30, 60, 230)[0], P(-300, 0, 250), 106, at_(-0.9)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Spillikins", "cytoplasm": ("Workbench", "streams"), "sky": "Thatsnotoneofus"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "RockJasmine", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.8},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Micromys", "Space", 4), ("Rootvole", "Time", 3), ("Kudu", "Mass", 2), ("Protoceratops", "Charge", 2), ("Helix", "Time", 4))]
HIVES = []
