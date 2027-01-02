"""Two long rowing boats coming straight at each other, with somebody standing at the top of a ladder on the back of each, holding a pole.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "ladderontheback"
SEED = 4431
NAME = "Whoever Is Still Dry"
DESCRIPTION = "There are two boats, a red one and a blue one, and each has ten people rowing and two playing the oboe. At the back is a ladder that goes up over the water, and at the top of it stands somebody in white with a shield and a very long pole. They have been rowing straight at each other since the bridge. Nobody has ever stayed dry for a whole summer. One of them is the baker, and he is looking at the other one's feet."
ORIGIN = {
    "maker": "two halves of a town that cannot agree about a bridge",
    "today": "two boats, two ladders and a baker",
    "needs": "warm water",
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


BEND = 0.0


def lane(t, z=0.0, h=0.0):
    u = UP * math.cos(t) + F * math.sin(t)
    b = BEND * math.sin(2 * t)
    f = W.unit(F * math.cos(t) - UP * math.sin(t) + S * 2 * BEND * math.cos(2 * t) / (R + 16))
    s = np.cross(u, f)
    return u * (R + 16 + h) + S * b + s * z, u, f, s


def rise(d):
    return R + 4 + 5 * math.sin(26 * (d @ F) + 7 * (d @ S)) if abs(d @ S) < 0.50 else R + 4


def boat(w, g, hue, other):
    """it is going along f, and the ladder is at the back"""
    c0 = UP * (R + 46)
    f, s = F * g, np.cross(UP, F * g)
    o = c0 + F * 74 * g - S * 66 * g
    HL = 208.0

    def side(a, t):
        x = a / HL
        return 42 * max(0.0, 1 - abs(x) ** 2.4) ** 0.7 * (0.55 + 0.45 * t), 6 + 40 * t + 34 * max(0.0, abs(x) - 0.55) ** 1.4
    w.part = "hull"
    n = 15
    for i in range(n):
        a = HL * (2 * (i + 0.5) / n - 1)
        for j in range(2):
            t = 0.25 + 0.5 * j
            z, y = side(a, t)
            sl = (side(min(HL - 1, a + 7), t)[0] - side(max(1 - HL, a - 7), t)[0]) / 14
            for m in (-1, 1):
                al = W.unit(f + s * m * sl)
                up = W.unit(UP + s * m * 0.35)
                w.plate(o + f * a + UP * y + s * m * z, W.unit(np.cross(al, up)) * m, al, (24, 7, 2 * HL / n * 0.96 * math.hypot(1, sl)), hue if j == 0 or i % 2 else W.BLUE)
        w.plate(o + f * a + UP * 5, UP, f, (max(8, 2 * side(a, 0.2)[0]), 6, 2 * HL / n * 0.95), hue)
    w.part = "ladder"
    a0, a1 = o - f * 96 + UP * 48, o - f * 262 + UP * 190
    v = W.unit(a1 - a0)
    for m in (-1, 1):
        stick(w, a0 + s * 17 * m, a1 + s * 17 * m, 9, 9, hue)
    for k in range(9):
        stick(w, a0 + (a1 - a0) * (k + 0.6) / 9.6 - s * 15, a0 + (a1 - a0) * (k + 0.6) / 9.6 + s * 15, 6, 6, W.BLUE)
    w.plate(a1 + UP * 6 - f * 14, UP, f, (58, 8, 56), hue)
    for m in (-1, 1):
        stick(w, o - f * 168 + UP * 44 + s * 8 * m, a1 - f * 4 + s * 20 * m, 7, 7, hue)
    # whoever is still dry
    c = a1 + UP * 11 - f * 14
    lean = W.unit(UP + f * 0.2)
    ff = W.unit(f - UP * 0.2)
    person(w, c, lean, ff, W.BLUE, hue, (1.55, 1.35), 1.35)
    w.part = "shield"
    p = c + lean * 88 + ff * 44 - s * 24
    w.plate(p, W.unit(ff - s * 0.3), UP, (50, 7, 66), hue)
    w.plate(p + ff * 6, W.unit(ff - s * 0.3), UP, (13, 6, 50), W.BLUE)
    w.plate(p + ff * 6 + UP * 6, W.unit(ff - s * 0.3), s, (13, 5, 40), W.BLUE)
    w.part = "lance"
    q = c + lean * 92 + s * 30 - ff * 40
    e = W.unit(f - UP * 0.02 - s * 0.10)
    stick(w, q, q + e * 236, 9, 9, W.BLUE)
    hoop(w, q + e * 236, e, UP, 9, 6, 11, 5, (hue,), tilt=0.5)
    w.part = "oar"
    for k in range(5):                                            # ten of them rowing
        x = 116 - 41 * k
        for m in (-1, 1):
            z, y = side(x, 1.0)
            r = o + f * x + UP * 14 + s * 15 * m
            person(w, r, W.unit(UP - f * 0.25), W.unit(-f - UP * 0.25), hue, W.BLUE, (1.5, 1.5), 0.62)
            w.part = "oar"
            h0 = r + UP * 42 + s * 8 * m
            far = 118 if (S @ s) * m * -g > 0 else 62
            h1 = o + f * (x + 24) + s * m * (z + far) + UP * (-22 if far > 100 else 46)
            stick(w, h0, h1, 5, 5, C if hue != C else W.BLUE)
            if far > 100:
                w.plate(h1, W.unit(UP + s * 0.2), W.unit(h1 - h0), (15, 5, 36), W.BLUE)
    for k in range(2):                                            # and two playing the oboe
        c = o - f * 76 + UP * 46 + s * (13 * (2 * k - 1))
        person(w, c - UP * 24, UP, f, C if hue != C else A, hue, (1.5, 1.4), 0.66)
        w.part = "oboe"
        a = c + UP * 33 + f * 11
        stick(w, a, a + f * 26 - UP * 13, 5, 7, C)
    w.part = "flag"
    p = o + f * 192 + UP * 56
    stick(w, p, p + UP * 82, 5, 5, W.BLUE)
    for k in range(3):
        w.plate(p + UP * (68 + 3 * math.sin(2 * k)) - f * (15 + 25 * k), W.unit(s + f * 0.3 * math.cos(2 * k)), f, (30, 4, 24), hue if k % 2 == 0 else W.BLUE)


def boats(w):
    boat(w, 1, C, B)
    boat(w, -1, B, C)


def quay(w):
    n = 27
    for g in (-1, 1):
        a = 0.53                                                  # the canal is this wide
        rad, off = (R + 34) * math.cos(a), (R + 34) * math.sin(a)
        m = 54
        for k in range(m):
            t = math.tau * k / m
            u = UP * math.cos(t) + F * math.sin(t)
            f = F * math.cos(t) - UP * math.sin(t)
            w.part = "stone"
            c = u * rad + S * off * g
            w.plate(c - u * 8 - S * 10 * g, W.unit(u * 0.25 - S * g), f, (52, 11, math.tau * rad / m * 0.97), C if k % 3 else W.BLUE)
            w.plate(c + S * 20 * g + u * 14, W.unit(u * math.cos(a) + S * g * math.sin(a)), f, (44, 9, math.tau * rad / m * 0.97), A)
        for k in range(96):                                       # the whole town, less the baker
            if k * 7 % 5 == 0:
                continue
            t = math.tau * (k + 0.3 * math.sin(3 * k)) / 96
            u = UP * math.cos(t) + F * math.sin(t)
            d = W.unit(u * math.cos(a + 0.05) + S * g * math.sin(a + 0.05))
            person(w, d * (R + 46), d, W.unit(turned(d, -S * g)), (A, B, W.BLUE, C)[k % 4], (C, A, B, W.BLUE)[k % 4], ((2.7, 2.7), (0.4, 2.6), (0.4, 0.4), (1.8, 0.4))[k % 4], 0.60)
        for k in range(n):
            t = math.tau * (k + 0.5 * (g > 0)) / n
            u = UP * math.cos(t) + F * math.sin(t)
            q = 0.80
            d = W.unit(u * math.cos(q) + S * g * math.sin(q))
            f = turned(d, -S * g)
            s = np.cross(d, f)
            c = d * (R + 10)
            hue = (C, B, A, B)[(k * 2 + (g > 0)) % 4]
            fl = 3 + k % 3
            for h in range(fl):
                w.part = "wall"
                for e in (-1, 1):
                    w.plate(c + d * (28 + 52 * h) + s * 21 * e, f, d, (40, 9, 50), hue if (h + e + k) % 5 else W.BLUE)
                    w.plate(c + d * (28 + 52 * h) + s * 42 * e - f * 28, s * e, f, (50, 8, 50), hue)
                w.part = "pane"
                for e in (-1, 1):
                    w.plate(c + d * (30 + 52 * h) + s * 20 * e + f * 7, f, d, (19, 5, 30), W.BLUE if hue == C else C)
            w.part = "roof"
            for h in range(2):
                w.plate(c + d * (52 * fl + 12 + 16 * h) - f * (6 + 26 * h), W.unit(d + f * 0.6), s, (32, 8, 92), B if hue != B else C)
    # and a string of little flags from one side to the other
    for k in range(12):
        t = math.tau * (k + 0.5) / 12
        u = UP * math.cos(t) + F * math.sin(t)
        f = F * math.cos(t) - UP * math.sin(t)
        w.part = "flag"
        for m in range(15):
            z = -266 + 38 * m
            w.plate(u * (R + 336 - 108 * (1 - (z / 285) ** 2) - 0.00115 * z * z) + S * z, f, u, (25, 4, 32), (C, B, A)[(m + k) % 3])


def sea(w):
    def paint(d, i, h):
        a = abs(d @ S)
        if a < 0.50:
            return ("sea", A if (i + h) % 7 else W.BLUE, (i + h) % 6 == 0, 0)
        if a < 0.62:
            return None
        return ("land", C if d @ S > 0 else B, (i + h) % 2 == 0 and a > 0.83, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    boats(w)
    quay(w)
    sea(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    boats(w)
    quay(w)
    sea(w)
    core(w)
    air.fill(w, "trumpet", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "lance", "shield", "oboe", "hat", "arm", "man", "ladder", "oar", "flag", "hull", "stone", "pane", "wall", "roof", "sea", "land", "core", "core")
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
    "whole": look(S * 520 + F * 520 + UP * 1080, UP * 520, 104, UP),
    "joust": look(UP * (R + 330) + S * 330 + F * 60, UP * (R + 210), 104, UP),
    "lance": look(UP * (R + 330) - F * 330 + S * 130, UP * (R + 200) + F * 140 - S * 20, 104, UP),
    "low": look(UP * (R + 100) + F * 420 + S * 20, UP * (R + 150), 104, UP),
    "quay": look(lane(-1.0, 190, 130)[0], lane(-0.1, 0, 130)[0], 104, lane(-0.7)[1]),
    "far": look(-S * 760 - F * 660 + UP * 640, UP * 240, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Heiscomingdown", "cytoplasm": ("Puddle", "streams"), "sky": "Askingforafriend"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Ocotillo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hydrochoerus", "Space", 4), ("Salamander", "Time", 4), ("Paddlefish", "Mass", 4), ("WaterBug", "Charge", 4), ("Argyroneta", "Time", 4))]
HIVES = []
