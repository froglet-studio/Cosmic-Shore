"""a storm learning to drive
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "learnerstorm"
SEED = 4777
NAME = "Mirror, Signal, Then Thunder"
DESCRIPTION = "The storm is having its first lesson. It has got an L on the front and an L on the back and the instructor has both feet on the brake. It went round the roundabout nine times and picked up a bandstand. Mirror, says the instructor, signal, and only then thunder."
ORIGIN = {
    "maker": "a storm, with both hands on the wheel",
    "today": "a roundabout, and an instructor",
    "needs": "everybody else to pull over",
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


TOP_ = 372


def rise(d):
    return R + 12


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)


def P(x, y, z):
    return UP * (R + 14 + z) + F * x + S * y


def bend(z):
    return 34 * math.sin(z / 88), 30 * math.cos(z / 74) - 30


def storm(w):
    for h in range(9):                                            # round and round
        z = 26 + 38 * h
        r = 34 + 118 * (h / 8) ** 1.5
        bx, by = bend(z)
        w.part = "funnel"
        hoop(w, P(bx, by, z), UP, F, r, max(8, round(math.tau * r / 42)), 37, 14, ((B, B, W.BLUE), (B, A, B))[h % 2], tilt=-0.32 - 0.02 * h, off=0.5 * h)
    bx, by = bend(TOP_)
    c = P(bx, by, TOP_ + 92)
    BL = [(0, 0, 0, 128), (-22, 122, -14, 84), (-22, -122, -14, 84), (-96, 0, 10, 92), (10, 58, 74, 74), (6, -62, 70, 70)]
    for m, (x, y, z, r) in enumerate(BL):                         # the rest of it, and it is concentrating
        k = max(5, round(math.pi * r / 41))
        for i in range(k):
            la = math.pi * ((i + 0.5) / k - 0.5)
            rr = r * math.cos(la)
            n = max(4, round(math.tau * rr / 45))
            for j in range(n):
                a = math.tau * (j + 0.5 * (i % 2)) / n
                o = (F * math.cos(a) + S * math.sin(a)) * math.cos(la) + UP * math.sin(la)
                q = F * x + S * y + UP * z + o * r
                if any(np.linalg.norm(q - (F * X_ + S * Y_ + UP * Z_)) < R_ + 5 for v, (X_, Y_, Z_, R_) in enumerate(BL) if v != m):
                    continue
                w.part = "cloud"
                w.plate(c + q, o, W.unit(np.cross(o, UP if abs(o @ UP) < 0.9 else S)), (math.pi * r / k * 0.95, 13, math.tau * rr / n * 0.94), B if (i + 2 * j) % 5 else W.BLUE)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(c + F * 131 + S * 40 * e + UP * 22, F, UP, (42, 12, 46), W.BLUE)
        w.plate(c + F * 140 + S * 36 * e + UP * 16, F, UP, (17, 10, 20), B)
        w.plate(c + F * 128 + S * 42 * e + UP * 56, F, W.unit(S * e + UP * 0.2), (12, 13, 50), C)
    for i in range(-2, 3):                                        # with its tongue out
        w.plate(c + F * 130 + S * 15 * i - UP * 34, F, S, (10, 12, 14), C)
    w.plate(c + F * 140 + S * 26 - UP * 44, F, UP, (17, 11, 26), C)
    p = c + F * 236 - UP * 60                                     # both hands on the wheel
    a1 = W.unit(F * -0.55 + UP * 0.84)
    w.part = "wheel"
    hoop(w, p, a1, S, 66, 14, 17, 17, (C, C, W.BLUE), tilt=0)
    for i in range(3):
        o = S * math.cos(math.tau * i / 3 + 0.5) + np.cross(a1, S) * math.sin(math.tau * i / 3 + 0.5)
        w.plate(p + o * 32, a1, o, (13, 11, 46), W.BLUE)
    for e in (-1, 1):
        q0 = c + F * 92 + S * 128 * e - UP * 52
        q1 = p + S * 78 * e
        v = W.unit(q1 - q0)
        L = float(np.linalg.norm(q1 - q0))
        for k in range(3):
            w.part = "arm"
            hoop(w, q0 + v * L * (k + 0.5) / 3, v, UP, 17, 6, L / 3 * 0.92, 10, (B, B, W.BLUE), tilt=0)
        w.part = "hand"
        w.plate(q1 + v * 8 + a1 * 14, a1, v, (28, 17, 30), A)
    for e in (-1, 1):                                             # an L on the front and an L on the back
        z = 214
        bx, by = bend(z)
        q = P(bx, by, z) + F * e * 132 + S * 0
        for i in (-1, 0, 1):
            for h in (-1, 0, 1):
                w.part = "sign"
                w.plate(q + S * 34 * i + UP * 34 * h, F * e, UP, (33, 10, 33), W.BLUE)
        right = np.cross(UP, F * -e)
        w.part = "letter"
        w.plate(q + F * e * 11 - right * 20, F * e, UP, (15, 9, 76), C)
        w.plate(q + F * e * 11 + right * 10 - UP * 30, F * e, S, (15, 9, 44), C)
    q = c + S * 206 + F * 60 + UP * 6                             # the instructor
    for i in range(2):
        w.part = "seat"
        w.plate(q + UP * (-6 + 48 * i) - F * 30 * i, UP if i == 0 else F, F if i == 0 else UP, (56, 13, 60), A)
    w.part = "folk"
    person(w, q + UP * 4, UP, F, C, W.BLUE, (2.2, 0.9), 1.35)
    w.part = "seat"
    for e in (-1, 1):
        w.plate(q + F * 46 + S * 11 * e - UP * 4, UP, F, (13, 14, 42), W.BLUE)


def picked(w):
    """what it picked up"""
    c = P(30, 214, 250)
    u = W.unit(UP + S * 0.3 + F * 0.16)
    f = W.unit(F - u * (F @ u))
    for k in range(8):                                            # a bandstand
        a = math.tau * k / 8
        o = f * math.cos(a) + np.cross(u, f) * math.sin(a)
        w.part = "bandstand"
        w.plate(c + o * 46 + u * 48, o, u, (9, 9, 66), W.BLUE)
        w.plate(c + o * 38, u, o, (36, 14, 34), C)
    for k, r in ((0, 50), (1, 30), (2, 12)):
        hoop(w, c + u * (92 + 17 * k), u, f, r, 8 - 2 * k, 27, 10, (C, A) if k % 2 == 0 else (C, W.BLUE), tilt=0.95)
    for k in range(3):
        w.part = "folk"
        a = math.tau * k / 3
        person(w, c + (f * math.cos(a) + np.cross(u, f) * math.sin(a)) * 19 + u * 8, u, f, (B, A, W.BLUE)[k], C, (1.2, 1.4), 0.62)
    for k in range(20):                                           # hats, sheep, a shed, somebody's tea
        a = 2.4 * k
        z = 60 + 15 * k
        r = 118 + 7.5 * k
        o = F * math.cos(a) + S * math.sin(a)
        if abs(a % math.tau - math.pi / 2) < 0.55 and 170 < z < 390:
            continue
        q = P(0, 0, z) + o * r
        v = W.unit(np.cross(UP, o) + UP * 0.3)
        w.part = "bits"
        w.plate(q, W.unit(o + UP * math.sin(k)), v, (24, 22, 32), (C, A, W.BLUE)[k % 3])
        w.plate(q + UP * 24, W.unit(UP + o * 0.4), v, (16, 12, 20), (A, W.BLUE, C)[k % 3])


def car(w, c, d, f, hue):
    s = np.cross(d, f)
    w.part = "car"
    w.plate(c + d * 26, d, f, (46, 24, 90), hue)
    w.plate(c + d * 50 - f * 6, d, f, (40, 21, 46), W.BLUE if hue != W.BLUE else A)
    for e in (-1, 1):
        for i in (-1, 1):
            w.plate(c + s * 30 * e + f * 26 * i + d * 14, s, d, (22, 10, 22), B if hue != B else W.BLUE)


def rest(w):
    for k in range(22):                                           # the kerb of it
        a = math.tau * k / 22
        d = W.unit(UP * math.cos(0.46) + (F * math.cos(a) + S * math.sin(a)) * math.sin(0.46))
        w.part = "kerb"
        w.plate(d * (R + 21), d, turned(d, np.cross(UP, d)), (22, 16, math.tau * math.sin(0.46) * R / 22 * 0.9), W.BLUE if k % 2 else C)
    for m in range(4):                                            # everybody else has pulled over
        for k in range(5):
            a = math.pi / 2 * m + math.pi / 4
            q = 1.16 + 0.30 * k
            o = F * math.cos(a) + S * math.sin(a)
            x = np.cross(UP, o)
            e = 1 if k % 2 else -1
            d = W.unit(UP * math.cos(q) + o * math.sin(q) + x * 0.15 * e)
            f = turned(d, W.unit(UP + x * 0.9 * e * (k < 3)))
            car(w, d * rise(d), d, f, (C, A, W.BLUE, C, B)[(k + m) % 5])

    def clear(d, x, z):
        q = math.acos(max(-1.0, min(1.0, float(d @ UP))))
        a = math.atan2(d @ S, d @ F)
        b = abs((a - math.pi / 4 + math.pi / 4) % (math.pi / 2) - math.pi / 4)
        return q < 1.02 or q < 2.6 and b * math.sin(q) < 0.27

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (C, W.BLUE, A)[k // 2 % 3], (A, C, C)[k // 2 % 3], 1 + k % 3, 0.95, B)
        else:                                                     # and the trees lean
            v = W.unit(d + turned(d, np.cross(UP, d)) * 0.45)
            for h in range(3):
                w.part = "tree"
                hoop(w, c + d * 4 + v * (58 + 27 * h), v, f, (24, 33, 21)[h], (6, 8, 6)[h], 27, 12, (A, A, W.BLUE), tilt=0.2 * (h - 1))
            w.plate(c + v * 23, W.unit(f - v * (f @ v)), v, (12, 12, 44), C)
    spread(w, 178, clear, put)

    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, float(d @ UP))))
        a = math.atan2(d @ S, d @ F)
        b = abs((a - math.pi / 4 + math.pi / 4) % (math.pi / 2) - math.pi / 4)
        if q < 0.46:
            return ("grass", A if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        if q < 0.94 or q < 2.7 and b * math.sin(q) < 0.20:
            return ("road", W.BLUE if (i + 2 * h) % 6 == 0 else B, False, 0)
        return ("land", (C if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 48, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(math.sin(2 * q + 3 * lat)) < 0.6 else (B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    storm(w)
    picked(w)
    rest(w)
    core(w)
    air.fill(w, "cloud", "road", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="cone")
    land.first(w, "eye", "letter", "sign", "hand", "wheel", "folk", "seat", "bandstand", "bits", "arm", "funnel", "cloud", "car", "kerb", "window", "door", "house", "roof", "tree", "grass", "road", "land", "core", "core")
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
    "whole": look(F * 920 + UP * 860 + S * 300, UP * 660, 106, UP),
    "front": look(P(560, -60, 330), P(0, 0, 330), 106, UP),
    "band": look(P(300, 420, 330), P(20, 130, 300), 106, UP),
    "wheel": look(P(420, 120, 520), P(60, 0, 420), 104, UP),
    "back": look(at_(-1.10, 60, 230)[0], P(0, 0, 260), 106, at_(-0.8)[1]),
    "road": look(W.unit(UP * math.cos(1.75) + W.unit(F + S) * math.sin(1.75)) * (R + 210), P(0, 0, 160), 104, W.unit(UP * math.cos(1.4) + W.unit(F + S) * math.sin(1.4))),
}
PARTS = {"nucleus": "Peel", "membrane": "Swirl", "cytoplasm": ("Puddle", "clumps"), "sky": "Murk"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Birch", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Drongo", "Mass", 4), ("LaceBug", "Space", 4), ("Merops", "Time", 4), ("Lampris", "Charge", 4), ("Owlfly", "Mass", 4))]
HIVES = []
