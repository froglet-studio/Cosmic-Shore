"""Two rivers on the telephone who have never met.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "riverphone"
SEED = 4719
NAME = "You Hang Up First"
DESCRIPTION = "One is in Peru. They found the number on a bridge. It is all about the weather and what fell in. The cord goes over nine hills and a cow has got it round one leg. She has kept him on so long that there is a flood. They have both got a delta on the way, and he would like it to be a surprise. A town at one end has had no water since dinner. Go on then. No, you. The receiver is lying off on the bank with a small sea coming out of it. Fly along the cord over the hills, round where the cow is, in at one ear of it, and out down the wet end."
ORIGIN = {
    "maker": "somebody who had scratched a number on a bridge",
    "today": "two rivers, and nine hills between them",
    "needs": "one of them to hang up",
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


def lie(d):
    """it is how far off the middle of a river"""
    t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
    a = abs(math.remainder(t - 1.5, math.tau))
    b = abs(math.remainder(t + 1.5, math.tau))
    e = 1 if a < b else -1
    return e, abs((min(a, b)) * R - 34 * math.sin(z / 70 * 1.0 + e)), z


def rise(d):
    e, q, z = lie(d)
    return R + 14 + 15 * smooth(52, 100, q) + 9 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def tube(w, pts, r, m, hues, part, thick=10):
    for i in range(len(pts) - 1):
        v = pts[i + 1] - pts[i]
        L = float(np.linalg.norm(v))
        v = v / L
        c = (pts[i] + pts[i + 1]) / 2
        k = r(i / max(1, len(pts) - 2)) if callable(r) else r
        w.part = part
        hoop(w, c, v, turned(v, W.unit(c)), k, m, L * 0.94, thick, hues[i % len(hues)], tilt=0)


def phone(w, e):
    """an old one, with a round thing at each end"""
    t0 = 1.02 * e
    c, d, f, s = put_(t0, 0, 0)
    f = f * e
    s = np.cross(d, f)
    hue = B if e > 0 else C
    up = 236 if e > 0 else 60                                     # one is off, on the bank
    m = c + d * up + f * (0 if e > 0 else 66)
    pts = []
    for i in range(12):
        a = -1.12 + 2.24 * i / 11
        pts.append(m + s * 196 * math.sin(a) + d * (128 * math.cos(a) - 78))
    tube(w, pts, lambda q: 31 + 9 * abs(2 * q - 1), 9, ((hue,), (hue, hue, W.BLUE)), "phone", 12)
    for g in (-1, 1):
        a = 1.16 * g
        b = m + s * 208 * math.sin(a) + d * (128 * math.cos(a) - 106)
        n = W.unit(-d + s * 0.16 * -g)
        for h in range(3):
            w.part = "phone"
            hoop(w, b + n * (24 * h - 8), n, f, 46 + 14 * h, 12 + 2 * h, 24, 12, (hue,) if h != 1 else (W.BLUE, hue), tilt=0.2)
        w.part = "holes"
        for i in range(7):
            q = math.tau * i / 6
            r = 0 if i == 6 else 36
            w.plate(b + n * 44 + (f * math.cos(q) + np.cross(n, f) * math.sin(q)) * r, n, f, (19, 8, 19), W.BLUE)
    return m, c, d, f, s


def talkers(w):
    ends = []
    for e in (-1, 1):
        m, c, d, f, s = phone(w, e)
        ends.append((m + s * 210 - d * 60, e))
        t = 1.5 * e                                               # the head of it, listening
        c, d, f, s = put_(t, 34 * math.sin(e) * 0, 0)
        f = -f * e
        s = np.cross(d, f)
        for i in range(7):
            q = i / 6
            r = 74 - 26 * abs(q - 0.4) * 1.5
            w.part = "river"
            hoop(w, c + d * (22 + 36 * i) + f * (72 * q * q), W.unit(d + f * 0.5 * q), f, r, 14, 37, 13, (A, A, W.BLUE) if i % 2 else (A,), tilt=0.12)
        h = c + d * 262 + f * 78
        w.plate(h, W.unit(d + f * 0.4), f, (74, 13, 74), A)
        w.part = "eye"
        for g in (-1, 1):
            w.plate(h - d * 44 + f * 54 + s * 27 * g, f, d, (17, 12, 25), W.BLUE if e > 0 else C)
        w.part = "smile"
        for i in range(5):
            x = (i - 2) / 2
            w.plate(h - d * (92 - 15 * x * x) + f * 60 + s * 32 * x, f, W.unit(s + d * 0.8 * x), (10, 11, 17), B)
    c, d, f, s = put_(-0.62, 214)                                 # with a small sea coming out of it
    w.part = "spill"
    for i in range(9):
        for j in range(3):
            q = i / 8
            p, d, f, s = put_(-0.95 + 0.6 * q, 176 + 60 * q + (j - 1) * (22 + 26 * q), 6 + 9 * math.sin(3 * i))
            w.plate(p, W.unit(d + f * 0.3 * math.cos(3 * i)), f, (24 + 22 * q, 8, 34), A if (i + j) % 4 else W.BLUE)


def cord(w):
    """over nine hills, and it is a curly one"""
    n = 150
    for k in range(n):
        q = (k + 0.5) / n
        t = -0.9 + 1.8 * q
        z = 206 * (1 - 2 * smooth(0, 1, q)) * 0.9
        a = 0.86 * k
        y = 92 + 46 * abs(math.sin(math.pi * 4.5 * q)) + 30 * math.sin(math.pi * q)
        c, d, f, s = put_(t, z, y)
        g = W.unit(f - s * 0.7 * math.sin(math.pi * q))
        u = np.cross(g, d)
        o = d * math.cos(a) + u * math.sin(a)
        w.part = "cord"
        w.plate(c + o * 26, o, W.unit(np.cross(g, o) + g * 0.24), (12, 11, 25), B if q > 0.5 else C)
    for k in range(9):
        q = (k + 0.5) / 9
        c, d, f, s = put_(-0.84 + 1.68 * q, 206 * (1 - 2 * smooth(0, 1, q)) * 0.9)
        r = 58
        w.part = "hill"
        for h in range(3):
            hoop(w, c + d * (12 + 23 * h), d, f, r - 14 * h, 11 - 2 * h, 25, 11, ((C, W.BLUE, B)[h] if k % 2 else (A, B, W.BLUE)[h],), tilt=0.55)
    c, d, f, s = put_(0.08, 60)                                   # has got it round one leg
    w.part = "cow"
    b = c + d * 24
    w.plate(b + d * 38, d, f, (38, 34, 40), W.BLUE)
    w.plate(b + d * 38 - f * 36, d, f, (36, 33, 30), B)
    w.plate(b + d * 53 + f * 38, f, d, (24, 32, 26), B)
    w.plate(b + d * 45 + f * 58, f, d, (18, 11, 15), W.BLUE)
    for g in (-1, 1):
        w.plate(b + d * 72 + f * 36 + s * 12 * g, f, W.unit(d + s * 0.6 * g), (6, 6, 16), C)
        for x in (-1, 1):
            w.plate(b + d * 10 + f * 27 * x + s * 12 * g, f, d, (9, 9, 26), W.BLUE)
    w.part = "cord"
    for i in range(12):
        a = 1.05 * i
        w.plate(b + d * (3 + 1.7 * i) + f * 27 + s * 12 + (f * math.cos(a) + s * math.sin(a)) * 15, f * math.cos(a) + s * math.sin(a), W.unit(-f * math.sin(a) + s * math.cos(a)), (8, 6, 13), C)


def rest(w):
    for e in (-1, 1):                                             # and they both have a delta on the way
        for j in range(-10, 11):
            z = 48 * j
            t = 1.5 * e + 34 * math.sin(z / 70 + e) / R
            if abs(z) < 90:
                continue
            for g in range(3):
                c, d, f, s = put_(t, z, 7)
                w.part = "water"
                w.plate(c + f * 31 * (g - 1), d, s, (29, 9, 45), A if (j + g) % 4 else W.BLUE)

    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        e, q, z = lie(d)
        return q < 78 or abs(t) < 1.3 and abs(z) < 285 or abs(abs(t) - 1.5) < 0.42 and abs(z) < 170

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        far = d @ F > 0
        if k % 2:
            hs(w, c + d * 3, d, f, (B, W.BLUE, B)[k // 2 % 3] if far else (C, W.BLUE, C)[k // 2 % 3], (C, B)[k // 2 % 2] if far else (B, C)[k // 2 % 2], 1 + k % 3 // 2, 0.95, A)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (B, B, W.BLUE) if far else (C, C, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), W.BLUE)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        e, q, z = lie(d)
        if q < 74:
            return ("bed", W.BLUE, False, 0)
        return ("land", ((B if d @ F > 0 else C) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(lat - 0.5 * math.sin(2 * q)) < 0.22 else ((B if math.sin(q) > 0 else C), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    talkers(w)
    cord(w)
    rest(w)
    core(w)
    air.fill(w, "bell", "rope", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="boat")
    land.first(w, "eye", "smile", "holes", "cow", "cord", "spill", "phone", "river", "hill", "water", "window", "door", "house", "roof", "tree", "bed", "land", "core", "core")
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
    "whole": look(S * 900 + UP * 700, UP * 260, 104, UP),
    "one": look(at_(0.5, -60, 330)[0], at_(1.3, 0, 190)[0], 106, at_(0.9)[1]),
    "two": look(at_(-0.36, -120, 330)[0], at_(-1.3, 0, 150)[0], 106, at_(-0.8)[1]),
    "cord": look(at_(-0.5, 60, 210)[0], at_(0.2, 0, 90)[0], 106, at_(-0.1)[1]),
    "cow": look(at_(0.32, 200, 130)[0], at_(0.08, 50, 70)[0], 104, at_(0.2)[1]),
    "ear": look(at_(0.72, 330, 190)[0], at_(1.05, 120, 170)[0], 106, at_(0.9)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Telegraph", "cytoplasm": ("Pond", "streams"), "sky": "Pleats"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Time", 5), ("Polliwog", "Mass", 5), ("Apalone", "Space", 4), ("Anhinga", "Charge", 4), ("Dytiscus", "Space", 4))]
HIVES = []
