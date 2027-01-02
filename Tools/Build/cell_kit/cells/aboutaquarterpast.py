"""Two men on ropes painting the hands of the biggest clock in the country, and it is still going.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "aboutaquarterpast"
SEED = 4569
NAME = "Mind Out, It Is Nearly Quarter Past"
DESCRIPTION = "The outside of a clock tower, with four white faces as big as houses, and three people hanging in front of one of them on ropes with buckets and brushes, giving the hands a new coat. It does not stop for them. Every minute the big hand jumps, and every quarter of an hour somebody has to move over. Fly round all four faces, and then up into the bells."
ORIGIN = {
    "maker": "a clockmaker who was never once late",
    "today": "four faces that have to agree",
    "needs": "somebody to do the backs of the hands as well",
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


def rise(d):
    return table(d, 470, 0.9)


HW = 128                                                          # half as wide as the tower is
FY, FR = 316, 104                                                 # the middle of a face, and how big


def tower(w):
    for a, b in ((F, S), (S, -F), (-F, -S), (-S, F)):             # out of this wall, and along it
        w.part = "wall"
        for h in range(7):
            for i in range(6):
                t = -HW + 256 * (i + 0.5) / 6
                if h < 4 and abs(t) < 44:                         # an arch that you can go in by
                    continue
                w.plate(G(0, 15 + 28 * h, 0) + a * HW + b * t, a, b, (27, 14, 41), B if (i + h) % 4 else W.BLUE)
        for i in range(5):
            q = math.pi * (i + 0.5) / 5
            w.plate(G(0, 92 + 48 * math.sin(q), 0) + a * (HW + 9) + b * 50 * math.cos(q), a, -b * math.sin(q) + UP * math.cos(q), (13, 13, 30), C)
        w.part = "frame"
        for t in (-HW + 7, HW - 7):
            for h in range(5):
                w.plate(G(0, 222 + 45 * h, 0) + a * (HW + 2) + b * t, a, UP, (22, 22, 44), B if h % 2 else C)
        for y in (204, 432):
            for i in range(7):
                w.plate(G(0, y, 0) + a * (HW + 6) + b * (-HW + 256 * (i + 0.5) / 7), UP, b, (36, 15, 35), C)
        c = G(0, FY, 0) + a * (HW + 2)
        w.part = "face"
        for r, n, wd in ((94, 30, 19), (72, 24, 21), (49, 16, 21), (27, 10, 19)):
            for j in range(n):
                q = math.tau * (j + 0.5) / n
                o = UP * math.cos(q) + b * math.sin(q)
                w.plate(c + o * r, a, np.cross(a, o), (wd, 7, math.tau * r / n * 0.96), W.BLUE)
        w.part = "figure"
        for j in range(60):
            q = math.tau * j / 60
            o = UP * math.cos(q) + b * math.sin(q)
            if j % 5 == 0:
                w.plate(c + o * 84 + a * 8, a, o, (13 if j % 15 else 20, 7, 25), B)
            else:
                w.plate(c + o * 97 + a * 7, a, o, (4, 5, 9), B)
        for j in range(24):
            q = math.tau * (j + 0.5) / 24
            o = UP * math.cos(q) + b * math.sin(q)
            w.plate(c + o * 110 + a * 6, a, np.cross(a, o), (12, 14, 28), C)
        w.part = "hand"                                           # nearly quarter past ten, and it is right. You are looking
        right = np.cross(UP, -a)                                  # at it from outside
        for q, L, k in ((math.tau * 13.6 / 60, 98, 11), (math.tau * (10 + 13.6 / 60) / 12, 62, 17)):
            o = UP * math.cos(q) + right * math.sin(q)
            z = 17 if L > 80 else 25
            for i in range(4):
                w.plate(c + a * z + o * L * (i - 0.3) / 4, a, o, (k * (1.25 - 0.17 * i), 7, L / 4 * 1.0), A)
        hoop(w, c + a * 21, a, UP, 7, 6, 9, 14, (C,))


def belfry(w):
    w.part = "frame"
    for i in range(6):
        for j in range(6):
            if 0 < i < 5 and 0 < j < 5:
                continue
            w.plate(G(-100 + 40 * i, 446, -100 + 40 * j), UP, F, (39, 11, 39), W.BLUE if (i + j) % 2 else C)
    for x in (-1, 1):
        for z in (-1, 1):
            for h in range(3):
                w.plate(G(100 * x, 470 + 36 * h, 100 * z), F, UP, (30, 30, 35), B)
            for h in range(3):
                w.plate(G(118 * x, 586 - 4 * h + 18 * h, 118 * z), F, UP, (24 - 7 * h, 24 - 7 * h, 20), C)
    for a, b in ((F, S), (S, -F), (-F, -S), (-S, F)):
        for i in range(7):
            q = math.pi * (i + 0.5) / 7
            w.plate(G(0, 512 + 52 * math.sin(q), 0) + a * 100 + b * 80 * math.cos(q), a, -b * math.sin(q) * 0.7 + UP * math.cos(q), (15, 26, 34), C if i % 2 else B)
    w.part = "bell"
    for x, z, k in ((0, 0, 1.5), (62, 0, 0.7), (-62, 0, 0.7), (0, 66, 0.75), (0, -66, 0.75)):
        for h in range(4):
            hoop(w, G(x, 548 - 21 * h * k, z), UP, F, (10, 21, 26, 36)[h] * k, (6, 9, 10, 12)[h] if k > 1 else (5, 6, 7, 8)[h], 22 * k, 7, (A, A, W.BLUE) if h < 3 else (C,), tilt=(1.0, 0.25, 0.1, 0.6)[h], off=0.5 * (h % 2))
        w.plate(G(x, 548 - 74 * k, z), UP, F, (10 * k, 14 * k, 10 * k), W.BLUE)
    w.part = "roof"
    for h in range(6):
        r = 112 - 19 * h
        m = (16, 14, 12, 9, 6, 4)[h]
        for j in range(4):
            a, b = ((F, S), (S, -F), (-F, -S), (-S, F))[j]
            m = (6, 5, 4, 3, 2, 1)[h]
            for i in range(m):
                w.plate(G(0, 596 + 13.5 * h, 0) + a * r + b * (-r + 2 * r * (i + 0.5) / m), W.unit(a * 0.6 + UP), b, (21, 7, 2 * r / m * 0.94), B if (i + h) % 3 else W.BLUE)


def painters(w):
    c = G(0, FY, 0) + F * (HW + 2)
    right = np.cross(UP, -F)
    for i, (x, y, arm, hue) in enumerate(((78, 34, (2.0, 0.6), C), (18, 58, (0.5, 2.0), B), (-58, 44, (2.2, 0.4), C), (40, -56, (1.4, 0.4), B))):
        q = c + F * 42 + right * x + UP * y
        w.part = "painter"
        person(w, q - UP * 26, UP, -F, hue, A if hue == C else C, arm, 0.86)
        w.part = "bucket"
        hoop(w, q - UP * 34 + right * 22, UP, F, 7, 6, 14, 6, (A,))
        w.part = "rope"
        top = c + F * 44 + right * x + UP * 124
        for e in (-1, 1):
            stick(w, q - UP * 26 + right * 13 * e, top + right * 4 * e, 4, 4, W.BLUE)
        w.plate(q - UP * 28, UP, right, (17, 5, 40), W.BLUE)
        w.plate(top - F * 12, UP, F, (13, 11, 46), C)
    w.part = "pigeon"                                             # one of them has sat down on the big hand
    q = math.tau * 13.6 / 60
    p = c + F * 26 + (UP * math.cos(q) + right * math.sin(q)) * 58
    w.plate(p + UP * 11, UP, right, (10, 11, 20), B)
    w.plate(p + UP * 20 + right * 9, UP, right, (7, 9, 8), B)


def town(w):
    w.part = "people"
    n = 0
    for i in range(130):
        a, r = 2.39996 * i, 150 + 25 * math.sqrt(i)
        x, z = r * math.cos(a), r * math.sin(a)
        if max(abs(x), abs(z)) < HW + 34 or r > 416:
            continue
        n += 1
        person(w, G(x, 4, z), UP, W.unit(-F * x - S * z), (A, B, C)[n % 3], (C, A, B)[n % 3], (2.7, 0.4) if n % 4 == 0 else (0.4, 0.4), 0.8 if n % 3 else 0.52)
    w.part = "tram"
    for e in (-1, 1):
        for i in range(3):
            c = G(-86 + 84 * i, 4, 262 * e)
            w.plate(c + UP * 30, UP, F, (42, 40, 80), A)
            w.plate(c + UP * 56, UP, F, (38, 9, 76), W.BLUE)
            for s in (-1, 1):
                for j in range(3):
                    w.plate(c + UP * 38 + S * 23 * s + F * 25 * (j - 1), S, F, (17, 5, 18), C)
        for j in range(16):
            w.plate(G(-390 + 52 * j, 5, 262 * e + 18) if math.hypot(-390 + 52 * j, 262) < 440 else G(-86, 5, 262 * e + 18), UP, F, (6, 5, 50), W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.6

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (B, A, C, B)[k % 4], (C, B, W.BLUE, W.BLUE)[k % 4], 1.4, 2 + k % 3, C if k % 4 != 2 else A)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("square", W.BLUE if (i + h) % 3 else A, (i + h) % 4 == 0, 0)
        return ("streets", (A if d @ F > 0 else B) if (i + h) % 3 == 0 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(math.sin(6 * q)) < 0.2 and abs(lat) < 0.9 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tower(w)
    belfry(w)
    painters(w)
    town(w)
    core(w)
    air.fill(w, "clock", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="wheel")
    land.first(w, "pigeon", "painter", "bucket", "rope", "hand", "figure", "bell", "face", "frame", "wall", "roof", "people", "tram", "window", "house", "roof", "square", "streets", "core", "core")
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
    "whole": look(F * 620 + S * 420 + UP * 1010, UP * 740, 104, UP),
    "face": look(G(330, 330, 40), G(120, 316, 0), 96, UP),
    "painters": look(G(214, 300, -128), G(138, 330, 30), 104, UP),
    "bells": look(G(0, 380, 0), G(0, 560, 0), 108, F),
    "arch": look(G(260, 97, -7), G(0, 150, 0), 106, UP),
    "far": look(-F * 640 - S * 620 + UP * 1000, UP * 700, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Clockwork", "cytoplasm": ("Feather", "streams"), "sky": "Barometer"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BirdOfParadise", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paradisaea", "Time", 4), ("ViolinBeetle", "Mass", 4), ("Hornet", "Space", 4), ("PeacockSpider", "Charge", 4), ("Theraphosa", "Time", 4))]
HIVES = []
