"""A river that is wound up on a reel at night like a garden hose.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "riverreel"
SEED = 4815
NAME = "It Is Only Out Until Six"
DESCRIPTION = "The river is only out until six. Then a man comes and winds it all in, on a reel as high as a church, and he does it by hand. Mind the fish on the last bit. In the morning it goes out again, and there is always a kink in it by the bridge."
ORIGIN = {
    "maker": "one man, by hand",
    "today": "a river, a reel and a bridge",
    "needs": "it all back in by six",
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


def way(t):
    """how far to the side it goes, and there is always a kink"""
    return 62 * math.sin(1.9 * t) * smooth(0.5, 1.1, t) + 190 * math.exp(-((t - 2.05) / 0.16) ** 2) - 150 * math.exp(-((t - 2.42) / 0.16) ** 2)


def bed(d):
    t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, float(d @ S)))) * R
    if t < -1.2:
        t += math.tau
    return t, y - way(t)


END = 4.55


def rise(d):
    t, y = bed(d)
    dip = (1 - smooth(74, 104, abs(y))) if 0.5 < t < END + 0.4 else 0
    return R + 26 - 18 * dip


def P(x, y, z):
    return UP * (R + 26 + z) + F * x + S * y


RC = 316                                                          # the axle
RD = 176                                                          # what is on it so far


def reel(w):
    for e in (-1, 1):
        y = 112 * e
        for m, r in enumerate((262, 218)):
            w.part = "wheel"
            hoop(w, P(0, y, RC), S, UP, r, round(math.tau * r / 46), 15, 42, (C, C, C, W.BLUE) if m == 0 else (C,), tilt=0, off=m)
        for i in range(8):
            a = math.tau * i / 8
            o = UP * math.cos(a) + F * math.sin(a)
            for m in range(4):
                w.part = "spoke"
                w.plate(P(0, y, RC) + o * (44 + 40 * m), S, o, (24, 14, 39), W.BLUE if m % 2 else C)
        for g in (-1, 1):                                         # legs
            foot = P(205 * g, 152 * e, -66)
            head = P(0, 152 * e, RC)
            v = W.unit(head - foot)
            L = float(np.linalg.norm(head - foot))
            for i in range(9):
                w.part = "leg"
                w.plate(foot + v * L * (i + 0.5) / 9, S, v, (32, 18, L / 9 * 0.97), B if i % 4 else W.BLUE)
        w.part = "axle"
        hoop(w, P(0, 176 * e, RC), S, UP, 24, 8, 26, 12, (A, W.BLUE), tilt=0)
        o = W.unit(F * 0.8 - UP * 0.6) * e                        # one handle each side, but there is only the one man
        for m in range(4):
            w.part = "crank"
            w.plate(P(0, 196 * e, RC) + o * (22 + 42 * m), S, o, (24, 13, 40), A)
        w.part = "grip"
        w.plate(P(0, 226 * e, RC) + o * 150, F, S, (17, 17, 52), W.BLUE)
    for j in range(5):                                            # wound on
        y = 40 * (j - 2)
        n = round(math.tau * RD / 40)
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            o = UP * math.cos(a) + F * math.sin(a)
            w.part = "river"
            w.plate(P(0, y, RC) + o * RD, o, W.unit(np.cross(S, o)), (38, 15, math.tau * RD / n * 0.96), A if (i + 2 * j) % 5 else W.BLUE)
    # and the bit that is still coming
    a0 = 0.62
    o = UP * math.cos(a0) + F * math.sin(a0)
    top = P(0, 0, RC) + o * (RD + 20)
    c1, d1, f1, s1 = at_(0.86, way(0.86), 0)
    low = d1 * (R + 26 + 6)
    m1 = P(330, 0, 330)
    pts = [(1 - q) ** 2 * top + 2 * q * (1 - q) * m1 + q * q * low for q in [i / 11 for i in range(12)]]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = W.unit(b - a)
        o = W.unit(np.cross(v, S)) if np.cross(v, S) @ UP > 0 else -W.unit(np.cross(v, S))
        for j in range(5):
            w.part = "river"
            w.plate((a + b) / 2 + S * 37 * (j - 2), o, v, (35, 13, float(np.linalg.norm(b - a)) * 0.98), A if (i + 2 * j) % 5 else W.BLUE)
    p = P(150, 262, -40)                                          # he does it by hand
    u = W.unit(p)
    w.part = "folk"
    person(w, p, u, W.unit(-F + S * -0.35), C, B, (2.2, 2.2), 2.3)
    for j in range(8):                                            # it drips
        w.part = "drip"
        w.plate(P(60 + 21 * j, 34 * math.sin(2.4 * j), 118 - 15 * (j % 4)), F, UP, (8, 7, 19), A)


def water(w):
    n = 80
    for i in range(n):
        t = 0.88 + (END - 0.88) * (i + 0.5) / n
        p0 = at_(t - 0.02, way(t - 0.02), 0)[0]
        p1 = at_(t + 0.02, way(t + 0.02), 0)[0]
        c, d, f, s = at_(t, way(t), 0)
        v = W.unit(p1 - p0)
        v = W.unit(v - d * (v @ d))
        s = np.cross(d, v)
        L = float(np.linalg.norm(p1 - p0)) / 0.04 * (END - 0.88) / n
        for j in range(4):
            w.part = "river"
            y = 34 * (j - 1.5)
            e = W.unit(d * R + s * y)
            w.plate(e * (R + 34), e, v, (32, 13, L * 0.97), A if (i + 2 * j) % 5 else W.BLUE)
    c, d, f, s = at_(END + 0.03, way(END), 0)                     # the end of it
    for h in range(3):
        w.part = "tap"
        hoop(w, d * (R + 44) + f * (18 + 34 * h), f, d, 66 - 19 * h, 11 - 2 * h, 33, 14, (C, C, W.BLUE), tilt=-0.4)
    for k in range(13):                                           # mind the fish
        t = 1.05 + 0.262 * k
        c, d, f, s = at_(t, way(t) + 26 * math.sin(2 * k), 0)
        g = W.unit(f + s * 0.5 * math.sin(3 * k))
        q = W.unit(np.cross(d, g))
        p = d * (R + 56 + 16 * (k % 2))
        w.part = "fish"
        for m, r in enumerate((10, 17, 13)):
            hoop(w, p + g * (18 * (m - 1)), g, d, r, 6, 17, 7, (C, B) if m == 1 else (C,), tilt=0)
        w.plate(p - g * 38, q, W.unit(d + g * 0.3), (20, 6, 34), C)


def rest(w):
    reel(w)
    water(w)
    for k, t in enumerate((1.62, 2.24, 3.3)):                     # there is always one by the bridge
        c, d, f, s = at_(t, way(t), 0)
        for i in range(9):
            a = -1.22 + 2.44 * (i + 0.5) / 9
            for m in (-1, 1):
                w.part = "bridge"
                w.plate(c - d * 28 + s * 152 * math.sin(a) + d * 152 * math.cos(a) + f * 23 * m, W.unit(s * math.sin(a) + d * math.cos(a)), W.unit(s * math.cos(a) - d * math.sin(a)), (44, 14, 40), C if (i + m) % 3 else W.BLUE)
        w.part = "folk"
        for m in range(2):
            person(w, c + d * (134 - 8 * m) + s * 44 * (2 * m - 1), d, W.unit(f * (-1) ** k + s * 0.3), (B, W.BLUE)[m], (C, B)[m], (0.5, 2.5) if m else (0.7, 0.7), 1.0)
    for k in range(16):
        t = 0.62 + 0.24 * k
        y = way(t) + (152 + 14 * (k % 3)) * (1 if k % 2 else -1)
        if min(abs(t - b) for b in (1.62, 2.24, 3.3)) < 0.16 or t < 1.0 and y > 0:
            continue
        c, d, f, s = at_(t, y, 0)
        w.part = "folk"
        person(w, d * rise(d), d, W.unit(s * (-1 if y > way(t) else 1) + f * 0.4), (C, B, W.BLUE)[k % 3], (B, C, C)[k % 3], (1.3, 0.4) if k % 3 else (0.6, 2.6), 1.05)

    def clear(d, x, z):
        t, y = bed(d)
        return 0.4 < t < END + 0.4 and abs(y) < 215 or d @ UP > 0.68

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.3)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (B, W.BLUE)[k % 2], (C, B)[k % 2], 1 + k % 2, 1.05, A)
        else:
            for h, r in ((0, 38), (1, 30), (2, 18)):
                w.part = "tree"
                hoop(w, c + d * (44 + 32 * h), d, f, r, 8 - h, 34, 10, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 14, f, d, (12, 12, 28), C)
    spread(w, 158, clear, put)

    def paint(d, i, h):
        t, y = bed(d)
        if 0.5 < t < END + 0.4 and abs(y) < 74:
            return None if 0.9 < t < END - 0.05 else ("land", C, True, 0)
        if 0.5 < t < END + 0.4 and abs(y) < 116:
            return ("land", C if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (B if y > 0 else C) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if math.sin(6 * lat + math.sin(2 * q)) > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "bucket", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="star")
    land.first(w, "fish", "folk", "drip", "grip", "crank", "axle", "river", "tap", "bridge", "spoke", "wheel", "leg", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(620, 720, 470), P(40, 0, 200), 104, UP),
    "side": look(P(40, 640, 330), P(20, 0, 260), 106, UP),
    "down": look(P(470, 0, 330), P(0, 0, 230), 108, UP),
    "through": look(P(-330, 40, 90), P(330, 0, 170), 112, UP),
    "kink": look(at_(1.32, -60, 330)[0], at_(2.2, 40, 0)[0], 108, at_(1.7)[1]),
    "bridge": look(at_(1.18, 20, 100)[0], at_(1.75, 20, 60)[0], 110, at_(1.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Lilypads", "cytoplasm": ("Pond", "streams"), "sky": "Firstprizeagain"}
FLORA = [
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paddlefish", "Mass", 4), ("Phoenicopterus", "Space", 4), ("Calopteryx", "Charge", 4), ("Triturus", "Time", 4), ("Matamata", "Time", 4))]
HIVES = []
