"""A mountain that is being made into a man on a horse, and so far there is only his face.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlyhisface"
SEED = 4551
NAME = "They Have Got as Far as His Nose"
DESCRIPTION = "A whole mountain being carved into one rider pointing over the head of his horse, begun by one man with a ladder and one box of dynamite, with the face finished, the arm half out of the rock, and four generations on ropes still working. Fly along the arm."
ORIGIN = {
    "maker": "a sculptor on their own, with a ladder and one box of dynamite",
    "today": "seventy five years so far",
    "needs": "about another hundred, they think",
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
    return table(d, 480, 0.95) + (0 if d @ UP > 0.62 else 26 * math.sin(5 * (d @ X) + 1) * math.cos(4 * (d @ Z)))


def crest(x):
    """how high the mountain still is, along its back"""
    if x < -300:
        return 210 + (x + 300) * 1.5
    if x < -40:
        return 236 + 22 * math.sin(x / 31)
    if x < 250:
        return 204
    return 188 - (x - 250) * 1.35


def wide(x, y):
    """and how thick"""
    k = max(0.0, 1 - abs(x + 20) / 430)
    return 58 + 92 * k ** 0.6 * (1 - y / 420) + 9 * math.sin(x / 47 + y / 29)


def line(x, y):
    """the horse is only a line of white paint, ninety feet high, so that they know where to go"""
    pts = ((40, 120), (110, 168), (176, 186), (214, 170), (268, 104), (272, 78), (246, 64), (206, 88), (178, 84), (166, 40), (150, 8))
    best = 999.0
    for (a, b), (c, d) in zip(pts[:-1], pts[1:]):
        g = (c - a) ** 2 + (d - b) ** 2
        t = max(0.0, min(1.0, ((x - a) * (c - a) + (y - b) * (d - b)) / g))
        best = min(best, math.hypot(x - a - t * (c - a), y - b - t * (d - b)))
    return best


def mountain(w):
    for i in range(33):
        x = -400 + 24.5 * i
        for j in range(13):
            y = 14 + 23 * j
            top = crest(x)
            if y > top:
                continue
            for e in (-1, 1):
                z = wide(x, y)
                n = W.unit(S * e + UP * 0.22 + F * (0.22 * math.sin(i * 2.3 + j) + (0.5 if x > 300 else -0.5 if x < -340 else 0)))
                near = line(x, y) < 13
                w.part = "horse" if near else "rock"
                w.plate(G(x, y, z * e), n, F, (21.5, 9, 23), A if near else (B if (3 * i + 5 * j) % 7 else W.BLUE))
        if -330 < x < 330:                                        # along the top, where the road goes
            w.part = "bench"
            for e in (-1, 0, 1):
                if -205 < x < 20 and e == 0:
                    continue
                w.plate(G(x, crest(x) + 8, 41 * e), UP, F, (38, 9, 23), W.BLUE if i % 3 else B)


def front(y):
    """the edge of his face, from the chin to the hair"""
    pts = ((0, 44), (14, 58), (26, 60), (34, 54), (42, 65), (49, 61), (54, 66), (62, 58), (70, 62), (78, 90), (90, 80), (104, 66), (112, 58), (122, 72), (134, 70), (152, 66), (172, 54), (186, 30))
    for (a, p), (b, q) in zip(pts[:-1], pts[1:]):
        if a <= y <= b:
            return p + (q - p) * (y - a) / (b - a)
    return pts[-1][1]


def rider(w):
    c = G(-112, 244, 0)
    n = 0
    for j in range(23):
        y = 4 + 8.1 * j
        half = 62 * math.sqrt(max(0.05, 1 - ((y - 96) / 118) ** 2))
        for i in range(17):
            a = -2.0 + 4.0 * i / 16
            nose = math.exp(-(a / 0.22) ** 2)
            flat = 62 * math.sqrt(max(0.05, 1 - ((y - 96) / 122) ** 2))
            deep = flat + (front(y) - flat) * (nose if 66 < y < 112 else math.exp(-(a / 0.62) ** 2))
            p = c + UP * y + F * (deep * math.cos(a) if math.cos(a) > 0 else half * math.cos(a)) + S * half * math.sin(a)
            v = W.unit(F * math.cos(a) / 60 + S * math.sin(a) / max(20, half) + UP * (y - 96) / 11000)
            eye = 106 < y < 121 and 0.30 < abs(a) < 0.85
            lip = 40 < y < 58 and abs(a) < 0.42
            n += 1
            if abs(a) > 1.45:
                w.part = "hair"
                w.plate(p - F * 7 + S * 9 * math.sin(a), v, UP, (18, 9, 10), W.BLUE if i % 2 else B)
                continue
            w.part = "eye" if eye else "lip" if lip else "face"
            wide_ = 4.0 / 16 * max(half, 30) * 0.98
            w.plate(p - v * (7 if eye else 0), v, S * math.cos(a) - F * math.sin(a), (7.7, 8, wide_), A if eye else W.BLUE if lip else C)
    w.part = "hair"
    for j in range(7):                                            # nobody has got round to the back
        for i in range(7):
            z = 21 * (i - 3)
            w.plate(c - F * (70 + 6 * math.sin(i + j)) + S * z + UP * (18 + 26 * j), W.unit(-F + S * z / 90), UP, (20, 10, 25), B if (i + j) % 3 else W.BLUE)
    w.part = "arm"                                                # my lands are where my dead lie buried
    for i in range(13):
        x = -34 + 25 * i
        r = 35 - 1.1 * i
        for k in range(8):
            a = math.tau * (k + 0.5) / 8
            v = UP * math.cos(a) + S * math.sin(a)
            if math.cos(a) < -0.7 and x < 30:
                continue
            w.plate(G(x, 286, 0) + v * r, v, F, (r * 0.74, 9, 24), C if (i + k) % 5 else W.BLUE)
    w.part = "hand"
    for k in range(4):
        w.plate(G(318, 272, -21 + 14 * k), UP, F, (12, 26, 46), C if k % 2 else W.BLUE)
    for i in range(4):
        w.plate(G(306 + 24 * i, 304, 10), S, F, (17, 15, 23), C)


def work(w):
    w.part = "rope"
    for i, (z, y) in enumerate(((-34, 330), (30, 352), (-58, 300), (52, 372))):
        p = G(-112 + 76, y, z)
        w.plate(p + UP * 42 + F * 12, F, UP, (5, 5, 74), W.BLUE)
        w.part = "man"
        person(w, p + F * 13 - UP * 18, UP, -F, (A, B)[i % 2], A, (1.5, 2.4), 0.34)
        w.part = "rope"
    w.part = "digger"
    for x, hue in ((150, A), (230, B)):
        y = crest(x) + 16
        for e in (-1, 1):
            w.plate(G(x, y + 4, 62 + 13 * e), S, F, (13, 9, 44), W.BLUE)
        w.plate(G(x, y + 22, 62), UP, F, (28, 20, 32), hue)
        stick(w, G(x + 16, y + 26, 62), G(x + 48, y + 58, 62), 8, 8, hue)
        stick(w, G(x + 48, y + 58, 62), G(x + 66, y + 24, 62), 7, 7, W.BLUE)
    w.part = "step"                                               # seven hundred and forty one, with the compressor at the bottom
    for i in range(40):
        x = 300 - 9.5 * i
        y = 8 + 5.2 * i
        w.plate(G(x, y, -(wide(x, y) + 21)), UP, F, (22, 5, 9), A if i % 4 else W.BLUE)
    w.part = "rubble"
    for i in range(130):
        x = -340 + 700 * ((i * 0.618) % 1)
        z = (186 + 88 * ((i * 0.381) % 1)) * (1 if i % 2 else -1)
        q = 11 + 9 * ((i * 0.27) % 1)
        v = W.unit(UP + F * math.sin(2.1 * i) * 0.7 + S * math.cos(1.7 * i) * 0.7)
        w.plate(G(x, q * 0.5 + 4, z), v, turned(v, F + S * math.sin(i)), (q, q * 0.8, q * 1.3), (B, C, W.BLUE, B)[i % 4])
    c = G(330, 0, 238)                                            # what it is going to look like
    w.part = "model"
    w.plate(c + UP * 28, UP, F, (72, 12, 128), W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 12 + F * 44 * e, F, S, (24, 10, 62), W.BLUE)
    for a, b, q in (((-44, 60), (30, 62), 27), ((26, 68), (52, 98), 17), ((50, 100), (74, 84), 12), ((-6, 78), (-6, 106), 17), ((-4, 104), (44, 110), 7), ((-38, 54), (-52, 34), 10), ((22, 54), (36, 34), 10)):
        stick(w, c + F * a[0] + UP * a[1], c + F * b[0] + UP * b[1], q, q * 0.8, A)
    w.plate(c + F * -6 + UP * 117, F, UP, (13, 13, 16), A)
    for i in range(24):
        a = math.tau * i / 24
        if i % 6 == 5:
            continue
        w.part = "man"
        q = c + (F * math.cos(a) + S * math.sin(a)) * (112 + 26 * (i % 2)) + UP * 5
        if abs((q @ S)) < 214:
            continue
        person(w, q, UP, W.unit(G(-60, 0, 0) - q + UP * ((q - G(-60, 0, 0)) @ UP)) if i % 3 else W.unit(c - q + UP * 0.01), (C, B, A)[i % 3], (W.BLUE, A, C)[i % 3], (2.7, 0.3) if i % 3 == 1 else (0.4, 0.4), 0.62 if i % 4 else 0.42)


def country(w):
    def clear(d, x, z):
        return d @ UP > 0.6

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * rise(d)
        w.part = "tree"
        g = 1.0 + 0.4 * ((k * 0.37) % 1)
        w.plate(c + d * 14 * g, f, d, (9, 9, 26), W.BLUE)
        for h in range(4):
            hoop(w, c + d * (34 + 23 * h) * g, d, f, (30, 23, 16, 8)[h] * g, (6, 6, 5, 4)[h], 25 * g, 7, ((A, C)[k % 2] if h % 2 else (A, B)[k % 3 == 0],), tilt=0.75)
    spread(w, 210, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.72:
            return ("yard", W.BLUE if (i + h) % 3 else C, (i + h) % 4 == 0, 0)
        return ("hills", (C if d @ S > 0.35 else A if d @ S > -0.3 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat - 0.3 * math.sin(3 * q)) < 0.16 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rider(w)
    mountain(w)
    work(w)
    country(w)
    core(w)
    air.fill(w, "star", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "hat", "eye", "lip", "face", "hand", "arm", "man", "rope", "model", "digger", "horse", "hair", "step", "bench", "tree", "rubble", "rock", "yard", "hills", "core", "core")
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
    "whole": look(F * 420 + S * 560 + UP * 860, UP * 640 - F * 20, 100, UP),
    "face": look(G(120, 380, 150), G(-70, 335, 0), 96, UP),
    "arm": look(G(-24, 372, 74), G(320, 280, 0), 104, UP),
    "horse": look(G(330, 150, 420), G(110, 150, 60), 104, UP),
    "under": look(G(420, 210, -110), G(-90, 320, 0), 100, UP),
    "far": look(-F * 480 - S * 560 + UP * 940, UP * 620, 100, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Cliffmonastery", "cytoplasm": ("Cinders", "even"), "sky": "Onlybit"}
FLORA = [
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Rupicola", "Time", 4), ("Stegosaur", "Mass", 2), ("Pachycephalosaurus", "Charge", 2), ("Kentrosaurus", "Space", 2), ("Tyrannosaurus", "Charge", 2))]
HIVES = []
