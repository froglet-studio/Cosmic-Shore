"""Nine hundred square hats all in the air at once over a lawn between old stone towers.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "whosehatisthis"
SEED = 4419
NAME = "Now Find Your Own"
DESCRIPTION = "They have all been told that they have passed, and somebody counted to three. There are nine hundred flat square hats up there, going round and round, and every one of them has a corner that hurts. The photographer is lying on the grass. For one second nobody has got anything on their head, and nobody owes anybody any homework."
ORIGIN = {
    "maker": "nine hundred people, on the count of three",
    "today": "three years and one afternoon",
    "needs": "somebody with a camera",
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
    return table(d, 470, 1.0)


HALF_ = 312.0


def hat_at(w, c, n, f, K=1.0, hue=B):
    n = W.unit(n)
    f = W.unit(f - n * (f @ n))
    w.part = "board"
    w.plate(c, n, f, (31 * K, 3.5, 31 * K), hue)
    w.part = "cap"
    w.plate(c - n * 8 * K, n, f, (17 * K, 10 * K, 17 * K), hue)
    w.part = "tassel"
    e = W.unit(f + np.cross(n, f))
    w.plate(c + n * 3 + e * 10 * K, n, e, (3, 3, 19 * K), C)
    w.plate(c + e * 24 * K - n * 9 * K, e, n, (4, 4, 17 * K), C)


def hats(w):
    n = 0
    for k in range(400):
        q = 2.399963 * k
        r = 13.0 * math.sqrt(k + 1.5)
        x, z = r * math.cos(q), r * math.sin(q)
        t = 0.5 + 0.5 * math.sin(k * 1.913)                       # some people throw harder
        y = 168 + 330 * (1 - (r / 330) ** 2) * (0.30 + 0.70 * t) + 34 * math.sin(2.7 * k)
        a, b = 1.7 * k, 0.9 * k
        up = UP * (0.5 + math.cos(b)) + F * math.sin(a) + S * math.cos(a)
        hat_at(w, G(x, y, z), up, F * math.cos(b) + S * math.sin(b) + UP * 0.1, 1.0 + 0.25 * math.sin(k), B)
    hat_at(w, G(-HALF_ - 18, 474, 23), UP + S * 0.8, F, 1.3, C)   # that one is staying there


def people(w):
    n = 0
    for h in range(8):
        for k in range(5 + 5 * h):
            q = math.tau * (k + 0.5 * (h % 2)) / (5 + 5 * h)
            v = F * math.cos(q) + S * math.sin(q)
            c = G(0, 3, 0) + v * (54 + 28 * h + 4 * math.sin(5 * k + h))
            n += 1
            if n % 2 and h > 3:
                continue
            K = 0.72
            w.part = "gown"
            hoop(w, c + UP * 20 * K, UP, v, 20 * K, 7, 36 * K, 4, (B if n % 3 else W.BLUE,), tilt=0.25)
            w.part = "hood"
            w.plate(c + UP * 57 * K + v * 11, W.unit(v + UP * 0.3), UP, (15, 4, 24), C)
            if n == 23:
                person(w, c, UP, -v, A, C, (0.6, 0.6), K)         # nobody told him it was three
                hat_at(w, c + UP * 88, UP, v, 0.9, B)
                continue
            person(w, c, UP, -v, A, C, (2.8, 2.7) if n % 4 else (2.8, 0.6), K)
    w.part = "camera"
    c = G(0, 9, 0)
    w.plate(c, UP, F, (25, 13, 54), A)
    for g in (-1, 1):
        w.plate(c - F * 48 + S * 8 * g, UP, F, (11, 10, 42), W.BLUE)
        stick(w, c + F * 16 + S * 15 * g, c + F * 30 + UP * 26 + S * 6 * g, 6, 6, A)
    w.plate(c + F * 40 + UP * 2, UP, F, (17, 15, 17), C)
    w.plate(c + F * 34 + UP * 32, UP, S, (15, 14, 26), W.BLUE)
    hoop(w, c + F * 34 + UP * 46, UP, F, 8, 7, 14, 4, (C,))


def cloister(w):
    for q in range(4):
        v = (F, S, -F, -S)[q]
        t = np.cross(UP, v)
        for k in range(9):
            x = 62 * (k - 4)
            c = G(0, 0, 0) + v * HALF_ + t * x
            if abs(c @ F) > HALF_ + 6 or abs(c @ S) > HALF_ + 6:
                continue
            w.part = "arch"
            for g in (-1, 1):
                w.plate(c + t * 25 * g + UP * 38, v, UP, (11, 15, 72), C)
            for m in range(4):
                p = math.pi * (m + 0.5) / 4
                w.plate(c + t * 20 * math.cos(p) + UP * (76 + 27 * math.sin(p)), -t * math.cos(p) - UP * math.sin(p), v, (19, 7, 13), C)
            w.part = "stone"
            for h in range(2):
                w.plate(c + UP * (134 + 50 * h), v, UP, (58, 13, 47), W.BLUE if (k + h) % 2 else C)
                w.part = "pane"
                if k % 2 == h:
                    w.plate(c + UP * (134 + 50 * h) - v * 8, -v, UP, (17, 5, 33), A)
                w.part = "stone"
            w.plate(c + UP * 216 - v * 0, v, UP, (24, 13, 21), C)
            w.part = "tiles"
            w.plate(c + v * 34 + UP * 208, W.unit(UP - v * 0.35), t, (58, 9, 59), A if k % 3 else B)
            w.plate(c + v * 66 + UP * 96, v, UP, (58, 9, 178), W.BLUE if k % 2 else B)
    for g in (-1, 1):                                             # four corners
        for e in (-1, 1):
            c = G(HALF_ * g * 1.06, 0, HALF_ * e * 1.06)
            w.part = "corner"
            for h in range(6):
                hoop(w, c + UP * (24 + 48 * h), UP, F, 34, 8, 46, 9, (W.BLUE, C) if h % 2 else (C,), off=0.5 * (h % 2))
            for h in range(3):
                hoop(w, c + UP * (310 + 36 * h), UP, F, 35 - 12 * h, 8, 37, 6, (B,), tilt=0.33)
    c = G(-HALF_ - 16, 0, 0)                                      # and the big one, with the bell
    w.part = "belfry"
    for h in range(4):
        for v in (F, -F, S, -S):
            t = np.cross(UP, v)
            for m in (-1, 1):
                w.plate(c + UP * (252 + 47 * h) + v * 47 + t * 24 * m, v, UP, (45, 10, 44) if h != 2 else (17, 10, 44), C if (h + m) % 2 else W.BLUE)
    for g in (-1, 1):
        for e in (-1, 1):
            for h in range(2):
                hoop(w, c + UP * (446 + 24 * h) + F * 46 * g + S * 46 * e, UP, F, 11 - 5 * h, 6, 24, 4, (C,), tilt=0.2)
    w.part = "bell"
    for h in range(3):
        hoop(w, c + UP * (360 - 13 * h), UP, F, 10 + 7 * h, 9, 14, 5, (A,), tilt=-0.5)


def lawn(w):
    def clear(d, x, z):
        return d @ UP > 0.36

    def put(k, d, x, z):
        f = turned(d, UP)
        if k % 2:
            home(w, d, f, (B, W.BLUE)[k // 2 % 2], C, 1.0, 2 + k % 3, A)
            return
        c = d * (rise(d) + 2)
        w.part = "tree"
        for h in range(3):
            hoop(w, c + d * (56 + 26 * h), d, f, (26, 34, 21)[h], 8, 27, 7, (A,) if d @ F < 0 else (C,), tilt=(-0.4, 0.1, 0.8)[h], off=0.5 * (h % 2))
        stick(w, c, c + d * 46, 11, 11, B)
    spread(w, 118, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.36:
            return ("land", A if h % 2 else W.BLUE, False, 0) if d @ UP > 0.8 else ("land", A, False, 0)
        return ("land", C if d @ F > 0 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    people(w)
    hats(w)
    cloister(w)
    lawn(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    people(w)
    hats(w)
    cloister(w)
    lawn(w)
    core(w)
    air.fill(w, "hat", "flags", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="book")
    land.first(w, "hat", "arm", "man", "tassel", "board", "cap", "hood", "gown", "camera", "arch", "stone", "pane", "corner", "belfry", "bell", "tiles", "tree", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 760 + S * 560 + UP * 1060, UP * 560, 104, UP),
    "under": look(G(30, 60, 20), G(-40, 420, 0), 104, F),
    "in": look(G(230, 210, 90), G(-80, 260, 0), 104, UP),
    "crowd": look(G(196, 118, -130), G(-40, 90, 20), 104, UP),
    "over": look(UP * (R + 640), UP * R, 104, F),
    "far": look(-F * 860 - S * 700 + UP * 860, UP * 500, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Matsatthebottom", "cytoplasm": ("Parade", "even"), "sky": "Dawn"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wasp", "Charge", 4), ("StagBeetle", "Space", 4), ("Spirobranchus", "Time", 4), ("Equus", "Mass", 2), ("OrchidMantis", "Space", 4))]
HIVES = []
