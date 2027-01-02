"""The place where hills leave their boots before they go in.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cloudshoes"
SEED = 4720
NAME = "Not on My Clean Floor"
DESCRIPTION = "It is a porch about nine miles long. There is mud on everything up to the knee and it is somebody's farm. They are in pairs, except for the one that has been a volcano. A scarf has been hung up with a village still knitting it. You can hear them all through the door having their tea. There is one that is far too small and has got its name in. A river has been left to run off into a saucer. Somebody has gone home in the wrong ones and there is a valley now where there was not. Fly along the row, down into the tall one, up over the pegs, and round by the door."
ORIGIN = {
    "maker": "somebody who has just done the floor",
    "today": "a porch, about nine miles long",
    "needs": "everybody's boots",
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
    return table(d, 454, 0.38)


def boot(w, c, f, k, hue, mud, tall=5, name="boot"):
    """mud on everything, up to the knee"""
    s = np.cross(UP, f)
    r = 40 * k
    n = max(8, round(math.tau * r / 25))
    for h in range(tall):
        w.part = name
        hoop(w, c + UP * (30 + 27 * h) * k, UP, f, r * (1 + 0.05 * abs(h - 2)), n, 27 * k, 11, (mud, mud, W.BLUE) if h < 2 else ((hue,) if h < tall - 1 else (W.BLUE,)), tilt=0.02)
    for i in range(4):                                            # the toe
        q = i / 3
        m = max(5, 7)
        for j in range(m):
            a = math.pi * (j + 0.5) / m
            o = s * math.cos(a) + UP * math.sin(a)
            g = (34 - 9 * q * q) * k
            w.plate(c + f * (45 + 24 * i) * k + UP * 9 * k + o * g * (1.0 - 0.18 * q), W.unit(o + f * 0.5 * q), f, (math.pi * g / m * 0.95, 10, 23 * k), mud if i > 1 else hue)
    w.part = "sole"
    for i in range(5):
        w.plate(c + f * (30 * i - 26) * k + UP * 5 * k, UP, f, (74 * k * (1 - 0.06 * i), 12, 28 * k), B if hue != B else A)
    w.part = "lace"
    for h in range(tall - 1):
        w.plate(c + f * (r + 9) + UP * (46 + 27 * h) * k, f, W.unit(s + UP * 0.4 * (-1) ** h), (7, 6, 32 * k), W.BLUE)


def row(w):
    kinds = [(-306, 1.0, C, B, 5), (-150, 1.25, A, C, 6), (18, 0.92, B, C, 4), (166, 1.1, C, A, 5), (302, 0.95, A, B, 5)]
    for n, (z, k, hue, mud, tall) in enumerate(kinds):
        for g in (-1, 1):
            if n == 2 and g > 0:
                continue
            a = 0.16 * g + (0.5 if n == 3 and g > 0 else 0)
            f = W.unit(F * math.cos(a) + S * math.sin(a))
            boot(w, G(-40 + 20 * math.sin(3 * n + g), 0, z + 48 * g * k), f, k, hue, mud, tall)
    c = G(-40, 0, 66)                                             # the one that has been a volcano
    w.part = "smoke"
    for i in range(6):
        hoop(w, G(-20, 152 + 25 * i, -26 + 9 * i), UP, F, 15 + 5 * i, 7, 14, 9, (W.BLUE,), tilt=0.1)
    for g in (-1, 1):                                             # that is far too small
        boot(w, G(150, 0, 34 + 26 * g), F, 0.36, B, C, 4, "small")
    for k in range(12):                                           # and it is somebody's farm
        x, z = 92 + 19 * (k % 3), -270 + 48 * k
        w.part = "farm"
        if k % 4 == 0:
            hs(w, G(x + 30, 0, z), UP, -F, C, A, 1, 0.62)
        elif k % 4 == 2:
            for i in range(3):
                w.plate(G(x + 26 * i, 8, z), UP, F, (26, 14, 23), B)
        else:
            q = G(x, 0, z)
            w.plate(q + UP * 18, UP, F, (17, 17, 29), W.BLUE)
            w.plate(q + UP * 26 + F * 19, F, UP, (11, 11, 12), C)
            for e in (-1, 1):
                w.plate(q + UP * 5 + S * 6 * e, F, UP, (4, 4, 10), C)


def porch(w):
    for i in range(-9, 10):                                       # over the pegs
        z = 46 * i
        door = 5 <= i <= 8
        for h in range(9):
            if door and h < 8:
                continue
            w.part = "wall"
            w.plate(G(-236, 24 + 47 * h, z), F, S, (45, 14, 44), A if (i + h) % 5 else W.BLUE)
        for g in range(4):
            w.part = "eaves"
            w.plate(G(-206 + 94 * g, 452 - 30 * g, z), W.unit(UP + F * 0.32), W.unit(F - UP * 0.32), (44, 13, 92), B if (i + g) % 4 else W.BLUE)
        if i % 3 == 0:
            for h in range(8):
                w.part = "post"
                w.plate(G(134, 22 + 43 * h, z), F, UP, (22, 22, 41), W.BLUE if h % 2 else C)
        if not door:
            w.part = "peg"
            w.plate(G(-222, 292, z), W.unit(UP - F * 0.3), F, (11, 11, 26), C)
    w.part = "great_door"                                              # having their tea
    for i in range(5, 9):
        for h in range(8):
            glass = h > 3 and i in (6, 7)
            w.plate(G(-240, 24 + 47 * h, 46 * i), F, UP, (43, 11, 45), C if glass else B)
    w.plate(G(-226, 190, 46 * 8), F, UP, (17, 17, 17), W.BLUE)
    for k, z in enumerate((-276, -138, 46)):                      # a coat, and it is a wood
        w.part = "coat"
        for h in range(6):
            for i in range(3):
                w.plate(G(-198 + 8 * abs(i - 1) * -1, 272 - 33 * h, z + (24 + 3.5 * h) * (i - 1)), W.unit(F + S * 0.4 * (i - 1)), UP, (25 + 3 * h, 13, 32), (C, B, A)[k] if (h + i) % 4 else W.BLUE)
        for e in (-1, 1):
            for h in range(4):
                w.plate(G(-190, 252 - 29 * h, z + (48 + 4 * h) * e), F, W.unit(UP - S * 0.2 * e), (22, 19, 28), (C, B, A)[k])
    w.part = "scarf"                                              # with a village still knitting it
    for i in range(30):
        q = i / 29
        x = -186 + 62 * q
        y = 292 - 250 * smooth(0, 0.7, q) - 24 * q
        w.plate(G(x + 150 * smooth(0.6, 1, q), y, 134 + 7 * math.sin(9 * q)), W.unit(F * (1 - 0.8 * smooth(0.6, 1, q)) + UP * smooth(0.5, 0.95, q) * 1.6), W.unit(UP * -(1 - smooth(0.6, 1, q)) + F * smooth(0.5, 1, q) + F * 0.1), (46, 9, 14), (C, A, B, W.BLUE)[(i // 2) % 4])
    for i in range(3):
        w.part = "folk"
        person(w, G(44, 0, 96 + 34 * i), UP, W.unit(-F), (B, C, A)[i], W.BLUE, (1.2, 1.2), 0.62)
    c = G(230, 4, -210)                                           # to run off, into a saucer
    w.part = "saucer"
    for r, h in ((22, 2), (48, 5), (76, 13), (102, 25)):
        hoop(w, c + UP * h, UP, F, r, max(6, round(math.tau * r / 36)), 11, 26, (W.BLUE,) if r != 102 else (B,), tilt=0)
    w.part = "river"
    for i in range(22):
        a = 0.62 * i
        r = 74 - 2.9 * i
        w.plate(c + UP * (24 - 0.3 * i) + (F * math.cos(a) + S * math.sin(a)) * r, UP, W.unit(-F * math.sin(a) + S * math.cos(a)), (21, 9, max(14, 0.62 * r * 0.9)), A)
    w.part = "brolly"
    for z, hue in ((-372, A), (-398, B)):
        v = W.unit(UP - F * 0.2)
        for i in range(5):
            w.plate(G(-160, 0, z) + v * (22 + 34 * i), S, v, (24 - 3 * i if i else 9, 24 - 3 * i if i else 9, 33), hue)
        hoop(w, G(-160, 0, z) + v * 200 + F * 13, S, UP, 14, 7, 8, 8, (C,), tilt=0)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.6

    def put(k, d, x, z):                                          # a valley now, where there was not
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        if k % 5 == 0:
            w.part = "print"
            for e in (-1, 1):
                for i in range(4):
                    w.plate(c + s * 32 * e + f * (26 * i - 39 + 22 * e) + d * 5, d, f, (32 - 9 * (i == 1), 9, 24), B)
        elif k % 2:
            hs(w, c + d * 3, d, f, (A, W.BLUE, C)[k // 2 % 3], (B, A, A)[k // 2 % 3], 1 + k % 3 // 2, 0.95)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 170, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.72:
            return ("floor", C if (i // 2) % 2 else W.BLUE, False, 0)
        return ("land", (C, B, W.BLUE, A)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if lat < -0.1 + 0.15 * math.sin(5 * q) else ((A if lat < 0.6 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    row(w)
    porch(w)
    rest(w)
    core(w)
    air.fill(w, "boot", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="cloud")
    land.first(w, "lace", "sole", "small", "farm", "smoke", "boot", "scarf", "folk", "river", "saucer", "brolly", "peg", "coat", "great_door", "post", "wall", "eaves", "print", "window", "door", "house", "roof", "tree", "floor", "land", "core", "core")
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
    "whole": look(F * 820 + UP * 760 + S * 420, UP * 600, 104, UP),
    "row": look(G(230, 130, 390), G(-60, 80, -40), 106, UP),
    "front": look(G(330, 190, -60), G(-120, 150, 20), 108, UP),
    "in": look(G(-30, 262, -150), G(-60, 60, -204), 106, F),
    "pegs": look(G(60, 300, 60), G(-230, 190, -210), 106, UP),
    "small": look(G(290, 70, 90), G(60, 60, 0), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Pawprints", "cytoplasm": ("Workbench", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pineapple", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Artichoke", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Space", 4), ("Helix", "Charge", 4), ("Dimetrodon", "Time", 2), ("Ankylosaur", "Mass", 2), ("Babirusa", "Charge", 4))]
HIVES = []
