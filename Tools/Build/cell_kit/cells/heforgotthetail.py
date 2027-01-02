"""A monk with big wings tied to his arms and his feet, half way between the top of the abbey tower and somebody's cabbages.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "heforgotthetail"
SEED = 4476
NAME = "He Said Afterwards That It Was the Tail"
DESCRIPTION = "He had thought about it a good deal. He had read about a man who did it. So he made the wings in the winter, out of willow and a sheet, and went up the abbey tower on a windy morning before anybody could say no, and jumped. And it worked, that is the thing. He went right over the wall and the road, and he was up there for as long as it takes to say a short prayer. All of the other monks have come out to look with their mouths open. He is just coming to the part with the cabbages. He broke both his legs, and he said it was his own fault, for he had forgotten to put a tail on."
ORIGIN = {
    "maker": "a monk who had been reading",
    "today": "willow, a bed sheet and a windy morning",
    "needs": "somebody who has thought about landing",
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


TX = -300.0                                                       # the tower that he went off


def brother(w):
    """so far, so good"""
    c = G(70, 330, 0)
    f = W.unit(F - UP * 0.26)
    u = W.unit(UP + F * 0.26)
    s = np.cross(u, f)
    k = 1.75

    def q(x, y, z=0.0):
        return c + (f * x + u * y + s * z) * k
    w.part = "monk"
    for m, r in enumerate((13, 17, 18, 17, 14)):
        hoop(w, q(-34 + 18 * m, 0), f, u, r * k, 8, 17.5 * k, 6 * k, (C,), flat=0.85)
    w.plate(q(52, 6), f, u, (21 * k, 21 * k, 22 * k), W.BLUE)
    hoop(w, q(51, 17), u, f, 11 * k, 7, 6 * k, 5 * k, (B,))
    w.part = "face"
    for g in (-1, 1):
        w.plate(q(63, 9, 5 * g), f, u, (5 * k, 3 * k, 5 * k), B)
    w.plate(q(63, 0), f, u, (8 * k, 3 * k, 8 * k), B)
    w.part = "belt"
    hoop(w, q(-6, 0), f, u, 21 * k, 9, 6 * k, 4 * k, (W.BLUE,), flat=0.85)
    for m in range(3):
        w.plate(q(-14 - 13 * m, -20 - 8 * m, 6), s, W.unit(-f - u * 0.6), (4 * k, 4 * k, 12 * k), W.BLUE)
    w.part = "monk"
    for g in (-1, 1):
        for m in range(2):
            w.plate(q(-54 - 21 * m, 0, (10 + 5 * m) * g), u, W.unit(-f + s * g * 0.25), (12 * k, 12 * k, 20 * k), C if m == 0 else W.BLUE)
        for m in range(3):
            w.plate(q(30, 5 + 2 * m, (26 + 18 * m) * g), u, s, (11 * k, 11 * k, 17 * k), C if m < 2 else W.BLUE)
    w.part = "wing"
    for g in (-1, 1):
        for i in range(7):
            z = 32 + 20 * i
            y = 14 + 4.0 * i - 0.55 * i * i
            for j in range(4):
                x = 24 - 5 * i - 21 * j * (1 - 0.055 * i)
                n = W.unit(u - s * g * (0.20 - 0.055 * i) + f * 0.10 * (j - 1))
                w.plate(q(x, y - 1.5 * j * j * 0.5, z * g), n, f, (18.5 * k, 3.4 * k, 19.5 * k * (1 - 0.05 * i)), (A if (i + j) % 4 else W.BLUE))
        w.part = "willow"
        for i in range(8):
            z = 22 + 20 * i
            y = 14 + 4.0 * i - 0.55 * i * i
            a, b = q(44 - 5 * i, y + 5, z * g), q(-48 + 1.5 * i, y - 8, z * g)
            stick(w, a, b, 4 * k * 0.8, 4 * k * 0.8, B)
        for i in range(7):
            z0, z1 = 22 + 20 * i, 42 + 20 * i
            stick(w, q(46 - 5 * i, 18 + 4.0 * i - 0.55 * i * i, z0 * g), q(41 - 5 * i, 18 + 4.0 * (i + 1) - 0.55 * (i + 1) ** 2, z1 * g), 5 * k, 5 * k, B)
        w.part = "wing"
    w.part = "small_"                                             # and a pair for his feet
    for g in (-1, 1):
        for i in range(3):
            w.plate(q(-82 - 6 * i, 4, (24 + 15 * i) * g), W.unit(u + s * g * 0.1), s, (24 * k - 6 * i, 3.4 * k, 14 * k), A)


def tower(w):
    c = G(TX, 0, 0)
    w.part = "tower"
    for h in range(8):
        for v, t in ((F, S), (-F, S), (S, F), (-S, F)):
            for g in (-1, 1):
                if h == 6:
                    w.part = "louvre"
                    for m in range(3):
                        w.plate(c + v * 52 + t * 22 * g + UP * (338 + 16 * m), W.unit(v + UP * 0.6), t, (13, 4, 30), C)
                    w.part = "tower"
                    continue
                w.plate(c + v * 54 + t * 25 * g + UP * (27 + 53 * h), v, UP, (46, 11, 51), W.BLUE if (h + g) % 3 == 0 else B)
            w.part = "corner"
            w.plate(c + v * 58 + t * 58 + UP * (27 + 53 * h), W.unit(v + t), UP, (24, 14, 51), B)
            w.part = "tower"
    w.part = "merlon"
    for v, t in ((F, S), (-F, S), (S, F), (-S, F)):
        for m in range(4):
            w.plate(c + v * 56 + t * 29 * (m - 1.5) + UP * 440, v, UP, (17, 11, 24), B)
    w.part = "top"
    w.plate(c + UP * 420, UP, F, (92, 8, 92), W.BLUE)
    person(w, c + UP * 426 + F * 26, UP, F, C, W.BLUE, (1.6, 1.6), 0.85)      # who was going to say no
    person(w, c + UP * 426 + F * 18 - S * 32, UP, F, C, W.BLUE, (2.5, 2.5), 0.85)


def nave(w):
    for i in range(4):
        z = 92 + 66 * i
        for g in (-1, 1):
            w.part = "nave"
            for h in range(2):
                w.plate(G(TX + 52 * g, 28 + 54 * h, z), F, UP, (22, 10, 51), W.BLUE)
            w.part = "pane"
            w.plate(G(TX + 53 * g, 60, z + 33), F, UP, (34, 5, 84), A)
            w.plate(G(TX + 53 * g, 114, z + 33), F, W.unit(UP), (22, 5, 19), C)
            w.part = "buttress"
            w.plate(G(TX + 80 * g, 40, z), S, UP, (18, 11, 80), B)
            stick(w, G(TX + 80 * g, 84, z), G(TX + 58 * g, 120, z), 10, 10, B)
            w.part = "slope"
            for m in range(2):
                w.plate(G(TX + (46 - 30 * m) * g, 136 + 34 * m, z + 33), W.unit(UP + F * g * 1.1), S, (42, 8, 62), B if (i + m) % 3 else W.BLUE)


def cabbages(w):
    """whose are these"""
    for i in range(9):
        for j in range(9):
            x, z = 168 + 34 * i, 40 * (j - 4)
            if math.hypot(x, z) > 452:
                continue
            c = G(x, 3, z)
            w.part = "cabbage"
            for m in range(2):
                hoop(w, c + UP * (9 + 8 * m), UP, F, 14 - 5 * m, 6, 15, 4, (A if m == 0 else B,), tilt=-0.6 + 1.2 * m, off=0.5 * m)
            w.plate(c + UP * 17, UP, F, (11, 11, 11), A)
    w.part = "fence"
    for k in range(20):
        for g in (-1, 1):
            w.plate(G(140 + 16 * k, 18, 196 * g), S, UP, (8, 5, 34), W.BLUE) if math.hypot(140 + 16 * k, 196) < 450 else None
    person(w, G(150, 3, -30), UP, W.unit(-F + UP * 0.0), B, C, (2.6, 2.6), 0.95)  # hers


def others(w):
    n = 0
    for k in range(44):
        q, r = 2.39996 * k, 60 + 34 * math.sqrt(k)
        x, z = -70 + r * math.cos(q) * 0.66, r * math.sin(q) * 1.25
        if x > 95 or x < TX + 100 and z > -70 or math.hypot(x, z) > 440 or x < TX + 70 and abs(z) < 80:
            continue
        n += 1
        f = W.unit(G(70, 0, 0) - G(x, 0, z))
        u = W.unit(UP - f * 0.22)
        person(w, G(x, 3, z), u, W.unit(f - u * (f @ u)), C, W.BLUE if n % 3 else B, ((0.5, 0.5), (0.5, 2.3), (2.6, 2.6))[n % 3], 0.8)
    w.part = "wall"                                               # which he went right over
    for k in range(17):
        z = 52 * (k - 8)
        if math.hypot(104, z) > 446:
            continue
        for h in range(2):
            w.plate(G(108, 14 + 24 * h, z + 13 * (h - 0.5)), F, S, (22, 14, 49), W.BLUE if (k + h) % 3 else B)
    w.part = "cloister"
    for k in range(9):
        x, z = TX + 116 + 34 * 0, -120 - 36 * k
        if math.hypot(x, z) > 440:
            continue
        w.plate(G(x, 34, z), F, UP, (11, 11, 66), C)
        w.plate(G(x, 74, z - 18), F, S, (13, 13, 33), B)


def country(w):
    def clear(d, x, z):
        return d @ UP > 0.60

    def put(k, d, x, z):
        if k % 3 == 0:
            home(w, d, turned(d, UP), (W.BLUE, C)[k % 2], B, 1.1, 1 + (k % 4 == 0), A)
            return
        c = d * rise(d)
        f = turned(d, F)
        w.part = "tree"
        w.plate(c + d * 24, f, d, (12, 12, 48), W.BLUE)
        for m in range(4):
            hoop(w, c + d * (56 + 17 * m), d, f, (23, 30, 27, 14)[m], 7, 18, 9, (A if k % 4 else C,), tilt=(-0.3, 0, 0.3, 0.7)[m])
    spread(w, 126, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            if d @ F * 700 > 145:
                return ("soil", C if (i + h) % 2 else W.BLUE, False, 0)
            return ("lawn", A if (i + h) % 4 else W.BLUE, False, 0)
        q = int(3 * math.atan2(d @ S, d @ F) + 9) + int(4 * (d @ UP) + 9)
        return ("land", (A, B, C)[q % 3] if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(6 * lat + 2 * q) > -0.2 else (A, 0))


def build(w):
    brother(w)
    tower(w)
    nave(w)
    cabbages(w)
    others(w)
    country(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    brother(w)
    tower(w)
    nave(w)
    cabbages(w)
    others(w)
    country(w)
    core(w)
    air.fill(w, "feather", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="book")
    land.first(w, "face", "belt", "monk", "willow", "wing", "small_", "hat", "arm", "man", "top", "louvre", "pane", "cabbage", "merlon", "corner", "tower", "buttress", "nave", "slope", "cloister", "fence", "wall", "tree", "window", "house", "roof", "lawn", "soil", "land", "core", "core")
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
    "whole": look(-S * 860 + F * 260 + UP * 1080, UP * 640, 104, UP),
    "him": look(G(330, 380, -190), G(40, 330, 0), 104, UP),
    "over": look(G(-230, 470, -70), G(190, 200, 10), 104, UP),
    "under": look(G(110, 70, -70), G(60, 340, 0), 108, F),
    "cabbage": look(G(420, 60, 60), G(60, 290, 0), 104, UP),
    "far": look(S * 760 + F * 560 + UP * 960, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Thereismoreofhim", "cytoplasm": ("Feather", "even"), "sky": "Pigsmight"}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Birch", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Yi", "Mass", 4), ("Colugo", "Time", 4), ("Latimeria", "Charge", 4), ("Nyctosaurus", "Space", 4), ("Merops", "Charge", 4))]
HIVES = []
