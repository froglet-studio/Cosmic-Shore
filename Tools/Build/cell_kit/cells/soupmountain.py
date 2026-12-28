"""A mountain made of soup tins, stacked too high in a shop window
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "soupmountain"
SEED = 4884
NAME = "Do Not Take the One at the Bottom"
DESCRIPTION = "There is a mountain in the shop window and it is made of soup. It took the grocer all of Sunday. A small boy has been told. Do not take the one at the bottom. He has only got his hand on it."
ORIGIN = {
    "maker": "four thousand tins of soup",
    "today": "a grocer, all of Sunday",
    "needs": "nobody to want tomato",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)



def tube(w, pts, r, hue, part, tile=36):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        n = max(1, round(L / 42))
        for m in range(n):
            w.part = part
            hoop(w, a + v * L * (m + 0.5) / n, v, S if abs(v @ S) < 0.9 else F, r, max(6, round(math.tau * r / tile)), L / n * 0.96, 13, hue if m % 2 else hue[:1], tilt=0, off=m % 2)


def puff(w, c, u, f, r, hue, part, seed=0, tile=0.62, n=13, alt=W.BLUE):
    """a lump of cloud"""
    g = np.cross(u, f)
    for j in range(n):
        y = 1 - 2 * (j + 0.5) / n
        b = 2.39996 * j + seed
        q = math.sqrt(1 - y * y)
        o = u * y + f * q * math.cos(b) + g * q * math.sin(b)
        w.part = part
        w.plate(c + o * r, o, turned(o, u + f * 0.4), (r * tile, 12, r * tile), hue if j % 5 else alt)


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def low(x, y):
    return math.sqrt(max(1.0, R * R - x * x - y * y)) - R


def rise(d):
    return R + 12


def tin(w, c, u, f, r, h, hue, part="tin"):
    """a lid, and a label with a plain middle"""
    n = 8
    s = np.cross(u, f)
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        o = f * math.cos(a) + s * math.sin(a)
        w.part = part
        w.plate(c + o * r + u * h / 2, o, u, (math.tau * r / n * 0.94, 9, h * 0.94), W.BLUE if i == 0 or i == 7 else hue)
    for e in (-1, 1):
        w.part = "lid"
        w.plate(c + s * r * 0.44 * e + u * h * 0.95, u, f, (r * 0.86, 6, r * 1.5), W.BLUE)


def rest(w):
    rows = 9                                                      # it took him all of Sunday
    for h in range(rows):
        n = rows - h
        for i in range(n):
            for j in range(n):
                if 0 < i < n - 1 and 0 < j < n - 1:
                    continue                                      # nobody will ever know
                x, y = 70 * (i - (n - 1) / 2), 70 * (j - (n - 1) / 2)
                if h == 0 and i == n - 1 and j == 4:
                    x += 62                                       # do not take that one
                lean = 0.0 if h < 5 else 5.0 * (h - 4) ** 1.5
                hue = (A, C, B)[h % 3] if (i + j) % 7 else (C, B, A)[h % 3]
                tin(w, P(x + lean, y + 4 * math.sin(h), 26 + 62 * h - 14), W.unit(UP + F * 0.02 * max(0, h - 4)), F, 31, 60, hue)
    d = W.unit(P(420, 0, low(420, 0)))                            # a small boy, who has been told
    g = turned(d, -F)
    s = np.cross(d, g)
    w.part = "boy"
    for e in (-1, 1):
        for h in range(2):
            w.plate(d * (R + 32 + 40 * h) + s * 26 * e, g, d, (28, 26, 38), A if h else W.BLUE)
        w.plate(d * (R + 18) + s * 26 * e + g * 15, d, g, (32, 13, 58), B)
    for h in range(3):
        hoop(w, d * (R + 116 + 38 * h), d, g, 47 - 4 * h, 8, 36, 12, (C, C, W.BLUE) if h % 2 else (C,), tilt=0.1, off=h % 2)
    orb(w, d * (R + 262), d, W.unit(g - d * 0.15), 47, ((W.BLUE,), (W.BLUE, C)), "boy", 6, 27)
    for m in range(9):
        a = 2.4 * m
        w.part = "hair"
        w.plate(d * (R + 312) + (g * math.cos(a) + s * math.sin(a)) * 14 * math.sqrt(m), W.unit(d + (g * math.cos(a) + s * math.sin(a)) * 0.6), W.unit(g * math.sin(3 * a) + s * math.cos(3 * a)), (18, 14, 32), B)
    for e in (-1, 1):
        w.part = "hair"
        w.plate(d * (R + 268) + W.unit(g + s * 0.36 * e) * 54, g, d, (10, 9, 17), B)
    tube(w, [d * (R + 206) + s * 50, d * (R + 170) + s * 62 + g * 50, P(342, 24, 74)], 15, (C, W.BLUE), "boy", 17)       # he has only got his hand on it
    tube(w, [d * (R + 206) - s * 50, d * (R + 160) - s * 70, d * (R + 118) - s * 62 - g * 20], 15, (C, W.BLUE), "boy", 17)
    q = W.unit(P(330, -300, low(330, -300)))                      # the grocer has seen him
    gq = turned(q, d - q)
    w.part = "folk"
    person(w, q * (R + 12), q, gq, W.BLUE, A, (2.6, 2.6), 3.0)
    for h in range(3):
        w.part = "folk"
        w.plate(q * (R + 60 + 50 * h) + gq * 34, gq, q, (76 - 8 * h, 9, 47), B)
    for i in range(34):                                           # the window, all the way round, with the blind half down
        a = math.tau * (i + 0.5) / 34
        o = F * math.cos(a) + S * math.sin(a)
        t = np.cross(UP, o)
        c = UP * (R - 60) + o * 640
        if abs(math.sin(a)) < 0.5 and math.cos(a) > 0:
            continue
        if i % 4 == 0:
            for h in range(9):
                w.part = "frame"
                w.plate(c + UP * (30 + 54 * h), o, UP, (25, 25, 51), C)
        for h, (z, hue) in enumerate(((0, B), (530, B), (482, A), (434, C), (386, A))):
            w.part = "blind" if h > 1 else "frame"
            w.plate(c + UP * z + -o * (0 if h < 2 else 22), o, t, (31 if h < 2 else 46, 17 if h < 2 else 8, 112), hue if h < 2 or i % 2 else W.BLUE)
        if i % 4 == 2:                                            # noses, on the outside
            w.part = "nose"
            orb(w, c + UP * (190 + 34 * (i % 3)) + o * 34, UP, -o, 50, (((C,), (C, W.BLUE)), ((A,), (A, W.BLUE)), ((B,), (B, W.BLUE)))[i % 3], "nose", 5, 34)
            for e in (-1, 1):
                w.plate(c + UP * (205 + 34 * (i % 3)) + t * 21 * e - o * 17, o, UP, (11, 8, 17), W.BLUE)
            w.plate(c + UP * (184 + 34 * (i % 3)) - o * 24, o, UP, (17, 13, 17), B if i % 3 != 2 else C)
    for i in range(9):                                            # the string bags are all waiting
        c, d1, f1, s1 = at_(1.45 + 0.34 * i, 66 * (-1) ** i, 0)
        for h, r in enumerate((26, 38, 40, 31)):
            w.part = "bag"
            hoop(w, d1 * (R + 30 + 26 * h), d1, f1, r, 9, 13, 8, (C, B), tilt=0.2, off=h % 2)
        for m in range(3):
            w.part = "bag"
            tin(w, d1 * (R + 24) + (f1 * math.cos(2.1 * m) + s1 * math.sin(2.1 * m)) * 13, d1, f1, 10, 40, (A, B, C)[m], "bag")

    def clear(d, x, z):
        return d @ UP > 0.36 or abs(d @ S) < 0.24 and d @ F > -0.5 or abs(d @ S) < 0.24 and d @ UP < 0

    def put(k, d, x, z):                                          # the ones that fell off last time
        f = turned(d, UP + S * 0.8 * math.sin(k))
        s1 = np.cross(d, f)
        c = d * (rise(d) + 4)
        if k % 4 == 0:
            hs(w, c, d, f, (B, W.BLUE)[k // 4 % 2], C, 1 + k % 3 // 2, 1.0, A)
        elif k % 4 == 1:
            tin(w, c + d * 33, s1, d, 31, 60, (A, B, C)[k % 3])
        else:
            for h in range(1 + k % 3):
                tin(w, c + d * 62 * h + s1 * 5 * h, d, f, 31, 60, (A, B, C)[(k + h) % 3])
    spread(w, 116, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", (W.BLUE if (i + h) % 2 else B) if d @ UP > 0.4 else ((B if (h // 3) % 2 else A) if (i + 2 * h) % 6 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 3) % 2 else W.BLUE) if int(q * 5) % 5 else C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "barrel", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="spoon")
    land.first(w, "hair", "lid", "boy", "tin", "folk", "nose", "blind", "frame", "bag", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(560, 240, 430), P(0, 0, 230), 112, UP),
    "boy": look(P(600, 150, 150), P(330, 0, 130), 106, UP),
    "up": look(P(330, -170, 60), P(40, 0, 420), 112, UP),
    "grocer": look(P(140, -330, 260), P(420, -40, 130), 108, UP),
    "noses": look(P(-180, -330, 300), P(-600, 100, 170), 110, UP),
    "bags": look(at_(1.45, -90, 190)[0], at_(2.4, 0, 60)[0], 108, at_(1.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Lace", "cytoplasm": ("Kitchen", "layers"), "sky": "Theywillallwantone"}
FLORA = [
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Mass", 4), ("Raphus", "Charge", 4), ("Badger", "Time", 4), ("Corgi", "Space", 4), ("Musca", "Time", 4))]
HIVES = []
