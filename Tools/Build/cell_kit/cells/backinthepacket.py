"""Somebody has found the corner where the world is folded, and is trying to get it back in the packet.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "backinthepacket"
SEED = 4681
NAME = "It Went In Like This When We Bought It"
DESCRIPTION = "It came out easily enough. There are instructions but they are for a different one. Four people are holding a coast each. They have got as far as the sea twice and then there is always a bit over. If you do the deserts first the lakes stick out. A town has been folded so that its two ends say good morning. Somebody is kneeling on Africa. The man in the shop said it just goes. The mountains have made a mark. Fly along the crease, under where it is folded over, and out at the corner that will not go down."
ORIGIN = {
    "maker": "a factory, and they have a machine for it",
    "today": "one world, and the packet it came in",
    "needs": "the instructions for this one",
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


def tri(x):
    x = x % 1.0
    return 4 * abs(x - 0.5) - 1


def rise(d):
    t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
    e = smooth(-0.12, 0.12, t) * (1 - smooth(1.35, 1.6, t))
    return R + 12 + 104 * e * (0.5 + 0.5 * tri(t / 0.29))         # they have got as far as this twice


def flap(w):
    """a bit over"""
    n = 30
    for i in range(n):
        t0, t1 = -0.2 - 1.6 * i / n, -0.2 - 1.6 * (i + 1) / n
        Y = lambda t: 6 + 236 * smooth(-0.2, -0.75, t) ** 0.8 + 90 * smooth(-1.3, -1.8, t) ** 1.6
        for j in range(-6, 7):
            z = 47 * j
            a, b = at_(t0, z, Y(t0) + 16 * math.sin(j * 0.8))[0], at_(t1, z, Y(t1) + 16 * math.sin(j * 0.8))[0]
            v = b - a
            s = at_((t0 + t1) / 2, z)[3]
            sea = math.sin(0.55 * i + 0.5 * j) + math.cos(0.7 * j - 0.2 * i) < 0.1
            w.part = "flap"
            w.plate((a + b) / 2, W.unit(np.cross(v, s)), W.unit(v), (44, 8, float(np.linalg.norm(v)) * 0.92), A if sea else (C if (i + j) % 5 else W.BLUE))
    for k in range(16):                                           # and there is a town on that side as well
        t, z = -0.72 - 0.062 * k, 210 * math.sin(2.7 * k)
        p, d, f, s = at_(t, z, 222 + 16 * math.sin(z / 47 * 0.8))
        hs(w, p, -d, f, (B, W.BLUE)[k % 2], C, 1 + k % 2, 0.72)


def folk(w):
    """one coast each"""
    for k, (t, z, y) in enumerate(((-1.98, -190, 0), (-1.98, 190, 0), (1.74, -200, 0), (1.74, 200, 0))):
        p, d, f, s = at_(t, z, 0)
        v = f if t < 0 else -f
        w.part = "folder"
        person(w, d * (rise(d) + 3), d, v, (B, C, C, B)[k], (C, B, W.BLUE, A)[k], (1.9, 1.9), 2.3)
    p, d, f, s = at_(0.62, -40, 0)                                # that is Africa he is kneeling on
    c = d * (R + 122)
    w.part = "folder"
    w.plate(c + d * 12 - f * 30, d, f, (54, 24, 66), W.BLUE)
    w.plate(c + d * 58, f, d, (62, 38, 70), A)
    w.plate(c + d * 112 + f * 8, f, d, (34, 34, 32), W.BLUE)
    w.plate(c + d * 131 + f * 8, d, f, (42, 9, 42), C)
    for e in (-1, 1):
        for i in range(3):
            w.plate(c + d * (78 - 24 * i) + f * (22 + 20 * i) + s * 40 * e, W.unit(f + d * 0.6), W.unit(-d + f * 0.8), (16, 16, 28), W.BLUE)


def packet(w):
    """it just goes"""
    t = math.pi
    p, d, f, s = at_(t, 0, 0)
    c = d * (R + 30)
    w.part = "packet"
    for i in range(7):
        for h in range(8):
            for e in (-1, 1):
                if e < 0 and h > 5:
                    continue
                w.plate(c + s * (47 * i - 141) + d * (22 + 44 * h) + f * 64 * e, f, d, (44, 9, 41), B if (2 < i + h % 2 < 5 and 1 < h < 6) is False else W.BLUE)
    for j in range(3):
        for h in range(8):
            for e in (-1, 1):
                w.plate(c + s * 170 * e + f * (40 * j - 40) + d * (22 + 44 * h), s, d, (37, 9, 41), B if h % 3 else W.BLUE)
    w.part = "label"                                              # a picture of it, as it should be
    for k, v in enumerate(W.fibonacci(26)):
        o = W.unit(-f * v[0] + d * v[1] + s * v[2])
        if o @ -f < 0.1:
            continue
        w.plate(c + d * 132 - f * 70 + (o * 58 + f * 30 * (o @ -f)), W.unit(o - f), turned(W.unit(o - f), d), (23, 6, 23), A if math.sin(2.1 * k) > 0 else C)
    w.part = "lid"
    for i in range(7):
        for h in range(2):
            v = W.unit(d + f * -1.1)
            w.plate(c + s * (47 * i - 141) + d * 356 + f * 64 + W.unit(d * 0.5 + f) * (24 + 44 * h), W.unit(f * 0.5 - d), W.unit(d * 0.5 + f), (44, 8, 41), C if h else W.BLUE)
    w.part = "sheet"                                              # it is for a different one
    p, d, f, s = at_(2.35, 120, 46)
    for i in range(4):
        for j in range(5):
            w.plate(p + f * (34 * j - 68) + s * (34 * i - 51) + d * 12 * tri(j / 2), W.unit(d + f * 0.4 * (-1) ** j), f, (32, 4, 33), W.BLUE if (i * j) % 3 else A)


def town(w):
    """good morning"""
    for k in range(15):
        for e in (-1, 1):
            n_ = k // 3
            t = 0.29 * (0.5 + n_) + 0.075 * e                     # one each side of a fold, face to face
            z = -170 + 170 * (k % 3) + 30 * (n_ % 2) - 15
            if n_ == 2 and k % 3 == 1:
                continue
            p, d, f, s = at_(t, z, 0)
            c = d * rise(d)
            u = W.unit(d - f * e * 0.75)
            hs(w, c + u * 3, u, turned(u, -f * e), (B, W.BLUE, B)[(k + (e > 0)) % 3], C, 1, 0.8)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return (abs(z) < 300 and -2.15 < t < 1.95) or (abs(z) < 230 and abs(t) > 2.1)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k // 3 % 3], (C, B, C)[k // 3 % 3], 1 + k % 2, 0.95)
        elif k % 3 == 1:                                          # and they have made a mark
            w.part = "peak"
            for h in range(4):
                hoop(w, c + d * (14 + 27 * h), d, f, 52 - 13 * h, 8 - h, 30, 10, (W.BLUE,) if h == 3 else (B, C)[k % 2:k % 2 + 1], tilt=0.55)
        else:
            w.part = "tree"
            for h, r in ((0, 26), (1, 20), (2, 12)):
                hoop(w, c + d * (32 + 24 * h), d, f, r, 7, 27, 8, (A, A, W.BLUE), tilt=0.6)
            w.plate(c + d * 12, f, d, (10, 10, 22), C)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if -0.05 < t < 1.5:
            q = tri(t / 0.29)
            if abs(q) > 0.86:
                return ("crease", W.BLUE, False, 0)
            sea = math.sin(4.1 * t + z / 90) + math.cos(z / 70 - 3 * t) < -0.1
            return ("fold", A if sea else B, False, 0)
        sea = math.sin(5 * (d @ X) + 2 * (d @ Z)) + math.cos(6 * (d @ Y) + 1) < -0.2
        if sea:
            return ("sea", A if (i + 3 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (B, C, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 64, paint, S)


def core(w):
    """somebody else has folded theirs perfectly"""
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(lat) < 0.12 or abs(math.sin(2 * q)) < 0.2 else ((C if lat * math.sin(2 * q) > 0 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    folk(w)
    town(w)
    packet(w)
    flap(w)
    rest(w)
    core(w)
    air.fill(w, "parcel", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="page")
    land.first(w, "label", "sheet", "folder", "window", "door", "lid", "packet", "roof", "house", "flap", "peak", "tree", "crease", "fold", "sea", "land", "core", "core")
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
    "whole": look(S * 960 + UP * 640, UP * 200, 106, UP),
    "creases": look(at_(-0.02, -60, 190)[0], at_(0.75, 0, 60)[0], 106, at_(0.4)[1]),
    "under": look(at_(-1.75, 20, 150)[0], at_(-0.9, 0, 110)[0], 108, at_(-1.3)[1]),
    "fold": look(at_(0.435, -330, 180)[0], at_(0.435, -20, 60)[0], 104, at_(0.435)[1]),
    "packet": look(at_(2.35, -60, 250)[0], at_(math.pi, 0, 170)[0], 104, at_(2.8)[1]),
    "corner": look(at_(-1.55, -330, 420)[0], at_(-1.5, 20, 230)[0], 106, at_(-1.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "PaperChains", "cytoplasm": ("Tideline", "even"), "sky": "Afterglow"}
FLORA = [
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "DragonTree", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mola", "Space", 2), ("Chimaera", "Charge", 4), ("Aurelia", "Time", 4), ("Puffer", "Mass", 4), ("Cotylorhiza", "Space", 4))]
HIVES = []
