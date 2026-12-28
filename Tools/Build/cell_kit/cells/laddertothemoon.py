"""The moon has a window cleaner, a postman and a milkman, and this is the ladder they use.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "laddertothemoon"
SEED = 4666
NAME = "Mind My Step, I Have Just Done It"
DESCRIPTION = "It leans on the edge. It is two hundred and thirty-eight thousand miles and they pass on it. Somebody has put a chair about half way. The bottom is held by a boy who was only asked to do it for a minute. There is a dog who can go up and not down. It has to be moved along every night. A woman sells tea at the cloud. The rungs are worn on one side. When the moon is new they feel about with one foot. Fly up between the rungs, past the chair and the tea, and round the back of the moon where the milk is left."
ORIGIN = {
    "maker": "a boy, who was only asked to hold it for a minute",
    "today": "one ladder, and it reaches",
    "needs": "somebody else to hold it",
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


FOOT = S * 612 - UP * 40
MOON = UP * 972 - S * 40
TIPR = 150.0
HEAD = MOON + W.unit(S * 0.93 + UP * 0.36) * 156


def rise(d):
    """they stood it on the hill, to save some"""
    a = math.acos(max(-1.0, min(1.0, d @ W.unit(FOOT))))
    return R + 9 + 128 * smooth(0.42, 0.2, a) + 6 * math.sin(6 * (d @ X)) * math.cos(6 * (d @ Z))


V = W.unit(HEAD - FOOT)
N = W.unit(np.cross(V, F))                                        # which is the front of it
N = N if N @ S > 0 else -N
LONG = float(np.linalg.norm(HEAD - FOOT))


def rung(x):
    return FOOT + V * x


def ladder(w):
    n = int(LONG / 30)
    for i in range(n):
        x = LONG * (i + 0.5) / n
        w.part = "rail"
        for e in (-1, 1):
            w.plate(rung(x) + F * 62 * e, F, V, (19, 14, LONG / n * 0.97), C if i % 5 else W.BLUE)
        w.part = "rung"                                           # worn on the one side
        w.plate(rung(x), N, F, (11, 10, 106), W.BLUE if i % 2 else C)
    w.part = "rope"
    for e in (-1, 1):                                             # it has to be moved along every night
        for h in range(3):
            w.plate(rung(LONG * 0.985) + F * (62 + 9 * e) - N * (12 + 15 * h), F, N, (9, 9, 14), A)


def climbers(w):
    who = ((60, 1), (170, -1), (262, 1), (420, 1), (520, -1), (640, 1), (740, -1), (860, 1), (925, -1))
    for i, (x, e) in enumerate(who):
        p = rung(x) + N * 21 + F * 24 * e
        w.part = "man"
        person(w, p, W.unit(V + N * 0.08), -N, (A, C, B)[i % 3], (C, B, W.BLUE)[i % 3], (2.4, 1.9), 0.78)
        w.part = "bag"
        q = p + V * 54 + N * 28
        if i % 3 == 0:                                            # milk
            w.plate(q, N, F, (24, 20, 36), W.BLUE)
            for h in range(3):
                w.plate(q + F * (12 * h - 12) + V * 18, N, V, (8, 8, 16), C)
        elif i % 3 == 1:                                          # letters
            w.plate(q, N, F, (32, 15, 38), C)
            w.plate(q + V * 18, N, F, (10, 6, 27), W.BLUE)
        else:                                                     # and a cloth
            hoop(w, q, V, F, 13, 7, 20, 6, (W.BLUE, A))
            w.plate(q + V * 24 + F * 17, N, V, (5, 5, 46), C)
    w.part = "chair"                                              # somebody has put this about half way
    c = rung(480) + N * 52
    w.plate(c, UP, F, (44, 7, 44), B)
    w.plate(c + UP * 26 + S * 20, S, UP, (44, 7, 48), B)
    for a in (-1, 1):
        for b in (-1, 1):
            w.plate(c - UP * 21 + F * 17 * a + S * 17 * b, F, UP, (6, 6, 34), W.BLUE)
    w.part = "man"
    person(w, c + UP * 5, UP, S, A, C, (0.9, 0.9), 0.72)
    w.part = "dog"                                                # who can go up, and not down
    p = rung(350) + N * 27
    w.plate(p, N, V, (25, 21, 44), C)
    w.plate(p + V * 31 + N * 9, N, V, (19, 18, 21), W.BLUE)
    for e in (-1, 1):
        for h in (-1, 1):
            w.plate(p + F * 17 * e + V * 17 * h, N, F, (8, 8, 17), C)
        w.plate(p + V * 42 + F * 10 * e + N * 9, N, V, (6, 6, 13), B)
    w.part = "boy"
    d = W.unit(FOOT + S * 40 - UP * 62)
    g = turned(d, UP)
    for e in (-1, 1):
        d2 = W.unit(FOOT + S * 40 + F * 98 * e)
        if e > 0:
            person(w, d2 * (rise(d2) + 4), d2, turned(d2, -F), A, B, (1.6, 1.6), 0.9)


def tea(w):
    """she is there till ten"""
    c = rung(585) + S * 150 + F * 10
    w.part = "cloud"
    for i in range(13):
        a = 2.4 * i
        q = c - UP * (31 + 9 * math.sin(2 * i)) + (S * math.cos(a) + F * math.sin(a)) * 31 * math.sqrt(i)
        hoop(w, q, UP, S, 30, 8, 28, 22, (W.BLUE, W.BLUE, A), tilt=0.4 * (-1) ** i)
    w.part = "stall"
    for h in range(2):
        w.plate(c + UP * (8 + 25 * h), S, F, (23, 40, 92), C if h else B)
    w.plate(c + UP * 47, UP, F, (56, 7, 104), W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 82 + F * 46 * e, S, UP, (7, 7, 62), C)
    for i in range(5):
        w.plate(c + UP * 122 + F * (22 * i - 44), W.unit(UP - S * 0.4), S, (21, 7, 72), B if i % 2 else C)
    hoop(w, c + UP * 66 + F * 26, UP, S, 13, 7, 24, 6, (C,), tilt=0.3)
    for i in range(3):
        w.plate(c + UP * 57 - F * 14 * i, UP, S, (10, 11, 10), A)
    w.part = "man"
    person(w, c + S * 42 - UP * 6, UP, -S, W.BLUE, C, (1.2, 1.2), 0.85)


def moon(w):
    m = 13
    for h in range(m):
        lat = math.pi * ((h + 0.5) / m - 0.5)
        r = TIPR * math.cos(lat)
        k = max(6, int(math.tau * r / 34))
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k
            o = W.unit((F * math.cos(a) + S * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))
            w.part = "moon_"
            w.plate(MOON + o * TIPR, o, np.cross(UP, o), (math.pi * TIPR / m * 0.96, 9, math.tau * r / k * 0.96), C if (i * 3 + h * 5) % 7 else W.BLUE)
    w.part = "pane"                                               # and they do all of these
    for i in range(14):
        a, y = 2.4 * i, 0.8 - 1.5 * i / 14
        o = (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - y * y) + UP * y
        w.plate(MOON + o * (TIPR + 8), o, W.unit(UP - o * (o @ UP)), (28, 7, 34), A)
        w.plate(MOON + o * (TIPR + 14), o, W.unit(UP - o * (o @ UP)), (6, 6, 36), W.BLUE)
    o = W.unit(-S * 0.9 + UP * 0.1)                               # it is left round the back
    u = W.unit(UP - o * (o @ UP))
    w.part = "step"
    w.plate(MOON + o * (TIPR + 9) + u * 8, o, u, (44, 9, 70), B)
    w.plate(MOON + o * (TIPR + 25) - u * 34, u, F, (36, 9, 74), W.BLUE)
    for i in range(4):
        w.plate(MOON + o * (TIPR + 27) - u * 18 + F * (13 * i - 20), o, u, (9, 9, 22), W.BLUE if i % 2 else A)


def rest(w):
    def clear(d, x, z):
        return d @ W.unit(FOOT) > 0.95

    def put(k, d, x, z):
        f = turned(d, W.unit(FOOT))
        c = d * rise(d)
        if k % 3 < 2 and d @ (UP + S) > -0.35:                    # they leave a light on
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k % 3 if k % 2 else 2], (B, C, B)[k % 3], 1 + k % 2, 0.95)
        elif k % 7 == 0:
            w.part = "man"
            person(w, c + d * 3, d, f, (C, B)[k % 2], A, (0.4, 2.8), 0.9)
        else:
            w.part = "tree"
            for h, r in ((0, 26), (1, 20), (2, 12)):
                hoop(w, c + d * (32 + 24 * h), d, f, r, 7, 27, 8, (A, A, W.BLUE), tilt=0.6)
            w.plate(c + d * 12, f, d, (10, 10, 22), C)
    spread(w, 170, clear, put)
    w.part = "cloud"                                              # and it goes up through these
    for k in range(9):
        a = 0.7 * k + 0.6
        c = (UP * math.cos(0.5 + 0.13 * k) + (F * math.cos(a) + S * math.sin(a)) * math.sin(0.5 + 0.13 * k)) * (690 + 30 * (k % 3))
        d = W.unit(c)
        f = turned(d, F + S * 0.1)
        if np.linalg.norm(np.cross(c - FOOT, V)) < 170:
            continue
        for i in range(6):
            q = c + f * (30 * i - 75) + np.cross(d, f) * 14 * (-1) ** i
            hoop(w, q, d, f, 24 + 5 * (i % 3), 8, 25, 19, (W.BLUE, W.BLUE, A), tilt=0.4 * (-1) ** i)

    def paint(d, i, h):
        if rise(d) > R + 40:
            return ("land", A if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (B, C, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if int(q * 12 / math.tau) % 6 == 0 else ((B if int((lat + 2) * 6) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    climbers(w)
    tea(w)
    ladder(w)
    moon(w)
    rest(w)
    core(w)
    air.fill(w, "ladder", "steps", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="bucket")
    land.first(w, "man", "dog", "bag", "boy", "chair", "rope", "rung", "rail", "stall", "pane", "step", "moon_", "window", "door", "house", "roof", "cloud", "tree", "land", "core", "core")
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
    "whole": look(F * 880 + S * 620 + UP * 420, S * 180 + UP * 380, 104, UP),
    "up": look(rung(20) + N * 150 + F * 40, rung(620) + N * 30, 106, UP),
    "chair": look(rung(400) + N * 240 + F * 190, rung(530) + N * 50, 100, UP),
    "tea": look(rung(640) + S * 390 - F * 170, rung(590) + S * 120, 100, UP),
    "moon": look(rung(800) + N * 210 - F * 130, MOON, 104, UP),
    "milk": look(MOON - S * 420 + UP * 60 + F * 120, MOON, 90, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Setittofour", "cytoplasm": ("Midnight", "streams"), "sky": "Thelastoneup"}
FLORA = [
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SeaAngel", "Mass", 4), ("VampireSquid", "Space", 4), ("Vipera", "Time", 4), ("Deinopis", "Charge", 4), ("Acherontia", "Time", 4))]
HIVES = []
