"""Two cliffs that are holding a bridge between them and are not speaking.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "ropebridgeargue"
SEED = 4822
NAME = "Tell It That I Said So"
DESCRIPTION = "The two cliffs are not speaking. They have still got hold of the bridge, one end each. Tell it that I said so, says this one, and somebody has to walk all the way over with it. They have been doing that for two hundred years and there is a hut in the middle now, with a kettle."
ORIGIN = {
    "maker": "two cliffs, a long time ago",
    "today": "a bridge, a hut and a kettle",
    "needs": "somebody to say it first",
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
    x, y = float(d @ F) * R, float(d @ S) * R
    if d @ UP < 0:
        return R + 34
    return R + 34 - 26 * (1 - smooth(120, 190, abs(y)))


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def cliff(w, e):
    hue = (C, B)[e > 0]
    prof = ((-150, 178), (-90, 170), (-34, 158), (22, 150), (78, 146), (134, 148), (190, 158), (246, 172), (302, 178), (358, 176), (414, 166), (468, 146), (512, 108))
    cy = 372
    for h, (a, b) in enumerate(zip(prof, prof[1:])):
        z, r = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        LL = math.hypot(b[0] - a[0], b[1] - a[1])
        n = round(math.tau * r / 47)
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            o = F * math.cos(q) + S * math.sin(q)
            jut = 10 * math.sin(3 * q + h) + 7 * math.sin(5 * q - 2 * h)
            u = W.unit(UP * (b[0] - a[0]) + o * (b[1] - a[1]))
            nn = W.unit(np.cross(W.unit(np.cross(UP, o)), u))
            if nn @ o < 0:
                nn = -nn
            w.part = "cliff"
            w.plate(P(0, cy * e, z) + o * (r + jut), nn, u, (math.tau * (r + jut) / n * 0.95, 15, LL * 0.96), hue if (i + 2 * h) % 6 else W.BLUE)
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) + abs(j) > 3:
                continue
            w.part = "grass"
            w.plate(P(44 * i, cy * e + 44 * j, 520), UP, F, (43, 13, 43), A if (i + j) % 3 else W.BLUE)
    g = W.unit(S * e + F * 0.62)                                  # looking the other way, on purpose
    s = np.cross(UP, g)
    c = P(0, cy * e, 0)
    for m in (-1, 1):
        n = W.unit(g + s * 0.36 * m)
        w.part = "face"
        w.plate(c + n * 190 + UP * 352, n, UP, (52, 13, 40), W.BLUE)
        w.plate(c + n * 200 + s * 12 * (1 if m > 0 else 1) * e + UP * 352, n, UP, (20, 10, 24), hue and (B if e < 0 else C))
        w.plate(c + n * 194 + UP * 383, n, W.unit(s * m + UP * 0.42), (16, 20, 62), B if e < 0 else C)
    for h in range(4):
        w.part = "nose"
        w.plate(c + g * (194 + 9 * h) + UP * (336 - 23 * h), g, UP, (26 + 9 * h, 28 + 6 * h, 22), hue)
    for m in range(5):                                            # and its mouth is shut
        n = W.unit(g + s * 0.13 * (m - 2))
        w.part = "face"
        w.plate(c + n * 188 + UP * (224 - 5 * (m - 2) ** 2), n, W.unit(s - UP * 0.26 * (m - 2)), (13, 13, 26), B if e < 0 else C)
    pts = [P(96, (cy - 96) * e, 306), P(150, (cy - 150) * e, 258), P(96, (cy - 200) * e, 236)]      # still got hold of it
    for f2 in (1, -1):
        q = [UP * float(p @ UP) + F * float(p @ F) * f2 + S * float(p @ S) for p in pts]
        for a, b in zip(q, q[1:]):
            v = W.unit(b - a)
            LL = float(np.linalg.norm(b - a))
            for i in range(2):
                w.part = "arm"
                hoop(w, a + v * LL * (i + 0.5) / 2, v, UP, 26, 8, LL / 2 * 0.96, 12, (hue, hue, W.BLUE), tilt=0)
        for m in range(4):
            w.part = "hand"
            w.plate(q[-1] + UP * (20 - 13 * m) - S * 12 * e, F, S, (11, 34, 40), hue if m % 2 else W.BLUE)
    for k, (x, y) in enumerate(((-52, 30), (46, -46), (30, 62), (-34, -56))):
        p = P(x, cy * e + y, 527)
        if k < 2:
            hs(w, p, UP, F * (1 if k else -1), (W.BLUE, A)[k], (hue, W.BLUE)[k], 1 + k, 0.78, A)
        else:
            for h, r in ((0, 25), (1, 16)):
                w.part = "tree"
                hoop(w, p + UP * (20 + 31 * h), UP, F, r, 6 - h, 32, 9, (A, A, W.BLUE), tilt=0.5)


def sag(y):
    return 176 + 62 * (y / 172) ** 2


def bridge(w):
    n = 17
    for i in range(n):
        y = 344 * ((i + 0.5) / n - 0.5)
        v = W.unit(S + UP * 124 * y / 172 ** 2)
        o = np.cross(F, v) if np.cross(F, v) @ UP > 0 else -np.cross(F, v)
        for j in range(3):
            w.part = "deck"
            w.plate(P(38 * (j - 1), y, sag(y)), o, v, (36, 9, 344 / n * 0.90), W.BLUE if (i + j) % 3 == 0 else A)
        for e in (-1, 1):
            w.part = "rope"
            w.plate(P(64 * e, y, sag(y) + 62), F, v, (11, 9, 344 / n * 1.02), C)
            if i % 2:
                w.plate(P(62 * e, y, sag(y) + 30), F, UP, (6, 6, 52), W.BLUE)
    hs(w, P(0, 0, 184), UP, F, C, B, 1, 0.80, A)                  # there is a hut in the middle now
    c = P(46, 0, 262)
    w.part = "kettle"
    for m in range(5):
        w.plate(P(6 * math.sin(2 * m), -28, 286 + 21 * m), F, W.unit(UP + S * 0.5 * math.sin(2 * m)), (12 + 2 * m, 7, 18), W.BLUE)
    for k, y in enumerate((-132, -84, 88, 136)):                  # tell it that I said so
        w.part = "folk"
        person(w, P(0, y, sag(y) + 6), UP, S * (1 if k in (0, 2) else -1), (B, W.BLUE, B, C)[k], (C, B, W.BLUE, B)[k], (0.6, 2.5) if k % 2 else (1.6, 0.6), 0.74)


def rest(w):
    for e in (-1, 1):
        cliff(w, e)
    bridge(w)
    for i in range(30):                                           # the river, which has heard all of it
        t = -1.36 + 2.72 * (i + 0.5) / 30
        c, d, f, s = at_(t, 0, 0)
        for j in range(5):
            w.part = "river"
            p = W.unit(c + s * 42 * (j - 2))
            w.plate(p * (R + 24 + 4 * math.sin(1.3 * i + j)), W.unit(p + f * 0.1 * math.cos(1.3 * i + j)), turned(p, f), (40, 12, 41), A if (i + 2 * j) % 5 else W.BLUE)
    for k, t in enumerate((-0.92, -0.42, 0.5, 0.98)):             # with people on it, pretending not to listen
        c, d, f, s = at_(t, 40 * (-1) ** k, 20)
        for i in range(4):
            q = (i - 1.5) / 1.5
            wide = 46 * (1 - 0.55 * max(0, q) ** 2)
            for e in (-1, 1):
                w.part = "boat"
                w.plate(c + f * 34 * (i - 1.5) + s * wide * 0.52 * e + d * 18, W.unit(s * e - d * 0.4 + f * 0.4 * max(0, q)), f, (34, 10, 33), C if k % 2 else B)
        w.part = "folk"
        person(w, c + d * 12, d, f, (B, C)[k % 2], W.BLUE, (0.9, 1.6), 0.9)

    def clear(d, x, z):
        y = (d @ S) * R
        return d @ UP > 0.12 and abs(y) < 175 or d @ UP > 0.05 and abs(d @ F) < 0.5 or abs(y) < 130 and d @ UP > 0

    def put(k, d, x, z):                                          # whose side everybody is on
        f = turned(d, UP + S * 0.3)
        c = d * rise(d)
        hue = B if d @ S > 0 else C
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (hue, W.BLUE)[k % 2], (W.BLUE, hue)[k % 2], 1 + k % 2, 1.05, A)
        elif k % 3 == 1:
            for h, r in ((0, 38), (1, 30), (2, 18)):
                w.part = "tree"
                hoop(w, c + d * (44 + 32 * h), d, f, r, 8 - h, 34, 10, (A, A, W.BLUE), tilt=0.5)
            w.plate(c + d * 14, f, d, (12, 12, 28), hue)
        else:
            for m in range(2):
                w.part = "folk"
                person(w, c + np.cross(d, f) * 60 * (m - 0.5), d, W.unit(f * (-1) ** m), hue, W.BLUE, (0.5, 2.6) if m else (1.4, 1.4), 1.05)
    spread(w, 156, clear, put)
    ground(w, rise, 50, lambda d, i, h: ("land", ((A if d @ UP < -0.55 else (B if d @ S > 0 else C)) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if q < math.pi else B) if int((lat + 1.6) * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "letter", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="leaf")
    land.first(w, "face", "nose", "folk", "kettle", "hand", "arm", "rope", "deck", "window", "door", "house", "roof", "boat", "tree", "grass", "cliff", "river", "land", "core", "core")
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
    "whole": look(P(930, 0, 460), P(0, 0, 230), 104, UP),
    "gorge": look(at_(0.92, 10, 90)[0], P(0, 0, 210), 110, UP),
    "bridge": look(P(58, -139, 400), P(-10, 160, 200), 112, UP),
    "face": look(P(430, 640, 390), P(60, 380, 300), 104, UP),
    "above": look(P(-330, -120, 640), P(60, 60, 200), 106, UP),
    "other": look(P(390, -680, 330), P(60, -380, 300), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Hehasgotthebottom", "cytoplasm": ("Cavern", "layers"), "sky": "Trench"}
FLORA = [
    {"species": "Gentian", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.9},
    {"species": "RockJasmine", "element": "Time", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 1.2},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Liverwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpinyLobster", "Time", 4), ("Heterocentrotus", "Space", 4), ("Parthenope", "Mass", 4), ("Octopus", "Charge", 4), ("Physalia", "Charge", 4))]
HIVES = []
