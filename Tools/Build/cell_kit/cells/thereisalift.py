"""The inside of a very tall building with nothing in it but stairs, and four hundred people running up them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thereisalift"
SEED = 4416
NAME = "Somebody Tell Them There Is a Lift"
DESCRIPTION = "It has a hundred floors, and once a year four hundred people run up the inside of it. They are going round and round and none of them is talking any more. There is a man lying down on the fortieth floor who says that he is only looking at the ceiling. The lift goes past them all every minute, up the middle, with one waiter in it and a bowl of soup."
ORIGIN = {
    "maker": "somebody who wondered how long it would take",
    "today": "a hundred floors and nothing else to do with them",
    "needs": "a whistle",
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


FLOORS = 9
HIGH = 64.0
OUT = 132.0


def rise(d):
    return table(d, 300, 1.0)


SIDE = (F, S, -F, -S)


def step(k, i):
    """flight k (four to a floor), step i of eight"""
    v = SIDE[(-k) % 4]
    t = np.cross(UP, v)
    y = HIGH / 4 * (k + (i + 0.5) / 8)
    return G(0, y, 0) + v * 84 + t * (-46 + 92 * (i + 0.5) / 8), v, t


def stairs(w):
    for k in range(4 * FLOORS):
        w.part = "step"
        for i in range(8):
            c, v, t = step(k, i)
            w.plate(c, UP, v, (10.8, 7, 60), C if i % 2 else W.BLUE)
        w.part = "landing"
        y = HIGH / 4 * (k + 1)
        w.plate(G(0, y - 2, 0) + v * 84 + t * 81, UP, v, (52, 7, 62), C)
        w.part = "rail"                                           # hold on to this
        a, b = G(0, HIGH / 4 * k, 0) + v * 50 - t * 44, G(0, y, 0) + v * 50 + t * 44
        stick(w, a + UP * 30, b + UP * 30, 6, 6, A)
        for m in range(4):
            o = a + (b - a) * (m + 0.5) / 4
            stick(w, o, o + UP * 25, 4, 4, A)


def runners(w):
    n = 0
    for k in range(4 * FLOORS):
        for i in ((1, 5) if k % 3 else (3,)) if k > 1 else ():
            c, v, t = step(k, i)
            n += 1
            c = c + UP * 4 + v * (14 if n % 2 else -10)
            if k == 15 and i == 3:                                # only looking at the ceiling
                w.part = "resting"
                w.plate(c + UP * 8, UP, t, (22, 14, 48), A)
                w.plate(c + UP * 10 + t * 35, UP, t, (15, 14, 16), C)
                for g in (-1, 1):
                    w.plate(c + UP * 7 - t * 43 + v * 7 * g, UP, t, (9, 9, 36), W.BLUE)
                continue
            person(w, c, UP, t, (A, B, C)[n % 3], (C, W.BLUE, A)[n % 3], ((0.9, 1.9), (1.9, 0.9), (0.5, 1.4))[n % 3], 0.50)
            w.part = "number"
            w.plate(c + UP * 31 - t * 9, -t, UP, (13, 3, 11), W.BLUE if n % 3 != 1 else C)


def lift(w):
    y = 316.0
    c = G(0, y, 0)
    w.part = "cage"
    w.plate(c, UP, F, (64, 6, 64), B)
    w.plate(c + UP * 88, UP, F, (64, 6, 64), B)
    for v in SIDE:
        t = np.cross(UP, v)
        for m in range(4):
            if v is SIDE[0] and m in (1, 2):
                continue
            stick(w, c + v * 30 + t * 19 * (m - 1.5) + UP * 5, c + v * 30 + t * 19 * (m - 1.5) + UP * 83, 5, 5, C)
    person(w, c + UP * 4, UP, F, W.BLUE, B, (1.6, 1.6), 0.76)
    w.part = "soup"                                               # it is still hot
    o = c + UP * 47 + F * 25
    w.plate(o, UP, F, (31, 3, 24), C)
    hoop(w, o + UP * 7, UP, F, 9, 8, 9, 3, (W.BLUE,), tilt=-0.5)
    for h in range(4):
        w.plate(o + UP * (17 + 8 * h) + S * 4 * math.sin(1.9 * h), S, UP, (4, 3, 7), W.BLUE)
    w.part = "cable"
    for h in range(4):
        p = c + UP * (94 + 50 * h)
        for g in (-1, 1):
            stick(w, p + S * 9 * g, p + S * 9 * g + UP * 47, 4, 4, A)
    w.part = "weight"
    for h in range(3):
        w.plate(G(-34, 112 + 17 * h, 0), UP, S, (9, 14, 40), B)


def tower(w):
    for h in range(FLOORS):
        for v in SIDE:
            t = np.cross(UP, v)
            for m in range(5):
                x = 52 * (m - 2)
                if h < 2 and m == 2:
                    continue                                      # the door
                c = G(0, HIGH * h + 32, 0) + v * OUT + t * x
                w.part = "pier"
                if m < 4:
                    w.plate(c + t * 26, v, UP, (9, 13, HIGH * 0.96), B)
                if (m + 2 * h) % 3 == 0:                          # they have opened these. it is very warm
                    w.part = "sill"
                    w.plate(c - UP * 24, v, t, (13, 9, 40), W.BLUE)
                    continue
                w.part = "pane"
                w.plate(c, v, UP, (38, 6, 54), A if (m + h) % 2 else W.BLUE)
            if h:
                w.part = "band"
                for g in (-1, 1):
                    w.plate(G(0, HIGH * h, 0) + v * (OUT + 13) + t * 57 * g, v, t, (9, 6, 108), B)
    for g in (-1, 1):
        for e in (-1, 1):
            w.part = "corner"
            for h in range(FLOORS):
                w.plate(G((OUT + 2) * g, HIGH * h + 32, (OUT + 2) * e), W.unit(F * g + S * e), UP, (25, 15, HIGH * 0.96), C)
    w.part = "roof_"
    y = HIGH * FLOORS
    for v in SIDE:
        t = np.cross(UP, v)
        for m in range(4):
            w.plate(G(0, y + 7, 0) + v * 107 + t * 62 * (m - 1.5) * 0.98, UP, t, (56, 9, 58), C if m % 2 else B)
    w.part = "finish"                                             # nine minutes and a bit
    for g in (-1, 1):
        stick(w, G(100, y + 13, 42 * g), G(100, y + 90, 42 * g), 7, 7, B)
    for m in range(6):
        for h in range(2):
            w.plate(G(100, y + 78 - 13 * h, 13.5 * (m - 2.5)), F, UP, (12, 4, 12), C if (m + h) % 2 else W.BLUE)
    person(w, G(76, y + 12, 0), UP, F, C, A, (2.8, 2.8), 0.62)
    for k in range(3):
        person(w, G(-104, y + 12, 52 * (k - 1)), UP, F + S * 0.4 * (k - 1), (B, A, B)[k], W.BLUE, ((2.6, 0.4), (1.6, 1.6), (0.4, 2.6))[k], 0.6)


def street(w):
    n = 0
    for v in SIDE:                                                # everybody who has not started yet
        t = np.cross(UP, v)
        for i in range(5):
            for j in range(3):
                n += 1
                c = G(0, 4, 0) + v * (176 + 28 * i) + t * (27 * (j - 1) + 5 * math.sin(3 * n))
                if np.linalg.norm(c - G(0, 4, 0)) > 296:
                    continue
                person(w, c, UP, -v, (A, B, C)[n % 3], (C, W.BLUE, A)[n % 3], ((0.4, 0.4), (1.9, 0.9), (2.7, 0.4))[n % 3], 0.60)
        w.part = "gate"
        for g in (-1, 1):
            stick(w, G(0, 2, 0) + v * 156 + t * 56 * g, G(0, 104, 0) + v * 156 + t * 56 * g, 9, 9, C)
        for m in range(5):
            w.plate(G(0, 100, 0) + v * 156 + t * 23 * (m - 2), v, UP, (21, 5, 24), C if m % 2 else W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.72

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 1)
        fl = 2 + (k * 5) % 5 + (1 if d @ UP < 0 else 0)
        hue = (B, A, C)[k % 3]
        w.part = "block"
        for h in range(fl):
            for v, x in ((f, s), (-f, s), (s, f), (-s, f)):
                w.plate(c + d * (24 + 47 * h) + v * 34, v, x, (44, 8, 62), hue if h % 2 else W.BLUE)
                if (h + k) % 2:
                    w.part = "light"
                    w.plate(c + d * (24 + 47 * h) + v * 40, v, x, (15, 5, 38), C if hue != C else A)
                    w.part = "block"
        w.plate(c + d * (47 * fl + 4), d, f, (72, 8, 72), hue)
        if k % 4 == 0:
            stick(w, c + d * (47 * fl + 9), c + d * (47 * fl + 62), 7, 5, hue)
    spread(w, 118, clear, put)


def city(w):
    def paint(d, i, h):
        if d @ UP > 0.60:
            return ("land", A if (i + h) % 4 else W.BLUE, False, 0)
        if d @ F > 0:
            return ("land", B, (i + h) % 2 == 0, 0)
        return ("land", C if d @ S > 0 else A, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    lift(w)
    stairs(w)
    runners(w)
    tower(w)
    street(w)
    city(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lift(w)
    stairs(w)
    runners(w)
    tower(w)
    street(w)
    city(w)
    core(w)
    air.fill(w, "clock", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="case")
    land.first(w, "soup", "hat", "arm", "man", "resting", "number", "cage", "cable", "weight", "rail", "step", "landing", "finish", "gate", "corner", "pier", "sill", "pane", "band", "roof_", "light", "block", "land", "core", "core")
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
    "whole": look(F * 760 + S * 460 + UP * 1060, UP * 700, 104, UP),
    "up": look(G(20, 40, 20), G(0, 420, 0), 104, F),
    "down": look(G(-12, 640, 16), G(0, 200, 0), 104, F),
    "run": look(G(-26, 262, 20), G(70, 250, 60), 104, UP),
    "door": look(G(330, 110, 40), G(0, 110, 0), 104, UP),
    "far": look(-F * 960 - S * 560 + UP * 860, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Matsatthebottom", "cytoplasm": ("Buzzerbeater", "layers"), "sky": "Window"}
FLORA = [
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mouse", "Mass", 4), ("Koala", "Space", 2), ("Tapirus", "Time", 2), ("Olm", "Charge", 4), ("Panda", "Charge", 2))]
HIVES = []
