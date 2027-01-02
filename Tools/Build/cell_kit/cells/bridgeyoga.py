"""bridges at an exercise class, holding it
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "bridgeyoga"
SEED = 4782
NAME = "And Hold It, and Breathe"
DESCRIPTION = "Nine bridges are at their keep fit. They are all in a row, touching their toes over nothing at all. And hold it, says the lady, and breathe. The old stone one at the back can only get down as far as its knees. Something went ping in the suspension one."
ORIGIN = {
    "maker": "nine bridges, on a Wednesday",
    "today": "a hall, and a lady with a loud voice",
    "needs": "to touch the other side",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)


def bridge(w, t, hue, hue2, tall, span, kind):
    """its feet on one side and its fingers on the other"""
    m = 17
    pts = []
    for i in range(m + 1):
        a = math.pi * i / m
        y = span * math.cos(a)
        z = tall * math.sin(a) ** 0.72 + 14
        pts.append(at_(t, y, z))
    for i in range(m):
        p, q = pts[i][0], pts[i + 1][0]
        v = W.unit(q - p)
        L = float(np.linalg.norm(q - p))
        f = pts[i][2]
        n = W.unit(np.cross(v, f))
        n = n if n @ pts[i][1] > -0.2 else -n
        c = (p + q) / 2
        for j in range(3 if kind != "stone" else 4):              # the deck
            k = 3 if kind != "stone" else 4
            w.part = "deck"
            w.plate(c + f * 36 * (j - (k - 1) / 2), n, v, (35, 14 if kind != "stone" else 34, L * 0.98), hue if (i + j) % 4 else W.BLUE)
        if kind == "iron":
            for e in (-1, 1):
                w.part = "strut"
                w.plate(c + f * 55 * e + n * 32, f, W.unit(v + n * (1.1 if i % 2 else -1.1)), (9, 9, 50), hue2)
                w.plate(c + f * 55 * e + n * 57, f, v, (11, 11, L * 1.3), hue2)
        elif kind == "stone":
            for e in (-1, 1):
                w.part = "strut"
                w.plate(c + f * 66 * e + n * 30, f, v, (28, 13, L * 1.02), hue2 if i % 2 else W.BLUE)
        else:
            for e in (-1, 1):
                w.part = "strut"
                w.plate(c + f * 53 * e + n * 22, f, v, (8, 8, L), hue2)
                if i % 2 and kind == "rope":
                    w.plate(c + f * 53 * e + n * 64, f, n, (6, 6, 80), W.BLUE)
    for e in (-1, 1):
        c, d, f, s = at_(t, span * e, 0)
        for i in (-1, 1):
            w.part = "shoe"
            if e > 0:
                w.plate(c + f * 31 * i + d * 11 + s * 14, d, s, (30, 18, 58), hue2)
            else:
                for k in range(4):
                    w.plate(c + f * (31 * i + 9 * (k - 1.5)) + d * 8 - s * 12, d, W.unit(-s + f * 0.2 * (k - 1.5)), (8, 12, 34), hue2)
    a = math.pi * 0.70                                            # its head, upside down
    c, d, f, s = at_(t, span * math.cos(a) + 48, tall * math.sin(a) ** 0.72 - 58)
    orb(w, c, d, f, 34, ((hue2,), (hue2, W.BLUE)), "head", 5, 30)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(c + f * 38 + s * 12 * e - d * 7, f, d, (14, 9, 18), W.BLUE if hue2 != W.BLUE else B)
    w.plate(c + f * 38 + d * 17, f, s, (6, 9, 22), B if hue2 != B else C)


ROW = [(-1.16 + 0.33 * i) for i in range(9)]


def lesson(w):
    KIND = ("stone", "iron", "plain", "rope", "iron", "plain", "iron", "rope", "plain")
    for i, t in enumerate(ROW):
        if KIND[i] == "stone":                                    # only as far as its knees
            bridge(w, t, C, B, 330, 236, "stone")
        else:
            bridge(w, t, (A, C, B)[i % 3], (B, A, C)[i % 3], 270 + 16 * (i % 3), 244, KIND[i])
        for j in range(-5, 6):                                    # a mat each
            for k in (-1, 0, 1):
                c, d, f, s = at_(t, 43 * j, 0)
                w.part = "mat"
                w.plate(c + f * 38 * k + d * 3, d, f, (41, 8, 36), (C, B, A)[i % 3] if k else W.BLUE)
    c, d, f, s = at_(ROW[3], 0, 0)                                # something went ping
    for k in range(9):
        a = 1.1 * k
        w.part = "ping"
        w.plate(c + d * (396 + 9 * k) + f * 34 * math.cos(a) + s * (13 * k - 40), W.unit(d * math.cos(a) + f * math.sin(a)), W.unit(s + f * math.cos(a + 1.5)), (7, 7, 30), C)


def lady(w):
    c, d, f, s = at_(ROW[8] + 0.40, 0, 0)
    for h in range(2):
        for i in range(-1, 2):
            for j in range(-1, 2):
                if h == 0 and i == 0 and j == 0:
                    continue
                w.part = "stand"
                w.plate(c + d * (20 + 41 * h) + s * 47 * i + f * 47 * j, d, f, (46, 38, 46), B if (i + j + h) % 2 else W.BLUE)
    w.part = "folk"
    person(w, c + d * 82, d, W.unit(-f), C, A, (2.3, 1.1), 2.1)
    for k in range(6):                                            # all the coats
        for e in (-1, 1):
            c, d, f, s = at_(-1.0 + 0.44 * k, 372 * e, 0)
            for h in range(3):
                w.part = "coat"
                w.plate(c + d * (62 + 32 * h) + f * 9 * h * (k % 2), s, d, (54 - 10 * h, 15, 32), (C, A, B)[(k + h // 3) % 3])
            w.part = "stand"
            w.plate(c + d * 84 + s * 15 * e, s, d, (9, 9, 158), W.BLUE)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -1.5 < t < 2.1 and abs(y) < 440

    def put(k, d, x, z):                                          # where they ought to be
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        if k % 3 == 0:
            for i in range(6):                                    # a queue, at the river
                w.part = "folk"
                if i % 2 == 0:
                    person(w, c + f * 34 * (i // 2 - 1) + s * 12, d, f, (C, A, B)[(i // 2 + k) % 3], W.BLUE, (0.5, 0.9), 1.05)
        elif k % 3 == 1:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 3 % 3], (B, C, A)[k // 3 % 3], 1 + k % 2, 0.95, A)
        else:
            for h in range(3):
                w.part = "tree"
                hoop(w, c + d * (58 + 27 * h), d, f, (24, 33, 21)[h], (6, 8, 6)[h], 27, 12, (A, A, W.BLUE), tilt=0.2 * (h - 1))
            w.plate(c + d * 23, f, d, (12, 12, 44), C)
    spread(w, 178, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if -1.5 < t < 2.1 and abs(y) < 400:
            return ("floor", C if (i // 2 + h) % 3 else W.BLUE, False, 0)
        if abs(math.sin(2.6 * math.atan2(d @ S, d @ F) + 2 * (d @ UP))) < 0.2:
            return ("river", A, False, 0)
        return ("land", (B if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(math.sin(4 * q)) < 0.35 else ((B if lat > 0 else C), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lesson(w)
    lady(w)
    rest(w)
    core(w)
    air.fill(w, "pillow", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="clock")
    land.first(w, "eye", "ping", "shoe", "folk", "head", "mat", "strut", "coat", "stand", "deck", "window", "door", "house", "roof", "tree", "floor", "river", "land", "core", "core")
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
    "whole": look(S * 860 + UP * 830, UP * 420, 106, UP),
    "row": look(at_(1.86, 60, 240)[0], at_(0.9, 0, 150)[0], 106, at_(1.4)[1]),
    "under": look(at_(1.32, 20, 120)[0], at_(0.2, 0, 130)[0], 110, at_(0.8)[1]),
    "lady": look(at_(1.06, -60, 230)[0], at_(1.9, 0, 170)[0], 106, at_(1.5)[1]),
    "ping": look(at_(0.34, 260, 470)[0], at_(-0.2, 0, 250)[0], 106, UP),
    "stone": look(at_(-1.86, 90, 230)[0], at_(-1.1, 0, 170)[0], 106, at_(-1.5)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Itisallintheneck", "cytoplasm": ("Birdsong", "even"), "sky": "Loweryet"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phoenicopterus", "Charge", 4), ("WaterStrider", "Space", 5), ("Gerris", "Mass", 4), ("Salamander", "Time", 4), ("Mudskipper", "Mass", 4))]
HIVES = []
