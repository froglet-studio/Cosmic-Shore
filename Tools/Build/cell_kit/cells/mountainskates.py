"""a mountain on roller skates holding on to a fence
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mountainskates"
SEED = 4751
NAME = "It Is All Right as Long as It Does Not Look Down"
DESCRIPTION = "It is a mountain's first time on skates. It has got hold of the fence, and the fence is coming with it. The village on the side of it has taken in the washing. A very small hill has just gone past backwards with its arms folded."
ORIGIN = {
    "maker": "a mountain, that had only come to watch",
    "today": "skates, in a size that they had to send for",
    "needs": "the fence, and for nobody to let go of it",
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


def limb(w, a, b, r, hue, part="limb", m=9):
    v = W.unit(b - a)
    L = float(np.linalg.norm(b - a))
    n = max(2, int(round(L / 34)))
    ref = UP if abs(v @ UP) < 0.8 else F
    for i in range(n):
        w.part = part
        hoop(w, a + v * L * (i + 0.5) / n, v, ref, r, m, L / n * 0.96, 13, (hue, hue, W.BLUE), tilt=0)


def skate(w, c, d, g, k, hue):
    """with its laces done up twice"""
    s = np.cross(d, g)
    for h in range(3):
        w.part = "boot"
        hoop(w, c + d * (62 + 32 * h) - g * 12, d, g, 38 - 2 * (h == 1), 9, 31, 13, (hue, hue, W.BLUE), tilt=0)
    for i in range(3):
        w.part = "boot"
        w.plate(c + g * (30 + 25 * i) + d * (58 - 4 * i), W.unit(d + g * 0.3 * i), g, (60 - 9 * i, 27, 25), hue)
    for i in range(5):
        w.part = "blade"
        w.plate(c + g * (38 * i - 66) + d * (14 + 9 * (i == 4)), s, W.unit(g + d * 0.4 * (i == 4)), (24, 9, 37), W.BLUE)
        if i in (1, 3):
            w.plate(c + g * (38 * i - 66) + d * 34, s, d, (13, 12, 18), W.BLUE)


def mountain(w):
    """it has got hold of the fence"""
    u = W.unit(UP + F * 0.20)                                     # leaning a good deal
    base = UP * (R + 12 + 236) + F * 6
    g = turned(u, F)
    s = np.cross(u, g)
    tall, r0 = 330, 196
    rows = 10
    for h in range(rows):
        q = (h + 0.5) / rows
        rad = r0 * (1 - q) ** 0.85 + 14
        m = max(6, round(math.tau * rad / 50))
        for i in range(m):
            a = math.tau * (i + 0.5 * (h % 2)) / m
            o = g * math.cos(a) * 0.86 + s * math.sin(a)
            rr = rad * (1 + 0.09 * math.sin(4 * a) + 0.05 * math.sin(9 * a + h))
            w.part = "mountain"
            w.plate(base + u * tall * q + o * rr, W.unit(o + u * 0.55), W.unit(u - o * 0.55), (math.tau * rad / m * 1.04, 15, tall / rows * 1.28), W.BLUE if q > 0.72 or (i * 3 + h) % 7 == 0 else B)
    for i in range(-3, 4):                                        # underneath
        for j in range(-3, 4):
            if i * i + j * j < 12:
                w.part = "under"
                w.plate(base + g * 44 * i + s * 50 * j - u * 4, u, g, (48, 13, 42), B if (i + j) % 3 else W.BLUE)
    for e in (-1, 1):                                             # do not look down
        p = base + u * 172 + g * 112 + s * 44 * e
        n = W.unit(g + u * 0.45)
        w.part = "eye"
        w.plate(p, n, u, (38, 14, 46), W.BLUE)
        w.plate(p + n * 12 - u * 9, n, u, (15, 10, 17), C)
        w.plate(p + u * 44 - g * 14 + n * 4, n, W.unit(s * e - u * 0.55), (12, 14, 46), C)
    for i in range(-3, 4):                                        # teeth
        w.part = "mouth"
        w.plate(base + u * (98 + 4 * (i % 2)) + g * 146 + s * 17 * i, W.unit(g + u * 0.45), u, (15, 13, 25), W.BLUE if i % 2 else C)
    feet = []
    for e in (-1, 1):                                             # one going one way
        c, d, f, sd = at_(0.10 + 0.22 * e, 118 * e, 2)
        gg = W.unit(f + sd * 0.35 * e)
        skate(w, c, d, gg, e, C)
        knee = at_(0.02 + 0.10 * e, 128 * e, 176)[0] + F * 26
        limb(w, base + s * 82 * e - u * 14, knee, 38, B)
        limb(w, knee, c + d * 156 - gg * 12, 32, B)
    for e in (-1, 1):
        a = base + u * 150 + s * 150 * e
        el = a + s * 96 * e - u * 40 + g * 50
        hand = at_(0.48, 214 * e, 142)[0] if e < 0 else el + u * 130 + s * 70 + g * 10
        limb(w, a, el, 27, B)
        limb(w, el, hand, 24, B)
        w.part = "hand"
        for k in range(4):
            x = W.unit(hand - el)
            y = W.unit(np.cross(x, u))
            w.plate(hand + x * 24 + y * 15 * (k - 1.5), y, W.unit(x + u * 0.3 * (k - 1.5)), (13, 13, 36), W.BLUE)
    for k, (h, a) in enumerate(((0.12, 0.95), (0.20, 1.35), (0.13, 1.7), (0.30, 1.15), (0.36, 1.6), (0.12, -1.2), (0.24, -1.6), (0.31, -1.1))):
        rad = r0 * (1 - h) ** 0.85 + 14                           # the village has taken in the washing
        o = W.unit(g * math.cos(a) * 0.86 + s * math.sin(a))
        c = base + u * tall * h + o * rad * 1.05
        hs(w, c + u * 6 + o * 4, u, o, W.BLUE if k % 2 else C, A, 1, 0.62, A)


def rink(w):
    N = 44
    for i in range(N):                                            # and the fence is coming with it
        a = math.tau * i / N
        x, z = 1.0 * math.cos(a), 0.86 * math.sin(a)
        d = W.unit(UP * math.cos(math.hypot(x, z)) + (F * x + S * z) / max(0.01, math.hypot(x, z)) * math.sin(math.hypot(x, z)))
        pull = math.exp(-((math.atan2(math.sin(a + 0.72), math.cos(a + 0.72))) / 0.30) ** 2)
        d = W.unit(d - (F * x + S * z) * 0.46 * pull)
        g = W.unit(turned(d, UP))
        s = np.cross(d, g)
        c = d * (R + 12)
        lean = W.unit(d + g * 0.5 * pull)
        for h in range(3):
            w.part = "fence"
            w.plate(c + lean * (30 + 36 * h), g, s, (15, 11, 66), C if h != 1 else W.BLUE)
        w.plate(c + lean * 58 + g * 12, s, lean, (13, 13, 112), W.BLUE if i % 2 else C)
        if i % 3 == 0 and pull < 0.05:                            # people looking over it
            w.part = "folk"
            person(w, d * (R + 14) - g * 40, d, g, (A, C, B)[i // 3 % 3], (C, B, A)[i // 3 % 3], (1.2, 1.2) if i % 2 else (2.6, 2.4), 1.0)
    for k in range(3):                                            # a very small hill, backwards
        a = (2.3, 3.6, 5.0)[k]
        d = W.unit(UP * math.cos(0.72) + (F * math.cos(a) + S * math.sin(a)) * math.sin(0.72))
        run = W.unit(np.cross(UP, d))
        s = np.cross(d, run)
        hue = (C, A, W.BLUE)[k]
        for h in range(5):
            q = (h + 0.5) / 5
            w.part = "hill"
            hoop(w, d * (R + 74 + 118 * q), d, run, 54 * (1 - q * q) + 7, max(5, 10 - h), 26, 13, (hue, hue, W.BLUE if hue != W.BLUE else C), tilt=0.3 + 0.7 * q)
        for e in (-1, 1):
            w.part = "blade"
            w.plate(d * (R + 44) + s * 24 * e, run, d, (17, 17, 44), hue)
            w.plate(d * (R + 21) + s * 24 * e, s, run, (10, 9, 62), W.BLUE)
            w.part = "eye"
            w.plate(d * (R + 134) - run * 46 + s * 14 * e, run, d, (12, 11, 16), B)
        w.part = "hand"
        for h in (0, 1):
            w.plate(d * (R + 100 + 15 * h) - run * 60, run, W.unit(s + d * 0.24 * (-1) ** h), (13, 12, 84), W.BLUE if hue != W.BLUE else A)
        for i in range(9):                                        # where it has been
            e = W.unit(UP * math.cos(0.72) + (F * math.cos(a + 0.13 * i + 0.16) + S * math.sin(a + 0.13 * i + 0.16)) * math.sin(0.72))
            w.part = "mark"
            w.plate(e * (R + 21), e, np.cross(UP, e), (9, 6, 38), W.BLUE)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.36

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            skate(w, c, d, f, k, (A, C, B)[k // 3 % 3])           # other sizes
        elif k % 3 == 1:
            hs(w, c + d * 3, d, f, (C, W.BLUE, A)[k // 3 % 3], (B, C, B)[k // 3 % 3], 1 + k % 2, 0.95, C)
        else:
            for h, r in ((0, 28), (1, 21), (2, 13)):
                w.part = "tree"
                hoop(w, c + d * (34 + 26 * h), d, f, r, 7 - h, 28, 9, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), C)
    spread(w, 200, clear, put)

    def paint(d, i, h):
        if math.hypot(math.atan2(d @ F, d @ UP) / 1.02, math.asin(max(-1.0, min(1.0, d @ S))) / 0.86) < 1 and d @ UP > 0:
            return ("ice", A if (i + h) % 5 else W.BLUE, False, 0)
        return ("land", (C if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(math.sin(3 * lat + q)) < 0.25 else ((A if lat > 0 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    mountain(w)
    rink(w)
    rest(w)
    core(w)
    air.fill(w, "wheel", "fence", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="cloud")
    land.first(w, "eye", "mouth", "hand", "mark", "blade", "fence", "boot", "folk", "hill", "limb", "mountain", "under", "window", "door", "house", "roof", "tree", "ice", "land", "core", "core")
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
    "whole": look(F * 900 + UP * 780 + S * 320, UP * 560, 104, UP),
    "face": look(at_(0.66, 30, 420)[0], UP * (R + 400) + F * 90, 104, UP),
    "legs": look(at_(0.82, -30, 110)[0], at_(0.0, 0, 190)[0], 108, at_(0.5)[1]),
    "fence": look(at_(0.18, -430, 250)[0], at_(0.34, -170, 190)[0], 106, at_(0.3, -250)[1]),
    "hill": look(at_(-0.95, 150, 190)[0], at_(-0.42, -110, 120)[0], 106, at_(-0.7)[1]),
    "village": look(at_(-0.10, 470, 330)[0], UP * (R + 330) + S * 90, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Whatkeptyou", "cytoplasm": ("Midnight", "layers"), "sky": "Thatsnotoneofus"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "MossCampion", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MuskOx", "Space", 2), ("Manis", "Charge", 4), ("Diplodocus", "Mass", 2), ("Lampris", "Time", 4), ("YetiCrab", "Space", 4))]
HIVES = []
