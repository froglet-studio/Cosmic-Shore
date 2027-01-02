"""a mountain that has been told to stand in the corner with its face to the wall
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mountaincorner"
SEED = 4799
NAME = "It Knows What It Did"
DESCRIPTION = "The mountain has been put in the corner. It has got its face to the wall and it knows what it did. There was a road there and now there is not. It has been told until four o'clock. The village has knitted it something for its neck, and one of the goats has gone round to see if it is crying."
ORIGIN = {
    "maker": "a mountain, which knows what it did",
    "today": "a corner",
    "needs": "it to be four o'clock",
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


CORNER = -352


def walls(w):
    for e in (-1, 1):
        v = W.unit(F + S * e)
        n = W.unit(F - S * e)
        for i in range(12):
            for h in range(-3, 11):
                q = P(CORNER, 0, 26 + 48 * h) + v * (24 + 48 * i)
                if float(np.linalg.norm(q)) < R + 22:
                    continue
                if h == 0 or h == -1 and i > 3:
                    w.part = "wall"
                rail = h == 4
                w.part = "rail" if rail else "wall"
                w.plate(q, n, UP, (46, 15, 46), C if rail else (A if h < 4 else (W.BLUE if (i + h) % 3 == 0 else A)))
                if h > 4 and (i * 2 + h) % 4 == 1:                # flowers. Somebody chose them
                    for k in range(5):
                        a = math.tau * k / 5
                        w.part = "flower"
                        w.plate(q + n * 13 + (v * math.cos(a) + UP * math.sin(a)) * 11, n, v * math.cos(a) + UP * math.sin(a), (8, 6, 13), B if k else C)
    n = W.unit(F - S)                                             # quarter to four
    v = W.unit(F + S)
    c = P(CORNER, 0, 400) + v * 330 + n * 24
    w.part = "clock"
    hoop(w, c, n, UP, 62, 12, 17, 31, (C, W.BLUE), tilt=0)
    for k in range(3):
        w.plate(c + UP * 36 * (k - 1) - n * 3, n, v, (35, 7, 100 - 24 * abs(k - 1)), W.BLUE)
    x = np.cross(UP, n)
    for a, L, t in ((math.tau * 0.75, 46, 7), (math.tau * 3.75 / 12, 32, 10)):
        o = UP * math.cos(a) - x * math.sin(a)
        w.part = "hand"
        w.plate(c + o * (L / 2 + 5) + n * 14, n, o, (t, 7, L), B)


def girth(z):
    return 196 * (1 - (z / 520) ** 1.25) + 16 + 9 * math.sin(z / 37)


def mountain(w):
    n = 12
    for h in range(n):
        z = 476 * (h + 0.5) / n
        r = girth(z)
        lean = -18 * (z / 476) ** 2
        slope = (girth(z - 12) - girth(z + 12)) / 24
        snow = z > 372
        if 296 < z < 336:                                         # knitted
            w.part = "scarf"
            hoop(w, P(lean, 0, z), UP, F, r + 20, round(math.tau * r / 27), 42, 24, (C, W.BLUE), tilt=0.05)
            continue
        w.part = "peak"
        hoop(w, P(lean, 0, z), UP, F, r, max(5, round(math.tau * r / 45)), 476 / n * 1.0, 14, (W.BLUE, W.BLUE, W.BLUE, A) if snow else (B, B, B, W.BLUE, B), tilt=math.atan(slope), off=h % 2)
    for e in (0, 1):                                              # the ends of it, down its back
        for k in range(5 - e):
            z = 286 - 36 * k
            w.part = "scarf"
            w.plate(P(girth(z) + 8, 26 - 50 * e + 5 * k * (1 - 2 * e), z), W.unit(F + UP * 0.45), UP, (42, 12, 35), C if (k + e) % 2 else W.BLUE)
        for m in range(4):
            z = 286 - 36 * (5 - e) + 4
            w.part = "fringe"
            w.plate(P(girth(z) + 14, 26 - 50 * e + 5 * (5 - e) * (1 - 2 * e) + 11 * (m - 1.5), z), F, UP, (6, 6, 20), C)
    for e in (-1, 1):                                             # hands behind its back
        pts = [P(4, 148 * e, 262), P(82, 186 * e, 196), P(172, 118 * e, 134), P(212, 24 * e, 118 + 14 * e)]
        for a, b in zip(pts, pts[1:]):
            v = W.unit(b - a)
            L = float(np.linalg.norm(b - a))
            for i in range(3):
                w.part = "arm"
                hoop(w, a + v * L * (i + 0.5) / 3, v, UP, 24, 7, L / 3 * 1.02, 12, (B, B, W.BLUE), tilt=0)
        for m in range(4):
            w.part = "arm"
            w.plate(pts[-1] + F * 9 - S * 28 * e + UP * (16 - 11 * m), F, S, (9, 13, 30), C)
    for e in (-1, 1):                                             # nobody is to look
        n = W.unit(-F + S * 0.42 * e + UP * 0.25)
        q = P(-16, 0, 252) + W.unit(-F + S * 0.42 * e) * (girth(252) + 12)
        u = W.unit(UP - n * (UP @ n))
        x = np.cross(n, u)
        w.part = "face"
        w.plate(q, n, u, (42, 12, 38), W.BLUE)
        w.plate(q + n * 11 - u * 9, n, u, (18, 10, 18), C)
        w.plate(q + n * 11 + u * 30, n, W.unit(x * e * -1 + u * 0.6), (12, 14, 48), C)
        for k in range(5):                                        # it is a bit
            z = 210 - 42 * k
            m = W.unit(-F + S * (0.44 + 0.03 * k) * e)
            w.part = "tear"
            w.plate(P(-8, 0, z) + m * (girth(z) + 15), W.unit(m + UP * 0.35), UP, (15, 10, 40), A if k % 2 else W.BLUE)
    for k in range(5):
        a = (k - 2) * 0.16
        m = W.unit(-F * math.cos(a) + S * math.sin(a))
        w.part = "face"
        w.plate(P(-10, 0, 190 - 7 * (k - 2) ** 2) + m * (girth(190) + 14), W.unit(m + UP * 0.35), W.unit(np.cross(UP, m) + UP * 0.45 * (k - 2) / 2), (13, 13, 25), C)


def goat(w, c, d, g, hue=W.BLUE, k=1.0):
    s = np.cross(d, g)
    w.part = "goat"
    for i in (-1, 1):
        w.plate(c + d * 38 * k + g * 15 * i * k, d, g, (26 * k, 26 * k, 28 * k), hue)
        for e in (-1, 1):
            w.plate(c + d * 12 * k + g * 20 * i * k + s * 8 * e * k, g, d, (7 * k, 7 * k, 24 * k), hue)
    w.plate(c + d * 62 * k + g * 38 * k, g, d, (16 * k, 24 * k, 20 * k), hue)
    for e in (-1, 1):
        w.plate(c + d * 82 * k + g * 30 * k + s * 7 * e * k, s, W.unit(d - g * 0.7), (6 * k, 5 * k, 24 * k), C)


def rest(w):
    q = P(-232, 74, 0)
    d = W.unit(q)
    goat(w, d * rise(d), d, W.unit(turned(d, P(-60, -30, 200) - q)), C, 1.5)
    for k in range(5):
        d = W.unit(P((210, 262, 180, 300, 236)[k], (-190, 160, 236, 40, -262)[k], 0))
        goat(w, d * rise(d), d, W.unit(turned(d, UP + S * 0.4 * math.sin(3 * k))), W.BLUE if k % 2 else C, 1.1)
    for k in range(9):                                            # the village would like its road back
        d = W.unit(P(330 + 34 * (k % 3), 58 * (k // 3 - 1) + 12 * math.sin(4 * k), 0))
        w.part = "folk"
        person(w, d * rise(d), d, W.unit(turned(d, UP)), (C, A, W.BLUE)[k % 3], (W.BLUE, C, A)[k % 3], (0.4, 2.7) if k % 4 == 0 else (1.2, 1.2), 1.0)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S)))
        return -0.95 < t < 0.95 and abs(y) < 0.86 and (d @ UP > 0.70 or t < 0)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.1)
        c = d * rise(d)
        if abs(float(d @ S)) < 0.12:
            return
        if k % 4 == 0:
            for h, r in ((0, 33), (1, 26), (2, 16)):
                w.part = "tree"
                hoop(w, c + d * (38 + 31 * h), d, f, r, 7 - h, 33, 10, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, C)[k % 3], (B, B, A)[k % 3], 1 + k % 2, 1.0, A)
    spread(w, 158, clear, put)

    def paint(d, i, h):
        y = float(d @ S)
        t = math.atan2(d @ F, d @ UP)
        if abs(y) < 0.10 and abs(t) > 0.42:                       # it stops
            return ("road", W.BLUE if i % 3 else C, False, 0)
        if t < 0.1 and t > -1.0 and abs(y) < 0.8 and abs(t) + abs(y) < 0.95:
            return ("lino", C if (i + h) % 2 else W.BLUE, False, 0)
        return ("land", (C if d @ UP > 0 else A) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if lat > 0 else C) if int(q * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    mountain(w)
    walls(w)
    rest(w)
    core(w)
    air.fill(w, "book", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="cloud")
    land.first(w, "hand", "flower", "face", "tear", "goat", "folk", "fringe", "scarf", "arm", "clock", "rail", "peak", "wall", "window", "door", "house", "roof", "tree", "road", "lino", "land", "core", "core")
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
    "whole": look(P(860, 420, 420), P(-60, 0, 170), 104, UP),
    "back": look(P(520, -60, 250), P(0, 0, 220), 104, UP),
    "face": look(P(-268, 0, 236), P(0, 0, 236), 112, UP),
    "round": look(P(36, 298, 217), P(-150, -40, 240), 110, UP),
    "up": look(P(-262, 0, 40), P(-90, 0, 420), 112, -F),
    "above": look(P(40, 0, 640), P(-120, 0, 200), 104, -F),
}
PARTS = {"nucleus": "Peel", "membrane": "Thistimeanet", "cytoplasm": ("Hedgerow", "clumps"), "sky": "Hush"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "RockTripe", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kudu", "Mass", 2), ("Diplodocus", "Space", 2), ("Llama", "Charge", 2), ("Buceros", "Time", 4), ("Styracosaurus", "Charge", 2))]
HIVES = []
