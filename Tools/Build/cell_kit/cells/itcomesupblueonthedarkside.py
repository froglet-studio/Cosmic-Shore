"""A mine on the moon where they cut the cheese, with little trucks and a railway.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itcomesupblueonthedarkside"
SEED = 4602
NAME = "It Is Rather Strong on the Dark Side"
DESCRIPTION = "It is all true. The holes are natural. They go in with wires, because you cannot use a drill on it, and they bring it out in wedges on the trucks, and a man in a white hat taps each one and listens to it. There are mice, but they have come to an arrangement. The rind is as thick as a house, and you can see the lamps of the next lot through the holes. Fly in at one hole and come out at a different one."
ORIGIN = {
    "maker": "a firm from Cheddar",
    "today": "wires, wedges and a man who taps them",
    "needs": "a bigger biscuit",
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


CRATER = [(W.unit(X * v[0] + Y * v[1] + Z * v[2]), 0.13 + 0.1 * ((i * 0.618) % 1)) for i, v in enumerate(W.fibonacci(26)) if v[1] < 0.55]


def rise(d):
    r = table(d, 470, 0.7)
    for c, a in CRATER:
        t = math.acos(max(-1.0, min(1.0, d @ c))) / a
        if t < 1.5:
            r += 30 * math.exp(-((t - 1) / 0.2) ** 2) - 0
    return r


BIN = 50
HOLES = ((-60, 60, 10, 92), (150, 74, -40, 84), (40, 190, -110, 72), (-215, 80, -40, 74), (-170, 200, 70, 66), (60, 210, 90, 74), (250, 160, 70, 68), (-40, 40, -170, 62), (300, 50, -10, 66), (-300, 60, 0, 66), (190, 40, 150, 58), (-90, 120, 170, 62), (170, 270, -20, 60))


def cheese(x, y, z):
    if y < 0 or y > 296 or abs(x) > 335 or abs(z) > 235:
        return False
    if x > 120 and y > 150 and z > 0 and x + z > 330:            # they have had a wedge out of it
        return False
    if (x / 350) ** 4 + (z / 250) ** 4 > 1:
        return False
    if abs(z - 10 * math.sin(x / 60)) < 46 and y < 96:            # the railway goes through here
        return False
    return not any((x - a) ** 2 + (y - b) ** 2 + (z - c) ** 2 < r * r for a, b, c, r in HOLES)


def rind(x, y, z):
    return y > 250 or (abs(x) / 350) ** 4 + (abs(z) / 250) ** 4 > 0.55


def block(w):
    n = 0
    for i in range(-7, 8):
        for j in range(6):
            for k in range(-5, 6):
                x, y, z = i * BIN, j * BIN + 26, k * BIN
                if not cheese(x, y, z):
                    continue
                for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                    a, b, c = x + v[0] * BIN, y + v[1] * BIN, z + v[2] * BIN
                    if cheese(a, b, c) or b < 0:
                        continue
                    o = F * v[0] + UP * v[1] + S * v[2]
                    n += 1
                    out = b > 296 or (abs(a) / 350) ** 4 + (abs(c) / 250) ** 4 > 1
                    w.part = "rind" if out else "cheese"
                    vein = math.sin(0.021 * x + 0.03 * y) + math.cos(0.027 * z - 0.02 * y) > 1.25
                    hue = (B if n % 4 else W.BLUE) if out else (A if vein else C if n % 5 else W.BLUE)
                    w.plate(G(x, 8 + y, z) + o * (BIN / 2 - 6), o, UP if abs(v[1]) < 1 else F, (BIN - 12, 11, BIN - 4), hue)


def railway(w):
    w.part = "rail"
    for i in range(38):
        x = -540 + 29 * i
        z = 10 * math.sin(x / 60)
        d = W.unit(G(x, 0, z))
        c = d * (rise(d) + 7)
        w.plate(c, d, S, (11, 6, 58), W.BLUE)
        for e in (-1, 1):
            w.plate(c + S * 18 * e + d * 8, d, W.unit(F - d * (F @ d)), (6, 7, 28), C if i % 2 else A)
    for k, x in enumerate((-430, -335, -110, -15, 180, 275, 400)):
        z = 10 * math.sin(x / 60)
        d = W.unit(G(x, 0, z))
        f = turned(d, F)
        s = np.cross(d, f)
        c = d * (rise(d) + 20)
        w.part = "truck"
        for a in (-20, 20):
            for e in (-1, 1):
                hoop(w, c + f * a + s * 19 * e + d * 7, s, d, 9, 7, 7, 5, (B,))
        for e in (-1, 1):
            w.plate(c + s * 23 * e + d * 32, W.unit(s * e - d * 0.25), f, (31, 7, 66), B if k % 2 else A)
            w.plate(c + f * 34 * e + d * 32, W.unit(f * e - d * 0.25), s, (31, 7, 40), B if k % 2 else A)
        w.plate(c + d * 18, d, f, (38, 6, 62), W.BLUE)
        if k % 3 != 2:
            w.part = "wedge"
            wedge(w, c + d * 52, d, f, 0.62)


def wedge(w, c, u, f, k):
    s = np.cross(u, f)
    for e in (-1, 1):
        w.plate(c + s * 13 * e * k, W.unit(s * e * 2.9 + f * 1.0), W.unit(f * 2.9 - s * e), (42 * k, 8 * k, 80 * k), C)
    w.plate(c - f * 37 * k, f, u, (52 * k, 8 * k, 42 * k), B)
    w.plate(c + u * 24 * k - f * 10 * k, u, f, (34 * k, 7 * k, 50 * k), C)


def miners(w):
    w.part = "miner"
    for i, (x, y, z, q, a) in enumerate(((-60, 8, 32, 4.7, 1.8), (150, 8, -50, 1.4, 2.0), (-215, 8, -44, 0.4, 1.2), (30, 124, -120, 1.8, 1.7), (60, 142, 90, 4.0, 1.4), (-175, 142, 70, 5.0, 1.6), (252, 98, 70, 3.4, 1.8), (-40, 8, -170, 1.3, 1.3), (300, 8, -40, 1.7, 2.2), (-520, 0, -60, 0.6, 0.5), (470, 0, 60, 3.6, 1.0))):
        d = W.unit(G(x, 0, z)) if abs(x) > 400 else UP
        c = d * rise(d) if abs(x) > 400 else G(x, y + 6, z)
        f = F * math.cos(q) + S * math.sin(q)
        w.part = "miner"
        person(w, c, d, f, (B, A, W.BLUE)[i % 3], (A, W.BLUE, A)[i % 3], (a, a), 0.66)
        f = W.unit(f - d * (f @ d))
        w.part = "lamp"
        w.plate(c + d * 61 + f * 14, f, d, (9, 8, 9), C)
    w.part = "wire"                                               # you cannot use a drill on it
    a, b = G(215, 306, -120), G(215, 306, 40)
    for e, p in ((-1, a), (1, b)):
        w.part = "miner"
        person(w, p, UP, F, B, A, (1.7, 1.7), 0.8)
        w.part = "wire"
        w.plate(p + F * 34 + UP * 50, UP, S, (7, 7, 30), W.BLUE)
    for i in range(5):
        stick(w, a + F * 34 + UP * (50 - 9 * math.sin(math.pi * i / 5)) + S * 32 * i, a + F * 34 + UP * (50 - 9 * math.sin(math.pi * (i + 1) / 5)) + S * 32 * (i + 1), 4, 4, A)
    w.part = "taster"                                             # who taps each one, and listens to it
    p, d, f, s = at_(1.12, 86, 0)
    c = d * rise(d)
    person(w, c, d, -s, W.BLUE, W.BLUE, (1.5, 2.3), 1.05)
    w.part = "wedge"
    for i in range(7):
        p, d, f, s = at_(1.02 + 0.095 * (i % 4), -30 - 74 * (i // 4), 0)
        wedge(w, d * (rise(d) + 29), d, W.unit(f + s * 0.7 * math.sin(3 * i)), 1.15)
    w.part = "mouse"                                              # they have come to an arrangement
    for i in range(12):
        q = 2.4 * i
        d = W.unit(G(395 + 34 * math.sin(i), 0, 0) * 1.0 + S * (150 * math.cos(q)) + F * 60 * math.sin(q))
        f = turned(d, F * math.cos(q) + S * math.sin(q))
        s = np.cross(d, f)
        c = d * (rise(d) + 11)
        w.plate(c, d, f, (16, 15, 26), W.BLUE)
        w.plate(c + f * 19 + d * 2, d, f, (11, 11, 12), W.BLUE)
        for e in (-1, 1):
            w.plate(c + f * 13 + s * 8 * e + d * 14, f, d, (9, 4, 9), A)
        w.plate(c - f * 27, d, W.unit(f + s * 0.5), (4, 4, 27), A)


def moon(w):
    w.part = "flag"
    p, d, f, s = at_(-1.35, 0, 0)
    c = d * rise(d)
    for h in range(4):
        w.plate(c + d * (20 + 38 * h), f, d, (8, 8, 37), W.BLUE)
    for i in range(4):
        for j in range(2):
            w.plate(c + d * (112 + 31 * j) + s * (22 + 31 * i) + f * 5 * math.sin(i), W.unit(f + s * 0.2 * math.cos(i)), d, (30, 6, 29), C if (i + j) % 2 else A)
    w.part = "earth"                                              # there it is
    c = W.unit(-F * 0.5 + S * 0.75 + UP * 0.42) * 960
    v = W.unit(UP + S * 0.3)
    for h in range(9):
        a = math.pi * ((h + 0.5) / 9 - 0.5)
        r = 112 * math.cos(a)
        m = max(5, int(math.tau * r / 37))
        for j in range(m):
            q = math.tau * (j + 0.5 * (h % 2)) / m
            x = W.unit(F - v * (F @ v))
            o = x * math.cos(q) + np.cross(v, x) * math.sin(q)
            land = math.sin(2 * q + 1.4 * a) + math.sin(3 * q - 3 * a) > 0.6
            w.plate(c + (o * math.cos(a) + v * math.sin(a)) * 112, W.unit(o * math.cos(a) + v * math.sin(a)), W.unit(v * math.cos(a) - o * math.sin(a)), (math.tau * r / m * 0.95, 11, 37), A if land else (W.BLUE if h in (0, 8) or (h + j) % 5 == 0 else B))

    def clear(d, x, z):
        p = d * (BASE / max(0.2, d @ UP)) if d @ UP > 0.2 else d * 9999
        return (abs(p @ F) < 640 and abs(p @ S) < 170) or d @ UP > 0.72

    def put(k, d, x, z):                                          # little lumps of it, everywhere
        f = turned(d, UP + F * 0.2)
        c = d * (rise(d) - 3)
        w.part = "crumb"
        g = 0.7 + 0.6 * ((k * 0.618) % 1)
        for h in range(3):
            hoop(w, c + d * (11 + 21 * h) * g, d, f, (34, 27, 14)[h] * g, 7, 22 * g, 9, ((C, C, W.BLUE), (B, B, W.BLUE), (A, W.BLUE), (B, B, C))[k % 4], tilt=0.15 + 0.4 * h, off=0.5 * (h % 2))
    spread(w, 170, clear, put)

    def paint(d, i, h):
        t = min(math.acos(max(-1.0, min(1.0, d @ c))) / a for c, a in CRATER)
        if t < 0.82:
            return ("hollow", B if (i + h) % 2 else A, (i + h) % 2 == 0, 0)
        return ("moon", (W.BLUE, C, A, W.BLUE, C, B)[(i + 2 * h) % 6], (i + h) % 3 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (B, 0) if math.sin(5 * q) * math.sin(5 * lat + 1) > 0.55 else (C if int((lat + 2) * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    railway(w)
    miners(w)
    block(w)
    moon(w)
    core(w)
    air.fill(w, "cheese", "road", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="moon")
    land.first(w, "lamp", "mouse", "taster", "miner", "wire", "rail", "wedge", "truck", "flag", "cheese", "rind", "earth", "crumb", "hollow", "moon", "core", "core")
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
    "whole": look(F * 820 + S * 640 + UP * 900, UP * 640, 104, UP),
    "tunnel": look(G(-320, 74, 0), G(100, 70, 0), 104, UP),
    "hole": look(G(-400, 170, 20), G(0, 110, 0), 104, UP),
    "taps": look(at_(1.42, 150, 130)[0], at_(1.02, -40, 40)[0], 104, at_(1.2)[1]),
    "up": look(G(330, 320, 250), G(100, 170, 0), 104, UP),
    "far": look(-F * 860 - S * 560 + UP * 800, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Foam", "cytoplasm": ("Cavern", "even"), "sky": "Moonwalkers"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tomopteris", "Mass", 4), ("Deinopis", "Space", 4), ("Chauliodus", "Time", 4), ("Wolf", "Charge", 2), ("Duskbat", "Mass", 4))]
HIVES = []
