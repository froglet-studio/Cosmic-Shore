"""A house on legs with skis on its feet, being towed across the snow with everybody's breakfast still in it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisallonskis"
SEED = 4459
NAME = "The Last Five Are Under the Snow"
DESCRIPTION = "This is the sixth one. The first four got buried and squashed, one after another, because it snows here and it never melts. So this one has got legs. When the snow comes up too high it lifts its feet, one at a time, and stands on top again. And because the ice it is standing on is sliding into the sea, all the feet are skis. Eight boxes in a row, seven blue ones and a big red one in the middle with the pool table in it, and today they are being towed fourteen miles inland behind some tractors. It will be night until August."
ORIGIN = {
    "maker": "fifty people who study the sky and one cook",
    "today": "steel legs, skis and a great many tractors",
    "needs": "five others that did not have legs",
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


def snow(d):
    return 7 * math.sin(26 * (d @ S) + 5 * (d @ F)) + 9 * math.sin(6 * (d @ UP) + 4 * (d @ F))


def rise(d):
    a = abs(math.asin(max(-1, min(1, d @ S))))
    return R + 14 + snow(d) * smooth(0.10, 0.34, a) + 34 * smooth(0.55, 1.1, a)


def at_(t, z, h=0.0):
    a = z / (R + 18)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(a) + S * math.sin(a)
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (R + 18 + h), d, f, W.unit(S - d * (S @ d))


def pod(w, t, hue, big, n):
    """a house, on four legs, on four skis"""
    c, d, f, s = at_(t, 0)
    k = 1.55 if big else 1.0
    L, H, W2, up_ = 92 * (1.35 if big else 1), 52 * k, 42 * (1.3 if big else 1), 66
    o = c + d * (up_ + H / 2)
    w.part = "shell"
    m = 4 if big else 3
    for i in range(m):
        x = L * ((i + 0.5) / m - 0.5)
        for g in (-1, 1):
            w.plate(o + f * x + s * W2 * g, s, d, (L / m * 0.94, 7, H * 0.60), hue)
            w.plate(o + f * x + s * W2 * 0.82 * g + d * H * 0.44, W.unit(s * g + d * 1.1), f, (H * 0.36, 7, L / m * 0.94), hue)
            w.plate(o + f * x + s * W2 * 0.82 * g - d * H * 0.44, W.unit(s * g - d * 1.1), f, (H * 0.36, 7, L / m * 0.94), W.BLUE)
            w.part = "window"
            w.plate(o + f * x + s * (W2 + 6) * g + d * 3, s, f, (H * 0.30, 5, L / m * 0.52), C if hue != C else W.BLUE)
            w.part = "shell"
        w.plate(o + f * x + d * H * 0.56, d, f, (W2 * 1.3, 7, L / m * 0.94), hue if i % 2 else W.BLUE)
        w.plate(o + f * x - d * H * 0.56, d, f, (W2 * 1.3, 7, L / m * 0.94), hue)
    for g in (-1, 1):
        for e in (-1, 1):
            w.plate(o + f * (L / 2 + 3) * g + s * W2 * 0.5 * e, f, d, (W2 * 0.86, 7, H * 0.72), hue)
    for x in (-1, 1):
        for g in (-1, 1):
            p = c + f * x * L * 0.36 + s * g * (W2 + 9)
            w.part = "leg"
            for h in range(2):
                w.plate(p + d * (20 + 30 * h), f, d, (13 - 3 * h, 13 - 3 * h, 28), A)
            stick(w, p + d * 52, o + f * x * L * 0.30 + s * g * W2 * 0.7 - d * H * 0.5, 9, 9, A)
            w.part = "ski"
            for m_ in range(2):
                w.plate(p + f * 23 * (2 * m_ - 1) + d * 2, d, f, (21, 6, 44), C)
            w.plate(p + f * 52 + d * 8, W.unit(d - f * 0.55), W.unit(f + d * 0.55), (21, 6, 20), C)
    w.part = "mast"
    if big:                                                       # this one has got the pool table in it
        for h in range(3):
            hoop(w, o + f * 10 + d * (H * 0.62 + 9 + 15 * h), d, f, 26 - 6 * h, 9, 14, 7, (W.BLUE, C))
    elif n % 2:
        stick(w, o + d * H * 0.6, o + d * (H * 0.6 + 74), 6, 6, C)
        w.plate(o + d * (H * 0.6 + 62), f, s, (5, 5, 44), W.BLUE)
    else:
        hoop(w, o + d * (H * 0.6 + 12), d, f, 15, 9, 17, 6, (W.BLUE,))
        hoop(w, o + d * (H * 0.6 + 27), d, f, 12, 8, 13, 6, (W.BLUE,), tilt=0.7)


TS = [-0.80 + 0.232 * k + (0.03 if k > 3 else 0) + (0.03 if k > 4 else 0) for k in range(8)]


def station(w):
    for k, t in enumerate(TS):
        pod(w, t, C if k == 4 else B, k == 4, k)
        if k < 7:                                                 # and a bendy bit between, so you can go to lunch
            u = (TS[k] + TS[k + 1]) / 2
            c, d, f, s = at_(u, 0, 92 + (6 if k in (3, 4) else 0))
            w.part = "corridor"
            hoop(w, c, f, d, 15, 8, 17, 5, (W.BLUE, A))


def tractors(w):
    n = 0
    for j, (t, z) in enumerate(((1.20, -58), (1.16, 0), (1.20, 58), (1.43, -30), (1.43, 30))):
        c, d, f, s = at_(t, z)
        w.part = "tractor"
        for g in (-1, 1):
            w.plate(c + s * 21 * g + d * 13, s, f, (22, 13, 62), A)
        w.plate(c + d * 27 + f * 12, d, f, (30, 14, 42), C)
        w.plate(c + d * 42 - f * 14, d, f, (30, 34, 26), C)
        w.plate(c + d * 45, f, s, (20, 4, 24), W.BLUE)
        w.part = "cable"
        q, dd, ff, ss = at_(1.02, z * 0.4, 34) if j < 3 else at_(1.24, z * 1.2, 30)
        a = c - f * 34 + d * 18
        for m in range(3):
            stick(w, a + (q - a) * (m + 0.03) / 3, a + (q - a) * (m + 0.95) / 3, 5, 5, W.BLUE)
    for k in range(16):
        n += 1
        g = (-1) ** k
        c, d, f, s = at_(-0.9 + 0.142 * k, (96 + 17 * (k % 3)) * g)
        person(w, c, d, W.unit(f + s * 0.8 * math.sin(2 * k)), (C, A, B)[k % 3], (C, W.BLUE)[k % 2], ((0.4, 0.4), (2.7, 0.6), (1.3, 1.3))[k % 3], 0.62)


def flags(w):
    w.part = "flag"                                               # so that you can find your way back
    for g in (-1, 1):
        for k in range(26):
            t = math.tau * k / 26
            c, d, f, s = at_(t, 172 * g)
            hoop(w, c + d * 12, d, f, 11, 7, 22, 5, (C if k % 2 else B,))
            stick(w, c + d * 24, c + d * 82, 4, 4, W.BLUE)
            w.plate(c + d * 71 + f * 15, s, f, (20, 3, 28), C if k % 2 else B)


def buried(w):
    """one to five"""
    n = 0
    for k, (q, p) in enumerate(((0.6, 1.0), (2.2, 1.25), (3.7, 0.95), (4.7, 1.3), (5.6, 1.1))):
        d = W.unit(UP * math.sin(q) * math.cos(p) + F * math.cos(q) * math.cos(p) + S * math.sin(p) * (1 if k % 2 else -1))
        c = d * (rise(d) + 3)
        f = turned(d, UP + F * 0.4 * k)
        s = np.cross(d, f)
        u = W.unit(d + f * 0.34 + s * 0.2 * (-1) ** k)
        ff = W.unit(f - u * (f @ u))
        ss = np.cross(u, ff)
        w.part = "hut"
        for g in (-1, 1):
            for m in range(3):
                w.plate(c + ss * 25 * g + ff * 40 * (m - 1) + u * 40, W.unit(u + ss * g * 0.8), ff, (58, 7, 37), (C, A)[(k + m) % 2])
        for m in range(4):
            w.plate(c + ff * 62 + ss * 13 * (m - 1.5) + u * (18 + 13 * (1.5 - abs(m - 1.5))), ff, u, (11, 6, 30 + 22 * (1.5 - abs(m - 1.5))), W.BLUE)
        w.part = "mast"
        stick(w, c - ff * 40 + u * 58, c - ff * 40 + u * 96, 8, 8, C)
        for j in range(16):                                       # these were here first
            q2 = 2.4 * j
            e = W.unit(d + (f * math.cos(q2) + s * math.sin(q2)) * (0.21 + 0.035 * math.sqrt(j)))
            p_ = e * (rise(e) + 3)
            v = turned(e, f * math.sin(j) + s * math.cos(j))
            n += 1
            w.part = "bird"
            w.plate(p_ + e * 17, v, e, (17, 14, 32), A)
            w.plate(p_ + e * 16 + v * 8, v, e, (11, 4, 25), W.BLUE)
            w.plate(p_ + e * 38 + v * 3, v, e, (10, 13, 9), C)


def ice(w):
    def paint(d, i, h):
        a = math.asin(max(-1, min(1, d @ S)))
        t = math.atan2(d @ F, d @ UP)
        if abs(a) < 0.24:
            return ("track", W.BLUE, False, 0)
        if a > 0.78 or a < -1.0:
            return ("ice", C, (i + h) % 2 == 0, 0)
        return ("ice", (A if (a > 0) == (math.sin(t) > -0.2) else B) if (i * 3 + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 62, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    station(w)
    tractors(w)
    flags(w)
    buried(w)
    ice(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    station(w)
    tractors(w)
    flags(w)
    buried(w)
    ice(w)
    core(w)
    air.fill(w, "sledge", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "cable", "hat", "arm", "man", "ski", "leg", "mast", "window", "corridor", "shell", "tractor", "flag", "bird", "hut", "track", "ice", "core", "core")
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
    "whole": look(UP * 1000 - F * 260 - S * 560, UP * 480, 104, UP),
    "row": look(at_(-1.02, 74, 190)[0], at_(0.1, 0, 90)[0], 104, at_(-1.0, 0)[1]),
    "under": look(at_(-0.94, 0, 44)[0], at_(-0.5, 0, 34)[0], 108, at_(-0.9, 0)[1]),
    "red": look(at_(0.02, 150, 130)[0], at_(0.19, 0, 100)[0], 104, UP),
    "tractors": look(at_(1.72, 40, 90)[0], at_(1.1, 0, 40)[0], 104, at_(1.6, 0)[1]),
    "far": look(-F * 700 + S * 760 + UP * 660, UP * 100, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Walkingtown", "cytoplasm": ("Pinewood", "streams"), "sky": "Walkinghouses"}
FLORA = [
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Saiga", "Space", 4), ("Siskin", "Time", 4), ("YetiCrab", "Charge", 4), ("Elasmotherium", "Mass", 2), ("MuskOx", "Space", 2))]
HIVES = []
