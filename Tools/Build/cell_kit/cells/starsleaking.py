"""the sky is leaking and people hold up pans to catch the stars
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "starsleaking"
SEED = 4792
NAME = "Mine Is Nearly Full"
DESCRIPTION = "The sky has got a drip. It comes through by the Plough and it is stars. Everybody is out in their nightshirts holding up a pan. They go tink. Mine is nearly full, says the baker, and holds it to his ear. There is a man on the roof with a finger in it, and he cannot reach his hot drink."
ORIGIN = {
    "maker": "a drip, by the Plough",
    "today": "pans, and people in nightshirts",
    "needs": "a man with a longer finger",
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


SKY = 1010


def rise(d):
    return R + 12


def star(w, c, n, u, k, hue):
    x = np.cross(n, u)
    for a in range(5):
        o = u * math.cos(math.tau * a / 5) + x * math.sin(math.tau * a / 5)
        w.part = "star"
        w.plate(c + o * 13 * k, n, o, (9 * k, 8, 18 * k), hue)


def sky(w):
    """with a drip in it"""
    for ring in range(1, 15):
        a = 0.045 + 0.047 * ring
        r = SKY * math.sin(a)
        n = round(math.tau * r / 49)
        for i in range(n):
            b = math.tau * (i + 0.5 * (ring % 2)) / n
            o = F * math.cos(b) + S * math.sin(b)
            sag = 74 * math.exp(-(a / 0.21) ** 2)                 # it is bulging
            d = W.unit(UP * math.cos(a) + o * math.sin(a))
            t = W.unit(np.cross(d, np.cross(UP, d)))
            nn = W.unit(d + t * 0.55 * math.exp(-((a - 0.17) / 0.1) ** 2))
            if ring == 14 and i % 2:
                continue
            w.part = "sky"
            w.plate(d * (SKY - sag), nn, W.unit(np.cross(UP, d)), (45, 13, math.tau * r / n * 0.95), W.BLUE if (i * 3 + ring) % 8 == 0 else (B if ring > 3 else A))
    for (x, y) in ((-300, -170), (-262, -84), (-216, -20), (-160, 46), (-78, 34), (-52, 124), (-142, 138)):    # the Plough
        d = W.unit(UP * 900 + F * x + S * y * 1.25)
        star(w, d * (SKY - 40 - 40 * math.exp(-(math.acos(float(d @ UP)) / 0.21) ** 2)), d, W.unit(np.cross(d, F)), 1.35, C)


def leak(w):
    for k in range(64):                                           # and it is stars
        q = k / 63
        z = 930 - 296 * q ** 0.85
        a = 2.39996 * k
        r = 12 + 46 * q * ((k * 7) % 10) / 10
        o = F * math.cos(a) + S * math.sin(a)
        star(w, UP * z + o * r, W.unit(o + UP * 0.3 * math.sin(k)), UP, 0.62 + 0.3 * (k % 3) / 2, C if k % 4 else W.BLUE)
    for h, r in ((0, 86), (1, 100), (2, 108)):                    # the biggest pan
        w.part = "pan"
        hoop(w, UP * (R + 104 + 35 * h), UP, F, r, 16 + h, 34, 13, (A, A, W.BLUE) if h % 2 else (A,), tilt=-0.2)
    for r, n in ((64, 9), (24, 4)):
        for i in range(n):
            o = F * math.cos(math.tau * i / n) + S * math.sin(math.tau * i / n)
            w.part = "pan"
            w.plate(UP * (R + 88) + o * r, UP, o, (math.tau * r / n * 0.92, 12, 39), A if i % 3 else W.BLUE)
    for i in range(5):
        w.part = "pan"
        w.plate(UP * (R + 172) + F * (134 + 38 * i), UP, F, (24, 13, 37), W.BLUE if i % 2 else C)
    for k in range(17):
        a = 2.39996 * k
        r = 18 * math.sqrt(k)
        star(w, UP * (R + 128 + 6 * (k % 3) + 22 * (1 - r / 80)) + (F * math.cos(a) + S * math.sin(a)) * r, UP, F, 0.85, C if k % 3 else W.BLUE)
    for k in range(6):                                            # six of them, to hold it
        a = math.tau * k / 6 + 0.3
        o = F * math.cos(a) + S * math.sin(a)
        d = W.unit(UP * R + o * 74)
        w.part = "folk"
        person(w, d * rise(d), d, W.unit(-turned(d, UP)), W.BLUE if k % 2 else B, C if k % 2 else W.BLUE, (3.0, 3.0), 1.0)


def finger(w):
    """he cannot reach his hot drink"""
    base, d, f, s = at_(-0.02, -196, 0)
    top = UP * 905 - S * 26 - F * 6
    c = base
    for h in range(4):                                            # a tall thin house
        for j in (-1, 1):
            w.part = "tower"
            w.plate(c + d * (22 + 44 * h) + s * 42 * j, s, d, (76, 13, 43), C if (h + j) % 3 else W.BLUE)
            w.plate(c + d * (22 + 44 * h) + f * 42 * j, f, d, (70, 13, 43), C if h % 2 else W.BLUE)
    w.part = "tower"
    w.plate(c + d * 184, d, f, (104, 14, 104), B)
    w.plate(c + d * 208 + f * 36 - s * 30, f, d, (24, 24, 44), C)
    p = c + d * 192
    for e in (-1, 1):
        for k in range(3):
            w.part = "legs"
            w.plate(p + f * 15 * e + d * (20 + 36 * k), f, d, (20, 20, 35), W.BLUE if k == 2 else C)
    for k in range(3):
        w.part = "legs"
        hoop(w, p + d * (128 + 36 * k), d, f, 34 - 4 * k, 8, 35, 12, (A, W.BLUE), tilt=0)
    w.plate(p + d * 240, f, d, (32, 32, 38), C)
    sh = p + d * 208 + s * 24
    v = W.unit(top - sh)
    L = float(np.linalg.norm(top - sh))
    m = max(3, round(L / 40))
    for k in range(m):
        w.part = "arm"
        hoop(w, sh + v * L * (k + 0.5) / m, v, F, 12 - 0.6 * k, 5, L / m * 0.95, 9, (A, W.BLUE) if k < m - 2 else (C,), tilt=0)
    sh = p + d * 200 - s * 26
    for k in range(2):
        w.plate(sh + W.unit(-s - d * 0.3) * (18 + 32 * k), F, W.unit(-s - d * 0.3), (15, 15, 31), A)
    c, d, f, s = at_(-0.02, -340, 0)                              # there it is
    for h in range(4):
        w.part = "tower"
        w.plate(c + d * (18 + 36 * h), f, d, (13, 13, 35), W.BLUE)
    w.plate(c + d * 168, d, f, (52, 10, 52), C)
    w.part = "pan"
    hoop(w, c + d * 188, d, f, 14, 7, 27, 7, (B, W.BLUE), tilt=0)
    for k in range(3):
        w.part = "steam"
        w.plate(c + d * (214 + 22 * k) + s * 7 * math.sin(2 * k), f, W.unit(d + s * 0.5 * math.cos(2 * k)), (7, 7, 20), W.BLUE)


def rest(w):
    for k in range(38):                                           # everybody is out
        a = 2.39996 * k
        t = 0.36 + 0.052 * k ** 0.72
        o = F * math.cos(a) + S * math.sin(a)
        d = W.unit(UP * math.cos(t) + o * math.sin(t))
        if abs(d @ F) < 0.16 and d @ S < -0.2:
            continue
        c = d * rise(d)
        f = W.unit(turned(d, UP))
        w.part = "folk"
        person(w, c, d, f, (W.BLUE, B, C)[k % 3], (C, W.BLUE, A)[k % 3], (3.0, 3.0), 1.2)
        q = c + d * 156
        w.part = "pan"
        hoop(w, q, d, f, 29, 8, 19, 9, ((A, W.BLUE), (C, W.BLUE), (B, W.BLUE))[k % 3], tilt=-0.25)
        w.plate(q - d * 10, d, f, (34, 8, 34), (A, C, B)[k % 3])
        w.plate(q + np.cross(d, f) * 56, d, np.cross(d, f), (9, 8, 46), W.BLUE)
        if k % 2:
            star(w, q + d * 26, W.unit(d + f * 0.6), f, 0.7, C)

    def clear(d, x, z):
        return d @ UP > 0.40

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 4:
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k % 3], (A, B, B)[k % 3], 1 + k % 3, 1.0, C)
        else:
            for h, r in ((0, 30), (1, 23), (2, 14)):
                w.part = "tree"
                hoop(w, c + d * (36 + 28 * h), d, f, r, 7 - h, 30, 10, (A, A, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
    spread(w, 178, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", ((C if d @ UP > 0.36 else A if d @ UP > -0.4 else C) if (i + 2 * h) % 3 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if lat > 0.5 else ((B if math.sin(3 * q) > 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    leak(w)
    finger(w)
    sky(w)
    rest(w)
    core(w)
    air.fill(w, "star", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="pot")
    land.first(w, "star", "steam", "folk", "arm", "legs", "pan", "tower", "sky", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(F * 1060 + UP * 640, UP * 660, 106, UP),
    "up": look(UP * (R + 250) + F * 190 + S * 60, UP * 930, 110, UP),
    "pan": look(at_(0.62, 100, 300)[0], UP * (R + 150), 106, at_(0.3)[1]),
    "finger": look(at_(0.42, -120, 330)[0], at_(-0.02, -130, 330)[0], 108, at_(0.2)[1]),
    "crowd": look(at_(1.32, -40, 200)[0], at_(0.4, 0, 190)[0], 106, at_(0.9)[1]),
    "down": look(UP * 900 + F * 210, UP * (R + 110), 106, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Whosturnisit", "cytoplasm": ("Midnight", "layers"), "sky": "Neighbour"}
FLORA = [
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "CenturyPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Baobab", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("StarMole", "Charge", 4), ("Bathypterois", "Mass", 4), ("Deinopis", "Space", 4), ("Tarsier", "Time", 4), ("Basilisk", "Time", 4))]
HIVES = []
