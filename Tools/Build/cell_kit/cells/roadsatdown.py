"""A road that got tired and has sat down.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "roadsatdown"
SEED = 4692
NAME = "It Will Be All Right in a Minute"
DESCRIPTION = "It had come from Rome. It has got its feet in the river and all its milestones in a heap. The cars have stopped at its knees and people are having their sandwiches. A bend was the last straw. The white line has come undone and is hanging down the hill. It says that it never wanted to go to Doncaster. A little lane has brought it some water. The cat's eyes are shut. Somebody has asked it nicely if it could just let the doctor by, and it has put out one arm. Fly along the good bit, over the heap where it has all folded up, and down the arm with the doctor on it."
ORIGIN = {
    "maker": "the Romans, and then the council",
    "today": "one road, all the way from Rome",
    "needs": "a minute",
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


RW = 62.0


def rise(d):
    return R + 10 + 14 * math.sin(4 * (d @ X) + 1) * math.cos(5 * (d @ Z))


def path():
    """here it comes, and here it sits"""
    P = []
    for i in range(40):                                           # the good bit
        t = -2.5 + 1.95 * i / 39
        z = 52 * math.sin(2.6 * t + 1.0)
        d = at_(t, z)[1]
        P.append(d * (rise(d) + 17))
    c, d, f, s = at_(-0.12, 0, 0)
    base = d * (rise(d) + 12)
    z0 = 52 * math.sin(2.6 * -0.55 + 1.0)
    for k in range(6):                                            # and it has all folded up
        x0, x1 = (-128 + 6 * k, 124 - 12 * k) if k % 2 == 0 else (124 - 12 * (k - 1), -128 + 6 * (k + 1))
        y = 14 + 58 * k
        for i in range(9):
            q = (i + 0.5) / 9
            P.append(base + f * (x0 + (x1 - x0) * q) + d * (y + 7 * math.sin(math.pi * q) * 2) + s * z0 * max(0, 1 - k / 2))
        e = 1 if k % 2 == 0 else -1
        if k < 5:
            for i in range(1, 6):
                a = math.pi * i / 6
                P.append(base + f * (x1 + e * 32 * math.sin(a)) + d * (y + 29 * (1 - math.cos(a))))
    return P, base, d, f, s


def strip(w, P, wide, s_of, dash=True, part="tar", hue=B):
    for i in range(len(P) - 1):
        v = P[i + 1] - P[i]
        L = float(np.linalg.norm(v))
        if L < 4:
            continue
        v = W.unit(v)
        c = (P[i] + P[i + 1]) / 2
        s = W.unit(s_of(c) - v * (s_of(c) @ v))
        n = W.unit(np.cross(v, s))
        w.part = part
        for e in (-1, 1):
            w.plate(c + s * wide * 0.3 * e, n, v, (wide * 0.56, 10, L * 0.93), hue)
        w.part = "kerb"
        if i % 2:
            for e in (-1, 1):
                w.plate(c + s * (wide * 0.62 + 5) * e, n, v, (8, 17, L * 0.9), W.BLUE)
        if dash and i % 2:
            w.part = "dash"
            for g in (-1, 1):
                w.plate(c + n * 9 * g, n, v, (7, 5, L * 0.7), W.BLUE)


def road(w):
    P, base, d, f, s = path()
    strip(w, P, RW, lambda c: s)
    top = base + d * (14 + 58 * 5 + 42)
    w.part = "eye"                                                # the cat's eyes are shut
    for e in (-1, 1):
        for i in range(4):
            w.plate(top + f * 84 + s * (24 * e + 8 * (i - 1.5)) + d * (8 - 5 * abs(i - 1.5)), f, s, (7, 13, 8), C)
    for i in range(5):
        w.plate(top + f * 88 - d * 26 + s * 11 * (i - 2) - d * 4 * abs(i - 2), f, s, (8, 13, 10), C)
    w.part = "sweat"
    for i in range(6):
        w.plate(top + d * (16 + 13 * (i % 3)) + f * (40 - 26 * i) + s * 40 * (-1) ** i, s, d, (8, 6, 16), A)
    for e in (-1, 1):                                             # it has got its feet in the river
        g = lambda q: base + s * 27 * e + f * (126 + 150 * q) + d * (54 * math.sin(math.pi * min(1, q * 1.1)) - 34 * q * q)
        Q = [g(i / 7) for i in range(8)]
        strip(w, Q, 27, lambda c: s, dash=False)
        w.part = "foot"
        w.plate(Q[-1] + d * 13 + f * 8, W.unit(f + d * 0.3), d, (40, 15, 46), C)
        for i in range(4):
            w.plate(Q[-1] + d * 42 + f * 10 + s * (10 * i - 15), W.unit(f + d * 0.3), d, (8, 13, 11), C)
    g = lambda q: base + d * (196 - 150 * q ** 1.5) - f * (18 + 30 * math.sin(3 * q)) - s * (32 + 300 * q)
    Q = [g(i / 13) for i in range(14)]                            # and it has put out one arm
    Q = [W.unit(p) * max(float(np.linalg.norm(p)), rise(W.unit(p)) + 16) for p in Q]
    strip(w, Q, 44, lambda c: f, dash=True)
    v = W.unit(Q[7] - Q[6])
    n = turned(v, d)
    w.part = "doctor"
    m = np.cross(n, v)
    c = (Q[6] + Q[7]) / 2 + n * 8
    w.plate(c + n * 14, n, v, (28, 17, 58), W.BLUE)
    w.plate(c + n * 32 - v * 5, n, v, (25, 16, 30), W.BLUE)
    w.plate(c + n * 46 - v * 5, n, v, (9, 9, 9), C)
    for e in (-1, 1):
        w.plate(c + n * 16 + m * 17 * e, m, v, (7, 5, 20), C)


def cars(w):
    """the cars have stopped at its knees"""
    for k in range(15):
        t = -0.72 - 0.105 * k
        z = 52 * math.sin(2.6 * t + 1.0) + 17 * (-1) ** k
        p, d, f, s = at_(t, z)
        c = d * (rise(d) + 24)
        w.part = "car"
        hue = (C, A, W.BLUE)[k % 3]
        w.plate(c + d * 11, d, f, (25, 15, 46), hue)
        w.plate(c + d * 26 - f * 3, d, f, (21, 14, 25), hue)
        for e in (-1, 1):
            w.plate(c + d * 27 - f * 3 + s * 13 * e, s, f, (9, 5, 19), W.BLUE if hue != W.BLUE else B)
    for k in range(9):                                            # and they are having their sandwiches
        t, e = -0.78 - 0.17 * k, (-1) ** k
        z = 52 * math.sin(2.6 * t + 1.0) + 98 * e
        p, d, f, s = at_(t, z)
        c = d * rise(d)
        w.part = "rug"
        for i in range(2):
            for j in range(2):
                w.plate(c + d * 7 + f * (27 * i - 13) + s * (27 * j - 13), d, f, (25, 5, 25), (C, W.BLUE)[(i + j) % 2])
        w.part = "folk"
        for g in (-1, 1):
            person(w, c - d * 9 + f * 40 * g, d, -f * g, (A, C, B)[(k + g) % 3], (B, W.BLUE, C)[k % 3], (0.4, 1.6), 0.66)


def heap(w):
    """and all of its milestones"""
    P, base, d, f, s = path()
    k = 0
    for h in range(4):
        for i in range(5 - h):
            for j in range(4 - h):
                k += 1
                c = base + s * 178 + f * (35 * (i - (4 - h) / 2)) + s * 31 * (j - (3 - h) / 2) - d * 14
                u = W.unit(c)
                w.part = "stone"
                w.plate(u * (rise(u) + 16 + 31 * h), W.unit(f + s * 0.4 * math.sin(2 * k)), W.unit(d + f * 0.2 * math.cos(3 * k)), (25, 17, 29), (C, W.BLUE, A)[k % 3])
    p, d2, f2, s2 = at_(0.06, 300)                                # a little lane has brought it some water
    Q = []
    for i in range(16):
        q = at_(0.75 - 0.045 * i, 330 - 12 * i)[1]
        Q.append(q * (rise(q) + 13 + (62 * smooth(12, 15, i))))
    strip(w, Q, 28, lambda c: s, dash=False, hue=C)
    w.part = "pail"
    c = Q[-1] + W.unit(Q[-1]) * 30
    hoop(w, c, W.unit(Q[-1]), f, 19, 7, 27, 6, (A,), tilt=-0.2)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return (-2.6 < t < -0.5 and abs(z - 52 * math.sin(2.6 * t + 1.0)) < 160) or (-0.55 < t < 0.85 and abs(z) < 400) or 0.2 < t < 0.7

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (W.BLUE, C, A)[k // 3 % 3], (B, B, C)[k // 3 % 3], 1 + k % 2, 0.95)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 160, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(t - 0.42 - 0.07 * math.sin(z / 90)) < 0.11:
            return ("river", W.BLUE if (i + h) % 4 == 0 else A, False, 0)
        return ("land", (C, A, B, W.BLUE)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    """that is Rome, it set out from there"""
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(lat) < 0.08 and int(q * 14) % 2 else ((B, 0) if abs(lat) < 0.34 else ((C if int(q * 9) % 3 else A), 0)))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    cars(w)
    road(w)
    heap(w)
    rest(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "dash", "eye", "sweat", "foot", "doctor", "car", "rug", "folk", "stone", "pail", "kerb", "tar", "window", "door", "house", "roof", "tree", "river", "land", "core", "core")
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
    "whole": look(S * 860 + UP * 700 - F * 380, UP * 420 - F * 100, 104, UP),
    "along": look(at_(-1.35, -20, 140)[0], at_(-0.4, 0, 150)[0], 106, at_(-0.9)[1]),
    "heap": look(at_(0.55, -190, 330)[0], at_(-0.1, 0, 190)[0], 104, at_(0.2)[1]),
    "fold": look(at_(-0.16, 330, 190)[0], at_(-0.12, 0, 170)[0], 104, at_(-0.1)[1]),
    "feet": look(at_(0.78, 60, 90)[0], at_(0.1, 0, 90)[0], 104, at_(0.4)[1]),
    "arm": look(at_(0.18, -330, 230)[0], at_(-0.2, -170, 110)[0], 104, at_(0)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Trellis", "cytoplasm": ("Meadow", "streams"), "sky": "Noneofyourbusiness"}
FLORA = [
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecobius", "Charge", 4), ("Manis", "Time", 4), ("Panda", "Space", 2), ("Latimeria", "Mass", 4), ("Torpedo", "Mass", 4))]
HIVES = []
