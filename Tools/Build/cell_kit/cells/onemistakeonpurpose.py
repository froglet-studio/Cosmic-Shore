"""A carpet as high as a house, still on the loom, with thirty people sitting in rows in front of it on planks, tying knots.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onemistakeonpurpose"
SEED = 4432
NAME = "There Is One Mistake and It Is on Purpose"
DESCRIPTION = "They have done four million knots and there are nine million to go. Everybody sits on a plank, and when they have done a row the plank goes up. Somebody walks up and down behind them and sings what colour comes next. At the bottom is a garden with a river in it, and at the top there is nothing yet, only strings. There is one mistake in it, because nobody ought to be perfect. The people on the third plank say that it was not them."
ORIGIN = {
    "maker": "somebody's grandmother, who had it all in her head",
    "today": "wool, strings and thirty pairs of hands",
    "needs": "one knot in the wrong place",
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


def rise(d):
    return table(d, 440, 1.0)


COLS, ROWS, PIX = 54, 25, 10.6
LX = -120.0                                                       # where the loom stands


def knot(i, j):
    """what colour comes next. somebody is singing this"""
    x, y = i - (COLS - 1) / 2, j
    e = min(i, COLS - 1 - i, j)
    if e == 0:
        return C
    if e == 1:
        return C if (i + j) % 2 else W.BLUE
    if e < 4:
        return (B, B, C)[(i // 2 + j // 2) % 3] if e == 2 else B
    if e == 4:
        return W.BLUE
    if (i, j) == (38, 13):
        return C                                                  # it was not them
    river = 3.4 * math.sin(0.42 * j + 0.6)
    if abs(x - river) < 2.6:
        return A
    if abs(x - river) < 3.6:
        return W.BLUE
    for tx, ty, r in ((-15, 10, 4.2), (13, 9, 4.2), (-12, 20, 3.8), (15, 19, 3.9)):
        q = math.hypot(x - tx, (y - ty - 1.5) * 1.05)
        if q < r:
            return C if (i * 3 + j * 5) % 7 == 0 else A
        if abs(x - tx) < 0.9 and ty - 6 < y < ty:
            return C
    if (abs(x) - 20.5) ** 2 + (y - 14.5) ** 2 < 3:
        return C
    return B


def P(i, j, out=0.0):
    return G(LX + out, 34 + PIX * j, PIX * (i - (COLS - 1) / 2))


def carpet(w):
    w.part = "knot"
    for j in range(ROWS):
        for i in range(COLS):
            if j >= ROWS - 3 and i > 17 + 9 * (ROWS - 1 - j) + 5 * math.sin(i):
                continue                                          # this is how far they have got
            w.plate(P(i, j), F, UP, (PIX * 0.96, 9, PIX * 0.96), knot(i, j))
    w.part = "string"
    y0, y1 = 34 + PIX * ROWS - 5, 470
    for i in range(0, COLS, 2):
        z = PIX * (i - (COLS - 1) / 2 + 0.5)
        stick(w, G(LX, y0 + 4, z), G(LX, y1, z), 3, 3, W.BLUE)
    w.part = "loom"
    for g in (-1, 1):
        for h in range(5):
            w.plate(G(LX - 3, 52 + 100 * h, 306 * g), F, UP, (30, 32, 98), C if h % 2 else B)
    for y, r in ((18, 22), (486, 24)):
        for k in range(9):
            z = 62 * (k - 4)
            hoop(w, G(LX - 6, y, z), S, UP, r, 8, 58, 9, (C,) if k % 2 else (B,))
    for k in range(9):
        w.plate(G(LX + 9, 362, 62 * (k - 4)), F, S, (13, 8, 58), A)
    w.part = "wool"                                               # a ball of every colour
    for k in range(15):
        z = 39 * (k - 7)
        y = 404 + 13 * math.sin(2.3 * k)
        hue = (A, C, B, W.BLUE)[k % 4]
        stick(w, G(LX + 40, y + 10, z), G(LX + 8, 466, z), 3, 3, hue)
        hoop(w, G(LX + 42, y, z), UP, F, 11, 7, 16, 8, (hue,))


def people(w):
    n = 0
    for p, y in enumerate((92, 188, 284)):
        w.part = "plank"
        for k in range(10):
            w.plate(G(LX + 66, y, 60 * (k - 4.5)), UP, S, (40, 7, 58), C if k % 2 else W.BLUE)
        for g in (-1, 1):
            stick(w, G(LX + 66, y, 292 * g), G(LX + 20, y + 14, 304 * g), 7, 7, A)
        for k in range(10):
            n += 1
            z = 57 * (k - 4.5) + 5 * math.sin(3 * n)
            hue = (A, B, C)[n * 2 % 3]
            c = G(LX + 58, y - 33, z)                             # sitting, so there are no feet to see
            person(w, c + UP * 12, UP, -F, hue, W.BLUE if n % 4 else C, ((1.6, 1.4), (1.2, 1.9), (2.0, 1.3))[n % 3], 0.86)
            w.part = "bobbin"
            w.plate(G(LX + 74, y + 10, z + 25), UP, S, (11, 11, 11), (C, A, B)[n % 3])
    person(w, G(LX + 170, 3, 90), UP, -S, B, C, (2.4, 0.6), 1.12)
    w.part = "pattern"
    w.plate(G(LX + 172, 92, 46), W.unit(S + UP * 0.4), UP, (44, 3, 34), W.BLUE)
    for k in range(5):                                            # tea
        person(w, G(250 + 20 * math.sin(2 * k), 3, -190 + 44 * k), UP, W.unit(-F + S * 0.5 * math.sin(k)), (C, A, B)[k % 3], W.BLUE, ((1.2, 1.7), (0.4, 1.9))[k % 2], 0.95)


def shed(w):
    n = 0
    w.part = "floor"
    for i in range(12):
        for k in range(14):
            x, z = -275 + 50 * i, 50 * (k - 6.5)
            if math.hypot(x, z) < 425:
                w.plate(G(x, -3, z), UP, F, (47, 8, 47), A if (i + k) % 2 else W.BLUE)
    w.part = "post"
    for g in (-1, 1):
        for k in range(4):
            x = -210 + 150 * k
            for h in range(4):
                w.plate(G(x, 60 + 118 * h, 366 * g), S, UP, (30, 30, 114), B if h % 2 else W.BLUE)
            if k < 3:
                for m in range(7):
                    q = math.pi * (m + 0.5) / 7
                    w.plate(G(x + 75 + 62 * math.cos(q), 400 + 62 * math.sin(q), 366 * g), -F * math.cos(q) - UP * math.sin(q), S, (30, 10, 26), C)
    w.part = "beam"
    for k in range(4):
        x = -210 + 150 * k
        for m in range(12):
            z = 62 * (m - 5.5)
            y = 494 + 96 * (1 - abs(z) / 360)
            w.plate(G(x, y, z), W.unit(UP + S * 0.27 * (1 if z > 0 else -1)), S, (24, 18, 62), B if m % 2 else W.BLUE)
    w.part = "skein"
    for g in (-1, 1):                                             # drying
        for k in range(12):
            x = -190 + 42 * k
            hue = (C, B, A)[(k // 2) % 3]
            for m in (-1, 1):
                w.plate(G(x + 8 * m, 300 + 9 * math.sin(k), 330 * g), S, UP, (13, 10, 96), hue)
            w.plate(G(x, 252 + 9 * math.sin(k), 330 * g), S, F, (15, 11, 27), hue)
        w.part = "post"
        w.plate(G(41, 353, 330 * g), UP, F, (8, 8, 520), C)
        w.part = "skein"
    w.part = "roll"
    for k in range(6):                                            # the ones that are finished
        z = -326 + 46 * (k % 3) + 23 * (k // 3)
        y = 25 + 40 * (k // 3)
        if k == 5:
            continue
        for h in range(4):
            hoop(w, G(130 + 60 * h, y, z), F, UP, 22, 9, 58, 7, ((B, C), (C, W.BLUE), (A, C))[k % 3], off=0.5 * h)


def around(w):
    def clear(d, x, z):
        return d @ UP > 0.5

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        s = np.cross(d, f)
        w.part = "sheep"                                          # the ones who started it
        o = c + d * 38
        for i in range(3):
            hoop(w, o + f * 21 * (i - 1), f, d, (17, 22, 18)[i], 8, 21, 8, (W.BLUE,), off=0.5 * (i % 2))
        w.plate(o + f * 44 + d * 12, W.unit(d + f * 0.4), f, (15, 15, 25), (C, B)[k % 2])
        for a in (-1, 1):
            for b in (-1, 1):
                stick(w, c + f * 19 * a + s * 10 * b, c + f * 19 * a + s * 10 * b + d * 22, 7, 7, (C, B)[k % 2])
    spread(w, 104, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.45:
            return ("land", B if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", C if d @ S > 0 else A, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    people(w)
    carpet(w)
    shed(w)
    around(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    people(w)
    carpet(w)
    shed(w)
    around(w)
    core(w)
    air.fill(w, "scissors", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="button")
    land.first(w, "bobbin", "hat", "arm", "man", "pattern", "plank", "wool", "string", "knot", "loom", "skein", "roll", "post", "beam", "floor", "sheep", "land", "core", "core")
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
    "whole": look(F * 840 + S * 260 + UP * 960, UP * 640, 104, UP),
    "carpet": look(G(330, 210, 30), G(LX, 215, 0), 104, UP),
    "plank": look(G(LX + 120, 236, 262), G(LX + 20, 196, -60), 104, UP),
    "strings": look(G(LX + 24, 330, 215), G(LX + 4, 400, -120), 108, UP),
    "back": look(G(LX - 190, 180, 160), G(LX, 215, -40), 104, UP),
    "far": look(-F * 860 + S * 640 + UP * 860, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Caravanserai", "cytoplasm": ("Pockets", "clumps"), "sky": "Window"}
FLORA = [
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Flytrap", "element": "Mass", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cicada", "Charge", 4), ("Butterfly", "Space", 3), ("Grasshopper", "Time", 4), ("Spoonbill", "Mass", 3), ("Spoonwing", "Time", 4))]
HIVES = []
