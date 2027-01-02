"""The people who hold the sky up are changing over, and there is a moment in the middle.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "holdinguptheskyshift"
SEED = 4674
NAME = "Have You Got It, Yes, Have You Got It"
DESCRIPTION = "They have done it in shifts since the beginning. It is not heavy so much as wide. The day men come up in a lorry with their sandwiches and get under it one at a time. An old one will not let go because he does not think the new one is ready. It dips a bit in the west and that is why the evenings are like that. They wear a folded cloth on their heads. Somebody has got an itch. There is a very small man who has always had a corner and nobody has told him it would stay up. Fly along under it between the men, round the lorry, and over the top where nobody has ever dusted."
ORIGIN = {
    "maker": "the day men, and then the night men",
    "today": "one sky, and two lots of men",
    "needs": "somebody to scratch it for him",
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


K = 1.95                                                          # they have to be big men
WEST = W.unit(F * 1.0 + UP * 0.12)


def rise(d):
    return R + 9 + 7 * math.sin(5 * (d @ X)) * math.cos(6 * (d @ Z))


def sky_at(d):
    """it is not heavy so much as wide"""
    a = math.acos(max(-1.0, min(1.0, d @ WEST)))
    return R + 268 - 62 * smooth(0.75, 0.1, a) + 7 * math.sin(7 * (d @ X) + 1) * math.cos(6 * (d @ Z))


def spots():
    out_ = []
    n = 92
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        q = 2.39996 * i
        d = W.unit(UP * y + (F * math.cos(q) + S * math.sin(q)) * math.sqrt(1 - y * y))
        if d @ UP > -0.32:
            out_.append(d)
    return out_


def man(w, c, u, f, k, hue, hat, both=True):
    """have you got it"""
    s = np.cross(u, f)
    w.part = "man"
    for e in (-1, 1):
        w.plate(c + (s * 11 * e + u * 13) * k, f, u, (13 * k, 15 * k, 25 * k), B if hue != B else C)
        w.plate(c + (s * 10 * e + u * 34) * k, f, u, (14 * k, 16 * k, 17 * k), W.BLUE)
    w.plate(c + u * 55 * k, f, u, (36 * k, 21 * k, 25 * k), hue)
    w.plate(c + u * 76 * k, f, u, (40 * k, 23 * k, 17 * k), hue)
    w.plate(c + u * 94 * k + f * 5 * k, f, u, (19 * k, 19 * k, 18 * k), W.BLUE)
    w.plate(c + u * 106 * k, u, f, (24 * k, 6 * k, 24 * k), hat)  # a folded cloth, for that
    for e in (-1, 1):
        if e > 0 and not both:                                    # it itches just there
            w.plate(c + (u * 80 + s * 28 + f * 8) * k, f, W.unit(s + u * 0.3), (10 * k, 10 * k, 20 * k), W.BLUE)
            w.plate(c + (u * 94 + s * 26 + f * 14) * k, f, W.unit(u - s * 0.8), (9 * k, 9 * k, 22 * k), W.BLUE)
            continue
        w.plate(c + (u * 94 + s * 27 * e) * k, f, W.unit(u + s * 0.25 * e), (10 * k, 10 * k, 30 * k), W.BLUE)
        w.plate(c + (u * 114 + s * 32 * e) * k, u, f, (17 * k, 6 * k, 19 * k), W.BLUE)


def men(w):
    for k, d in enumerate(spots()):
        f = turned(d, WEST * math.cos(k) + S * math.sin(k))
        z = math.asin(max(-1.0, min(1.0, d @ S))) * R
        t = math.atan2(d @ F, d @ UP)
        if abs(z) < 70 and -0.75 < t < 0.1:                       # that is where they park
            continue
        big = (sky_at(d) - rise(d) - 14) / 118
        if k % 11 == 7:                                           # and nobody has told him
            w.part = "small"
            person(w, d * (rise(d) + 4), d, f, C, A, (2.95, 2.95), 1.15)
            continue
        man(w, d * (rise(d) + 3), d, f, min(K * 1.05, big), (A, C)[(k // 3) % 2], (W.BLUE, B)[k % 2], k % 9 != 4)


def lorry(w):
    """with their sandwiches"""
    p, d, f, s = at_(-0.36, 0, 0)
    w.part = "lorry"
    for i in range(5):
        for j in range(3):
            w.plate(p + f * (46 * i - 130) + s * (38 * j - 38) + d * 40, d, f, (36, 9, 44), C if (i + j) % 3 else W.BLUE)
        for e in (-1, 1):
            w.plate(p + f * (46 * i - 130) + s * 60 * e + d * 58, s, f, (28, 8, 44), B)
    for h in range(2):
        for e in (-1, 1):
            w.plate(p + f * 110 + s * 50 * e + d * (58 + 40 * h), s, d, (54, 9, 38), A if h == 0 else W.BLUE)
        w.plate(p + f * 140 + d * (58 + 40 * h), f, s, (38, 9, 106), A if h == 0 else W.BLUE)
    w.plate(p + f * 112 + d * 122, d, f, (106, 9, 66), A)
    for i in (-100, 0, 104):
        for e in (-1, 1):
            hoop(w, p + f * i + s * 58 * e + d * 20, s, f, 19, 8, 16, 15, (W.BLUE, B))
    w.part = "fresh"
    for i in range(5):
        q = p + f * (46 * i - 130) + s * 16 * (-1) ** i + d * 46
        person(w, q, d, f * (-1) ** i, (A, C)[i % 2], B, (1.2, 0.5), 0.85)
        w.plate(q + s * 24 * (-1) ** i + d * 10, d, f, (17, 10, 21), W.BLUE)
    for i in range(6):                                            # one at a time, please
        p, d, f, s = at_(-0.72 - 0.075 * i, 26 * (-1) ** i, 0)
        person(w, d * (rise(d) + 4), d, -f, A, (B, W.BLUE)[i % 2], (0.4, 0.4), 1.2)


def sky_(w):
    def paint(d, i, h):
        if d @ UP < -0.36:
            return None
        if d @ W.unit(-F * 0.6 + S * 0.62 + UP * 0.5) > 0.955:    # it has worn a bit thin
            return None
        a = math.acos(max(-1.0, min(1.0, d @ WEST)))
        if a < 0.62:                                              # that is why the evenings are like that
            return ("sky_", (C, C, W.BLUE, C, A)[int(a * 16 + 0.6 * math.sin(4 * (d @ S))) % 5], False, 0)
        return ("sky_", (B, B, W.BLUE, B, A)[int((d @ UP) * 9 + 9 + 0.7 * math.sin(5 * (d @ S))) % 5], False, 0)
    ground(w, sky_at, 58, paint, UP)
    w.part = "dust"                                               # and nobody has ever done up here
    for k, v in enumerate(W.fibonacci(150)):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        if d @ UP < -0.28 or d @ W.unit(-F * 0.6 + S * 0.62 + UP * 0.5) > 0.94:
            continue
        f = turned(d, F * math.sin(k) + S)
        c = d * (sky_at(d) + 17)
        if k % 4 == 0:
            for h in range(3):
                a = math.pi * h / 3 + k
                o = f * math.cos(a) + np.cross(d, f) * math.sin(a)
                w.plate(c + d * (12 + 6 * h), np.cross(d, o), o, (7, 6, 40), C)
        else:
            for h in range(2):
                w.plate(c + f * 17 * h, W.unit(d + f * 0.3), f, (18, 11, 15), W.BLUE)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return d @ UP > -0.2 and (any(d @ q > 0.987 for q in P) or (abs(z) < 80 and -1.3 < t < 0.1))
    P = spots()

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 4 == 0:
            hs(w, c + d * 3, d, f, (W.BLUE, B, A)[k // 4 % 3], C, 1, 0.8)
        else:
            w.part = "tree"
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z) < 60:
            return ("road", W.BLUE if (i + h) % 4 else C, False, 0)
        return ("land", (A, C, B, W.BLUE)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int(q * 9) % 3 else W.BLUE), 0) if lat < 0 else (A if int((lat + 2) * 7) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    men(w)
    lorry(w)
    sky_(w)
    rest(w)
    core(w)
    air.fill(w, "star", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="lamp")
    land.first(w, "small", "fresh", "man", "lorry", "dust", "sky_", "window", "door", "house", "roof", "tree", "road", "land", "core", "core")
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
    "whole": look(S * 960 + UP * 420 + F * 420, UP * 160 + F * 60, 104, UP),
    "under": look(at_(0.25, 0, 150)[0], at_(0.95, 0, 130)[0], 108, at_(0.6)[1]),
    "lorry": look(at_(-0.02, 40, 150)[0], at_(-0.5, 0, 60)[0], 104, at_(-0.2)[1]),
    "evening": look(at_(0.9, -60, 120)[0], WEST * 640, 106, at_(1.2)[1]),
    "top": look(at_(-0.5, 0, 460)[0], at_(0.4, 0, 270)[0], 104, at_(0)[1]),
    "thin": look(W.unit(-F * 0.6 + S * 0.62 + UP * 0.5) * 1050, W.unit(-F * 0.6 + S * 0.62 + UP * 0.5) * 500, 100, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Rigging", "cytoplasm": ("Birdsong", "layers"), "sky": "Coal"}
FLORA = [
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Armadillo", "Space", 4), ("Cordylus", "Time", 4), ("Warthog", "Charge", 4), ("Merops", "Mass", 4), ("Bactrianus", "Charge", 2))]
HIVES = []
