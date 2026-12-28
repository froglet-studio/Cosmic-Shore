"""A bench as long as a street that wriggles like a snake, all covered with broken plates.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "brokenplates"
SEED = 4570
NAME = "Somebody Has Dropped Every Plate in Town"
DESCRIPTION = "A terrace at the top of a hill above a hot city by the sea, with a bench going all the way round the edge of it like a snake, made to fit your back, and covered in bits of smashed plates and tiles. Underneath it there are eighty six fat leaning columns, and a lizard as big as a van sits on the stairs with water coming out of its mouth. Fly in under the terrace and round the columns."
ORIGIN = {
    "maker": "an architect with a white beard, and a man with a hammer",
    "today": "every cracked cup and plate in the city",
    "needs": "somebody to sit down on it",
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
    return table(d, 470, 0.95)


TY = 156                                                          # the terrace


def edge(q):
    """how far out the bench is, going round: like a snake"""
    return 236 + 26 * math.sin(9 * q)


def bench(w):
    m = 132
    for j in range(m):
        q, q2 = math.tau * j / m, math.tau * (j + 1) / m
        p = G(edge(q) * math.cos(q), TY, edge(q) * math.sin(q))
        p2 = G(edge(q2) * math.cos(q2), TY, edge(q2) * math.sin(q2))
        c, v, L = (p + p2) / 2, W.unit(p2 - p), np.linalg.norm(p2 - p)
        o = np.cross(v, UP)
        if o @ (F * math.cos(q) + S * math.sin(q)) < 0:
            o = -o
        if min(q, math.tau - q) < 0.13:                           # where the stairs come up
            continue
        hue = (A, C, B, A, W.BLUE, C, B, W.BLUE)[(j // 2) % 8]
        h2 = (C, B, A, W.BLUE, A, B, C)[(j * 3) % 7]
        w.part = "seat"
        w.plate(c - o * 15 + UP * 19, W.unit(UP + o * 0.12), v, (24, 9, L * 1.0), hue)
        w.part = "back"
        w.plate(c + UP * 32, W.unit(o - UP * 0.3), v, (27, 9, L * 1.02), h2)
        w.plate(c + o * 6 + UP * 56, W.unit(o - UP * 0.55), v, (21, 9, L * 1.05), hue)
        w.plate(c + o * 9 + UP * 6, o, v, (24, 11, L * 1.05), W.BLUE if j % 3 else A)
        if j % 6 == 0:
            w.part = "spout"
            w.plate(c + o * 24 - UP * 2, UP, o, (12, 12, 22), C)


def hall(w):
    w.part = "floor"
    for i in range(16):
        for j in range(16):
            x, z = -232 + 31 * i, -232 + 31 * j
            r, q = math.hypot(x, z), math.atan2(z, x)
            if r > edge(q) - 8:
                continue
            if r < 44:                                            # a round hole to come up by
                continue
            w.plate(G(x, TY, z), UP, F, (30, 9, 30), W.BLUE if (i + j) % 2 else C)
    w.part = "rose"                                               # stuck on the ceiling, one between every four
    for i in range(8):
        for j in range(8):
            x, z = -196 + 56 * i, -196 + 56 * j
            r = math.hypot(x, z)
            if r > 200 or r < 58:
                continue
            hue = (A, B, C)[(i + 2 * j) % 3]
            w.plate(G(x, TY - 12, z), UP, F, (15, 8, 15), (B, C, A)[(i + 2 * j) % 3])
            for k in range(6):
                a = math.tau * k / 6
                o = F * math.cos(a) + S * math.sin(a)
                w.plate(G(x, TY - 11, z) + o * 14, W.unit(UP - o * 0.3), o, (11, 6, 13), hue if k % 2 else W.BLUE)
    w.part = "column"
    for i in range(8):
        for j in range(8):
            x, z = -224 + 64 * i, -224 + 64 * j
            r = math.hypot(x, z)
            if r > 226 or r < 40 or (x > 150 and abs(z) < 40):
                continue
            lean = smooth(150, 226, r) * 22
            o = W.unit(F * x + S * z)
            for h in range(4):
                c = G(x, 20 + 32 * h, z) + o * lean * (1 - h / 3)
                hoop(w, c, UP, o, 14 + (2 if h == 0 else 0), 6, 31, 7, ((A, W.BLUE) if h == 0 else (W.BLUE, B)), off=0.5 * (h % 2))
            w.plate(G(x, TY - 14, z), UP, F, (38, 10, 38), B)


def lizard(w):
    w.part = "step"
    for e in (-1, 1):
        for i in range(13):
            w.plate(G(258 + 13.5 * i, TY - 6 - 11.6 * i, 50 * e), UP, S, (15, 11, 52), W.BLUE if i % 2 else C)
        for i in range(6):
            w.plate(G(262 + 30 * i, TY + 6 - 25.5 * i, 82 * e), S, W.unit(F - UP * 0.86), (34, 10, 38), (A, B)[i % 2] if i % 3 else C)
    def spine(t):
        return G(292 + 128 * t, 118 - 88 * t + 9 * math.sin(math.pi * t), 13 * math.sin(6.2 * t))
    w.part = "lizard"
    for i in range(11):
        t = i / 10
        v = W.unit(spine(t + 0.02) - spine(t - 0.02))
        r = 5 + 17 * math.sin(math.pi * min(1, 0.12 + 0.88 * t) ** 0.9) if t < 0.93 else 13
        hoop(w, spine(t) + UP * 7, v, UP, r, 9 if r > 12 else 6, 15, 7, (A, C, A) if i % 2 else (A, B, A, A))
    c = spine(1.0) + UP * 9
    v = W.unit(F - UP * 0.35)
    w.part = "head"
    w.plate(c + v * 15 + UP * 7, W.unit(UP + F * 0.2), v, (27, 11, 31), A)
    w.plate(c + v * 14 - UP * 7, W.unit(UP + F * 0.5), v, (22, 7, 25), C)
    for e in (-1, 1):
        w.plate(c + v * 6 + UP * 16 + S * 11 * e, UP, F, (9, 9, 9), C)
        for t, f in ((0.45, 0.6), (0.82, 1.0)):
            stick(w, spine(t) + UP * 5 + S * 14 * e, spine(t) + S * 34 * e + F * 10 * f - UP * 6, 10, 10, A)
            w.plate(spine(t) + S * 39 * e + F * 14 * f - UP * 9, UP, F, (15, 6, 17), C)
    w.part = "water"
    for i in range(6):
        w.plate(c + v * 34 + F * 6 * i - UP * (5 + 1.5 * i * i), W.unit(F + UP * 0.4 * (3 - i) / 3), UP, (10, 5, 14), W.BLUE)


def gate(w):
    for e in (-1, 1):                                             # like a cake that somebody has sat on
        c = G(352, 4, 186 * e)
        w.part = "lodge"
        for h in range(4):
            hoop(w, c + UP * (17 + 29 * h), UP, F, 46, 12, 28, 10, (C, C, W.BLUE) if h != 2 else (C, A), off=0.5 * (h % 2))
        w.part = "icing"
        for h in range(4):
            hoop(w, c + UP * (128 + 15 * h), UP, F, (54, 46, 32, 14)[h], (14, 12, 9, 6)[h], 22, 10, (W.BLUE, B) if h % 2 else (W.BLUE, W.BLUE, A), tilt=(0.3, 0.7, 1.1, 1.4)[h])
        w.part = "tower"
        k = 9 if e > 0 else 3
        for h in range(k):
            hoop(w, c + UP * (190 + 19 * h) - F * 4, UP, F, 12, 6, 18, 7, (B, W.BLUE), off=0.5 * (h % 2))
        w.plate(c + UP * (190 + 19 * k) - F * 4, UP, F, (15, 22, 15), A)


def park(w):
    w.part = "people"
    n = 0
    for i in range(70):
        a, r = 2.39996 * i, 24 * math.sqrt(i + 5)
        if r > 190 or r < 58:
            continue
        n += 1
        person(w, G(r * math.cos(a), TY + 5, r * math.sin(a)), UP, F * math.cos(3 * i) + S * math.sin(3 * i), (A, B, C)[n % 3], (C, A, B)[n % 3], (0.4, 0.4) if n % 4 else (2.5, 0.4), 0.8 if n % 3 else 0.52)
    for i in range(20):
        q = 0.4 + 0.285 * i
        r = edge(q) - 16
        o = F * math.cos(q) + S * math.sin(q)
        person(w, G(0, TY + 12, 0) + o * r, UP, -o, (B, C, A)[i % 3], (A, B, C)[i % 3], (0.8, 0.8), 0.72)
    for i in range(16):                                           # round the bottom, a road on slanting legs
        q = 0.75 + 0.316 * i
        o = F * math.cos(q) + S * math.sin(q)
        t = np.cross(UP, o)
        if q > math.tau - 0.7:
            continue
        w.part = "arcade"
        for k in range(4):
            w.plate(G(0, 14 + 25 * k, 0) + o * (392 - 12 * k), W.unit(o + UP * 0.45), W.unit(UP - o * 0.45), (24 - 2 * k, 24 - 2 * k, 28), W.BLUE if k % 2 else B)
        for k in (-1, 0, 1):
            w.plate(G(0, 112, 0) + o * 356 + t * 38 * k, UP, t, (58, 11, 37), B if k else C)

    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * rise(d)
        if k % 3 == 0:                                            # palms
            w.part = "trunk"
            for h in range(4):
                w.plate(c + d * (17 + 31 * h) + f * 3 * h, f, d, (13, 13, 30), W.BLUE if h % 2 else C)
            w.part = "leaf"
            for j in range(8):
                a = math.tau * j / 8
                o = W.unit(np.cross(d, f) * math.sin(a) + f * math.cos(a))
                for t in range(2):
                    w.plate(c + d * (143 - 15 * t * t) + f * 9 + o * (22 + 29 * t), W.unit(d + o * (0.1 + 0.6 * t)), W.unit(o - d * (0.1 + 0.6 * t)), (15 - 4 * t, 6, 30), A)
        elif k % 3 == 1:
            w.part = "trunk"
            w.plate(c + d * 26, f, d, (14, 14, 50), W.BLUE)
            w.part = "leaf"
            for h in range(3):
                hoop(w, c + d * (66 + 22 * h), d, f, (34, 40, 22)[h], (8, 9, 6)[h], 26, 8, (A, A, W.BLUE), tilt=(-0.5, 0.2, 1.0)[h], off=0.5 * (h % 2))
        else:
            home(w, d, f, (W.BLUE, C)[k % 2], B, 1.15, 1 + k % 2, A)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.6:
            return ("sand", C if (i + h) % 3 else W.BLUE, (i + h) % 4 == 0, 0)
        return ("hill", (A if d @ S > -0.2 else B) if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, B, C)[int(7 * q + 5 * lat + 40) % 3], 0) if int(9 * q + 11 * lat + 60) % 4 == 0 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lizard(w)
    gate(w)
    hall(w)
    bench(w)
    park(w)
    core(w)
    air.fill(w, "cup", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="pot")
    land.first(w, "head", "lizard", "water", "people", "spout", "seat", "back", "rose", "column", "floor", "step", "tower", "icing", "lodge", "arcade", "window", "house", "roof", "leaf", "trunk", "sand", "hill", "core", "core")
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
    "whole": look(F * 640 + S * 420 + UP * 960, UP * 590, 104, UP),
    "bench": look(G(117, 275, -120), G(-150, 170, 110), 104, UP),
    "columns": look(G(192, 105, 12), G(-120, 80, 6), 110, UP),
    "lizard": look(G(476, 76, 26), G(330, 92, 0), 100, UP),
    "up": look(G(-300, 70, 40), G(-60, 130, 0), 106, UP),
    "far": look(-F * 640 + S * 620 + UP * 960, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Skydragon", "cytoplasm": ("Wreck", "streams"), "sky": "Notseenyou"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Charge", 4), ("Mouse", "Time", 3), ("Chlamyphorus", "Space", 4), ("Raccoon", "Mass", 2), ("Macrotermes", "Mass", 4))]
HIVES = []
