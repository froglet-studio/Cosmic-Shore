"""New carpets spread out all the way along a main road, so that the lorries will drive over them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "pleasedriveoverit"
SEED = 4471
NAME = "It Is Much Better When Somebody Has Driven Over It"
DESCRIPTION = "A new carpet is no good to anybody. It is too bright, and it is stiff, and it smells of sheep. So they bring them out in the morning and lay them down in the road, red ones and blue ones, edge to edge, right round the corner, and then they sit down on a wall and have some tea. First a lorry goes over. Then a bus, and then eleven goats. By the end of the week it looks as if somebody's great grandmother was married on it, and that is what it says on the label. One man has stopped his car and got out and is trying to wipe his feet."
ORIGIN = {
    "maker": "four brothers and a very old uncle on a wall",
    "today": "wool, a main road and other people's lorries",
    "needs": "somebody who wants an old one",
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


def rise(d):
    return R + 8 + 18 * smooth(0.20, 0.5, abs(d @ S)) * (0.6 + 0.4 * math.sin(6 * (d @ F)))


def at_(t, z, h=0.0):
    """along the road by an angle, and across it"""
    q = z / (R + 20)
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    f = W.unit(f - d * (f @ d))
    return d * (rise(d) + 4 + h), d, f, np.cross(d, f)


HUES = ((C, B, W.BLUE), (B, C, A), (A, W.BLUE, C), (C, W.BLUE, B), (B, A, C), (A, C, B))


def knot(m, i, j, nx, nz):
    """which wool goes here. every one of them is different, and every one of them is his grandmother's"""
    if i in (0, nx - 1) or j in (0, nz - 1):
        return 1
    if i in (1, nx - 2) or j in (1, nz - 2):
        return 0 if (i + j) % 2 else 2
    x, z = i - (nx - 1) / 2, j - (nz - 1) / 2
    k = m % 6
    if k == 0:
        return 2 if abs(x) * 0.6 + abs(z) < 1.6 else 0
    if k == 1:
        return 2 if (i + 2 * j) % 4 == 0 else 0
    if k == 2:
        return 1 if abs(abs(x) - 2) + abs(z) < 1.4 else 0
    if k == 3:
        return (0, 2, 0, 1)[int(abs(x) + abs(z)) % 4]
    if k == 4:
        return 2 if abs(z) < 0.6 or abs(x) < 0.6 else 0
    return 1 if (int(x + 9) // 2 + j) % 2 else 0


def carpets(w):
    w.part = "carpet"
    N = 15
    for m in range(N):
        t0 = math.tau * m / N
        nx, nz = 9, 7
        for i in range(nx):
            for j in range(nz):
                c, d, f, s = at_(t0 + (i - 4) * 21.6 / (R + 12), 22.5 * (j - 3), 5 + 2.5 * math.sin(1.3 * i + m) * (1 if j in (0, 6) else 0.3))
                w.plate(c, d, f, (21, 5, 20.4), HUES[m % 6][knot(m, i, j, nx, nz)])
        w.part = "tassel"
        for e in (-1, 1):
            for j in range(7):
                c, d, f, s = at_(t0 + e * 99 / (R + 12), 22.5 * (j - 3), 3)
                w.plate(c, d, f, (7, 3, 9), W.BLUE)
        w.part = "carpet"


def lorry(w, t, z, hue, load, k=1.0, back=False):
    c, d, f, s = at_(t, z, 10)
    if back:
        f, s = -f, -s

    def q(x, y, a=0.0):
        return c + (f * x + d * y + s * a) * k
    w.part = "wheel"
    for x in (-62, -34, 52):
        for g in (-1, 1):
            hoop(w, q(x, 14, 29 * g), s, d, 13 * k, 8, 12 * k, 6 * k, (W.BLUE,))
    w.part = "cab"
    w.plate(q(66, 52), f, d, (56 * k, 34 * k, 44 * k), hue)
    w.plate(q(60, 86), f, d, (50 * k, 34 * k, 22 * k), W.BLUE)
    w.plate(q(60, 103), d, s, (44 * k, 8 * k, 58 * k), hue)
    for g in (-1, 1):
        w.plate(q(85, 40, 20 * g), f, d, (11 * k, 6 * k, 11 * k), C if hue != C else W.BLUE)
    w.part = "bed_"
    w.plate(q(-22, 34), d, f, (62 * k, 9 * k, 128 * k), hue)
    for g in (-1, 1):
        for m in range(3):
            w.plate(q(-66 + 43 * m, 56, 32 * g), s, f, (30 * k, 6 * k, 40 * k), hue if m % 2 else load)
    w.part = "load"
    for m in range(9):
        w.plate(q(-64 + 21 * (m % 5), 66 + 26 * (m // 5) + 4 * (m % 2), 12 * (-1) ** m), d, W.unit(f + s * 0.4 * math.sin(m)), (26 * k, 20 * k, 24 * k), (load, W.BLUE, hue)[m % 3])


def traffic(w):
    for t, z, hue, load, k, back in ((0.16, 36, C, B, 1.15, False), (0.92, -34, B, A, 1.0, True), (-0.62, 34, A, C, 1.0, False), (1.9, 36, C, W.BLUE, 1.1, False), (2.75, -34, A, B, 1.1, True), (3.6, 36, B, C, 1.0, False), (4.6, -34, C, A, 1.15, True)):
        lorry(w, t, z, hue, load, k, back)
    for k in range(11):                                           # eleven
        c, d, f, s = at_(-0.12 - 0.035 * (k // 2) - 0.02 * math.sin(3 * k), -34 + 34 * (k % 2) + 8 * math.sin(2 * k), 9)
        hue = (W.BLUE, C, B)[k % 3]
        w.part = "goat"
        for m in range(2):
            hoop(w, c + d * 24 + f * (-7 + 14 * m), f, d, 10, 6, 14, 4, (hue,))
        for x in (-10, 10):
            for g in (-1, 1):
                w.plate(c + f * x + s * 6 * g + d * 7, f, d, (5, 5, 14), hue)
        w.plate(c + d * 40 + f * 22, W.unit(f - d * 0.4), d, (10, 15, 12), hue)
        for g in (-1, 1):
            w.plate(c + d * 53 + f * 17 + s * 5 * g, s, W.unit(d - f * 0.5), (4, 4, 15), W.BLUE if hue != W.BLUE else C)
    c, d, f, s = at_(-0.36, 40, 9)                                # he would rather not
    w.part = "cab"
    w.plate(c + d * 24, d, f, (48, 20, 104), B)
    w.plate(c + d * 44 - f * 6, d, f, (42, 17, 54), A)
    w.part = "wheel"
    for x in (-32, 32):
        for g in (-1, 1):
            hoop(w, c + f * x + s * 25 * g + d * 11, s, d, 11, 7, 8, 5, (W.BLUE,))
    person(w, c - s * 58 + f * 14, d, f, C, W.BLUE, (0.6, 0.6), 0.9)


def shops(w):
    n = 0
    for m in range(16):
        for g in (-1, 1):
            t = math.tau * (m + (0.5 if g > 0 else 0.2)) / 16
            c, d, f, s = at_(t, 158 * g)
            if m % 4 == 3:                                        # rolled up, for tomorrow
                w.part = "roll"
                for i in range(6):
                    row, col = (0, i) if i < 3 else (1, i - 3) if i < 5 else (2, 0)
                    p = c + d * (15 + 25 * row) + f * (30 * (col - 1) + 15 * row)
                    hoop(w, p, s, d, 13, 7, 94, 6, (HUES[(m + i) % 6][0], HUES[(m + i) % 6][1]))
                continue
            if m % 4 == 1:                                        # and hung up on a rack
                w.part = "rack"
                for e in (-1, 1):
                    w.plate(c + f * 62 * e + d * 52, f, d, (9, 9, 104), W.BLUE)
                w.plate(c + d * 106, d, f, (9, 9, 140), W.BLUE)
                w.part = "hung"
                for i in range(6):
                    for j in range(5):
                        w.plate(c - s * g * 9 + f * 19 * (i - 2.5) + d * (22 + 18 * j), s, d, (18, 5, 17), HUES[(m + g) % 6][knot(m + 2, i, j, 6, 5)])
                continue
            w.part = "wall"
            for i in range(5):
                w.plate(c - s * 12 * g + f * 34 * (i - 2) + d * 15, s, f, (30, 14, 32), W.BLUE if i % 2 else C)
            for i in range(3):
                n += 1
                person(w, c - s * 12 * g + f * 40 * (i - 1) + d * 14, d, -s * g, (A, B, C)[n % 3], (W.BLUE, C, B)[n % 3], ((1.2, 1.2), (0.6, 2.3), (1.4, 0.6))[n % 3], 0.8)
            if m % 4 == 0:
                w.part = "teapot"
                p = c - s * 52 * g + f * 10
                w.plate(p + d * 10, d, f, (36, 5, 36), C)
                hoop(w, p + d * 21, d, f, 8, 6, 15, 5, (B,))
                for i in range(3):
                    w.plate(p + d * 16 + (f * math.cos(2.1 * i) + s * math.sin(2.1 * i)) * 14, d, f, (5, 6, 5), W.BLUE)


def country(w):
    def clear(d, x, z):
        return abs(d @ S) < 0.40

    def put(k, d, x, z):
        if k % 4 == 3:
            w.part = "tree"
            c = d * rise(d)
            f = turned(d, F)
            w.plate(c + d * 20, f, d, (9, 9, 40), W.BLUE)
            for m in range(5):
                hoop(w, c + d * (46 + 19 * m), d, f, (11, 14, 13, 10, 5)[m], 6, 19, 7, (A,), tilt=0.1)
            return
        home(w, d, turned(d, S * (1 if d @ S > 0 else -1)), (C, W.BLUE, C)[k % 3], (W.BLUE, B, B)[k % 3], 1.1, 1 + k % 2, A)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        if abs(d @ S) < 0.20:
            return ("road", W.BLUE if (i + h) % 3 else B, False, 0)
        return ("land", (A if d @ S > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(4 * q) * math.sin(5 * lat) > -0.1 else (C, 0))


def build(w):
    traffic(w)
    carpets(w)
    shops(w)
    country(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    traffic(w)
    carpets(w)
    shops(w)
    country(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="button")
    land.first(w, "wheel", "load", "cab", "bed_", "goat", "hat", "arm", "man", "teapot", "tassel", "carpet", "hung", "rack", "roll", "wall", "tree", "window", "house", "roof", "road", "land", "core", "core")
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
    "whole": look(-S * 760 + F * 420 + UP * 980, UP * 240, 104, UP),
    "along": look(at_(0.60, 6, 130)[0], at_(0.10, 0, 30)[0], 104, at_(0.4, 0)[1]),
    "over": look(at_(-0.60, -10, 210)[0], at_(-0.12, 0, 0)[0], 104, at_(-0.4, 0)[1]),
    "tea": look(at_(0.20, -60, 70)[0], at_(-0.10, 150, 40)[0], 104, at_(0.1, 0)[1]),
    "low": look(at_(1.52, -10, 70)[0], at_(1.92, 30, 50)[0], 108, at_(1.7, 0)[1]),
    "far": look(F * 940 + S * 420 + UP * 640, UP * 120, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Middleoftheroad", "cytoplasm": ("Meadow", "even"), "sky": "Holdeverything"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pineapple", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Micromys", "Time", 4), ("Gallus", "Mass", 4), ("WeaverBird", "Charge", 4), ("Musca", "Space", 4), ("Meleagris", "Mass", 4))]
HIVES = []
