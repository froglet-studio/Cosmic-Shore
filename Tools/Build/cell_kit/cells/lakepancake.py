"""a frozen lake being turned like a pancake
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lakepancake"
SEED = 4784
NAME = "It Is Done on This Side"
DESCRIPTION = "The lake is done on this side. They have got a long thing under the edge of it and they are going to turn it over. All the skaters have been told to go up at the same time and come down when it does. There is a man with butter. Somebody's dog has gone right up over the trees."
ORIGIN = {
    "maker": "a cook, with a very long arm",
    "today": "a lake, done on one side",
    "needs": "everybody to go up at once",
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


def P(x, y, z):
    return UP * (R + 14 + z) + F * x + S * y


TILT = 0.62
MID = P(0, 0, 300)
UU = W.unit(UP * math.cos(TILT) - F * math.sin(TILT))
VV = W.unit(F * math.cos(TILT) + UP * math.sin(TILT))
RAD = 330


def L(x, y, z=0.0):
    """a place on the lake, which sags; x goes up it"""
    q = (x * x + y * y) / RAD ** 2
    return MID + VV * x + S * y + UU * (z - 74 * q + 16 * math.sin(x / 70))


def lake(w):
    k = 0
    r = RAD - 22
    while r > 20:
        n = round(math.tau * r / 47)
        for i in range(n):
            a = math.tau * (i + 0.5 * (k % 2)) / n
            x, y = r * math.cos(a), r * math.sin(a)
            p = L(x, y)
            a1 = L(x + 4, y) - L(x - 4, y)
            b1 = L(x, y + 4) - L(x, y - 4)
            nn = W.unit(np.cross(a1, b1))
            nn = nn if nn @ UU > 0 else -nn
            o = W.unit(L(1.02 * x, 1.02 * y) - p)
            w.part = "ice"
            w.plate(p, nn, o, (math.tau * r / n * 0.95, 13, 42), W.BLUE if (i * 3 + k) % 7 == 0 else A)
            # done on this side
            w.part = "done"
            w.plate(p - nn * 22, nn, o, (math.tau * r / n * 0.93, 13, 42), C if math.sin(x / 40) + math.sin(y / 33) < 0.9 else B)
        r -= 45
        k += 1
    for i in range(40):                                           # and it is a bit crisp round the edge
        a = math.tau * i / 40
        p = L((RAD + 4) * math.cos(a), (RAD + 4) * math.sin(a))
        o = W.unit(p - MID)
        w.part = "edge"
        w.plate(p - UU * 10 + o * 5 * (i % 2), o, W.unit(np.cross(UU, o)), (42 + 8 * (i % 3), 13, 49), C if i % 4 else W.BLUE)


def people(w):
    for k in range(19):                                           # all at the same time
        a = 2.39996 * k
        r = 58 * math.sqrt(k + 0.8)
        x, y = r * math.cos(a), r * math.sin(a)
        p = L(x, y, 74 + 26 * math.sin(2.2 * k))
        u = W.unit(UP * 0.7 + UU * 0.6 + S * 0.2 * math.sin(k))
        f = W.unit(F * math.cos(1.3 * k) + S * math.sin(1.3 * k))
        f = W.unit(f - u * (f @ u))
        w.part = "folk"
        person(w, p, u, f, (C, B, W.BLUE)[k % 3], (B, C, A)[k % 3], (2.3, 2.5) if k % 2 else (1.7, 2.9), 1.05)
        for e in (-1, 1):
            w.part = "skate"
            w.plate(p + np.cross(u, f) * 8 * e - u * 9, np.cross(u, f), f, (7, 5, 30), W.BLUE)
    c = P(230, -120, 640)                                         # somebody's dog
    f = W.unit(S + UP * 0.3)
    s = np.cross(UP, f)
    w.part = "dog"
    hoop(w, c, f, UP, 15, 7, 58, 10, (B, B, W.BLUE), tilt=0)
    w.plate(c + f * 44 + UP * 15, UP, f, (22, 22, 30), B)
    for e in (-1, 1):
        w.plate(c + f * 38 + UP * 32 + s * 13 * e, W.unit(s * e + UP), UP, (12, 6, 24), W.BLUE)
        for i in (-1, 1):
            v = W.unit(f * i - UP * 0.5 + s * 0.3 * e)
            w.plate(c + f * 22 * i + s * 10 * e + v * 20, W.unit(np.cross(v, s)), v, (8, 8, 34), B)
    w.plate(c - f * 42 + UP * 14, s, W.unit(-f + UP), (8, 8, 32), B)


def cook(w):
    """a long thing, under the edge of it"""
    for i in range(6):                                            # the blade of it
        for j in range(-2, 3):
            w.part = "slice"
            p = L(-RAD + 38 + 43 * i, 44 * j) - UU * 52
            q = L(-RAD + 42 + 43 * i, 44 * j) - UU * 52
            if j in (-1, 1) and 1 <= i <= 4:
                continue
            w.plate(p, UU, W.unit(q - p), (42, 11, 42), W.BLUE if (i + j) % 2 else B)
    p0 = L(-RAD + 20, 0) - UU * 52
    c, d, f, s = at_(-1.12, 0, 210)
    v = W.unit(c - p0)
    Ls = float(np.linalg.norm(c - p0))
    m = round(Ls / 40)
    for i in range(m):
        w.part = "handle"
        hoop(w, p0 + v * Ls * (i + 0.5) / m, v, UP, 17, 6, Ls / m * 0.96, 10, (B, B, W.BLUE), tilt=0)
    c, d, f, s = at_(-1.24, 0, 0)                                 # the cook
    for h in range(6):
        r = (78, 88, 84, 72, 58, 44)[h]
        w.part = "cook"
        hoop(w, c + d * (22 + 40 * h), d, f, r, round(math.tau * r / 42), 39, 14, ((W.BLUE, C), (C,))[h % 2] if h < 3 else (C, C, W.BLUE), tilt=0.1 * h - 0.1)
    for h in range(3):
        w.part = "cook"
        hoop(w, c + d * (268 + 26 * h), d, f, (38, 42, 32)[h], 9, 26, 12, (W.BLUE, C), tilt=0.5 * (h - 1))
    for h in range(3):                                            # in a tall hat
        w.part = "hat"
        r = (36, 38, 52)[h]
        hoop(w, c + d * (346 + 36 * h), d, f, r, round(math.tau * r / 30), 35, 11, (W.BLUE, W.BLUE, B), tilt=0)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(c + d * 298 + f * 48 + s * 15 * e, f, d, (12, 9, 16), B)
        q0 = c + d * 226 + s * 62 * e
        q1 = c + d * 212 + f * (104 + 38 * e) + s * 10 * e
        v = W.unit(q1 - q0)
        Lx = float(np.linalg.norm(q1 - q0))
        for k in range(3):
            w.part = "arm"
            hoop(w, q0 + v * Lx * (k + 0.5) / 3, v, d, 19, 6, Lx / 3 * 0.94, 11, (C, W.BLUE), tilt=0)
    c, d, f, s = at_(-0.92, 250, 0)                               # a man with butter
    w.part = "folk"
    person(w, c, d, f, B, A, (1.5, 1.5), 1.7)
    for i in range(3):
        w.part = "butter"
        w.plate(c + f * 62 + s * 32 * (i - 1) + d * 96, d, s, (46, 40, 31), C)
    w.plate(c + f * 62 + d * 72, d, s, (62, 7, 112), W.BLUE)


def rest(w):
    for i in range(34):                                           # where it was, and all the little fishes
        a = 2.39996 * i
        r = 46 * math.sqrt(i + 0.5)
        c, d, f, s = at_(r * math.cos(a) / R + 0.10, r * math.sin(a), 0)
        g = W.unit(f * math.cos(2 * i) + s * math.sin(2 * i))
        w.part = "fish"
        w.plate(c + d * 18, np.cross(d, g), g, (22, 11, 38), (C, B)[i % 2])
        w.plate(c + d * 18 - g * 28, np.cross(d, g), W.unit(d + g * 0.1), (12, 7, 28), W.BLUE)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return math.hypot((t - 0.1) * R, y) < 330 or -1.5 < t < 0 and abs(y) < 320

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 4 == 0:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 4 % 3], (B, C, W.BLUE)[k // 4 % 3], 1 + k % 3, 0.95, C)
        else:                                                     # snow on them
            for h, r in ((0, 32), (1, 24), (2, 15)):
                w.part = "tree"
                hoop(w, c + d * (38 + 29 * h), d, f, r, 8 - h, 31, 10, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 14, f, d, (11, 11, 26), C)
    spread(w, 172, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        q = math.hypot((t - 0.1) * R, y)
        if q < 300:
            return ("bed", B if (i + h) % 3 else W.BLUE, False, 0)
        if q < 340:
            return ("shore", C, False, 0)
        return ("snow", W.BLUE if (i + 2 * h) % 3 else A, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if lat > 0.4 * math.sin(3 * q) else (B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    people(w)
    lake(w)
    cook(w)
    rest(w)
    core(w)
    air.fill(w, "flake", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="spoon")
    land.first(w, "eye", "skate", "folk", "dog", "butter", "hat", "arm", "cook", "fish", "slice", "handle", "edge", "ice", "done", "window", "door", "house", "roof", "tree", "bed", "shore", "snow", "land", "core", "core")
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
    "whole": look(S * 900 + UP * 860 + F * 200, UP * 600, 108, UP),
    "under": look(P(300, 60, 60), P(-160, 0, 220), 110, UP),
    "over": look(MID + UU * 330 + S * 330 - VV * 60, MID + UU * 30, 106, UP),
    "cook": look(at_(-0.62, 270, 170)[0], at_(-1.2, 0, 210)[0], 106, at_(-0.9)[1]),
    "shore": look(at_(1.35, 60, 200)[0], P(0, 0, 260), 106, at_(1.0)[1]),
    "slice": look(at_(-1.10, -200, 260)[0], P(-120, 0, 200), 106, at_(-0.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Makeawish", "cytoplasm": ("Pinewood", "even"), "sky": "Elder"}
FLORA = [
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Salvinia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Carassius", "Space", 4), ("Beaver", "Mass", 2), ("Triops", "Time", 4), ("Phoenicopterus", "Charge", 4), ("Catfish", "Time", 4))]
HIVES = []
