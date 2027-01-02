"""There is only one street, and it is a rope.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "tightropetown"
SEED = 4653
NAME = "Do Not Everybody Come to This Side"
DESCRIPTION = "It is tied to a mountain at one end and nobody has looked at the other. All the houses have poles sticking out at the sides, with the washing on one and the coal on the other. When the fat baker goes to see his sister they all have to put a cat out. They walk with one foot in front of the other and hold out their arms. It is a good place for wind. A child is born every so often on the left. The church is on a unicycle. There is no such thing as a corner. Fly along underneath, where the lamps hang, and up between the houses."
ORIGIN = {
    "maker": "a man who was only going to do it once",
    "today": "one street, and it is a rope",
    "needs": "nobody to sneeze",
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


UPS = 268                                                         # so far down, and do not look


def rise(d):
    a, b = [math.acos(max(-1.0, min(1.0, d @ at_(t)[1]))) for t in (-1.75, 1.75)]
    return R + 9 + 270 * smooth(0.42, 0.08, a) + 270 * smooth(0.42, 0.08, b) + 8 * math.sin(6 * (d @ X)) * math.cos(6 * (d @ Z))


def sag(t):
    return UPS + 22 * math.cos(t * 1.0) * -1 + 22 + 9 * math.sin(4 * t)


def rope(w):
    """there is only one of these"""
    n = 74
    for i in range(n):
        t = -1.72 + 3.44 * (i + 0.5) / n
        p, d, f, s = at_(t, 0, sag(t))
        w.part = "rope"
        for j in range(3):                                        # three strands, all going round
            a = 1.05 * i + math.tau * j / 3
            o = d * math.cos(a) + s * math.sin(a)
            w.plate(p + o * 8, o, W.unit(f + (np.cross(f, o)) * 0.55), (13, 10, 38), C if j else W.BLUE)
    for e in (-1, 1):                                             # and that end is round a mountain
        p, d, f, s = at_(1.72 * e, 0, 0)
        c = d * (rise(d) - 8)
        w.part = "knot"
        for h in range(4):
            hoop(w, c + d * (17 * h - 6), d, f, 41, 9, 14, 15, (C, W.BLUE), off=0.3 * h, tilt=0.1)
        for h in range(3):
            w.plate(c + d * (56 + 25 * h), f, d, (31 - 8 * h, 29 - 8 * h, 25), B)


def balance(w, c, d, f, s, k, i):
    """the washing on one, and the coal on the other"""
    long_ = 128 + 12 * (i % 3)
    tip = 0.09 * math.sin(2.2 * i)
    w.part = "pole"
    v = W.unit(s + d * tip)
    for h in range(-3, 4):
        w.plate(c + v * long_ / 3.5 * h, d, v, (8, 8, long_ / 3.5 * 0.94), W.BLUE if h % 2 else C)
    w.part = "washing"
    for h in range(4):
        q = c + v * (62 + 23 * h) - d * 24
        w.plate(q, f, d, (18, 5, 34 if h % 2 else 25), (A, W.BLUE, B, C)[(h + i) % 4])
    w.part = "coal"
    q = c - v * (long_ - 9)
    w.plate(q - d * 18, f, d, (4, 4, 26), W.BLUE)
    hoop(w, q - d * 43, d, f, 14, 6, 21, 7, (B, C), tilt=-0.2)
    w.plate(q - d * 32, d, f, (15, 11, 15), B)


def houses(w):
    n = 0
    for i in range(17):
        t = -1.42 + 0.178 * i
        p, d, f, s = at_(t, 0, sag(t) + 21)
        n += 1
        roll_ = 0.07 * math.sin(2.2 * i)
        u = W.unit(d + s * roll_)
        if i == 9:                                                # it is on a unicycle
            w.part = "wheel"
            hoop(w, p + d * 33, s, f, 32, 11, 11, 9, (W.BLUE, B))
            for h in range(5):
                q = math.tau * h / 5
                o = f * math.cos(q) + d * math.sin(q)
                w.plate(p + d * 33 + o * 14, s, o, (5, 5, 25), W.BLUE)
            for e in (-1, 1):
                w.plate(p + d * 58 + s * 13 * e, s, d, (9, 7, 60), C)
            w.part = "church"
            c = p + d * 92
            for h in range(4):
                for a, v in ((f, s), (s, f), (-f, s), (-s, f)):
                    w.plate(c + d * (21 + 40 * h) + a * 25, a, d, (43, 8, 38), (B, W.BLUE)[h % 2] if h != 3 else C)
            for h in range(3):
                hoop(w, c + d * (177 + 25 * h), d, f, 26 - 9 * h, 6, 28, 8, (C,), tilt=0.42)
            balance(w, c - d * 6, d, f, s, 1, i)
            continue
        w.part = "foot"                                           # one in front of the other
        for e in (-1, 1):
            w.plate(p + f * 21 * e + d * 1, d, f, (15, 11, 34), C)
            w.plate(p + f * 17 * e + d * 24 + s * 4 * e, s, W.unit(d + f * -0.25 * e), (10, 10, 38), W.BLUE)
        hs(w, p + d * 44, u, f if i % 2 else -f, (A, B, W.BLUE)[n % 3], (C, C, B)[n % 3], 1 + n % 2, 0.86)
        balance(w, p + d * 34, d, f, s, 1, i)
        w.part = "lamp"                                           # and underneath
        q = p - d * 40
        w.plate(q - d * 9, f, d, (4, 4, 36), W.BLUE)
        hoop(w, q - d * 39, d, f, 10, 6, 21, 7, (C,), tilt=-0.2)
    w.part = "walker"
    for i in range(9):
        t = -1.33 + 0.178 * 2 * i * 0.94
        if abs(t) > 1.6:
            continue
        p, d, f, s = at_(t, 0, sag(t) + 19)
        g = f * (-1) ** i
        person(w, p, W.unit(d + s * 0.1 * (-1) ** i), g, (C, A, W.BLUE)[i % 3], (B, C, A)[i % 3], (0.2, 0.2), 0.7)
        w.part = "parasol"
        for h in range(5):
            a = math.tau * h / 5
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(p + d * 91 + o * 14, W.unit(d + o * 0.5), o, (16, 5, 23), C if h % 2 else B)
        w.part = "walker"


def below(w):
    def clear(d, x, z):
        return any(d @ at_(t)[1] > 0.9 for t in (-1.75, 1.75))

    w.part = "net"                                                # and the net has got a hole in it
    for i in range(23):
        t = -1.0 + 2.0 * (i + 0.5) / 23
        for j in range(9):
            z = 50 * j - 200
            if math.hypot((t - 0.2) * 560, z - 20) < 74:
                continue
            p, d, f, s = at_(t, z, 92 + 0.0011 * z * z)
            if i % 2 == j % 2:
                w.plate(p, d, f, (6, 6, 46), A)
            else:
                w.plate(p, d, s, (6, 6, 46), A)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        c = d * rise(d)
        t = math.atan2(d @ F, d @ UP)
        if abs(t) < 1.1 and abs(z) < 235:                         # they are looking up
            w.part = "looker"
            person(w, c + d * 4, W.unit(d - f * 0.12), f, (B, C)[k % 2], (C, A)[k % 2], (0.4, 2.9), 0.7)
            return
        if k % 3 == 0:
            home(w, d, f, (B, W.BLUE)[k % 2], C, 0.95, 1, C)
        else:
            w.part = "tree"
            for h, r in ((0, 26), (1, 20), (2, 12)):
                hoop(w, c + d * (32 + 24 * h), d, f, r, 7, 27, 8, (A, A, W.BLUE), tilt=0.6)
            w.plate(c + d * 12, f, d, (10, 10, 22), C)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        up = rise(d) - R
        if up > 200:
            return ("rock", W.BLUE if (i + h) % 4 else B, False, 0)
        if up > 40:
            return ("rock", B if (i + h) % 3 else W.BLUE, (i + h) % 3 == 0, 0)
        return ("land", (A, B, C, W.BLUE, A)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(q)) < 0.12 else ((B if int((lat + 2) * 5) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    houses(w)
    rope(w)
    below(w)
    core(w)
    air.fill(w, "house", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="lamp")
    land.first(w, "walker", "parasol", "coal", "lamp", "washing", "foot", "wheel", "church", "window", "door", "house", "roof", "pole", "rope", "knot", "looker", "net", "tree", "rock", "land", "core", "core")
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
    "whole": look(S * 960 + UP * 560, UP * 300, 104, UP),
    "street": look(at_(-0.82, 60, sag(-0.8) + 150)[0], at_(0.1, 0, sag(0) + 60)[0], 106, at_(-0.4)[1]),
    "under": look(at_(-0.6, 20, 170)[0], at_(0.2, 0, 240)[0], 106, at_(-0.2)[1]),
    "church": look(at_(0.42, -120, 400)[0], at_(0.18, 0, 380)[0], 104, at_(0.3)[1]),
    "end": look(at_(1.15, 90, 420)[0], at_(1.7, 0, 260)[0], 104, at_(1.4)[1]),
    "down": look(at_(0.0, 70, 520)[0], at_(0.25, 0, 60)[0], 104, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Thistimeanet", "cytoplasm": ("Birdsong", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Mass", 4), ("Rhamphorhynchus", "Charge", 4), ("Drongo", "Space", 4), ("Hedgehog", "Time", 3), ("Microraptor", "Charge", 4))]
HIVES = []
