"""a hill whose mouth is a railway tunnel, and it does not like trains
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shyechotunnel"
SEED = 4804
NAME = "Open Wide, Here Comes the 9.15"
DESCRIPTION = "The hill does not like trains. It would not open its mouth. The 9.15 is waiting outside with its lamps on and the driver is being very nice about it. Open wide, he says, here it comes, round the houses and in. It is only a small one. It has had the 8.40 and it did not finish that."
ORIGIN = {
    "maker": "a hill, which had the 8.40",
    "today": "a railway",
    "needs": "it to open wide",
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


HA, HB, HC = 330, 268, 372
TR = 88


def axis(x):
    """down the throat"""
    t = x / (R + 80)
    return at_(t, 0, 78)


def hill(w):
    n = 15
    base = -92
    for i in range(n):
        la = (math.pi / 2) * (i + 0.5) / n
        z = base + (HC - base) * math.sin(la)
        k = math.cos(la)
        L = (HC - base) * math.pi / 2 / n
        per = math.tau * math.sqrt((HA ** 2 + HB ** 2) / 2) * k
        m = max(5, round(per / 47))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            p = P(HA * k * math.cos(a), HB * k * math.sin(a), z)
            o = W.unit(F * math.cos(a) / HA * k + S * math.sin(a) / HB * k + UP * math.sin(la) / (HC - base))
            c, d, f, s = axis(float(p @ F))
            dy, dz = float((p - c) @ s), float((p - c) @ d)
            if (dy / 132) ** 2 + (dz / 106) ** 2 < 1:             # and that is its mouth
                continue
            if float(np.linalg.norm(p)) < R + 16:
                continue
            v = W.unit(UP - o * (UP @ o))
            w.part = "hill"
            w.plate(p, o, v, (per / m * 0.95, 14, L * 0.99), B if (i * 3 + j) % 8 else W.BLUE)

    def front(y, z, off=0):
        k = math.sqrt(max(0.02, 1 - (y / HB) ** 2 - ((z - base) / (HC - base)) ** 2))
        o = W.unit(F * k / HA + S * y / HB ** 2 + UP * (z - base) / (HC - base) ** 2)
        return P(HA * k, y, z) + o * off, o
    for e in (-1, 1):                                             # it does not like trains
        q, o = front(84 * e, 236, 14)
        v = W.unit(UP - o * (UP @ o))
        x = np.cross(o, v)
        for h in (-1, 1):                                         # screwed up
            w.part = "eye"
            w.plate(q + v * 12 * h, o, W.unit(x + v * 0.42 * h * e * -1), (13, 13, 78), C)
        for h in range(3):
            w.plate(q + x * 50 * e * (1 if x @ S > 0 else -1) + v * 15 * (h - 1), o, W.unit(x * (1 if x @ S > 0 else -1) * e + v * 0.5 * (h - 1)), (7, 11, 26), C)
        for m in range(5):                                        # eyebrows
            b, o2 = front((38 + 26 * m) * e, 292 - 7 * m + 9 * (m == 0), 26)
            w.part = "brow"
            hoop(w, b, W.unit(UP + o2), S, 17, 6, 34, 9, (A, A, W.BLUE), tilt=0.4)
    q, o = front(0, 182, 24)
    w.part = "brow"
    hoop(w, q, o, UP, 30, 8, 40, 14, (B, W.BLUE), tilt=0.5)
    for k in range(22):                                           # lips
        a = math.tau * k / 22
        c, d, f, s = axis(HA - 26)
        y, z = 140 * math.cos(a), 112 * math.sin(a)
        p = c + s * y + d * z
        if float(np.linalg.norm(p)) < R + 14:
            continue
        g, o = front(y, min(330, float(p @ UP) - R - 12), 15)
        t = W.unit(-s * math.sin(a) * 140 + d * math.cos(a) * 112)
        w.part = "lip"
        w.plate(g, o, W.unit(t - o * (t @ o)), (30, 24, 38), C)


def throat(w):
    for i in range(-6, 7):
        c, d, f, s = axis(47 * i)
        w.part = "throat"
        r = TR + 22 * smooth(4, 6, abs(i))
        hoop(w, c + d * 4, f, d, r, 12, 45, 13, (C, C, C, W.BLUE) if i % 2 else (A, A, W.BLUE), tilt=0, off=i % 2)
    c, d, f, s = axis(250)                                        # that thing at the back
    for h in range(3):
        w.part = "eye"
        hoop(w, c + d * (72 - 19 * h), d, f, 12 + 3 * h, 6, 18, 8, (A, W.BLUE), tilt=0)


def coach(w, t, k, eng, hue):
    c, d, f, s = at_(t, 0, 12)
    for i in range(3):
        for e in (-1, 1):
            w.part = "coach"
            w.plate(c + f * 41 * (i - 1) + s * 33 * e + d * 38, s, d, (40, 11, 36), hue)
            w.plate(c + f * 41 * (i - 1) + s * 33 * e + d * 73, s, d, (40 if i % 2 else 26, 11, 30), W.BLUE if hue != W.BLUE else C)
            if i != 1:
                w.part = "wheel"
                hoop(w, c + f * 41 * (i - 1) + s * 37 * e + d * 14, s, d, 13, 6, 9, 9, (B, W.BLUE), tilt=0)
        w.part = "coach"
        w.plate(c + f * 41 * (i - 1) + d * 95, d, f, (74, 11, 40), hue)
    for e in (-1, 1):
        w.plate(c + f * 64 * e + d * 56, f, d, (56, 9, 68), hue)
    if eng:                                                       # with its lamps on
        g = -f
        for h in range(3):
            w.part = "coach"
            hoop(w, c + g * (88 + 36 * h) + d * 50, g, d, 32, 8, 35, 12, (A, A, W.BLUE) if h != 1 else (C,), tilt=0)
        w.plate(c + g * 196 + d * 50, g, d, (44, 12, 44), W.BLUE)
        for h in range(2):
            hoop(w, c + g * 168 + d * (92 + 26 * h), d, f, 11 + 4 * h, 6, 25, 8, (C, W.BLUE), tilt=0)
        for e in (-1, 1):
            w.part = "lamp"
            hoop(w, c + g * 206 + d * 26 + s * 25 * e, g, d, 10, 6, 11, 8, (C,), tilt=0.3)
            for m in range(3):
                w.plate(c + g * (236 + 34 * m) + d * 26 + s * (25 + 5 * m) * e, d, W.unit(g + s * 0.12 * e), (9 + 5 * m, 6, 28), C if m % 2 else W.BLUE)


def rails(w):
    n = 88
    for i in range(n):
        t = math.tau * i / n
        c, d, f, s = at_(t, 0, 4)
        w.part = "rail"
        w.plate(c, d, s, (15, 8, 92), C if i % 2 else W.BLUE)
        for e in (-1, 1):
            w.plate(c + d * 9 + s * 27 * e, d, f, (7, 8, math.tau * (R + 25) / n * 0.96), A)


def rest(w):
    rails(w)
    for k in range(5):
        coach(w, 1.42 + 0.262 * k, k, k == 0, B if k % 2 == 0 else A)
    for k in range(3):                                            # it did not finish that
        coach(w, -0.80 - 0.262 * k, k, False, C if k % 2 == 0 else W.BLUE)
    c, d, f, s = at_(1.00, 74, 0)                                 # the driver, being very nice about it
    w.part = "folk"
    person(w, c, d, -f, W.BLUE, C, (2.4, 1.2), 1.35)
    for k in range(6):                                            # the people who wanted the 8.40
        c, d, f, s = at_(-0.92 - 0.09 * k, 88 + 8 * (k % 2), 0)
        w.part = "folk"
        person(w, c, d, W.unit(f - s * 0.3), (A, B, W.BLUE)[k % 3], (C, W.BLUE, B)[k % 3], (2.7, 0.5) if k % 2 else (1.4, 1.4), 1.05)
    for k in range(8):                                            # everybody else, on the platform
        c, d, f, s = at_(1.36 + 0.105 * k, -92 - 9 * (k % 2), 0)
        w.part = "folk"
        person(w, c, d, W.unit(s - f * 0.5), (C, W.BLUE, A)[k % 3], (B, A, C)[k % 3], (0.4, 0.4) if k % 3 else (0.5, 2.5), 1.05)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return abs(y) < 118 or d @ UP > 0.72

    def put(k, d, x, z):
        f = turned(d, S * (1 if d @ S < 0 else -1) + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            for h, r in ((0, 33), (1, 26), (2, 16)):
                w.part = "tree"
                hoop(w, c + d * (38 + 31 * h), d, f, r, 7 - h, 33, 10, (A, A, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, C)[k % 3], (B, B, A)[k % 3], 1 + k % 3, 1.0, A)
    spread(w, 172, clear, put)

    def paint(d, i, h):
        y = math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(y) < 62:
            return None
        return ("land", ((A if (d @ S) > 0 else C) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, C)[int((lat + 1.6) * 2.5 + q) % 2], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    throat(w)
    hill(w)
    rest(w)
    core(w)
    air.fill(w, "lamp", "train", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bell")
    land.first(w, "eye", "lamp", "folk", "brow", "lip", "wheel", "throat", "coach", "rail", "hill", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(F * 900 + UP * 780 + S * 420, UP * 600 + F * 80, 104, UP),
    "face": look(at_(1.18, 0, 190)[0], P(250, 0, 170), 104, at_(0.8)[1]),
    "throat": look(at_(0.72, 0, 96)[0], at_(0.0, 0, 84)[0], 112, at_(0.4)[1]),
    "out": look(at_(-0.30, 0, 84)[0], at_(-0.95, 0, 70)[0], 112, at_(-0.6)[1]),
    "train": look(at_(1.10, -170, 150)[0], at_(1.7, 10, 60)[0], 106, at_(1.4)[1]),
    "back": look(at_(-1.75, 130, 220)[0], P(-200, 0, 130), 104, at_(-1.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Thiswonthurt", "cytoplasm": ("Hedgerow", "streams"), "sky": "Gauze"}
FLORA = [
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Rupicola", "Charge", 4), ("Tarsier", "Mass", 4), ("Kudu", "Space", 2), ("Greyhound", "Time", 4), ("Diplodocus", "Time", 2))]
HIVES = []
