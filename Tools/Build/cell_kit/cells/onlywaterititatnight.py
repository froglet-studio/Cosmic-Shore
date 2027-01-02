"""A glass house as big as a hill, where the sun is kept in the winter and looked after by gardeners.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlywaterititatnight"
SEED = 4592
NAME = "Do Not Water It in the Daytime"
DESCRIPTION = "It is brought in at the end of October, before the frosts. It has its own bed with straw round it, and they turn it a little every morning so that it does not go flat on one side. The gardeners wear dark glasses and very long gloves. It has gone rather orange, but it always does that, and there are some small ones coming up round the bottom of it. Fly in by the door and right round it, under the glass."
ORIGIN = {
    "maker": "seven gardeners in dark glasses",
    "today": "a glass house, a bed of straw",
    "needs": "a cooler pair of gloves",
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


def rise(d):
    return table(d, 470, 0.8) + smooth(0.75, 0.5, d @ UP) * 13 * math.sin(6 * (d @ X)) * math.cos(5 * (d @ Z))


LONG, WIDE = 400, 262                                             # half of the glass house


def rib(a):
    """the outline of it, from one side over to the other; a from 0 to 1"""
    q = math.pi * a
    return -WIDE * math.cos(q), 70 + 330 * math.sin(q) ** 0.85 if 0 < a < 1 else 70


def house(w):
    N = 11
    w.part = "frame"
    for i in range(9):
        x = -LONG + 100 * i
        P = [G(x, 8, -WIDE)] + [G(x, rib(k / N)[1], rib(k / N)[0]) for k in range(N + 1)] + [G(x, 8, WIDE)]
        for a, b in zip(P, P[1:]):
            v = W.unit(b - a)
            w.plate((a + b) / 2, F, v, (13, 13, np.linalg.norm(b - a) * 0.97), A if i % 2 == 0 else W.BLUE)
    w.part = "bar"
    for i in range(8):
        for k in range(1, N, 2):
            z, y = rib(k / N)
            w.plate(G(-LONG + 50 + 100 * i, y, z), UP, F, (8, 8, 84), W.BLUE if k == 5 else A)
    w.part = "pane"                                               # a few of them are open
    for i in range(8):
        for k in (3, 7):
            if (i + k) % 3 == 0:
                z, y = rib(k / N)
                e = 1 if z > 0 else -1
                w.plate(G(-LONG + 50 + 100 * i, y + 36, z + 20 * e), W.unit(UP + S * e * 0.05), F, (52, 5, 78), A)
    w.part = "wall"
    for e in (-1, 1):
        for i in range(16):
            w.plate(G(-LONG + 25 + 50 * i, 26, (WIDE + 12) * e), S, F, (38, 15, 48), B if i % 2 else W.BLUE)
    w.part = "door"
    for e in (-1, 1):
        for h in range(4):
            w.plate(G(LONG + 40, 28 + 42 * h, 96 * e), W.unit(S * e + F * 0.8), UP, (62, 8, 40), B if h % 2 else W.BLUE)


SUN = G(-60, 172, 0)


def sun(w):
    w.part = "sun"
    r = 128
    for h in range(9):
        a = math.pi * ((h + 0.5) / 9 - 0.5)
        hoop(w, SUN + UP * r * math.sin(a), UP, F, r * math.cos(a), max(5, int(17 * math.cos(a) + 1)), 43, 19, (C, C, W.BLUE) if h == 6 else (C,), tilt=math.tan(a) * 0.98 if abs(a) < 1.2 else math.copysign(3, a), off=0.5 * (h % 2))
    w.part = "flame"
    for i, v in enumerate(W.fibonacci(64)):
        o = F * v[0] + UP * v[1] + S * v[2]
        if o @ UP < -0.45:
            continue
        t = W.unit(np.cross(o, UP * 0.9 + F * 0.3))
        g = 17 + 11 * math.sin(5 * i)
        w.plate(SUN + o * (r + 17 + g / 2), t, W.unit(o + t * 0.25 * math.sin(i)), (17, 9, 22 + g), C)
        w.plate(SUN + o * (r + 42 + g * 1.4), t, W.unit(o + np.cross(o, t) * 0.4 * math.sin(2 * i)), (9, 7, 20), W.BLUE if i % 3 == 0 else C)
    w.part = "straw"
    for i in range(96):
        q = math.tau * i / 48
        o = F * math.cos(q) + S * math.sin(q)
        k = i // 48
        w.plate(SUN - UP * (136 - 23 * k) + o * (106 + 34 * k + 10 * math.sin(5 * i)), W.unit(UP + o * 0.5 * math.sin(3 * i)), W.unit(np.cross(UP, o) + o * 0.8 * math.sin(7 * i)), (8, 8, 47), (B, W.BLUE, B)[i % 3])
    w.part = "tub"
    hoop(w, SUN - UP * 146, UP, F, 168, 26, 34, 12, (B, B, W.BLUE), tilt=-0.2)


def gardeners(w):
    w.part = "gardener"
    for k in range(7):
        q = math.tau * k / 7 + 0.3
        o = F * math.cos(q) + S * math.sin(q)
        p = SUN * 1.0 + o * 218
        p = p - UP * (p @ UP - BASE - 8)
        person(w, p, UP, -o, B, A, (1.3, 1.6), 0.88)
        w.part = "glove"
        s = np.cross(UP, -o)
        for z in (-1, 1):
            w.plate(p + UP * 58 - o * 34 + s * 21 * z, UP, o, (15, 15, 22), A)
        w.plate(p + UP * 73 - o * 10, o, s, (6, 5, 20), A)        # dark glasses
        w.part = "gardener"
        if k % 3 == 0:                                            # to turn it round with
            w.part = "pole"
            stick(w, p + UP * 58 - o * 40, p + UP * 82 - o * 82, 7, 7, A)
            w.part = "gardener"
    w.part = "can"
    for x, z in ((180, -90), (-300, 60)):
        c = G(x, 12, z)
        for h in range(2):
            hoop(w, c + UP * (15 + 22 * h), UP, F, 20, 8, 21, 6, (A, W.BLUE))
        stick(w, c + UP * 14 + F * 20, c + UP * 58 + F * 54, 7, 7, A)
        hoop(w, c + UP * 60 + F * 57, W.unit(UP + F), S, 8, 6, 6, 8, (A,), tilt=2)


def young(w):
    """there are some small ones coming up"""
    n = 0
    for row, z in enumerate((-214, 214)):
        for i in range(8):
            x = -350 + 100 * i
            n += 1
            w.part = "bed"
            for e in (-1, 1):
                w.plate(G(x, 19, z + 25 * e), S, F, (22, 8, 84), B)
            w.plate(G(x, 20, z), UP, F, (40, 9, 82), W.BLUE)
            for j in range(3):
                c = G(x - 27 + 27 * j, 26, z + 7 * math.sin(3 * j + i))
                g = 7 + 4 * ((n + j) % 3)
                high = 14 + 13 * ((n * 2 + j) % 4)
                w.part = "stalk"
                w.plate(c + UP * high / 2, F, UP, (5, 5, high), A)
                for e in (-1, 1):
                    w.plate(c + UP * high * 0.5 + S * 9 * e, W.unit(UP - S * e * 0.5), S, (8, 4, 15), A)
                w.part = "bud"
                for h in (-1, 0, 1):
                    hoop(w, c + UP * (high + g + h * g * 0.75), UP, F, g if h == 0 else g * 0.6, 7 if h == 0 else 5, g * 0.8, 5, (C,), tilt=h * 0.9)


def out(w):
    """and it is snowing"""
    w.part = "lit"                                                # it comes out over the snow in stripes
    for i in range(8):
        for e in (-1, 1):
            for j in range(3):
                w.plate(G(-LONG + 50 + 100 * i, 11 - 11 * j, e * (WIDE + 66 + 52 * j)), W.unit(UP + S * e * 0.2), S, (56, 7, 47), C)
    w.part = "stove"
    c = G(-LONG - 72, 0, 130)
    for h in range(9):
        hoop(w, c + UP * (24 + 35 * h), UP, F, 27 if h < 3 else 14, 8, 33, 8, (B, W.BLUE, B) if h % 2 else (B,), off=0.5 * (h % 2))

    def clear(d, x, z):
        p = d * (BASE / max(0.2, d @ UP)) if d @ UP > 0.2 else d * 9999
        return abs(p @ F) < 540 and abs(p @ S) < 450

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 5 == 0:
            home(w, d, f, B, W.BLUE, 1.1, 1 + k % 2, C)
            return
        w.part = "tree"                                           # with nothing on it
        w.plate(c + d * 26, f, d, (13, 13, 50), B)
        for j in range(5):
            a = math.tau * j / 5 + k
            v = W.unit(d * 1.1 + f * math.cos(a) + np.cross(d, f) * math.sin(a))
            w.plate(c + d * 50 + v * 26, f - v * (f @ v), v, (8, 8, 46), B)
            w.plate(c + d * 54 + v * 58, f - v * (f @ v), W.unit(v + d * 0.8), (6, 6, 28), W.BLUE)
    spread(w, 170, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.72:
            return ("floor", (C if d @ UP > 0.9 else B) if (i + h) % 2 else W.BLUE, (i + h) % 3 == 0, 0)
        return ("snow", W.BLUE if (i + 2 * h) % 4 else A, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE if (int(q * 3) + int((lat + 2) * 4)) % 2 else A, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sun(w)
    house(w)
    gardeners(w)
    young(w)
    out(w)
    core(w)
    air.fill(w, "palm", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="flower")
    land.first(w, "glove", "pole", "can", "gardener", "bud", "stalk", "flame", "sun", "straw", "tub", "bed", "bar", "frame", "pane", "door", "wall", "lit", "stove", "window", "house", "roof", "tree", "floor", "snow", "core", "core")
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
    "whole": look(F * 700 + S * 560 + UP * 960, UP * 640, 104, UP),
    "door": look(G(330, 110, 20), G(-60, 170, 0), 104, UP),
    "round": look(G(-250, 130, 150), G(0, 200, -40), 108, UP),
    "beds": look(G(-390, 90, -130), G(200, 60, -190), 106, UP),
    "over": look(G(68, 374, 22), G(-40, 160, -40), 108, F),
    "far": look(-F * 820 + S * 500 + UP * 820, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Palmhouse", "cytoplasm": ("Greenfingers", "even"), "sky": "Backwards"}
FLORA = [
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wolf", "Space", 2), ("Hedgehog", "Charge", 2), ("Mammuthus", "Time", 2), ("Bison", "Mass", 2), ("Smilodon", "Time", 2))]
HIVES = []
