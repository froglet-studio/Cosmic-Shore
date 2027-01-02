"""Two kings meeting in a field to be friends, each with a bigger tent than the other.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theybothsaiditwasfriendly"
SEED = 4373
NAME = "They Both Said It Was Not a Competition"
DESCRIPTION = "Two kings have come to a field to be friends for a fortnight. There are two thousand eight hundred tents, and most of them are gold. One king has brought a palace with real windows and walls made of cloth. There is a fountain, and it is not water in it. Nobody has mentioned the wrestling."
ORIGIN = {
    "maker": "two kings, each a little taller than the other",
    "today": "a palace made of cloth and two thousand tents",
    "needs": "a fountain, but not for water",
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
    return table(d, 330, 0.92)


def flag(w, c, d, f, hue, K=1.0):
    w.part = "pole"
    stick(w, c, c + d * 40 * K, 4 * K, 4 * K, W.BLUE)
    w.part = "flag"
    w.plate(c + d * 31 * K + f * 17 * K, np.cross(d, f), f, (17 * K, 3 * K, 30 * K), hue)


def tent(w, c, d, f, K, one, two, fly):
    """round, with a point"""
    w.part = "tent"
    n = 12 if K > 2 else 7
    open_ = K > 2
    for h in range(2 if open_ else 1):
        for j in range(n):
            if open_ and h == 0 and j in (0, n // 2):             # you can go through
                continue
            q = math.tau * j / n
            a = f
            b = np.cross(d, a)
            o = a * math.cos(q) + b * math.sin(q)
            y = (13 + 24 * h) * K if open_ else 21 * K
            w.plate(c + o * 34 * K + d * y, o, d, (math.tau * 34 * K / n * 0.93, 3.4 * K, (23 if open_ else 38) * K), one if j % 2 else two)
    w.part = "top"
    y = 49 if open_ else 41
    for h, (r, lean) in enumerate(((29.5, 1.05), (19, 1.35), (8.5, 1.7))):
        hoop(w, c + d * (y + 7 + 15 * h) * K, d, f, r * K, n, 21 * K, 3.4 * K, (one, two) if h != 1 else (two, one), tilt=lean)
    if open_:                                                     # and this bit hangs down
        w.part = "fringe"
        hoop(w, c + d * 47 * K, d, f, 38 * K, 2 * n, 9 * K, 2 * K, (two, W.BLUE), off=0.5)
    flag(w, c + d * (y + 44) * K, d, fly, two if one is W.BLUE else one, 0.7 * K if K > 2 else K)


def pavilions(w):
    tent(w, G(-206, 5, 40), UP, F, 3.1, C, W.BLUE, S)
    tent(w, G(206, 5, 40), UP, F, 3.1, B, W.BLUE, S)
    for g in (-1, 1):                                             # and a chair for each of them, the same height
        hue = C if g < 0 else B
        w.part = "chair"
        w.plate(G(206 * g, 22, 40), UP, F, (32, 32, 32), hue)
        w.plate(G(206 * g + 15 * g, 62, 40), F, UP, (32, 6, 58), hue)


def palace(w):
    # it has real windows. The walls are cloth
    z = -196
    w.part = "window"
    for i in range(7):
        x = 46 * (i - 3)
        for h in range(2):
            if i == 3 and h == 0:
                continue
            w.plate(G(x, 40 + 62 * h, z), S, UP, (28, 5, 46), A)
    w.part = "cloth"
    for i in range(8):
        w.plate(G(46 * (i - 3.5), 72, z), S, UP, (15, 11, 138), C if i % 2 else B)
    for g in (-1, 1):
        w.plate(G(0, 146 if g > 0 else 74, z), S, F, (12, 11, 340 if g > 0 else 0.1) if g > 0 else (6, 5, 30), C)
        for m in range(3):
            w.plate(G(170 * g, 72, z - 28 - 44 * m), F, UP, (42, 6, 138), C if m % 2 else B)
    w.part = "roof"
    for i in range(7):
        x = 48 * (i - 3)
        for g in (-1, 1):
            w.plate(G(x, 178, z - 68 + 34 * g), W.unit(UP + S * g * 0.85), F, (88, 5, 46), B if i % 2 else C)
    for i in range(4):
        flag(w, G(104 * (i - 1.5), 212, z - 68), UP, F, A, 1.0)


def fountain(w):
    c = G(0, 4, 112)
    w.part = "basin"
    hoop(w, c + UP * 14, UP, F, 58, 12, 28, 8, (C, W.BLUE))
    w.part = "wine"
    hoop(w, c + UP * 20, UP, F, 36, 8, 5, 34, (B,))
    w.part = "bowl"
    stick(w, c, c + UP * 116, 12, 12, C)
    hoop(w, c + UP * 74, UP, F, 25, 8, 21, 5, (C,), tilt=-0.9)
    hoop(w, c + UP * 116, UP, F, 13, 6, 14, 5, (C,), tilt=-0.9)
    w.part = "wine"
    for m in range(8):
        q = math.tau * m / 8
        o = F * math.cos(q) + S * math.sin(q)
        stick(w, c + UP * 74 + o * 36, c + UP * 27 + o * 47, 6, 6, B)
    for k in range(9):
        q = math.tau * k / 9 + 0.2
        o = F * math.cos(q) + S * math.sin(q)
        person(w, c + o * 86, UP, -o, (A, W.BLUE)[k % 2], (B, C)[k % 2], (1.5, 0.3), 0.6)
        w.part = "cup"
        w.plate(c + o * 66 + UP * 40, UP, o, (8, 11, 8), C)


def kings(w):
    # nobody is going to write this down
    c = G(0, 4, -48)
    w.part = "mat"
    w.plate(c + UP * 3, UP, F, (170, 5, 170), A)
    for g in (-1, 1):
        hue = C if g < 0 else B
        p = c + F * 45 * g + UP * 7
        u = W.unit(UP - F * 0.42 * g)
        b = Bigger(w, p, 1.65)
        person(b, p, u, -F * g, hue, hue, (1.5 + 0.35 * g, 1.8), 1.0)
        w.part = "crown"
        for m in range(5):
            q = math.tau * m / 5
            o = F * math.cos(q) + S * math.sin(q)
            b.plate(p + u * 105 + o * 10, W.unit(o), u, (9, 3, 16), W.BLUE)
    for k in range(16):
        q = math.tau * k / 16
        o = F * math.cos(q) + S * math.sin(q)
        if abs(math.sin(q)) > 0.9 and math.sin(q) > 0:
            continue
        person(w, c + o * (124 + 6 * (k % 2)), UP, -o, C if o @ F < 0 else B, W.BLUE, (2.7 if k % 3 == 0 else 0.4, 0.4 + (k % 2)), 0.55)


def dragon(w):
    # and in the middle of dinner this went over
    f0 = None
    n = 26
    P = lambda t: G(250 * math.cos(t), 330 + 40 * math.sin(3 * t), 250 * math.sin(t))
    for j in range(n):
        t = 1.2 + 4.3 * j / n
        p, v = P(t), W.unit(P(t - 0.05) - P(t + 0.05))
        o = W.unit(np.cross(UP, v))
        u = np.cross(v, o)
        r = 19 * (1 - 0.75 * (j / n) ** 1.5)
        w.part = "dragon"
        hoop(w, p, v, u, r, 5, 46, 5, (A, A, A, C, C), off=0.5)
        if j % 2 == 0:
            w.part = "spike"
            w.plate(p + u * (r + 11), o, u, (20, 3, 22), C)
        if j == 6:
            w.part = "wing"
            for g in (-1, 1):
                for m in range(5):
                    a = 0.9 - 0.42 * m
                    q = W.unit(o * g * 1.0 + v * a + u * 0.35)
                    w.plate(p + q * 72, W.unit(np.cross(q, v)), q, (30, 3, 104 - 7 * m), A if m % 2 else W.BLUE)
        if j == 0:
            w.part = "jaw"
            w.plate(p + v * 38 + u * 9, W.unit(u - v * 0.1), v, (25, 13, 46), A)
            w.plate(p + v * 34 - u * 13, W.unit(u + v * 0.4), v, (21, 8, 38), A)
            w.part = "spike"
            for g in (-1, 1):
                w.plate(p + v * 26 + u * 22 + o * 11 * g, o, v, (11, 5, 11), W.BLUE)
            for m in range(3):
                w.plate(p + v * (74 + 24 * m) - u * 5 * m, W.unit(u + o * (m - 1)), v, (12 + 9 * m, 7, 26), C)


def camps(w):
    def clear(d, x, z):
        return d @ UP > math.cos(0.76)

    def put(k, d, x, z):
        g = d @ F
        hue = C if g < 0 else B
        f = turned(d, UP + F * 0.02)
        c = d * (rise(d) + 4)
        if k % 6 == 4:
            for m in range(3):
                a = math.tau * m / 3 + k
                o = f * math.cos(a) + np.cross(d, f) * math.sin(a)
                person(w, c + o * 27, d, -o if m else o, hue, A, (1.4, 0.4), 0.72)
            return
        tent(w, c, d, f, 0.95 + 0.35 * abs(math.sin(2.3 * k)), hue, W.BLUE if k % 3 else A, f)
    spread(w, 150, clear, put)


def field(w):
    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if abs(d @ F) < 0.035:
            return ("line", W.BLUE, False, 0)
        if t < 0.55:
            return ("land", A if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", (C if d @ UP < -0.45 else B if d @ F < 0 else A) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    kings(w)
    fountain(w)
    dragon(w)
    pavilions(w)
    palace(w)
    camps(w)
    field(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    kings(w)
    fountain(w)
    dragon(w)
    pavilions(w)
    palace(w)
    camps(w)
    field(w)
    core(w)
    air.fill(w, "tent", "flags", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="crown")
    land.first(w, "hat", "head", "arm", "man", "crown", "cup", "wine", "bowl", "basin", "jaw", "spike", "wing", "dragon", "chair", "flag", "pole", "fringe", "window", "cloth", "roof", "tent", "top", "mat", "line", "land", "core", "core")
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
    "whole": look(F * 620 + S * 960 + UP * 900, UP * 600, 104, UP),
    "kings": look(G(60, 130, 150), G(0, 100, -50), 104, UP),
    "tent": look(G(-206, 60, 30), G(-204, 190, 48), 108, S),
    "dragon": look(G(-60, 250, 330), G(20, 300, 100), 104, UP),
    "over": look(G(330, 330, 240), G(0, 70, -30), 104, UP),
    "far": look(-F * 860 - S * 640 + UP * 640, UP * 460, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Webs", "cytoplasm": ("Allfools", "streams"), "sky": "Borrowedcow"}
FLORA = [
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lacewing", "Time", 4), ("Cicada", "Charge", 3), ("LeafInsect", "Space", 4), ("Alucita", "Mass", 4), ("Equus", "Charge", 2))]
HIVES = []
