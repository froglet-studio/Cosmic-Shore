"""The hills are having a dance, and the ground will never be the same.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillsdance"
SEED = 4676
NAME = "Mind My Foothills"
DESCRIPTION = "They only do it once in ten thousand years so nobody has seen both. The big ones are holding hands. There is a band of thunder. A small hill has been sat against the wall since it started and is looking at its valley. The snow has come off somebody and gone all over the floor. They have told the villages to hold on to something. It is a slow one now and they are leaning. One has trodden on a river. The sheep are going round with them and are not sure when to clap. Fly in through the arms, round with them the way they are going, and over the one who has not been asked."
ORIGIN = {
    "maker": "the hills, on their one night",
    "today": "eight hills, and room to swing",
    "needs": "somebody to ask the small one",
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


RING, H0 = 0.74, 262.0                                            # how far out they stand, and how tall they are
SHY = W.unit(F * 0.93 - UP * 0.36)


def rise(d):
    return R + 10 + 6 * math.sin(5 * (d @ X)) * math.cos(6 * (d @ Z))


def about(a, t=RING):
    return UP * math.cos(t) + (F * math.cos(a) + S * math.sin(a)) * math.sin(t)


def hill(w, k, d, look_, lean, H, R0, hue, snow):
    """a big one, and it has somebody by the hand"""
    u = W.unit(d + lean)
    f = turned(u, look_)
    s = np.cross(u, f)
    c = d * (rise(d) - 10)
    wide = lambda q: R0 * (1 - q) ** 0.8 * (1 + 0.16 * math.sin(3.0 * q * math.pi + k)) + 9
    n = 8
    for i in range(n):
        q = (i + 0.5) / n
        r, r2 = wide(q), wide(min(1.0, q + 0.06))
        sl = (r - r2) / (0.06 * H)
        m = max(6, round(math.tau * r / 35))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            o = f * math.cos(a) + s * math.sin(a)
            face = abs(math.sin(a / 2)) < 0.38 and i in (4, 5)
            w.part = "snow" if snow and i >= 6 else "hill"
            if face:
                continue
            w.plate(c + u * q * H + o * r, W.unit(o + u * sl), W.unit(u - o * sl), (math.tau * r / m * 0.9, 11, H / n * 1.02), W.BLUE if snow and i >= 6 else hue)
    w.part = "face"
    r = wide(0.62)
    for e in (-1, 1):
        w.plate(c + u * H * 0.66 + f * (r + 3) + s * 14 * e, f, u, (13, 7, 17), W.BLUE)
        w.plate(c + u * H * 0.66 + f * (r + 9) + s * (14 * e), f, u, (6, 5, 8), C if hue != C else A)
    w.plate(c + u * H * 0.56 + f * (r + 8), f, s, (9, 7, 26), W.BLUE)
    w.part = "foot"
    for e in (-1, 1):
        w.plate(c + d * 24 + f * (R0 + 26) + s * 36 * e, W.unit(d + f * 0.2), f, (42, 20, 56), hue)
    return c, u, f, s, wide


def ring(w):
    n = 8
    J = []
    for k in range(n):
        a = math.tau * k / n
        d = about(a)
        tan = -F * math.sin(a) + S * math.cos(a)
        lean = tan * 0.2 + d * 0 + (d - UP * (d @ UP)) * 0.06
        hue = (A, C, B, A, C, B, A, C)[k]
        H = H0 * (1 + 0.13 * math.sin(2.3 * k))
        J.append((hill(w, k, d, UP, lean, H, 86, hue, k % 3 != 1), H, hue, d))
        c, u, f, s, wide = J[-1][0]
        for i in range(5):                                        # hold on to something
            q, b = 0.17 + 0.15 * (i % 3), 1.6 + 0.8 * i + k
            o = f * math.cos(b) + s * math.sin(b)
            if o @ f > 0.75:
                continue
            p = c + u * q * H + o * (wide(q) + 5)
            hs(w, p, W.unit(o * 0.62 + u), turned(W.unit(o * 0.62 + u), s), (B, W.BLUE, C)[(i + k) % 3], (C, B, A)[(i + k) % 3], 1, 0.42)
    for k in range(n):                                            # they are holding hands
        (c, u, f, s, wide), H, hue, d = J[k]
        (c2, u2, f2, s2, wide2), H2, hue2, d2 = J[(k + 1) % n]
        v = W.unit(c2 - c)
        p = c + u * H * 0.5 + v * wide(0.5) * 0.9
        q = c2 + u2 * H2 * 0.5 - v * wide2(0.5) * 0.9
        up = W.unit(d + d2)
        mid = (p + q) / 2 + up * (26 if k % 2 else -8)
        for a_, b_, h_ in ((p, mid, hue), (mid, q, hue2)):
            w.part = "arm"
            g = b_ - a_
            L = float(np.linalg.norm(g))
            m = max(2, round(L / 26))
            for i in range(m):
                w.plate(a_ + g * (i + 0.5) / m, turned(W.unit(g), up), W.unit(g), (21, 21, L / m * 0.9), h_)
        w.part = "hand"
        w.plate(mid, up, v, (30, 30, 30), W.BLUE)


def band(w):
    """thunder, and it can be asked to do a slow one"""
    for k in range(5):
        a = math.tau * k / 5 + 0.3
        d = about(a, 0.2)
        c = d * (rise(d) + 60)
        f = turned(d, UP - d)
        s = np.cross(d, f)
        w.part = "cloud"
        for h, r in ((0, 26), (1, 33), (2, 25)):
            hoop(w, c + d * (20 * h - 8), d, f, r, 8, 19, 11, (W.BLUE, B), tilt=(h - 1) * 0.55)
        w.plate(c + d * 52, d, f, (30, 9, 30), W.BLUE)
        w.part = "drum"
        if k % 2:
            hoop(w, d * (rise(d) + 22) + f * 46, d, f, 24, 9, 34, 7, (C, W.BLUE), tilt=0)
            w.plate(d * (rise(d) + 40) + f * 46, d, f, (33, 5, 33), A)
        w.part = "flash"                                          # that is the violin
        for h in range(3):
            w.plate(c + f * (30 + 10 * h) + s * 14 * (-1) ** h + d * (30 - 21 * h), s, W.unit(-d + s * 0.8 * (-1) ** h), (8, 7, 29), C)
    w.part = "bass"
    c = UP * (rise(UP) + 4)
    for i in range(7):
        w.plate(c + UP * (18 + 27 * i), F, UP, ((62, 74, 60, 50, 66, 54, 22)[i], 26, 25), C if i != 3 else W.BLUE)
    for i in range(4):
        w.plate(c + UP * (216 + 21 * i), F, UP, (13, 13, 20), W.BLUE)


def shy(w):
    """nobody has come over yet"""
    d = SHY
    hill(w, 3, d, W.unit(UP) + S * 0.2, -(UP - d * (UP @ d)) * 0.16, 176, 66, B, True)
    s = np.cross(d, turned(d, UP))
    w.part = "wall"
    for i in range(-3, 4):
        for h in range(4):
            f = -turned(d, UP)
            w.plate(d * (rise(d) + 22 + 40 * h) + f * 104 + s * (44 * i + 20 * (h % 2)), f, s, (38, 11, 42), C if (i + h) % 4 else W.BLUE)


def sheep(w):
    for k in range(44):
        a = math.tau * k / 44
        d = about(a, 1.22 + 0.05 * math.sin(5 * a))
        if d @ SHY > 0.9:
            continue
        f = W.unit(-F * math.sin(a) + S * math.cos(a))
        f = turned(d, f)
        up = 13 * abs(math.sin(2.2 * k))
        c = d * (rise(d) + 18 + up)
        w.part = "sheep"
        w.plate(c, d, f, (22, 19, 30), W.BLUE)
        w.plate(c + f * 20 + d * 8, f, d, (12, 11, 14), C if k % 5 else A)
        for e in (-1, 1):
            w.plate(c - d * 14 + f * 9 * e, f, d, (13, 5, 11), C)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.12 or d @ SHY > 0.9

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k // 3 % 3], (C, B, C)[k // 3 % 3], 1 + k % 2, 0.95)
        else:
            w.part = "tree"
            for h, r in ((0, 26), (1, 20), (2, 12)):
                hoop(w, c + d * (32 + 24 * h), d, f, r, 7, 27, 8, (A, A, W.BLUE), tilt=0.6)
            w.plate(c + d * 12, f, d, (10, 10, 22), C)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if t < 0.98:                                              # it will never be the same
            return ("floor", (B, W.BLUE)[(i // 2 + h) % 2], (i + h) % 4 == 0, 0)
        if abs(t - 1.42 - 0.07 * math.sin(4 * math.atan2(d @ S, d @ F))) < 0.055:
            return ("river", W.BLUE, False, 0)
        return ("land", (C, B, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C if int(q * 9 / math.pi) % 3 else W.BLUE, 0) if abs(lat) < 0.5 else (B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ring(w)
    shy(w)
    band(w)
    sheep(w)
    rest(w)
    core(w)
    air.fill(w, "trumpet", "flags", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="drum")
    land.first(w, "face", "hand", "foot", "arm", "bass", "flash", "drum", "cloud", "snow", "hill", "sheep", "wall", "window", "door", "house", "roof", "tree", "river", "floor", "land", "core", "core")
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
    "whole": look(UP * 930 + F * 560, UP * 300 + F * 60, 104, F * -1 + UP),
    "middle": look(about(0.5, 0.36) * 640, about(3.6, 0.7) * 640, 108, UP),
    "arms": look(about(0.39, 1.15) * 640, about(0.39, 0.2) * 620, 106, about(0.39, 0.7)),
    "shy": look(W.unit(SHY + S * 0.5 + UP * 0.42) * 690, SHY * 560, 104, SHY),
    "round": look(about(1.2, 0.98) * 820, about(2.3, 0.74) * 640, 106, about(1.6, 0.8)),
    "sheep": look(about(4.2, 1.34) * 540, about(4.9, 1.2) * 530, 106, about(4.5, 1.25)),
}
PARTS = {"nucleus": "Peel", "membrane": "Swirl", "cytoplasm": ("Meadow", "even"), "sky": "Thelastoneup"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Charge", 2), ("Cacatua", "Time", 4), ("Corythosaurus", "Space", 2), ("Lyrebird", "Mass", 4), ("Llama", "Charge", 2))]
HIVES = []
