"""An old volcano telling the others about when it was somebody.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "oldvolcano"
SEED = 4737
NAME = "I Was in All the Papers"
DESCRIPTION = "An old volcano is telling the young ones about the time it went off. It is doing it with its hands. The young ones have all heard it. They are sitting round in a ring with their knees drawn up, and one is asleep, and one has started to smoke and been told not to."
ORIGIN = {
    "maker": "an old volcano, with its hands",
    "today": "nine young ones, who have all heard it",
    "needs": "one of them to put that out",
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
    return R + 12 + 6 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def round_(a, r):
    """a place on the ring"""
    d = W.unit(UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r))
    return d * rise(d), d, turned(d, UP)


def cone(w, c, u, f, r0, r1, h, hue, part, streak=None, bare=()):
    s = np.cross(u, f)
    n = max(3, round(h / 34))
    for i in range(n):
        q = (i + 0.5) / n
        r = r1 + (r0 - r1) * (1 - q) ** 1.35
        m = max(7, round(math.tau * r / 40))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            b = math.remainder(a, math.tau)
            if any(math.hypot(b - x, (q - y) * 1.7) < g for x, y, g in bare):
                continue
            o = f * math.cos(a) + s * math.sin(a)
            run = streak is not None and math.cos(5 * a + 1.5 * math.sin(4 * q)) > 0.72 and abs(b) > 0.75
            w.part = part
            w.plate(c + u * h * q + o * r, W.unit(o + u * 0.55), W.unit(u - o * 0.55), (math.tau * r / m * 0.95, 14, h / n * 1.16), streak if run else (hue if (i * 2 + j) % 6 else W.BLUE))
    w.part = part
    hoop(w, c + u * (h + 4), u, f, r1 + 3, max(6, round(math.tau * r1 / 24)), 13, 14, (W.BLUE, hue), tilt=0)


def old(w):
    """the time it went off"""
    c = UP * (rise(UP) - 6)
    f = W.unit(F + S * 0.15)
    s = np.cross(UP, f)
    cone(w, c, UP, f, 192, 58, 372, B, "old", C, ((-0.34, 0.56, 0.17), (0.34, 0.56, 0.17), (0.0, 0.3, 0.2)))
    def skin(q, a, out=0):
        r = 58 + 134 * (1 - q) ** 1.35 + out
        return c + UP * 372 * q + (f * math.cos(a) + s * math.sin(a)) * r
    w.part = "eye"
    for e in (-1, 1):
        o = W.unit(f * math.cos(0.32) + s * math.sin(0.32) * e)
        w.plate(skin(0.58, 0.32 * e, 2), W.unit(o + UP * 0.2), UP, (38, 13, 38), W.BLUE)
        w.plate(skin(0.57, 0.32 * e, 13), W.unit(o + UP * 0.2), UP, (15, 9, 17), B)
        w.part = "brow"
        for i in range(3):
            w.plate(skin(0.69 + 0.02 * i, e * (0.18 + 0.17 * i), 13), o, W.unit(np.cross(UP, o) * e + UP * 0.4), (17, 21, 25), W.BLUE)
        w.part = "eye"
    w.part = "beard"
    for i in range(11):
        for h in range(4 - abs(i - 5) // 2):
            a = 0.115 * (i - 5)
            w.plate(skin(0.30 - 0.075 * h, a, 15), W.unit(f * math.cos(a) + s * math.sin(a) + UP * 0.2), UP, (18, 15, 30), W.BLUE)
    w.part = "mouth"
    for i in range(5):
        w.plate(skin(0.385, 0.08 * (i - 2), 5), f, s, (22, 12, 15), C)
    for e in (-1, 1):                                             # it is doing it with its hands
        p = skin(0.42, 1.25 * e, 6)
        k = p + s * 128 * e + UP * 24 + f * 24
        h = k + UP * 122 + s * 34 * e
        for a, b in ((p, k), (k, h)):
            v = W.unit(b - a)
            L = float(np.linalg.norm(b - a))
            for i in range(4):
                w.part = "arm"
                hoop(w, a + v * L * (i + 0.5) / 4, v, f, 26, 7, L / 4 * 0.95, 12, (B, B, W.BLUE), tilt=0)
        w.part = "hand"
        w.plate(h + UP * 18, f, UP, (44, 24, 42), B)
        for i in range(5):
            x = (i - 2) / 2
            w.plate(h + UP * (54 - 9 * x * x) + s * 21 * x * 1.3, f, W.unit(UP + s * 0.7 * x), (10, 13, 36), W.BLUE if i % 2 else B)
    top = c + UP * 384                                            # and it went right up, like that
    w.part = "lava"
    for r, n, y in ((17, 5, -4), (42, 9, -9)):
        hoop(w, top + UP * y, UP, f, r, n, 10, 25, (C,), tilt=0)
    for k in range(26):
        a, q = 2.4 * k, (k + 1) / 26
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "spark"
        w.plate(top + UP * (24 + 176 * math.sin(2.1 * q)) + o * (12 + 120 * q), o, W.unit(UP * math.cos(2.1 * q) + o * 0.8), (12, 11, 25), C if k % 3 else W.BLUE)


def young(w):
    """sitting round in a ring with their knees drawn up"""
    for k in range(9):
        a = math.tau * k / 9 + 0.35
        c, d, f = round_(a, 0.92 + 0.03 * (k % 2))
        s = np.cross(d, f)
        size = 0.88 + 0.12 * (k * 5 % 3)
        asleep = k == 4
        u = W.unit(d + s * 0.36) if asleep else W.unit(d - f * 0.1 + s * 0.08 * math.sin(3 * k))
        hue = (C, A, C)[k % 3]
        h = 172 * size
        cone(w, c, u, f, 88 * size, 27 * size, h, hue, "young", None, ((-0.42, 0.62, 0.2), (0.42, 0.62, 0.2)))
        x = np.cross(u, f)
        for e in (-1, 1):
            o = W.unit(f * math.cos(0.42) + x * math.sin(0.42) * e)
            p = c + u * h * 0.62 + o * 49 * size
            w.part = "eye"
            if asleep:
                w.plate(p, W.unit(o + u * 0.4), np.cross(u, o), (7, 11, 27), W.BLUE)
            else:
                w.plate(p, W.unit(o + u * 0.4), u, (21, 11, 23), W.BLUE)
                w.plate(p + o * 9, W.unit(o + u * 0.4), u, (9, 8, 11), B)
            for (g0, y0), (g1, y1), n in (((60, 18), (112, 66), 2), ((112, 66), (132, 8), 2)):
                p0 = c + (f * g0 + x * 33 * e + d * y0) * size
                p1 = c + (f * g1 + x * 33 * e + d * y1) * size
                v = W.unit(p1 - p0)
                L = float(np.linalg.norm(p1 - p0))
                for i in range(n):
                    w.part = "knee"
                    w.plate(p0 + v * L * (i + 0.5) / n, W.unit(np.cross(v, x)), v, (26 * size, 24 * size, L / n * 0.95), hue if i or g0 > 70 else W.BLUE)
        top = c + u * (h + 9)
        if k == 6:                                                # and has been told not to
            for i in range(9):
                w.part = "smoke"
                hoop(w, top + d * (15 + 22 * i) + s * 15 * math.sin(0.9 * i), W.unit(d + s * 0.4 * math.cos(0.9 * i)), f, 14 + 3.4 * i, 7, 15, 9, (W.BLUE, W.BLUE, C), tilt=0.1)
        elif asleep:
            for i in range(3):
                q = top + d * (30 + 38 * i) + s * (18 + 20 * i)
                z = 8 + 4 * i
                w.part = "smoke"
                for y in (-1, 1):
                    w.plate(q + d * z * y, f, s, (6, 7, 2.4 * z), W.BLUE)
                w.plate(q, f, W.unit(d + s), (6, 7, 2.6 * z), W.BLUE)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.36

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (B, W.BLUE, C)[k // 2 % 3], (C, B, B)[k // 2 % 3], 1 + (k * 5 % 4) // 2, 0.97, A)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 200, clear, put)

    def paint(d, i, h):
        return ("land", ((C if d @ UP > 0.72 else (A if d @ UP > -0.1 else B)) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(5 * q + 3 * math.sin(3 * lat)) > 0.1 else (B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    old(w)
    young(w)
    rest(w)
    core(w)
    air.fill(w, "cloud", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "eye", "brow", "mouth", "beard", "hand", "spark", "smoke", "lava", "knee", "arm", "young", "old", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(F * 820 + UP * 960 + S * 260, UP * 560, 104, UP),
    "old": look(round_(0.2, 0.75)[0] * 1.38, UP * (R + 230), 106, UP),
    "ring": look(round_(2.0, 0.55)[0] * 1.36, round_(4.0, 0.92)[0] * 1.12, 108, UP),
    "asleep": look(round_(3.1, 0.45)[0] * 1.45, round_(math.tau * 4 / 9 + 0.35, 0.92)[0] * 1.16, 104, UP),
    "smoke": look(round_(math.tau * 6 / 9 + 0.9, 0.7)[0] * 1.45, round_(math.tau * 6 / 9 + 0.35, 0.92)[0] * 1.3, 104, UP),
    "over": look(UP * 1090 + F * 90, UP * 600 - F * 40, 104, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Flames", "cytoplasm": ("Cinders", "streams"), "sky": "Spiral"}
FLORA = [
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Diplodocus", "Charge", 2), ("Llama", "Space", 2), ("Styracosaurus", "Mass", 2), ("Pachycephalosaurus", "Time", 2), ("Dimetrodon", "Charge", 2))]
HIVES = []
