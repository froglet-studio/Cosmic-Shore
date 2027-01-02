"""A town that turns to face the sun, and it is pushed round by hand.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "townonroundabout"
SEED = 4648
NAME = "It Is Our Turn to Have the Morning"
DESCRIPTION = "It is on a big wheel with teeth, and there are sixty of them pushing on the bars underneath. The bread shop gets it first because of the bread. Everybody's shadow stays where it is. When they stop for tea it is noon for an hour and a half. The church got left behind once and had to run. There is an argument about oil. An old man on the edge has his feet hanging over and drags them. Fly in underneath, between the bars where they are pushing, and up through the middle by the stairs."
ORIGIN = {
    "maker": "the bread shop, for the bread",
    "today": "one town, on a wheel",
    "needs": "sixty people, and no more tea",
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
    return table(d, 390, 1.1) + smooth(0.75, 0.45, d @ UP) * 9 * math.sin(8 * (d @ X)) * math.cos(8 * (d @ Z))


HIGH, RIM = 208, 366                                              # how far up the town is, and how far across


def P(r, q, y):
    return G(r * math.cos(q), y, r * math.sin(q))


def out(q):
    return F * math.cos(q) + S * math.sin(q)


def wheel(w):
    for k in range(8):
        r = 62 + 41 * k
        m = max(8, int(math.tau * r / 46))
        for j in range(m):
            q = math.tau * (j + 0.5 * (k % 2)) / m
            w.part = "deck"
            w.plate(P(r, q, HIGH), UP, out(q), (math.tau * r / m * 0.95, 12, 39), (W.BLUE if (j + k) % 3 else B) if k % 3 else (C if j % 2 else W.BLUE))
            if (j + k) % 2 == 0:
                w.sow(P(r, q, HIGH + 9), UP, (W.BED, W.CLIMB, W.LEDGE)[j % 3])
    n = 44
    for j in range(n):                                            # it has teeth
        q = math.tau * j / n
        t = np.cross(UP, out(q))
        w.part = "tooth"
        w.plate(P(RIM + 6, q, HIGH - 10), out(q), t, (34, 13, math.tau * RIM / n * 0.95), C)
        if j % 2 == 0:
            w.plate(P(RIM + 29, q, HIGH - 10), UP, out(q), (34, 26, 28), C if j % 4 else B)
    for j in range(12):
        q = math.tau * j / 12
        w.part = "beam"
        for h in range(6):
            w.plate(P(92 + 47 * h, q, HIGH - 21), UP, out(q), (18, 16, 45), B if h % 2 else W.BLUE)
    w.part = "post"
    for h in range(5):
        hoop(w, G(0, 20 + 40 * h, 0), UP, F, 47 if h % 4 else 60, 11, 38, 11, (B, B, C) if h % 2 else (W.BLUE, B, C))
    w.part = "stair"
    for i in range(17):                                           # and up through the middle by these
        q = 0.42 * i
        w.plate(P(84, q, 14 + 11.6 * i), UP, out(q), (33, 7, 44), C if i % 2 else W.BLUE)
        if i % 2 == 0:
            w.plate(P(104, q, 34 + 11.6 * i), out(q), UP, (5, 5, 32), W.BLUE)


def pushers(w):
    """it is our turn to have the morning"""
    n = 0
    for j in range(10):
        q = math.tau * (j + 0.5) / 10
        t = np.cross(UP, out(q))
        w.part = "bar"
        for h in range(6):
            w.plate(P(130 + 44 * h, q, 74), UP, out(q), (14, 14, 42), C if h % 2 else W.BLUE)
        w.part = "pusher"
        for h in range(6):
            n += 1
            p = P(130 + 43 * h, q, 6) - t * 40
            if n % 13 == 4:                                       # he drags them
                continue
            person(w, p, W.unit(UP + t * 0.3), t, (A, C, B, W.BLUE)[n % 4], (B, A, C)[n % 3], (1.5, 1.5), 0.86)
    w.part = "tea"
    for j in range(5):
        q = math.tau * j / 5 + 0.2
        p = P(376, q, 8)
        w.plate(p + UP * 32, UP, out(q), (32, 7, 32), W.BLUE)
        w.plate(p + UP * 15, out(q), UP, (10, 10, 27), C)
        hoop(w, p + UP * 46, UP, F, 8, 5, 16, 6, (A, C))
    w.part = "oil"                                                # there is an argument about this
    c = P(330, 0.94, 6)
    for h in range(2):
        hoop(w, c + UP * (15 + 27 * h), UP, F, 24 - 5 * h, 7, 26, 8, (B, C))
    w.plate(c + UP * 64 + F * 18, S, W.unit(F + UP), (8, 8, 40), C)


def town(w):
    n = 0
    for r, m, a in ((312, 17, 0.0), (208, 11, 0.2), (122, 0, 0)):
        for j in range(m):
            q = math.tau * j / m + a
            n += 1
            if r == 208 and j == 3:                               # it got left behind once
                w.part = "church"
                c = P(r, q, HIGH + 8)
                for h in range(5):
                    for v in range(4):
                        o = out(q + math.pi / 2 * v)
                        w.plate(c + UP * (22 + 41 * h) + o * 28, o, UP, (49, 9, 39), (B, W.BLUE)[h % 2] if h != 3 else C)
                for h in range(3):
                    hoop(w, c + UP * (222 + 26 * h), UP, F, 29 - 10 * h, 6, 29, 8, (C,), tilt=0.42)
                continue
            hs(w, P(r, q, HIGH + 7), UP, out(q) * (-1 if r > 300 else 1), (B, W.BLUE, A, C)[n % 4], (C, B, B, B)[n % 4], 1 + (n * 5) % 3, 0.98)
            sh = -F                                               # and that stays where it is
            if (P(r, q, 0) - G(0, 0, 0)) @ F > -230:
                w.part = "shadow"
                w.plate(P(r, q, HIGH + 11) + sh * 62, UP, F, (44, 5, 34), B)
    w.part = "folk"
    for j in range(16):
        q = math.tau * (j + 0.4) / 16
        if j == 9:                                                # with his feet over
            person(w, P(RIM + 2, q, HIGH - 14), UP, out(q), C, B, (0.8, 0.8), 0.95)
            continue
        person(w, P(262 if j % 2 else 152, q, HIGH + 7), UP, W.unit(F * 0.8 + np.cross(UP, out(q)) * 0.6), (C, A, B)[j % 3], (B, C, A)[j % 3], (0.5, 2.8) if j % 3 == 0 else (0.9, 0.5), 0.85)
    w.part = "well"
    hoop(w, G(0, HIGH + 112, 0), UP, F, 46, 9, 28, 9, (C, B), tilt=0.7)
    for j in range(6):
        w.plate(P(66, math.tau * j / 6, HIGH + 52), out(math.tau * j / 6), UP, (10, 10, 88), W.BLUE)


def morning(w):
    """over there"""
    c = F * 830 + UP * 470
    w.part = "sun"
    v = W.unit(c)
    for h in range(-2, 3):
        r = 96 * math.cos(0.62 * h)
        m = max(6, int(math.tau * r / 50))
        hoop(w, c + v * 96 * math.sin(0.62 * h), v, UP, r, m, 56, 11, (C,), tilt=0.62 * h)

    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        f = turned(d, F + UP * 0.3)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 4 == 0:
            home(w, d, f, (W.BLUE, B)[k // 4 % 2], C, 1.0, 1 + k // 4 % 2, C)
        elif k % 4 == 2:                                          # they turn as well, but by themselves
            w.part = "flower"
            for h in range(3):
                w.plate(c + d * (17 + 33 * h), f, d, (9, 9, 32), A)
            g = W.unit(f + d * 0.5)
            hoop(w, c + d * 112 + g * 8, g, d, 24, 9, 21, 7, (C, C, W.BLUE), tilt=9)
            w.plate(c + d * 112 + g * 11, g, d, (21, 9, 21), B)
        else:
            w.part = "tree"
            w.plate(c + d * 14, f, d, (10, 10, 26), C)
            for h, r in ((0, 24), (1, 30), (2, 18)):
                hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 140, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.72:
            return ("floor", (B, W.BLUE)[(i // 2 + h) % 2], (i + h) % 3 == 0, 0)
        if d @ F > 0.1:
            return ("land", (A, C, A, W.BLUE)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
        return ("land", (A, B, B, W.BLUE)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if math.cos(q) > 0 else B) if int(q * 14 / math.tau) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    pushers(w)
    wheel(w)
    town(w)
    morning(w)
    core(w)
    air.fill(w, "house", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "pusher", "folk", "tea", "oil", "bar", "stair", "post", "beam", "well", "church", "shadow", "tooth", "deck", "sun", "flower", "window", "door", "house", "roof", "tree", "floor", "land", "core", "core")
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
    "whole": look(F * 720 + S * 660 + UP * 960, UP * 640, 104, UP),
    "under": look(G(365, 120, 60), G(0, 70, -40), 106, UP),
    "push": look(G(120, 130, 300), G(-60, 60, 120), 106, UP),
    "street": look(P(236, 3.57, HIGH + 111), P(262, 4.37, HIGH + 50), 106, UP),
    "over": look(G(-330, 560, -160), G(40, 230, 20), 104, UP),
    "sun": look(G(-420, 380, 90), F * 830 + UP * 470, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Clockwork", "cytoplasm": ("Meadow", "streams"), "sky": "Afteryounow"}
FLORA = [
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Grapevine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Draco", "Charge", 4), ("Gallus", "Space", 4), ("Geococcyx", "Time", 4), ("Lycosa", "Mass", 4), ("Watusi", "Mass", 2))]
HIVES = []
