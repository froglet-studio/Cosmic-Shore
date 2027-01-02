"""The Equator is a belt, and after such a big dinner it is being let out one hole.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "equatorletout"
SEED = 4682
NAME = "Breathe In, No, the Other Way"
DESCRIPTION = "The world has had seconds. The buckle is in the Pacific and it takes sixty men to lift the prong. They all have to pull before they can let go and that is the worst bit. The tropics have been undone since the pudding. A button has gone and somebody in Peru saw it. You can see the mark where it used to be, it goes right round, and there are little flowers coming up in it. They have used a jungle to pad the back. A tailor stands with pins in his mouth and will not say the number. Fly along the leather, in under the buckle, through the holes one after another, and out where the end is flapping."
ORIGIN = {
    "maker": "the tailor, he did say",
    "today": "one world, and what it had for dinner",
    "needs": "a walk",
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
    """it has had seconds, and it is trying not to breathe"""
    t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
    a = abs(z)
    return R + 10 + (118 + 10 * math.sin(5 * t)) * smooth(74, 200, a) * (1 - 0.8 * smooth(250, 560, a))


def strap(w):
    """it was made for a smaller one"""
    n = 88
    for i in range(n):
        t = 0.2 + (math.tau - 0.4) * i / n
        p, d, f, s = at_(t, 0, 34 + 5 * math.sin(6 * t))
        L = (math.tau - 0.4) / n * (R + 46) * 0.93
        hole = i % 6 == 3 and i < 34
        w.part = "leather"
        for j in range(3):
            if hole and j == 1:
                continue
            w.plate(p + s * 40 * (j - 1), W.unit(d + s * 0.12 * (j - 1)), f, (37, 13, L), C)
        for e in (-1, 1):
            w.part = "stitch"
            if i % 2:
                w.plate(p + s * 47 * e + d * 10, d, f, (7, 6, L * 0.75), W.BLUE)
        if hole:
            hoop(w, p + d * 8, d, f, 16, 8, 14, 7, (W.BLUE,), tilt=9)


def buckle(w):
    """it takes sixty to lift the prong"""
    p, d, f, s = at_(0, 0, 62)
    w.part = "brass"
    for e in (-1, 1):
        for i in range(5):
            w.plate(at_(-0.16 + 0.08 * i, 92 * e, 62)[0], at_(-0.16 + 0.08 * i)[1], at_(-0.16 + 0.08 * i)[2], (30, 34, 40), A if i % 2 else W.BLUE)
        for j in range(5):
            q = at_(0.2 * e, 37 * (j - 2), 62)
            w.plate(q[0], q[1], q[3], (30, 34, 34), A if j % 2 else W.BLUE)
    w.part = "prong"
    v = W.unit(-f + d * 0.62)
    c = at_(0.2, 0, 86)[0]
    for i in range(8):
        w.plate(c + v * (18 + 32 * i), W.unit(np.cross(v, s)), v, (22 - 1.2 * i, 22 - 1.2 * i, 30), W.BLUE if i % 3 else A)
    top = c + v * 262
    w.part = "rope"
    for e in (-1, 1):                                             # that is the worst bit
        for r in range(2):
            q = at_(0.5 - 0.95 * r, 178 * e, 0)
            z0 = q[1] * (rise(q[1]) + 48)
            g = z0 - top
            L = float(np.linalg.norm(g))
            m = round(L / 34)
            for i in range(m):
                w.plate(top + g * (i + 0.5) / m, turned(W.unit(g), UP), W.unit(g), (6, 6, L / m * 0.92), W.BLUE)
            for i in range(9):
                t = (0.5 - 0.95 * r) + (0.052 * i if r == 0 else -0.052 * i)
                a = at_(t, (178 + 10 * (i % 2)) * e, 0)
                w.part = "man"
                dd = a[1]
                back = a[2] * (1 if r == 0 else -1)
                person(w, dd * (rise(dd) + 3), W.unit(dd + back * 0.35), -back, (B, A, C)[i % 3], (C, B, W.BLUE)[i % 3], (1.5, 1.7), 0.95)
            w.part = "rope"


def tail_(w):
    """and this is where the end is flapping"""
    n = 26
    P = []
    for i in range(n + 1):
        q = i / n
        P.append(at_(-0.24 - 1.15 * q, 30 * math.sin(4 * q), 84 + 330 * q ** 1.5 + 34 * math.sin(8 * q))[0])
    for i in range(n):
        v = P[i + 1] - P[i]
        L = float(np.linalg.norm(v))
        v = W.unit(v)
        s = S
        nn = W.unit(np.cross(v, s))
        for j in range(3):
            if i > n - 3 and j != 1:
                continue
            if j == 1 and i % 5 == 2 and i < n - 4:
                continue
            w.part = "leather"
            w.plate((P[i] + P[i + 1]) / 2 + s * 40 * (j - 1), nn, v, (37, 12, L * 0.92), C if i < n - 2 else A)
    

def tailor(w):
    """he will not say the number"""
    p, d, f, s = at_(1.15, 0, 0)
    w.part = "tailor"
    dd = at_(1.15, 150, 0)[1]
    c = dd * (rise(dd) + 3)
    g = turned(dd, -S)
    person(w, c, dd, g, B, W.BLUE, (1.3, 1.9), 2.5)
    for i in range(5):                                            # they are in his mouth
        w.plate(c + dd * 226 + g * (50 + 3 * i) + np.cross(dd, g) * (9 * i - 18), dd, W.unit(g + dd * 0.12 * (i - 2)), (4, 4, 34), A)
    w.part = "tape"
    for i in range(26):
        t = 0.55 + 0.05 * i
        q = at_(t, 116 + 12 * math.sin(5 * t), 0)
        w.plate(q[1] * (rise(q[1]) + 9), q[1], q[2], (22, 6, 24), W.BLUE if i % 2 else A)
    w.part = "button"                                             # somebody in Peru saw it
    q = at_(1.95, -240, 0)
    hoop(w, q[1] * (rise(q[1]) + 16), q[1], q[2], 52, 12, 26, 13, (C,), tilt=9)
    for a in range(4):
        o = q[2] * math.cos(a * math.pi / 2 + 0.7) + q[3] * math.sin(a * math.pi / 2 + 0.7)
        w.plate(q[1] * (rise(q[1]) + 15) + o * 20, q[1], o, (24, 9, 22), W.BLUE)


def pad(w):
    """they have used a jungle"""
    for k in range(64):
        t = math.pi + 0.62 * math.sin(2.1 * k) * (1 - 0.3 * (k % 2))
        z = 150 * math.sin(3.7 * k + 1)
        if abs(z) < 72:
            z = 72 * (1 if z > 0 else -1) + z * 0.4
        q = at_(t, z, 0)
        d = q[1]
        c = d * rise(d)
        w.part = "palm"
        for h in range(2):
            w.plate(c + d * (16 + 27 * h), q[2], d, (10, 10, 26), B)
        for a in range(6):
            o = q[2] * math.cos(a * math.pi / 3 + k) + q[3] * math.sin(a * math.pi / 3 + k)
            w.plate(c + d * 62 + o * 24, W.unit(d + o * 0.5), W.unit(o - d * 0.3), (13, 6, 38), A if k % 4 else B)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return abs(z) < 130 or (abs(z) < 290 and -0.6 < t < 1.4) or (abs(z) < 260 and abs(t) > 2.3) or (abs(t - 1.95) < 0.2 and -330 < z < -150)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3:
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k // 2 % 3], (C, B, C)[k // 2 % 3], 1 + k % 2, 0.95)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 150, clear, put)
    w.part = "bloom"                                              # the mark of where it used to be
    for k in range(70):
        t = math.tau * k / 70
        q = at_(t, -128 - 6 * math.sin(3 * k), 0)
        if q[1] @ F > 0.93 or abs(t - 1.95) < 0.0:
            continue
        w.plate(q[1] * (rise(q[1]) + 9), W.unit(q[1] + q[2] * 0.4 * math.sin(k)), q[2], (15, 7, 15), C if k % 2 else W.BLUE)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z) < 66:
            return ("skin", W.BLUE, False, 0)
        if abs(z + 128) < 15:
            return ("skin", W.BLUE, False, 0)
        sea = math.sin(3.2 * t + z / 130) + math.cos(z / 100 - 2 * t) < -0.15
        return ("sea", A if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0) if sea else ("land", (B, C, W.BLUE, C)[(i // 2 + h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, S)


def core(w):
    """that is the pudding"""
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if lat > 0.55 + 0.25 * math.sin(4 * q) else ((C if int(q * 11) % 4 else A), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    buckle(w)
    strap(w)
    tail_(w)
    tailor(w)
    pad(w)
    rest(w)
    core(w)
    air.fill(w, "button", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="spoon")
    land.first(w, "prong", "rope", "stitch", "brass", "leather", "man", "tape", "tailor", "button", "bloom", "palm", "window", "door", "house", "roof", "tree", "skin", "sea", "land", "core", "core")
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
    "whole": look(UP * 900 + S * 420 + F * 480, UP * 320 + F * 100, 104, W.unit(UP - F)),
    "groove": look(at_(0.95, 0, 118)[0], at_(0.1, 0, 90)[0], 108, at_(0.5)[1]),
    "buckle": look(at_(-0.5, -120, 330)[0], at_(0.1, 0, 90)[0], 104, at_(-0.2)[1]),
    "tail": look(at_(-0.3, -150, 250)[0], at_(-1.1, 0, 230)[0], 104, at_(-0.8)[1]),
    "tailor": look(at_(0.72, -30, 190)[0], at_(1.2, 120, 230)[0], 104, at_(1.0)[1]),
    "jungle": look(at_(2.35, 0, 120)[0], at_(3.1, 0, 90)[0], 108, at_(2.7)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Orbits", "cytoplasm": ("Kitchen", "streams"), "sky": "Afterglow"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Weevil", "Charge", 3), ("Squirrel", "Mass", 3), ("Poodle", "Space", 4), ("Gallus", "Time", 4), ("Peafowl", "Time", 4))]
HIVES = []
