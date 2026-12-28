"""The weather's Monday morning, when it all gets sent out from one yard.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "weatherqueue"
SEED = 4703
NAME = "Who Is Doing Wales"
DESCRIPTION = "There is a board with it all on. The drizzle has put its hand up for everywhere. Four gales are being told not to go through the gate together. A frost has overslept. The sunny spell is quite new, and has been given a flask and one field. A thunderstorm wants to know if anybody is having a wedding. There is a very small one that only does buses. Fly in over the gate, down the yard between the lines of them, past the board, and out with the drizzle."
ORIGIN = {
    "maker": "one woman with a list, at ten to seven",
    "today": "a yard with walls, and all of the weather",
    "needs": "Wales to be done by somebody",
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
    return table(d, 452, 0.5)


def cloud(w, c, u, f, k, hue, low, part, seed):
    """each of them has made an effort"""
    s = np.cross(u, f)
    for i, (x, z, y, r) in enumerate(((-30, 0, 0, 27), (4, -14, 13, 34), (10, 18, 6, 29), (40, 2, -2, 25))):
        o = c + (f * x + s * z + u * y) * k
        w.part = part
        for la in (-0.55, 0.2, 0.9):
            n = max(5, round(math.tau * r * math.cos(la) / 21))
            for j in range(n):
                a = math.tau * (j + 0.3 * i + seed) / n
                v = (f * math.cos(a) + s * math.sin(a)) * math.cos(la) + u * math.sin(la)
                w.plate(o + v * r * k, W.unit(v), turned(W.unit(v), u), (math.tau * r * math.cos(la) / n * 0.9 * k, 8 * k, 21 * k), low if la < 0 else hue)
    w.part = "eye"
    for e in (-1, 1):
        w.plate(c + (f * 66 + s * 9 * e + u * 4) * k, f, u, (6 * k, 5 * k, 9 * k), W.BLUE if hue != W.BLUE else C)


def lines(w):
    n = 0
    for z in (-262, -164, 164, 262):
        for i in range(6):
            x = -270 + 108 * i
            n += 1
            kind = n % 6
            c = G(x, 0, z)
            f = F
            if kind in (0, 1):                                    # the drizzle has put its hand up for everywhere
                cloud(w, c + UP * 104, UP, f, 0.92, W.BLUE, B, "drizzle", n)
                w.part = "rain"
                for k in range(8):
                    w.plate(c + F * (20 * (k % 4) - 34) + S * (24 * (k // 4) - 12) + UP * (50 - 16 * (k % 3)), F, UP, (5, 5, 19), A)
                w.part = "arm"
                for k in range(3):
                    w.plate(c + S * 30 + UP * (156 + 21 * k), F, UP, (9, 9, 20), B)
            elif kind == 2:                                       # they do not know what they are doing here
                w.part = "gale"
                for k in range(26):
                    q = k / 26
                    a = 15 * q
                    r = 14 + 52 * q
                    o = F * math.cos(a) + S * math.sin(a)
                    w.plate(c + UP * (12 + 176 * q) + o * r + F * 22 * math.sin(4 * q), W.unit(o - UP * 0.3), W.unit(np.cross(UP, o)), (15, 8, 15 * r / 26 * 1.0 + 3), A)
                w.part = "eye"
                for e in (-1, 1):
                    w.plate(c + UP * 146 + F * 84 + S * 14 * e, F, UP, (9, 6, 12), C)
            elif kind == 3:                                       # wants to know if anybody is having a wedding
                cloud(w, c + UP * 142, UP, f, 1.12, B, B, "thunder", n)
                w.part = "bolt"
                p = c + UP * 104
                for k in range(4):
                    v = W.unit(-UP + F * 0.8 * (-1) ** k)
                    w.plate(p + v * 14, S, v, (13, 7, 27), C)
                    p = p + v * 28
            elif kind == 4:                                       # quite new, and has a flask
                w.part = "sunny"
                for la in (-1.0, -0.5, 0.0, 0.5, 1.0):
                    m = max(5, round(math.tau * 40 * math.cos(la) / 21))
                    for j in range(m):
                        a = math.tau * j / m
                        v = (F * math.cos(a) + S * math.sin(a)) * math.cos(la) + UP * math.sin(la)
                        w.plate(c + UP * 92 + v * 40, v, turned(v, UP), (math.tau * 40 * math.cos(la) / m * 0.9, 9, 19), C)
                w.part = "ray"
                for j in range(9):
                    a = math.tau * j / 9
                    v = S * math.cos(a) + UP * math.sin(a)
                    w.plate(c + UP * 92 + v * 70, F, v, (11, 7, 30), C if j % 2 else W.BLUE)
                w.part = "eye"
                for e in (-1, 1):
                    w.plate(c + UP * 96 + F * 49 + S * 12 * e, F, UP, (8, 6, 11), W.BLUE)
                w.part = "flask"
                w.plate(c + S * 50 + UP * 17, F, UP, (14, 14, 32), B)
            else:                                                 # a frost has overslept
                w.part = "frost"
                for h in range(3):
                    for j in range(6):
                        a = math.pi * j / 3
                        v = S * math.cos(a) + UP * math.sin(a)
                        q = W.unit(np.cross(F, v))
                        if h == 0:
                            for g in range(3):
                                w.plate(c + UP * 88 + v * (18 + 26 * g), F, v, (9, 8, 25), W.BLUE if g < 2 else A)
                        else:
                            for e in (-1, 1):
                                b = W.unit(v + q * 0.9 * e)
                                w.plate(c + UP * 88 + v * (30 + 22 * (h - 1)) + b * 16, F, b, (6, 7, 21), A)


def yard(w):
    """who is doing Wales"""
    for z in (-1, 1):
        for i in range(16):
            x = -345 + 46 * i
            for h in range(3):
                w.part = "wall"
                w.plate(G(x, 17 + 34 * h, 338 * z), S, F, (32, 19, 43), B if (i + h) % 4 else W.BLUE)
    for i in range(15):
        z = 46 * (i - 7)
        for h in range(3):
            w.part = "wall"
            if abs(z) > 60:
                w.plate(G(384, 17 + 34 * h, z), F, S, (32, 19, 43), B if (i + h) % 4 else W.BLUE)
    for e in (-1, 1):                                             # not through the gate together
        for h in range(6):
            w.part = "post"
            w.plate(G(384, 18 + 36 * h, 72 * e), F, UP, (34, 34, 34), C)
        for k in range(4):
            v = W.unit(S * -e + F * 1.5)
            w.part = "gate"
            w.plate(G(406, 62, 66 * e) + v * (14 + 26 * k), W.unit(np.cross(v, UP)), UP, (21, 8, 100), W.BLUE)
    for i in range(5):
        w.part = "sign"
        w.plate(G(384, 236, 34 * (i - 2)), F, S, (38, 14, 32), C if i % 2 else W.BLUE)
    for i in range(-4, 5):                                        # a board with it all on
        for h in range(5):
            w.part = "board"
            w.plate(G(-372, 90 + 40 * h, 40 * i), F, S, (37, 13, 37), W.BLUE if i in (-1,) else B)
            if h < 4 and i not in (-1,):
                w.part = "chalk"
                w.plate(G(-358, 90 + 40 * h, 40 * i), F, S, (9, 7, 14 + 13 * ((i * 3 + h) % 2)), (C, A, W.BLUE, C)[(i + 2 * h) % 4])
    w.part = "board"
    for e in (-1, 1):
        for h in range(2):
            w.plate(G(-374, 18 + 34 * h, 140 * e), F, UP, (17, 17, 32), C)
    w.part = "woman"
    person(w, G(-292, 0, 30), UP, F, C, A, (0.5, 2.6), 1.15)
    w.part = "list"
    w.plate(G(-254, 82, 8), W.unit(F * -0.6 + UP), F, (30, 5, 46), W.BLUE)
    cloud(w, G(-190, 44, -40), UP, W.unit(-F + S * 0.3), 0.42, A, B, "smallone", 3)     # this one only does buses
    for k in range(7):                                            # the ones who have already gone
        t = 1.02 + 0.2 * k
        p, d, f, s = at_(t, 60 * math.sin(2 * k), 0)
        cloud(w, d * (rise(d) + 120 + 22 * (k % 3)), d, f, 0.95, (W.BLUE, A, B)[k % 3], B, "gone", k)
        w.part = "rain"
        for g in range(6):
            w.plate(d * (rise(d) + 66 - 14 * (g % 3)) + f * (17 * g - 42) + s * 14 * (-1) ** g, f, d, (5, 5, 19), A)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return d @ UP > 0.68 or abs(z) < 90 and 0 < t < 2.5

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (C, W.BLUE, A)[k // 2 % 3], (B, C, C)[k // 2 % 3], 1 + k % 3 // 2, 0.95)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE) if k % 4 else (C, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 170, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if d @ UP > 0.72:
            return ("cobble", W.BLUE if (i + h) % 3 else C, False, 0)
        if abs(z) < 72 and 0 < t < 2.6:
            return ("road", W.BLUE, False, 0)
        return ("land", (B, C, W.BLUE, A)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, B, C)[int((q + math.pi) * 3) % 3], 0) if math.sin(5 * lat) > 0 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    yard(w)
    lines(w)
    rest(w)
    core(w)
    air.fill(w, "cloud", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, 26, 6, second="drop")
    land.first(w, "eye", "flask", "ray", "bolt", "rain", "arm", "list", "woman", "chalk", "board", "smallone", "sunny", "frost", "gale", "thunder", "drizzle", "gate", "sign", "post", "wall", "gone", "window", "door", "house", "roof", "tree", "road", "cobble", "land", "core", "core")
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
    "whole": look(F * 700 + UP * 980 + S * 420, UP * 480, 104, UP),
    "yard": look(G(330, 130, 0), G(-330, 110, 0), 106, UP),
    "gate": look(G(560, 60, -60), G(330, 120, 0), 106, UP),
    "line": look(G(-330, 90, -213), G(200, 90, -205), 106, UP),
    "board": look(G(-90, 90, 40), G(-372, 150, 0), 104, UP),
    "out": look(at_(0.95, 150, 300)[0], at_(1.75, 0, 130)[0], 106, at_(1.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Contours", "cytoplasm": ("Puddle", "layers"), "sky": "Lattice"}
FLORA = [
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Coneflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MoleCricket", "Time", 4), ("Ceratotherium", "Mass", 2), ("OrchidMantis", "Space", 4), ("Ichneumon", "Charge", 4), ("Alucita", "Mass", 4))]
HIVES = []
