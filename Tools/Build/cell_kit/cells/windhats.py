"""The wind is in a hat shop.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "windhats"
SEED = 4711
NAME = "I Will Know It When I See It"
DESCRIPTION = "It has been in since ten. It has tried on everything and put none of it back. The bowlers are going round the lamp. The lady says that it is a medium and it says it is a gale. A sombrero has got out. Straw ones are no good to it, they only fly off. It wants something that will make it look like a breeze. A bishop came in for a new one and has lost the old. There are eleven boxes left on the top shelf, and the ladder. Fly in at the door, round in the middle of them all with the wind, up past the shelves, and out after the sombrero."
ORIGIN = {
    "maker": "a gale, who wants to look like a breeze",
    "today": "a hat shop, with everything on the shelves",
    "needs": "something in a medium",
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
    return table(d, 456, 0.46)


RM = 318.0                                                        # it is a round shop
H = 430.0


def hat(w, c, u, f, kind, k, hue, band):
    s = np.cross(u, f)
    n, brim, crown, top = ((9, 34, 19, 30), (9, 62, 17, 26), (8, 27, 17, 62), (9, 44, 21, 18), (7, 0, 20, 44))[kind]
    w.part = "crown"
    rows = max(1, round(top / 21))
    for h in range(rows):
        r = crown * (1 - (0.34 * h / rows if kind in (0, 1) else 0.62 * h / rows if kind == 4 else 0))
        hoop(w, c + u * (5 + top * (h + 0.5) / rows) * k, u, f, r * k, n, top / rows * k, 8 * k, (band,) if h == 0 else (hue,), tilt=0.1 if kind != 4 else 0.4)
    w.plate(c + u * (6 + top) * k, u, f, (crown * 1.2 * k, 7 * k, crown * 1.2 * k), hue)
    if brim:
        w.part = "brim"
        r = (brim + crown) / 2
        hoop(w, c + u * 3 * k, u, f, r * k, max(9, round(math.tau * r / 19)), 7 * k, (brim - crown + 9) * k, (hue,), tilt=0)
    if kind == 3:
        w.part = "feather"
        for i in range(3):
            w.plate(c + (s * 23 + u * (20 + 17 * i) - f * 9 * i) * k, s, W.unit(u - f * 0.5), (11 * k, 6 * k, 18 * k), band)


def wind(w):
    """it has been in since ten"""
    n = 118
    for k in range(n):                                            # it goes round and round, and it is wide at the top
        q = k / n
        a = 0.62 * k
        r = 52 + 128 * q ** 1.2
        y = 22 + 330 * q
        o = F * math.cos(a) + S * math.sin(a)
        c = G(0, y, 0) + o * r + F * 22 * math.sin(3 * q * 2)
        w.part = "wind"
        w.plate(c, W.unit(o - UP * 0.36), W.unit(np.cross(UP, o) + UP * 0.12), (19, 8, 0.62 * r * 0.72), A if k % 5 else W.BLUE)
    for k in range(27):                                           # and it has put none of it back
        a = 2.39996 * k
        q = (k + 0.5) / 27
        r = 112 + 118 * q ** 0.8 + 14 * math.sin(3 * k)
        c = G(math.cos(a) * r, 52 + 320 * ((k * 0.618) % 1), math.sin(a) * r)
        o = F * math.cos(a) + S * math.sin(a)
        u = W.unit(UP + o * 0.7 * math.sin(k) + np.cross(UP, o) * 0.5 * math.cos(2 * k))
        hat(w, c, u, turned(u, o), k % 5, 1.0, (B, C, B, C, A)[k % 5], (W.BLUE, B, C)[k % 3])
    m = G(0, 385, 0)                                              # a face, and the one that it has on
    w.part = "eye"
    for e in (-1, 1):
        w.plate(m + F * 158 + S * 34 * e - UP * 34, F, UP, (19, 11, 25), C)
    w.part = "mouth"
    hoop(w, m + F * 160 - UP * 92, F, UP, 24, 9, 12, 11, (C,), tilt=0)
    hat(w, G(0, 378, 0), W.unit(UP + S * 0.12), F, 0, 3.6, B, C)


def shop(w):
    n = 44
    for j in range(n):
        a = math.tau * (j + 0.5) / n
        o = F * math.cos(a) + S * math.sin(a)
        t = np.cross(UP, o)
        gap = abs(math.remainder(a, math.tau)) < 0.3
        for h in range(9):
            y = 24 + 47 * h
            if gap and h < 6 or h in (3, 4, 5) and j % 11 in (4, 5, 6) and not gap:
                continue
            w.part = "wall"
            w.plate(UP * (BASE + y) + o * (RM + 36), o, UP, (math.tau * (RM + 36) / n * 0.95, 12, 45), B if (j + h) % 4 else W.BLUE)
        if gap or j % 11 in (4, 5, 6):
            continue
        for h in range(5):                                        # eleven boxes left
            w.part = "shelf"
            y = 58 + 82 * h
            w.plate(UP * (BASE + y) + o * (RM + 4), UP, t, (46, 9, math.tau * RM / n * 0.95), C)
            if (j * 3 + h) % 5 == 0 or h == 4 and j % 3 == 0:
                w.part = "box"
                hoop(w, UP * (BASE + y + 22) + o * (RM + 3), UP, o, 17, 8, 30, 8, ((A, B)[j % 2], W.BLUE), tilt=0)
            elif (j + h) % 4 == 1 and h < 4:
                hat(w, UP * (BASE + y + 6) + o * (RM + 1), UP, -o, (0, 2, 4)[(j + h) % 3], 0.72, (A, C, B)[(j + 2 * h) % 3], W.BLUE)
    w.part = "ladder"
    a = 2.2
    o = F * math.cos(a) + S * math.sin(a)
    t = np.cross(UP, o)
    v = W.unit(UP * 4 + o)
    b = UP * BASE + o * (RM - 118)
    for i in range(9):
        for e in (-1, 1):
            w.plate(b + v * (20 + 40 * i) + t * 17 * e, t, v, (7, 9, 38), W.BLUE)
        w.plate(b + v * (20 + 40 * i), W.unit(np.cross(v, t)), t, (6, 7, 27), W.BLUE)
    w.part = "lady"                                               # it is a medium
    person(w, G(196, 0, -112), UP, W.unit(-F + S * 0.5), C, B, (0.8, 2.2), 1.1)
    w.part = "lady"
    person(w, G(176, 0, 142), UP, W.unit(-F - S * 0.4), B, B, (2.7, 2.7), 1.05)            # a bishop
    w.part = "entrance"
    for e in (-1, 1):
        for h in range(6):
            w.plate(G(RM + 46, 24 + 47 * h, 116 * e), F, UP, (30, 30, 45), C)
        v = W.unit(F + S * 0.5 * e)
        for h in range(3):
            for i in range(2):
                w.plate(G(RM + 74, 50 + 92 * h, 116 * e) + v * (22 + 44 * i), W.unit(np.cross(v, UP)), UP, (42, 9, 90), A if h % 2 else W.BLUE)
    w.part = "sign"
    for i in range(5):
        w.plate(G(RM + 52, 318, 47 * (i - 2)), F, S, (52, 14, 45), C if i % 2 == 0 else W.BLUE)


def out(w):
    """a sombrero has got out"""
    for k in range(12):
        t = 0.98 + 0.125 * k
        p, d, f, s = at_(t, 80 * math.sin(1.3 * k), 60 + 74 * abs(math.sin(1.1 * k)))
        u = W.unit(d + f * 0.6 * math.sin(2 * k) + s * 0.5 * math.cos(k))
        hat(w, p, u, turned(u, f), 1 if k in (0, 5) else k % 5, 2.0 if k == 0 else 1.15, (C, B, A)[k % 3], (B, W.BLUE, C)[k % 3])
    for k in range(4):
        p, d, f, s = at_(1.05 + 0.3 * k, 50 * (-1) ** k, 0)
        w.part = "folk"
        v = W.unit(d + f * 0.3)
        person(w, d * (rise(d) + 1), v, turned(v, f), (A, B, C)[k % 3], W.BLUE, (2.2, 2.2), 1.0)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return d @ UP > 0.6 or abs(z) < 130 and 0 < t < 2.5

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (C, W.BLUE, A)[k // 2 % 3], (B, A, C)[k // 2 % 3], 1 + k % 3 // 2, 0.95)
        else:
            v = W.unit(d + f * 0.25)
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + v * (32 + 19 * h), v, W.unit(np.cross(np.cross(v, f), v)), r, 7, 21, 8, (A, A, W.BLUE) if k % 4 else (C, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 20), C)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if d @ UP > 0.72:
            return ("floor", W.BLUE if (i + h) % 2 else B, False, 0)
        if abs(z) < 92 and 0 < t < 2.6:
            return ("road", W.BLUE, False, 0)
        return ("land", (B, A, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (B, 0) if lat > 0.35 or abs(lat) < 0.14 else (C if lat < 0 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    wind(w)
    out(w)
    shop(w)
    rest(w)
    core(w)
    air.fill(w, "hat", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="feather")
    land.first(w, "feather", "eye", "mouth", "crown", "brim", "wind", "lady", "folk", "ladder", "box", "shelf", "sign", "entrance", "wall", "window", "door", "house", "roof", "tree", "floor", "road", "land", "core", "core")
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
    "whole": look(F * 760 + UP * 960 + S * 420, UP * 600, 104, UP),
    "in": look(G(290, 150, 0), G(-60, 230, 0), 108, UP),
    "up": look(G(-196, 40, 214), G(30, 330, -20), 108, UP),
    "down": look(G(-170, 452, -170), G(60, 120, 40), 106, UP),
    "out": look(at_(0.8, 210, 330)[0], at_(1.5, 0, 90)[0], 106, at_(1.3)[1]),
    "shelf": look(G(20, 250, 262), G(-260, 200, 60), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Swirl", "cytoplasm": ("Parade", "streams"), "sky": "Twilight"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Archaeopteryx", "Mass", 4), ("Quetzalcoatlus", "Time", 2), ("Rhamphorhynchus", "Charge", 4), ("Tapejara", "Space", 2), ("Drongo", "Time", 4))]
HIVES = []
