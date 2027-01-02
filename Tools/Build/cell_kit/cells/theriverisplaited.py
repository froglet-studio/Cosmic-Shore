"""Three rivers are being plaited, and they will not keep still.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theriverisplaited"
SEED = 4663
NAME = "Sit Still, I Am Nearly at the Sea"
DESCRIPTION = "There is a woman on a hill doing it. One is brown and one has got trout in. The boats go over and under and nobody on board says a word. A bridge got plaited in at about lunchtime and she has left it. She has a ribbon ready the length of a town. The middle one has always been difficult. A man fishing has been in three counties since breakfast. The ends are split where it gets to the sand. Fly along the parting, over and under with the boats, and through the bow."
ORIGIN = {
    "maker": "a woman on a hill, before school",
    "today": "three rivers, over and under",
    "needs": "a ribbon, the length of a town",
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


T0, T1 = -1.75, 1.95                                              # from her hands to the ribbon
TURN = 7.4


def rise(d):
    a = math.acos(max(-1.0, min(1.0, d @ at_(-2.75)[1])))
    return R + 9 + 60 * smooth(0.7, 0.15, a) + 7 * math.sin(6 * (d @ X)) * math.cos(6 * (d @ Z))


def lie(k, t):
    """across, and up"""
    q = (t - T0) * TURN + math.tau * k / 3
    far = 126 * smooth(T1 + 0.75, T1 + 0.2, t) if t > T1 else 126
    u = smooth(T1 + 0.02, T1 - 0.25, t)
    z = far * math.sin(q) * (0.35 + 0.65 * u)
    y = 74 + 52 * math.sin(2 * q) * u
    return z, y


def rivers(w):
    n = 88
    for k, hue in enumerate((A, C, B)):
        def P(t):
            z, y = lie(k, t)
            return at_(t, z, y)[0]
        for i in range(n):
            t = T0 + (T1 - T0) * (i + 0.5) / n
            p, d = P(t), at_(t)[1]
            v = P(t + 0.012) - P(t - 0.012)
            long_ = float(np.linalg.norm(v)) / 0.024 * (T1 - T0) / n
            v = W.unit(v)
            nn = W.unit(d - v * (d @ v))
            s = np.cross(nn, v)
            w.part = "river"
            for j in range(3):
                w.plate(p + s * 31 * (j - 1), nn, v, (29.5, 8, long_ * 1.0), hue if (i + 5 * j) % 17 else W.BLUE)
            w.part = "bank"
            if i % 2 == 0:
                for e in (-1, 1):
                    w.plate(p + s * 51 * e + nn * 4, nn, v, (8, 15, long_ * 1.8), W.BLUE)
        w.part = "end"                                            # they are split at the sand
        for j in range(5):
            for i in range(9):
                t = T1 + 0.09 + 0.066 * i
                z = 34 * (k - 1) + (8 + 7.5 * i) * (j - 2) + 24 * (k - 1) * i / 5
                p, d, f, s = at_(t, z, 40 * smooth(6, 0, i) + 4)
                w.plate(p, d, W.unit(f + s * 0.02 * i * (j - 2)), (11, 7, 31), hue if (i + j) % 4 else W.BLUE)


def boats(w):
    """nobody on board says a word"""
    for k in range(3):
        for i in range(6):
            t = T0 + 0.3 + 0.62 * i + 0.17 * k
            if t > T1 - 0.1:
                continue
            z, y = lie(k, t)
            z2, y2 = lie(k, t + 0.02)
            p, d, f, s = at_(t, z, y)
            v = at_(t + 0.02, z2, y2)[0] - p
            v = W.unit(v)
            nn = W.unit(d - v * (d @ v))
            q = np.cross(nn, v)
            w.part = "boat"
            hue = (C, B, A)[k]
            for e in (-1, 1):
                w.plate(p + nn * 15 + q * 13 * e, W.unit(q * e - nn * 0.5), v, (22, 6, 62), hue)
            w.plate(p + nn * 30 - v * 14, q, v, (21, 18, 25), W.BLUE)
            if i % 2:
                w.part = "man"
                person(w, p + nn * 9 + v * 13, nn, v, W.BLUE, hue, (0.4, 0.4), 0.5)
    t = 0.32                                                      # and she has left it
    p, d, f, s = at_(t, 10, 178)
    g = W.unit(s + f * 0.5 + d * 0.12)
    n = W.unit(d - g * (d @ g))
    v = np.cross(n, g)
    w.part = "bridge"
    for i in range(9):
        x = 34 * (i - 4)
        w.plate(p + g * x + n * 18 * math.cos(x / 100), n, g, (44, 8, 32), W.BLUE if i % 2 else C)
        for e in (-1, 1):
            w.plate(p + g * x + v * 24 * e + n * (18 * math.cos(x / 100) + 17), v, g, (21, 7, 32), C)
    w.part = "man"
    z, y = lie(1, -0.35)                                          # three counties since breakfast
    p, d, f, s = at_(-0.35, z, y + 9)
    person(w, p, d, s, B, W.BLUE, (1.5, 1.5), 1.0)
    w.plate(p + d * 104 + s * 58, f, W.unit(s + d * 0.5), (5, 5, 98), C)


def bow(w):
    """she had it ready"""
    p, d, f, s = at_(T1 + 0.03, 0, 74)
    w.part = "bow"
    for h in range(3):
        hoop(w, p + f * (26 * h - 26), f, d, 66, 14, 29, 24, (C, C, W.BLUE))
    for e in (-1, 1):
        for i in range(15):
            a = math.tau * (i + 0.5) / 15
            c = p + d * 104 + s * e * (96 + 92 * math.cos(a)) + d * (52 * math.sin(a) + 34)
            v = W.unit(-s * e * 92 * math.sin(a) + d * 52 * math.cos(a))
            nn = np.cross(v, f)
            for h in range(3):
                w.plate(c + f * (26 * h - 26), nn, v, (24, 7, 33), C if (i + h) % 5 else W.BLUE)
        for i in range(6):
            q = p + d * (70 - 6 * i) + s * e * (80 + 27 * i) + f * 9 * i
            for h in range(2):
                w.plate(q + f * (26 * h - 13), W.unit(d + s * e * 0.3), W.unit(s * e + f * 0.3 - d * 0.2), (24, 7, 28), C if (i + h) % 3 else W.BLUE)


def woman(w):
    """sit still"""
    p, d, f, s = at_(-2.42, 0, 0)
    c = d * (rise(d) - 14)
    w.part = "skirt"
    for h in range(8):
        r = 128 - 10.5 * h + 6 * math.sin(2 * h)
        m = max(8, int(math.tau * r / 38))
        hoop(w, c + d * (18 + 33 * h), d, f, r, m, math.tau * r / m * 0.98, 32, (B, B, W.BLUE) if h % 3 else (W.BLUE, C), tilt=0.28)
    w.part = "body"
    for h in range(4):
        r = 50 + 7 * h - 5 * (h == 3) * 3
        hoop(w, c + d * (284 + 29 * h), d, f, r, 9, math.tau * r / 9, 28, (A, A, W.BLUE))
    w.part = "head"
    q = c + d * 452
    for h in range(5):
        y = -40 + 20 * h
        r = 45 * math.sqrt(max(0.1, 1 - (y / 54) ** 2))
        hoop(w, q + d * y, d, f, r, 9, math.tau * r / 9, 20, (W.BLUE,), tilt=y / 60)
    w.plate(q - d * 66, f, d, (30, 30, 34), W.BLUE)
    for e in (-1, 1):
        w.plate(q + f * 47 + s * 17 * e + d * 6, f, s, (7, 7, 17), B)
    w.plate(q + f * 50 - d * 7, f, d, (9, 13, 18), W.BLUE)
    w.plate(q + f * 46 - d * 23, f, s, (6, 7, 21), C)
    w.part = "hair"                                               # hers is up
    for h in range(4):
        r = (52, 50, 40, 22)[h]
        hoop(w, q + d * (24 + 16 * h) - f * (9 + 2 * h), d, f, r, 9, math.tau * r / 9, 17, (C,), tilt=0.25 * h)
    for h in range(3):
        hoop(w, q + d * (88 + 15 * h) - f * 16, d, f, (22, 27, 17)[h], 8, 20, 14, (C,), tilt=0.3 * (h - 1))
    w.part = "arm"
    for e in (-1, 1):
        a = c + d * 376 + s * 66 * e
        b = c + d * 270 + s * 112 * e + f * 118
        g = at_(T0 + 0.02, 74 * e, 150)[0]
        for x, y, r in ((a, b, 24), (b, g, 19)):
            v = W.unit(y - x)
            L = float(np.linalg.norm(y - x))
            m = max(2, int(L / 36))
            for h in range(m):
                hoop(w, x + (y - x) * (h + 0.5) / m, v, turned(v, d), r, 6, r * 1.0, L / m * 0.95, (A, A, W.BLUE) if r == 24 else (W.BLUE,))
        w.part = "hand"
        for h in range(4):
            w.plate(g + W.unit(g - b) * 14 + d * (11 * h - 16), s, W.unit(g - b + d * (3 * h - 5)), (9, 11, 38), W.BLUE)
        w.part = "arm"


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return (t > T0 - 0.15 and t < T1 + 0.75 and abs(z) < 235) or d @ at_(-2.42)[1] > 0.9 or (d @ at_(-1.95)[1] > 0.95)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            home(w, d, f, (W.BLUE, B, A)[k // 3 % 3], C, 0.95, 1 + k % 2, C)
        else:
            w.part = "tree"
            w.plate(c + d * 14, f, d, (10, 10, 26), C)
            for h, r in ((0, 24), (1, 31), (2, 19)):
                hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, B, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if t > T1 + 0.1 and t < 2.75 and abs(z) < 260:
            return ("sand", C if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
        if T0 - 0.1 < t < T1 + 0.1 and abs(z) < 232:              # and there is nothing else on it just now
            return ("bed", W.BLUE, (i + h) % 5 == 0, 0)
        return ("land", (A, W.BLUE, B, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, C, B)[int((q * 6 / math.tau + lat * 2.5) % 3)] if abs(lat) < 1.0 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    boats(w)
    bow(w)
    woman(w)
    rivers(w)
    rest(w)
    core(w)
    air.fill(w, "comb", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="button")
    land.first(w, "man", "boat", "bridge", "bow", "hand", "arm", "hair", "head", "body", "skirt", "river", "bank", "end", "window", "door", "house", "roof", "tree", "sand", "bed", "land", "core", "core")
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
    "whole": look(at_(-0.35, 330, 560)[0], at_(0.0, 0, 40)[0], 104, at_(0.2)[2]),
    "parting": look(at_(-1.4, 0, 260)[0], at_(-0.6, 0, 100)[0], 106, at_(-1)[1]),
    "woman": look(at_(-1.72, 170, 400)[0], at_(-2.42, 0, 330)[0], 104, at_(-2.2)[1]),
    "bow": look(at_(1.35, 60, 280)[0], at_(1.98, 0, 170)[0], 104, at_(1.6)[1]),
    "under": look(at_(-0.15, 235, 60)[0], at_(0.45, 40, 110)[0], 106, at_(0.15)[1]),
    "ends": look(at_(2.75, 120, 330)[0], at_(2.1, 0, 60)[0], 104, at_(2.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Shehasletitgrow", "cytoplasm": ("Tideline", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shark", "Time", 2), ("Haliclystus", "Space", 4), ("Chimaera", "Mass", 4), ("EagleRay", "Charge", 2), ("SlipperLobster", "Charge", 4))]
HIVES = []
