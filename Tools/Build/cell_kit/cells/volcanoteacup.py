"""A volcano that is trying very hard to be a teacup.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "volcanoteacup"
SEED = 4698
NAME = "It Has Been Asked to Tea"
DESCRIPTION = "It has always wanted to be asked. It has got a handle now, they made it one out of a viaduct. The lava has gone brown and it has let it stand. An island is the saucer. Somebody has put in a lump of an iceberg and it went very quiet. The little hills are cakes. There is a spoon standing up in it and a man in a silver suit is stirring. It must not slurp. Everybody has got their little finger out and a helmet on. It is doing so well. There is just a bit of a rumble under the table, and the old lady says, one lump or two. Fly round under the handle, over the lip and across the top, past the spoon, and down between the cakes."
ORIGIN = {
    "maker": "a volcano that was asked",
    "today": "an island for a saucer, and little hills",
    "needs": "not to slurp",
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
    """the island is the saucer"""
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    return table(d, 470, 0.4) + 34 * smooth(0.72, 0.95, a) * (1 - smooth(1.0, 1.15, a))


def cup_r(y):
    return 96 + 118 * (y / 300) ** 0.55


def cup(w):
    """it has always wanted to be asked"""
    w.part = "foot"
    for h in range(2):
        hoop(w, G(0, 12 + 22 * h, 0), UP, F, 92 - 8 * h, 14, 21, 18, (C,), tilt=0.1)
    for i in range(13):
        y = 40 + 21.5 * i
        r = cup_r(y - 30)
        n = max(12, round(math.tau * r / 44))
        w.part = "cup"
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            o = F * math.cos(a) + S * math.sin(a)
            lava = math.sin(3 * a) > 0.55 and i > 9 - 6 * math.sin(3 * a)
            hue = C if i == 12 else (W.BLUE if i in (3, 11) else B)
            w.plate(G(0, y, 0) + o * r, W.unit(o - UP * 0.34), W.unit(np.cross(UP, o)), (21, 17, math.tau * r / n * 0.94), hue)
            if i in (5, 7) and j % 4 == 0:                        # little roses, somebody has painted
                w.part = "rose"
                w.plate(G(0, y + 10, 0) + o * (r + 15), o, UP, (21, 9, 21), C)
                w.part = "cup"
    w.part = "tea"                                                # the lava has gone brown
    for i in range(5):
        r = 18 + 36 * i
        n = max(3, round(math.tau * r / 46))
        for j in range(n):
            a = math.tau * (j + 0.4 * i) / n
            o = F * math.cos(a) + S * math.sin(a)
            w.plate(G(0, 262, 0) + o * r, UP, o, (34, 11, math.tau * r / n * 0.86 if i else 26), C if (i + j) % 6 else W.BLUE)


def handle(w):
    """they made it one, out of a viaduct"""
    n = 17
    for i in range(n):
        a = -1.25 + 2.55 * (i + 0.5) / n
        o = F * math.cos(a) + UP * math.sin(a)
        c = G(182, 168, 0) + o * 118
        v = W.unit(F * -math.sin(a) + UP * math.cos(a))
        w.part = "handle"
        w.plate(c, o, v, (54, 17, 118 * 2.55 / n * 0.95), A)
        for e in (-1, 1):
            w.plate(c + o * 14 + S * 24 * e, o, v, (8, 14, 118 * 2.55 / n * 0.9), W.BLUE)
        if 5 < i < 15 and i % 3 == 1:
            w.part = "train"
            w.plate(c + o * 27, o, v, (22, 26, 24), C)


def spoon(w):
    """and a man in a silver suit is stirring"""
    v = W.unit(UP - F * 0.42 + S * 0.36)
    c = G(-40, 268, 34)
    s = W.unit(np.cross(v, UP))
    w.part = "spoon"
    for i in range(8):
        w.plate(c + v * (18 + 33 * i), W.unit(np.cross(s, v)), v, (15 + (6 if i > 5 else 0), 10, 31), W.BLUE)
    hoop(w, c + v * 300, W.unit(np.cross(s, v)), v, 23, 8, 12, 10, (W.BLUE,), tilt=0)
    w.part = "man"
    person(w, G(74, 270, -112), UP, W.unit(-F * 0.6 + S * 0.6), W.BLUE, A, (1.4, 1.4), 0.8)
    w.part = "ice"                                                # it went very quiet
    for i, (x, y, z, k) in enumerate(((88, 288, 60, 1.0), (52, 282, 100, 0.7), (112, 283, 18, 0.65))):
        w.plate(G(x, y, z), W.unit(UP + F * 0.2 * (i - 1)), S, (56 * k, 52 * k, 54 * k), A)
    w.part = "steam"
    for g in range(3):
        for i in range(15):
            a = 1.1 * i + 2.1 * g
            y = 300 + 23 * i
            c = G(-20 + 66 * math.cos(2.1 * g) + 30 * math.sin(0.55 * i + g), y, 66 * math.sin(2.1 * g) + 24 * math.cos(0.5 * i))
            w.plate(c, W.unit(F * math.cos(a) + S * math.sin(a)), UP, (30 - i, 9, 21), W.BLUE)


def cakes(w):
    """the little hills"""
    for k in range(9):
        a = 0.62 + math.tau * k / 9.0
        o = F * math.cos(a) + S * math.sin(a)
        c = UP * BASE + o * 330
        r = 46
        for h in range(3):
            w.part = "cake"
            hoop(w, c + UP * (11 + 20 * h), UP, F, r - 2 * h, 9, 19, 12, ((A, B, C)[k % 3] if h != 1 else W.BLUE,), tilt=0.02)
        w.part = "icing"
        for i in range(3):
            q = math.tau * i / 3 + k
            w.plate(c + UP * 70 + (F * math.cos(q) + S * math.sin(q)) * 19, UP, F * math.cos(q) + S * math.sin(q), (32, 10, 32), W.BLUE)
        w.part = "cherry"
        w.plate(c + UP * 88, UP, F, (20, 21, 20), (C, C, A)[k % 3])
    for k in range(12):                                           # little finger out, and a helmet on
        a = 0.36 + math.tau * k / 12.0
        o = F * math.cos(a) + S * math.sin(a)
        if abs(math.sin(4.5 * (a - 0.62))) < 0.2:
            a += 0.12
            o = F * math.cos(a) + S * math.sin(a)
        c = UP * BASE + o * 418
        c = W.unit(c) * (rise(W.unit(c)) + 1)
        w.part = "guest"
        person(w, c, W.unit(c), turned(W.unit(c), -o), (B, A, W.BLUE, C)[k % 4], (C, W.BLUE, B, A)[k % 4], (1.7, 0.4), 0.95)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.4

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k // 3 % 3], (C, B, B)[k // 3 % 3], 1 + k % 2, 0.9)
        elif k % 3 == 1:                                          # volcanoes who were not asked
            w.part = "small"
            for h in range(3):
                hoop(w, c + d * (13 + 24 * h), d, f, 44 - 12 * h, 9 - 2 * h, 25, 9, (B, W.BLUE, C)[h:h + 1], tilt=0.5)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A,), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 170, clear, put)

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        if a < 0.98:
            return ("saucer", C if 0.86 < a else (A if 0.36 < a < 0.44 or 0.7 < a < 0.77 else W.BLUE), 0.44 < a < 0.7 and (i + h) % 2 == 0, 0)
        if a < 1.35:
            return ("sea", A if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", (B, C, W.BLUE, B)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(4 * q + 3 * lat) > 0 else (B if lat > 0.4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    spoon(w)
    handle(w)
    cakes(w)
    cup(w)
    rest(w)
    core(w)
    air.fill(w, "teapot", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="cup")
    land.first(w, "man", "spoon", "ice", "train", "rose", "cherry", "icing", "guest", "cake", "handle", "foot", "cup", "tea", "steam", "window", "door", "house", "roof", "small", "tree", "saucer", "sea", "land", "core", "core")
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
    "whole": look(F * 700 + UP * 940 + S * 480, UP * 620, 104, UP),
    "in": look(G(-250, 480, -210), G(20, 262, 30), 106, UP),
    "handle": look(G(260, 120, -300), G(230, 190, 0), 106, UP),
    "cakes": look(G(-235, 128, -250), G(-330, 50, 90), 106, UP),
    "low": look(G(350, 96, 340), G(60, 190, 0), 106, UP),
    "steam": look(G(-150, 330, 170), G(0, 560, -30), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Steam", "cytoplasm": ("Kitchen", "clumps"), "sky": "Afterglow"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecobius", "Charge", 4), ("Panda", "Mass", 2), ("Macrotermes", "Space", 4), ("Babirusa", "Time", 4), ("Bison", "Mass", 2))]
HIVES = []
