"""A king sitting in one side of an enormous pair of scales, and people putting gold in the other side until he goes up.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "andonemoregrape"
SEED = 4399
NAME = "He Has Had a Very Big Breakfast"
DESCRIPTION = "It is his birthday, and whatever he weighs, they give it away. First it is gold, and then they do it again with silk, and then with butter, and rice, and nuts. He has had two breakfasts and he is wearing all of his jewels. Everybody in the yard is a good deal poorer than he is, and they are all looking at the pointer. Somebody has just put a grape on."
ORIGIN = {
    "maker": "a king who had been told that he ought to give more away",
    "today": "a pair of scales as high as the palace",
    "needs": "his birthday, twice a year",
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


ARM, TOPY, TIP = 212.0, 408.0, 0.10                       # and he has just begun to go up


def rise(d):
    return table(d, 390, 1.0)


def pan(w, g):
    """g is -1 for the king"""
    v = W.unit(F * g - UP * TIP * g)
    hook = G(0, TOPY, 0) + v * ARM
    low = hook - UP * 268
    w.part = "pan"
    for h, (r, y, t) in enumerate(((92, 10, -1.0), (70, -1, -0.35), (40, -5, -0.1))):
        hoop(w, low + UP * y, UP, F, r, (20, 14, 8)[h], (22, 30, 34)[h], 7, (C, C, W.BLUE) if h == 0 else (C,), tilt=(0.0, 1.6, 6.0)[h], off=0.5 * (h % 2))
    w.part = "chain"
    for k in range(4):
        q = math.tau * (k + 0.5) / 4
        p = low + (F * math.cos(q) + S * math.sin(q)) * 94 + UP * 20
        for h in range(9):
            a, b = p + (hook - p) * h / 9, p + (hook - p) * (h + 0.8) / 9
            u = W.unit(b - a)
            w.plate((a + b) / 2, W.unit(np.cross(u, S if h % 2 else F)), u, (9, 4, np.linalg.norm(b - a)), C if h % 2 else W.BLUE)
    w.part = "hook"
    hoop(w, hook + UP * 4, S, UP, 13, 8, 11, 6, (C,))
    return low


def scales(w):
    w.part = "post"
    for h in range(10):
        r = 21 if h % 3 else 27
        hoop(w, G(0, 40 + 38 * h, 0), UP, F, r, 9, 36, 8, (B, B, W.BLUE) if h % 3 else (C,), off=0.5 * (h % 2))
    for h in range(3):
        hoop(w, G(0, 7 + 11 * h, 0), UP, F, 66 - 13 * h, 14, 11, 22, (C, B) if h != 1 else (W.BLUE,))
    w.part = "beam"
    v = W.unit(F - UP * TIP)
    n = W.unit(np.cross(S, v))
    for g in (-1, 1):
        for k in range(6):
            p = G(0, TOPY + 24 - 3.2 * k, 0) + v * g * (26 + 34 * k)
            w.plate(p, S, v, (34 - 3.6 * k, 15, 33), C if k % 2 else B)
            w.plate(p - UP * (22 - 2 * k), S, v, (9, 11, 33), W.BLUE)
    w.part = "pointer"                                            # they are all looking at this
    u = W.unit(np.cross(S, v))
    u = u if u @ UP > 0 else -u
    for h in range(3):
        w.plate(G(0, TOPY + 46, 0) + u * 27 * h, S, u, (11 - 3 * h, 7, 26), A)
    for k in range(9):
        q = math.pi * (0.24 + 0.52 * k / 8)
        w.plate(G(0, TOPY + 20, 0) + (F * math.cos(q) + UP * math.sin(q)) * 122, S, F * math.cos(q) + UP * math.sin(q), (6, 5, 17 if k % 4 == 0 else 10), C if k % 4 == 0 else W.BLUE)


def king(w):
    c = pan(w, -1) + UP * 12
    w.part = "cushion"
    for h in range(3):
        hoop(w, c + UP * (7 + 14 * h), UP, F, 50 - 9 * h, 10, 13, 26, (B, A, B)[h:h + 1])
    f = W.unit(S + F * 0.5)
    s = np.cross(UP, f)
    P = lambda a, y, b=0.0: c + f * a + UP * (y + 40) + s * b
    w.part = "king"                                               # two breakfasts
    for h, (y, r) in enumerate(((13, 40), (35, 44), (57, 40), (77, 29))):
        hoop(w, P(0, y), UP, s, r, 12, 22, 9, (A, A, C) if h % 2 else (A, C, A), off=0.5 * (h % 2), flat=0.86, tilt=(-0.2, 0, 0.2, 0.5)[h])
    for g in (-1, 1):
        w.plate(P(36, 7, 26 * g), UP, W.unit(f - s * g * 0.6), (24, 18, 50), W.BLUE)
        u = W.unit(s * g * 0.7 - UP * 0.6 + f * 0.5)
        w.plate(P(6, 70, 34 * g) + u * 24, f, u, (17, 17, 46), A)
    w.part = "head"
    hoop(w, P(3, 104), UP, f, 17, 8, 28, 8, (W.BLUE,))
    w.part = "beard"
    w.plate(P(23, 95), f, UP, (24, 7, 25), B)
    w.part = "turban"
    for h in range(3):
        hoop(w, P(1, 121 + 9 * h), W.unit(UP + f * 0.15), f, 23 - 5 * h, 9, 10, 10, (C, W.BLUE, C), off=0.4 * h)
    w.plate(P(22, 138), f, UP, (9, 6, 30), A)
    w.part = "jewel"
    for h in range(3):
        for k in range(7):
            q = 0.5 * (k - 3)
            w.plate(P(0, 74 - 14 * h) + (f * math.cos(q) + s * math.sin(q)) * (36 + 10 * (h > 0)), f * math.cos(q) + s * math.sin(q), UP, (8, 7, 8), C if (k + h) % 2 else B)
    w.part = "chop"                                               # and this is still going down
    w.plate(P(20, 62, 52), UP, f, (12, 12, 22), C)


def gold(w):
    c = pan(w, 1) + UP * 12
    w.part = "gold"
    n = 0
    for h in range(5):
        r = 74 - 15 * h
        m = max(1, int(math.tau * r / 25))
        for ring in range(2 if h < 3 else 1):
            rr = r - 27 * ring
            for k in range(max(1, int(m * rr / r))):
                n += 1
                q = math.tau * k / max(1, int(m * rr / r)) + h
                v = F * math.cos(q) + S * math.sin(q)
                w.plate(c + UP * (9 + 16 * h) + v * rr, UP, np.cross(UP, v), (17, 13, 22), C if n % 6 else W.BLUE)
    w.part = "stair"                                              # up here with it
    for k in range(10):
        w.plate(G(ARM + 2, 7 + 11.5 * k, 292 - 18.5 * k), UP, F, (17, 6, 58), W.BLUE if k % 2 else B)
    for k in range(5):
        y, z = 10 + 23 * k, 292 - 37 * k
        person(w, G(ARM + 14 * (-1) ** k, y, z), UP, -S, (A, B)[k % 2], (W.BLUE, C)[k % 2], (1.5, 1.5) if k < 4 else (1.9, 0.4), 0.66)
        w.part = "tray"
        w.plate(G(ARM + 14 * (-1) ** k, y + 47, z - 25), UP, F, (22, 5, 34), W.BLUE)
        w.plate(G(ARM + 14 * (-1) ** k, y + 56, z - 25), UP, F, (13, 12, 22), C if k < 4 else A)
        w.part = "stair"
    w.part = "grape"
    hoop(w, c + UP * 98, UP, F, 9, 7, 15, 9, (A,))


def yard(w):
    n = 22
    for k in range(n):
        q = math.tau * (k + 0.5) / n
        v = F * math.cos(q) + S * math.sin(q)
        t = np.cross(UP, v)
        for h in range(2):
            y = 112 * h
            w.part = "pillar"
            for m in range(3):
                w.plate(G(0, 18 + 27 * m + y, 0) + v * 372 + t * 50, v, UP, (17, 17, 26), W.BLUE if m != 1 else C)
            w.part = "arch"
            for g in (-1, 1):
                w.plate(G(0, 92 + y, 0) + v * 372 + t * 25 * g, v, W.unit(t * g * -0.9 + UP), (13, 13, 47), B)
            w.part = "floor"
            w.plate(G(0, 109 + y, 0) + v * 372, UP, t, (42, 7, 100), B if (k + h) % 2 else W.BLUE)
            if k % 2 == h:                                        # upstairs, behind a screen
                person(w, G(0, 4 + y, 0) + v * 372, UP, -v, (A, C)[k % 4 > 1], B, (0.4, 2.0), 0.66)
        if k % 4 == 1:
            w.part = "dome"
            for h in range(3):
                e = 0.2 + 0.5 * h
                hoop(w, G(0, 230 + 34 * math.sin(e), 0) + v * 372, UP, v, 34 * math.cos(e), 9, 19, 6, (A, W.BLUE) if h == 1 else (A,), tilt=math.tan(e) * 0.8, off=0.5 * (h % 2))
            w.plate(G(0, 278, 0) + v * 372, v, UP, (6, 6, 27), C)


def waiting(w):
    # and then they are going to do it all over again, with these
    for j, (q, hue) in enumerate(((0.9, B), (1.5, W.BLUE), (2.2, A), (3.6, W.BLUE), (4.3, C), (5.4, B))):
        c = G(268 * math.cos(q), 4, 268 * math.sin(q))
        w.part = "heap"
        for h in range(3):
            m = (7, 4, 1)[h]
            for k in range(m):
                a = math.tau * k / m + h
                v = F * math.cos(a) + S * math.sin(a)
                o = c + UP * (13 + 23 * h) + v * (32, 17, 0)[h]
                if j % 3 == 0:                                    # silk
                    hoop(w, o, np.cross(UP, v), UP, 11, 6, 33, 5, (hue, hue, C))
                else:
                    w.plate(o, UP, np.cross(UP, v), (25, 21, 25), hue if (k + h) % 3 else W.BLUE)
    for k in range(26):
        q = 2.399963 * k
        r = 150 + 6.2 * k
        x, z = r * math.cos(q), r * math.sin(q)
        if abs(x - ARM) < 46 and z > 60:
            continue
        person(w, G(x, 4, z), UP, W.unit(G(-60, 0, 0) - G(x, 0, z)), (A, B, C, W.BLUE)[k % 4], (W.BLUE, C, B)[k % 3], ((0.4, 2.4), (1.5, 1.5), (0.4, 0.4))[k % 3], 0.62)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.47

    def put(k, d, x, z):
        f = turned(d, UP)
        if k % 5 == 3:
            w.part = "bush"
            c = d * (rise(d) + 2)
            for h in range(3):
                hoop(w, c + d * (52 + 20 * h), d, f, (24, 30, 16)[h], 8, 22, 7, (A,), tilt=(-0.4, 0.1, 0.8)[h], off=0.5 * (h % 2))
            stick(w, c, c + d * 44, 10, 10, C)
            return
        home(w, d, f, (W.BLUE, C, B)[k % 3], (B, W.BLUE, C)[k % 3], 0.95, 1 + k % 3, A)
    spread(w, 150, clear, put)


def country(w):
    def paint(d, i, h):
        if d @ UP > 0.47:
            return ("land", A if (i + h) % 3 else W.BLUE, False, 0)
        if d @ F > 0:
            return ("land", C, (i + h) % 2 == 0, 0)
        return ("land", B if d @ S > 0 else A, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    king(w)
    gold(w)
    scales(w)
    yard(w)
    waiting(w)
    town(w)
    country(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    king(w)
    gold(w)
    scales(w)
    yard(w)
    waiting(w)
    town(w)
    country(w)
    core(w)
    air.fill(w, "parcel", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "hat", "arm", "man", "jewel", "chop", "beard", "turban", "head", "king", "cushion", "grape", "gold", "tray", "pointer", "hook", "chain", "pan", "beam", "post", "stair", "heap", "dome", "pillar", "arch", "floor", "bush", "window", "roof", "house", "land", "core", "core")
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
    "whole": look(F * 420 + S * 1000 + UP * 1020, UP * 620, 104, UP),
    "king": look(G(-120, 230, 210), G(-212, 220, 0), 104, UP),
    "gold": look(G(110, 250, 190), G(212, 170, 0), 104, UP),
    "both": look(G(-20, 120, 330), G(0, 250, 0), 104, UP),
    "above": look(G(-160, 470, -190), G(40, 200, 20), 104, UP),
    "far": look(-F * 860 - S * 700 + UP * 760, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Wicker", "cytoplasm": ("Petal", "clumps"), "sky": "Mostofhim"}
FLORA = [
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macrotermes", "Charge", 4), ("Panda", "Space", 2), ("Helix", "Time", 4), ("Babirusa", "Mass", 4), ("Raphus", "Mass", 4))]
HIVES = []
