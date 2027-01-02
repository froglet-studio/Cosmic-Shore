"""two weathers playing chess on a county
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "countychess"
SEED = 4760
NAME = "It Has Taken the Bishop's Garden"
DESCRIPTION = "A warm front and a cold front are playing chess, and they are using a county. The black squares are woods. Nobody who lives there has been told the rules. A castle was moved on Thursday, with a wedding in it, and somebody has just said check about a duck pond."
ORIGIN = {
    "maker": "two fronts, on a wet afternoon",
    "today": "a county, and nobody to have told it the rules",
    "needs": "one of them to say check about a pond",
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


SQ = 0.23


def rise(d):
    return R + 12


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)


def sq(i, j, y=0.0):
    """square i along, square j across"""
    return at_((i - 3.5) * SQ, (j - 3.5) * SQ * R * 0.86, y)


def lathe(w, c, u, f, prof, hue, part="piece"):
    for k in range(len(prof) - 1):
        y = (prof[k][0] + prof[k + 1][0]) / 2
        r = (prof[k][1] + prof[k + 1][1]) / 2
        dy, dr = prof[k + 1][0] - prof[k][0], prof[k + 1][1] - prof[k][1]
        w.part = part
        hoop(w, c + u * y, u, f, max(8, r), max(6, round(math.tau * r / 32)), math.hypot(dy, dr) * 0.93, 13, (hue, hue, W.BLUE) if k % 2 else (hue,), tilt=math.atan2(dr, max(1e-6, dy)))


BASE = ((0, 47), (26, 42), (40, 26), (74, 19), (112, 18))


def piece(w, i, j, kind, hue):
    c, d, f, s = sq(i, j, 4)
    if hue == A:
        f = -f
        s = -s
    if kind == "p":
        lathe(w, c, d, f, ((0, 38), (22, 34), (34, 18), (66, 14)), hue)
        orb(w, c + d * 88, d, f, 25, ((hue,),), "piece", 4, 30)
        return
    lathe(w, c, d, f, BASE, hue)
    w.part = "piece"
    hoop(w, c + d * 122, d, f, 28, 8, 14, 18, (W.BLUE, hue), tilt=0)
    if kind == "r":                                               # with a wedding in it
        lathe(w, c + d * 130, d, f, ((0, 32), (40, 36), (76, 38)), hue)
        for k in range(6):
            a = math.tau * k / 6
            o = f * math.cos(a) + s * math.sin(a)
            w.part = "crown"
            w.plate(c + d * 220 + o * 38, o, d, (22, 13, 26), hue)
        for k, x in enumerate((-13, 13)):
            w.part = "folk"
            person(w, c + d * 204 + s * x, d, f, W.BLUE if k else B, W.BLUE, (0.6, 2.4 if k else 0.6), 0.42)
    elif kind == "n":
        for k, (x, y, a) in enumerate(((0, 18, 1.4), (6, 46, 1.2), (16, 72, 0.7), (38, 84, 0.0), (62, 74, -0.4))):
            v = W.unit(f * math.cos(a) + d * math.sin(a))
            w.part = "piece"
            hoop(w, c + d * (128 + y) + f * x, v, s, 25 - 3 * k, 7, 29, 13, (hue, hue, W.BLUE), tilt=0)
        for e in (-1, 1):
            w.part = "crown"
            w.plate(c + d * 226 + f * 14 + s * 11 * e, s, W.unit(d - f * 0.3), (12, 9, 26), hue)
            w.plate(c + d * 214 + f * 38 + s * 23 * e, s, f, (10, 7, 10), W.BLUE)
    elif kind == "b":
        lathe(w, c + d * 130, d, f, ((0, 20), (26, 33), (56, 29), (84, 12)), hue)
        orb(w, c + d * 226, d, f, 11, ((W.BLUE,),), "crown", 3, 22)
    else:
        lathe(w, c + d * 130, d, f, ((0, 21), (50, 30), (84, 40)), hue)
        for k in range(8):
            a = math.tau * k / 8
            o = f * math.cos(a) + s * math.sin(a)
            w.part = "crown"
            w.plate(c + d * 228 + o * 38, W.unit(o - d * 0.2), d, (18, 11, 30 if k % 2 else 20), W.BLUE if k % 2 else hue)
        if kind == "k":
            w.part = "crown"
            w.plate(c + d * 252, f, d, (15, 14, 66), hue)
            w.plate(c + d * 260 + s * 20, f, s, (15, 13, 22), hue)
            w.plate(c + d * 260 - s * 20, f, s, (15, 13, 22), hue)


def board(w):
    for i, j, k, h in ((0, 0, "r", C), (0, 4, "k", C), (0, 3, "q", C), (2, 2, "n", C), (3, 5, "b", C), (1, 1, "p", C), (1, 4, "p", C), (2, 6, "p", C), (3, 3, "p", C), (1, 7, "p", C),
                       (7, 7, "r", A), (7, 3, "k", A), (5, 1, "q", A), (5, 5, "n", A), (4, 2, "b", A), (6, 6, "p", A), (6, 3, "p", A), (4, 4, "p", A), (5, 0, "p", A), (3, 7, "r", A)):
        piece(w, i, j, k, h)
    used = {(0, 0), (0, 4), (0, 3), (2, 2), (3, 5), (1, 1), (1, 4), (2, 6), (3, 3), (1, 7), (7, 7), (7, 3), (5, 1), (5, 5), (4, 2), (6, 6), (6, 3), (4, 4), (5, 0), (3, 7)}
    for i in range(8):
        for j in range(8):
            if (i, j) in used:
                continue
            if (i + j) % 2:                                       # the black squares are woods
                for k in range(4):
                    c, d, f, s = sq(i + 0.27 * (-1) ** k, j + 0.27 * (-1) ** (k // 2), 2)
                    for h, r in ((0, 19), (1, 12)):
                        w.part = "tree"
                        hoop(w, c + d * (26 + 21 * h), d, f, r, 6 - h, 24, 8, (B, B, W.BLUE), tilt=0.5)
            elif (i, j) == (4, 6):                                # check
                c, d, f, s = sq(i, j, 4)
                for k in range(8):
                    a = math.tau * k / 8
                    w.part = "pond"
                    w.plate(c + (f * math.cos(a) + s * math.sin(a)) * 25 + d * 7, d, W.unit(f * math.cos(a) + s * math.sin(a)), (22, 8, 36), W.BLUE)
            else:
                c, d, f, s = sq(i, j, 2)
                for x in (-1, 1):
                    hs(w, c + s * 24 * x, d, f * x, W.BLUE, C if (i * 3 + j + x) % 4 else B, 1, 0.55, A)
    for i in range(-1, 9):                                        # an edge to it
        for e in (0, 1):
            c, d, f, s = sq(i, -0.72 + 8.44 * e, 12)
            w.part = "edge"
            w.plate(c, d, f, (30, 24, SQ * R * 0.98), W.BLUE if i % 2 else B)
            c, d, f, s = sq(-0.72 + 8.44 * e, i, 12)
            w.plate(c, d, s, (30, 24, SQ * R * 0.86 * 0.98), W.BLUE if i % 2 else B)


def front(w, e, hue):
    """one of the players, leaning on its elbows"""
    c, d, f, s = at_(1.42 * e, 0, 168)
    g = W.unit(-f * e)
    for k, (x, y, r) in enumerate(((0, 0, 118), (-128, -56, 82), (128, -56, 82), (-70, 74, 66), (62, 82, 72))):
        orb(w, c + s * x + d * y - g * (20 if k else 0), d, g, r, ((hue,), (hue, hue, W.BLUE)), "cloud", 0, 44)
    for k in (-1, 1):
        w.part = "eye"
        w.plate(c + g * 124 + s * 38 * k + d * 22, g, d, (30, 13, 36), W.BLUE)
        w.plate(c + g * 134 + s * 38 * k + d * 14, g, d, (13, 9, 15), B)
        w.plate(c + g * 122 + s * 40 * k + d * 58, g, W.unit(s * k + d * (0.5 if e > 0 else -0.5)), (11, 14, 42), B)
        a = c + s * 150 * k - d * 80 + g * 40
        b = at_(1.02 * e, (176 if k > 0 else 236) * k, 26)[0]
        if k > 0:
            b = at_(0.62 * e, 96, 236)[0]
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        n = max(3, round(L / 38))
        for i in range(n):
            w.part = "arm"
            hoop(w, a + v * L * (i + 0.5) / n, v, d if abs(v @ d) < 0.8 else g, 26 - 6 * i / n, 8, L / n * 0.95, 13, (hue, hue, W.BLUE), tilt=0)
        for i in range(4):
            w.part = "hand"
            w.plate(b + v * 14 + s * 14 * (i - 1.5), d, W.unit(v - d * 0.6 * (k > 0)), (12, 13, 36), W.BLUE)
    for i in range(-2, 3):
        w.part = "eye"
        w.plate(c + g * 122 + s * 15 * i - d * (36 + (2.6 * i * i if e > 0 else -2.6 * i * i)), g, W.unit(s), (9, 13, 15), B)


def fronts(w):
    front(w, 1, A)
    front(w, -1, C)
    for k in range(6):                                            # taken
        for e in (-1, 1):
            c, d, f, s = at_(0.95 * e, (250 + 34 * (k % 2)) * (-1) ** (k // 3) - 60 * e, 2)
            c, d, f, s = at_((0.50 + 0.17 * (k % 3)) * e, (330 + 58 * (k // 3)) * e, 4)
            hue = C if e > 0 else A
            lathe(w, c, d, f, ((0, 30), (20, 27), (30, 15), (58, 12)), hue)
            orb(w, c + d * 74, d, f, 20, ((hue,),), "piece", 3, 28)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return abs(t) < 1.85 and abs(y) < 470

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (C, W.BLUE, A)[k // 2 % 3], (B, C, B)[k // 2 % 3], 1 + k % 2, 0.95, B)
        else:
            for h, r in ((0, 28), (1, 21), (2, 13)):
                w.part = "tree"
                hoop(w, c + d * (34 + 26 * h), d, f, r, 7 - h, 28, 9, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
    spread(w, 190, clear, put)
    for i in range(8):                                            # the squares themselves
        for j in range(8):
            for a in (-1, 1):
                for b in (-1, 1):
                    c, d, f, s = sq(i + 0.25 * a, j + 0.25 * b, 0)
                    w.part = "square"
                    w.plate(c, d, f, (SQ * R * 0.43 * 0.98, 13, SQ * R * 0.5 * 0.99), B if (i + j) % 2 else W.BLUE)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(t) < SQ * 4 and abs(y) < SQ * 4 * R * 0.86:
            return None
        return ("land", ((C if d @ F < 0 else A) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (B if (int(8 * lat + 20) + int(12 * (q + 7) / math.pi)) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    board(w)
    fronts(w)
    rest(w)
    core(w)
    air.fill(w, "crown", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "eye", "folk", "crown", "hand", "arm", "pond", "piece", "tree", "edge", "cloud", "window", "door", "house", "roof", "square", "land", "core", "core")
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
    "whole": look(S * 860 + UP * 900 + F * 60, UP * 480, 106, UP),
    "board": look(at_(-0.98, 60, 330)[0], at_(0.35, 0, 60)[0], 106, at_(-0.4)[1]),
    "low": look(at_(-0.60, -42, 70)[0], at_(0.45, 40, 110)[0], 110, at_(0.0)[1]),
    "cold": look(at_(0.35, -150, 330)[0], at_(1.36, 0, 190)[0], 104, at_(0.9)[1]),
    "warm": look(at_(-0.30, 170, 300)[0], at_(-1.36, 0, 190)[0], 104, at_(-0.9)[1]),
    "king": look(at_(-0.52, 200, 250)[0], sq(0, 4, 190)[0], 100, at_(-0.7)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Contours", "cytoplasm": ("Meadow", "layers"), "sky": "Marbling"}
FLORA = [
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "JugVine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "DevilsFingers", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cicada", "Charge", 3), ("Penguin", "Space", 3), ("Grasshopper", "Time", 3), ("FlyingFrog", "Space", 3), ("Spoonbill", "Mass", 3))]
HIVES = []
