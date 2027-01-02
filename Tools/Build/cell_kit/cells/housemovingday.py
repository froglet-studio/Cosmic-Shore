"""a whole town built on the back of a whale-sized snail of cloud
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "housemovingday"
SEED = 4759
NAME = "It Did Say It Was Moving House"
DESCRIPTION = "The house next door is moving, and it has not told anybody. It has got its skirts up and it is going down the road on its bricks. The path is running after it with the gate. There is a gap in the terrace like a tooth, and the bath is still in it."
ORIGIN = {
    "maker": "the house next door, which had said so all along",
    "today": "its skirts up, and a clear road",
    "needs": "the path to keep up with it",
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
    return R + 12


def build_(w, c, u, f, wide, deep, tall, hue, roof, k, part="brick"):
    """a proper house, with a front"""
    s = np.cross(u, f)
    P_ = 39
    nx, ny, nh = max(2, round(wide / P_)), max(2, round(deep / P_)), max(2, round(tall / P_))
    px, py, ph = wide / nx, deep / ny, tall / nh
    for h in range(nh):
        for e in (-1, 1):
            for i in range(nx):
                z = (i + 0.5) * px - wide / 2
                glass = h % 2 == 1 and i % 2 == 1
                w.part = "glass" if glass else part
                if h < 2 and i == 0 and e > 0:
                    w.part = "front"
                    w.plate(c + f * (deep / 2 + 3) + s * z + u * (h + 0.5) * ph, f, u, (px * 0.8, 15, ph * 0.98), C if hue != C else B)
                    continue
                w.plate(c + f * deep / 2 * e + s * z + u * (h + 0.5) * ph, f, u, (px * 0.95, 10 if glass else 15, ph * 0.95), W.BLUE if glass else hue)
            for i in range(1, ny - 1) if ny > 2 else ():
                z = (i + 0.5) * py - deep / 2
                w.part = part
                w.plate(c + s * wide / 2 * e + f * z + u * (h + 0.5) * ph, s, u, (py * 0.95, 15, ph * 0.95), hue if (h + i + k) % 4 else W.BLUE)
    m = max(2, round(wide / 46))
    for e in (-1, 1):
        for i in range(m):
            for j in (0, 1):
                w.part = "tiles"
                q = (j + 0.5) / 2
                w.plate(c + s * ((i + 0.5) / m - 0.5) * (wide + 14) + f * e * (deep / 2 + 9) * (1 - q) + u * (tall + 10 + deep * 0.42 * q), W.unit(u + f * e * 0.8), W.unit(f * e - u * 0.8), (wide / m * 0.98, 13, deep * 0.335), roof if (i + j) % 3 else W.BLUE)
    w.part = "stack"
    for h in range(3):
        w.plate(c + s * wide * 0.3 + u * (tall + deep * 0.42 + 26 * h + 8), f, u, (30, 26, 25), hue)


def runner(w):
    """down the road on its bricks"""
    c, d, f, s = at_(0.98, 14, 104)
    u = W.unit(d + f * 0.20)
    g = turned(u, s)
    build_(w, c, u, g, 196, 150, 236, B, C, 1, "runner")
    x = np.cross(u, g)
    fwd = turned(u, f)
    for i in range(16):                                           # it has got its skirts up
        a = math.tau * i / 16
        o = g * math.cos(a) * 92 + x * math.sin(a) * 112
        w.part = "skirt"
        w.plate(c + o - u * (10 + 11 * (i % 2)), W.unit(o + u * 50), u, (39, 12, 36), W.BLUE if i % 2 else A)
    for e in (-1, 1):
        hip = c + g * 38 * e - u * 14
        foot = at_(0.98 + (0.24 if e > 0 else -0.22), 14 + 38 * e, 20 if e > 0 else 44)[0]
        knee = (hip + foot) / 2 + fwd * 44
        for p, q in ((hip, knee), (knee, foot)):
            v = W.unit(q - p)
            L = float(np.linalg.norm(q - p))
            for i in range(3):
                w.part = "leg"
                hoop(w, p + v * L * (i + 0.5) / 3, v, g, 19, 7, L / 3 * 0.95, 12, (B, W.BLUE), tilt=0)
        w.part = "boot"
        w.plate(foot + fwd * 14, W.unit(d + fwd * (0.0 if e > 0 else -0.7)), fwd, (38, 24, 66), C)
    for e in (-1, 1):
        w.part = "eye"
        p = c + fwd * 121 + g * 34 * e + u * 158
        w.plate(p, fwd, u, (31, 14, 39), W.BLUE)
        w.plate(p + fwd * 11 + u * 2, fwd, u, (12, 9, 14), C)
    for i in range(5):
        w.plate(c + fwd * 116 + g * 20 * (i - 2) + u * (92 + 4 * (i - 2) ** 2), fwd, g, (14, 13, 19), C)
    for k in range(5):                                            # smoke, going the other way
        w.part = "smoke"
        p = c + u * (330 + 12 * k) - fwd * (24 + 44 * k) + g * 50
        hoop(w, p, fwd, u, 15 + 5 * k, 6 + k, 24, 10, (W.BLUE,), tilt=0)


def path(w):
    """and the path is running after it"""
    for i in range(25):
        t = 0.10 + 0.026 * i
        z = 190 * (1 - smooth(0.10, 0.42, t)) + 14 + 34 * math.sin(16 * t) * smooth(0.25, 0.4, t)
        y = 14 + 23 * (1 + math.sin(21 * t))
        c, d, f, s = at_(t, z, y)
        v = W.unit(at_(t + 0.005, 190 * (1 - smooth(0.10, 0.42, t + 0.005)) + 14 + 34 * math.sin(16 * (t + 0.005)) * smooth(0.25, 0.4, t), 14 + 23 * (1 + math.sin(21 * (t + 0.005))))[0] - c)
        x = np.cross(d, v)
        for j in (-1, 0, 1):
            w.part = "path"
            w.plate(c + x * 27 * j, np.cross(v, x) if np.cross(v, x) @ d > 0 else -np.cross(v, x), v, (26, 11, 15), W.BLUE if (i + j) % 2 else A)
    c, d, f, s = at_(0.10 + 0.026 * 25.6, 14, 62)                 # with the gate
    w.part = "gate"
    for j in range(-3, 4):
        w.plate(c + s * 17 * j + d * (14 + 4 * (3 - abs(j))), f, d, (12, 10, 72 + 6 * (3 - abs(j))), C)
    for h in (-1, 1):
        w.plate(c + d * (14 + 22 * h) - f * 11, f, s, (12, 10, 122), W.BLUE)


def terrace(w):
    n = 0
    for e in (-1, 1):
        for i in range(-2, 11):
            t = 0.10 + 0.262 * i
            if e > 0 and i == 0:                                  # like a tooth
                continue
            c, d, f, s = at_(t, 282 * e, 0)
            build_(w, c, d, W.unit(-s * e), 116, 116, 118 + 39 * ((i * 2 + (e > 0)) % 3 == 0), (C, A, W.BLUE)[n % 3] if (n % 3) < 2 else C, B, n)
            n += 1
    c, d, f, s = at_(0.10, 282, 0)                                # the bath is still in it
    for i in range(-2, 3):
        for j in range(-2, 3):
            w.part = "lino"
            w.plate(c + f * 23 * i + s * 27 * j + d * 7, d, f, (26, 12, 22), B if (i + j) % 2 else W.BLUE)
    for i in range(5):
        b = 25 if 0 < i < 4 else 17
        for e in (-1, 1):
            w.part = "bath"
            w.plate(c + s * 23 * (i - 2) + f * b * e + d * 42, W.unit(f * e - d * 0.3), s, (36, 11, 22), A)
        w.plate(c + s * 23 * (i - 2) + d * 54, d, s, (2 * b - 12, 9, 22), W.BLUE)
    for e in (-1, 1):
        w.plate(c + s * 59 * e + d * 44, W.unit(s * e - d * 0.2), d, (36, 11, 36), A)
    w.part = "folk"
    person(w, c + d * 30 + s * 18, d, W.unit(-s), C, B, (1.9, 0.5), 0.8)
    for h in range(4):                                            # and where the stairs went
        for j in range(3):
            w.part = "scar"
            w.plate(c + f * 54 * 1 + s * (30 * j - 30) + d * (20 + 34 * h), f, s, (30, 7, 26), (C, W.BLUE)[(h + j) % 2])
    for k in range(9):                                            # come out on their steps
        c, d, f, s = at_(0.02 + 0.27 * k, 176 * (-1) ** k, 2)
        w.part = "folk"
        person(w, c, d, W.unit(f * (1 if k < 3 else -1) - s * 0.5 * (-1) ** k), (B, C, A)[k % 3], (C, A, B)[k % 3], (0.4, 2.4) if k % 2 else (1.9, 1.9), 0.95)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -0.75 < t < 3.05 and abs(y) < 400

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            build_(w, c, d, f, 116, 116, 118, (C, B, A)[k // 3 % 3], (B, C, C)[k // 3 % 3], k)
        else:
            for h in range(3):
                w.part = "tree"
                hoop(w, c + d * (62 + 27 * h), d, f, (25, 34, 22)[h], (6, 8, 6)[h], 27, 12, (A, A, W.BLUE), tilt=0.2 * (h - 1))
            w.plate(c + d * 24, f, d, (12, 12, 46), C)
    spread(w, 195, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if -0.72 < t < 3.05 and abs(y) < 118:
            return ("road", A if (i + h) % 5 else W.BLUE, False, 0)
        if -0.72 < t < 3.05 and abs(y) < 210:
            return ("kerb", W.BLUE, False, 0)
        return ("land", ((B if d @ S > 0 else C) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if (int(8 * lat + 20) % 3 == 0) else ((C if math.sin(6 * q + 3 * int(8 * lat + 20)) > 0 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    runner(w)
    path(w)
    terrace(w)
    rest(w)
    core(w)
    air.fill(w, "cloud", "road", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="house")
    land.first(w, "eye", "gate", "glass", "front", "smoke", "scar", "stack", "boot", "folk", "skirt", "leg", "bath", "lino", "path", "runner", "brick", "tiles", "tree", "kerb", "road", "land", "core", "core")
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
    "whole": look(F * 960 + UP * 620 + S * 220, UP * 360 + F * 260, 106, UP),
    "runner": look(at_(1.62, -60, 170)[0], at_(1.0, 14, 210)[0], 106, at_(1.3)[1]),
    "path": look(at_(0.22, -40, 190)[0], at_(0.86, 14, 130)[0], 108, at_(0.5)[1]),
    "gap": look(at_(0.04, 30, 210)[0], at_(0.10, 282, 60)[0], 104, at_(0.1, 120)[1]),
    "legs": look(at_(1.34, 90, 60)[0], at_(0.94, 10, 110)[0], 110, at_(1.1)[1]),
    "street": look(at_(-0.7, 0, 200)[0], at_(0.4, 20, 110)[0], 108, at_(-0.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Firstclasspost", "cytoplasm": ("Puddle", "clumps"), "sky": "Mindthebannister"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Greyhound", "Mass", 4), ("Fregata", "Time", 4), ("Gallus", "Space", 4), ("Tapirus", "Charge", 2), ("Harvestman", "Mass", 4))]
HIVES = []
