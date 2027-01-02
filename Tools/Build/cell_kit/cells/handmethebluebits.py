"""The floor of a rich man's dining room, being made out of a million little squares of stone.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "handmethebluebits"
SEED = 4451
NAME = "He Has Put One In Wrong on Purpose"
DESCRIPTION = "The rich man wanted a floor with the whole sea on it, so that people could look at it while they waited for dinner. Six men have been on their knees here since the spring with buckets of little stone squares, and they have done the octopus, and the lobster that the octopus has got hold of, and nearly all of the fish. There is a corner still to do, where you can see the lines scratched in the plaster. One square is the wrong colour, and one of them knows which. In two thousand years somebody will find it under a field."
ORIGIN = {
    "maker": "six men with sore knees",
    "today": "a million small squares, sorted by colour",
    "needs": "a rich man who likes seafood",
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
    return table(d, 470, 1.0)


NX, NZ, PX = 42, 30, 13.6


def drawn():
    """the whole sea. 0 water, 1 the octopus, 2 the lobster, 3 and 4 fish, 5 a border, 6 an eye"""
    g = [[0] * NZ for _ in range(NX)]

    def dot(x, z, r, v):
        for i in range(NX):
            for k in range(NZ):
                if math.hypot(i - x, k - z) <= r:
                    g[i][k] = v
    for a in range(8):                                            # arms
        side = 1 if a % 2 else -1
        q = (0.35 + 0.42 * (a // 2)) * side
        for m in range(26):
            t = m / 25
            r = 3.0 + 9.6 * t
            b = q + side * 0.55 * math.sin(4.6 * t + a) * t
            dot(20 + r * math.cos(b) * 1.15, 14.5 + r * math.sin(b), 1.15 - 0.55 * t, 1)
    dot(16.0, 14.5, 4.2, 1)
    dot(13.6, 14.5, 3.9, 1)
    for e in (-1, 1):
        dot(18.4, 14.5 + 2 * e, 0.9, 6)
    for m in range(9):                                            # and he has got the lobster
        dot(29.5 + 0.55 * m, 14.5 + 0.25 * m, 1.5 - 0.09 * m, 2)
    for e in (-1, 1):
        for m in range(5):
            dot(28.6 - 0.8 * m, 14.4 + e * (1.6 + 0.5 * m), 0.75 if m < 4 else 1.2, 2)
    for x, z, s, v in ((6, 5, 1, 3), (7, 24, 1, 4), (17, 3.8, -1, 4), (29, 4.2, 1, 3), (36, 9, -1, 4), (36.5, 20, 1, 3), (27, 25.4, -1, 4), (16, 25.6, 1, 3)):
        for m in range(7):
            dot(x + s * (m - 3) * 0.75, z, max(0.3, 1.7 * math.sin(math.pi * (m + 1) / 8)), v)
        for e in (-1, 0, 1):
            dot(x - s * 3.4, z + e * 1.0, 0.6, v)
        dot(x + s * 1.7, z - 0.4, 0.4, 6)
    for i in range(NX):
        for k in range(NZ):
            if min(i, k, NX - 1 - i, NZ - 1 - k) < 1:
                g[i][k] = 5
            elif min(i, k, NX - 1 - i, NZ - 1 - k) == 1:
                g[i][k] = 7 if (i + k) % 4 < 2 else 5
    return g


def todo(i, k):
    return i > 33 and k > 20 + (i * 7 % 3) and i - 34 + k - 21 > 2


def picture(w):
    g = drawn()
    hues = {0: A, 1: C, 2: B, 3: B, 4: W.BLUE, 5: B, 6: B, 7: W.BLUE}
    for i in range(NX):
        for k in range(NZ):
            x, z = PX * (i - (NX - 1) / 2), PX * (k - (NZ - 1) / 2)
            if todo(i, k):
                continue
            v = g[i][k]
            hue = hues[v]
            if v == 0 and (i * 5 + k * 3) % 11 == 0:
                hue = W.BLUE
            w.part = "wrong" if (i, k) == (9, 19) else "square"
            if (i, k) == (9, 19):
                hue = C
            w.plate(G(x, 1 + (3 if v in (1, 2) else 0), z), UP, F, (PX * 0.9, 6, PX * 0.9), hue)
    w.part = "scratch"                                            # how it will go, once they get to it
    for m in range(7):
        a = 0.6 + 0.3 * m
        w.plate(G(222 + 26 * math.cos(a), 4, 134 + 26 * math.sin(a)), UP, -F * math.sin(a) + S * math.cos(a), (4, 3, 9), C)
    w.part = "plaster"
    for i in range(3):
        for k in range(3):
            w.plate(G(196 + 36 * i, -5, 118 + 34 * k), UP, F, (32, 5, 34), W.BLUE)


def men(w):
    n = 0
    for x, z, a in ((176, 142, 0.5), (212, 82, 1.2), (252, 70, 1.4), (150, 178, 0.1), (-60, 60, 2.2), (-150, -110, 4.0)):
        n += 1
        f = F * math.cos(a) + S * math.sin(a)
        person(w, G(x, -24, z), W.unit(UP + f * 0.35), f, (A, W.BLUE, B)[n % 3], C, (1.4, 1.1), 0.86)
        s = np.cross(UP, f)
        w.part = "bucket"
        for e in range(2):
            p = G(x, 0, z) + s * (44 + 27 * e) - f * 6 * e
            hoop(w, p + UP * 12, UP, F, 10, 7, 20, 4, (B,))
            for m in range(3):
                q = 2.1 * m
                w.plate(p + UP * 25 + F * 4 * math.cos(q) + S * 4 * math.sin(q), UP, W.unit(F * math.cos(q) + S), (7, 5, 7), (A, C, W.BLUE)[(n + e) % 3])
    person(w, G(-316, 1, 60), UP, F, C, W.BLUE, (0.4, 2.0), 1.05)       # is that my lobster
    person(w, G(-322, 1, 104), UP, F, B, C, (0.4, 0.4), 0.9)
    w.part = "tray"
    for k in range(12):                                           # the blue bits are in here somewhere
        x, z = -316 + 48 * k, -256
        w.plate(G(x, 14, z), UP, F, (38, 6, 42), B)
        for m in range(5):
            w.plate(G(x - 14 + 7 * m, 21 + 3 * (m % 2), z + 9 * math.sin(2 * m + k)), UP, W.unit(F + S * math.sin(3 * m + k)), (10, 7, 9), (A, C, W.BLUE, A, C, B)[k % 6])


def house_(w):
    n = 0
    for x0, z0, x1, z1, m in ((-372, -296, 372, -296, 9), (-372, 296, 372, 296, 9), (-372, -296, -372, 296, 7), (372, -296, 372, 296, 7)):
        a, b = G(x0, 0, z0), G(x1, 0, z1)
        t = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        v = np.cross(UP, t)
        v = v if v @ (a - G(0, 0, 0)) > 0 else -v
        for k in range(m):
            p = a + t * L * k / (m - 1)
            if k in (0,) and x0 == x1 or k == m - 1 and x0 == x1:
                continue
            w.part = "column"
            for h in range(4):
                hoop(w, p + UP * (24 + 46 * h), UP, F, 15 - h, 8, 45, 7, (C,) if h == 0 else (W.BLUE,))
            w.plate(p + UP * 196, UP, t, (36, 13, 36), C)
            if k < m - 1:
                w.part = "beam"
                w.plate(p + t * L / (m - 1) / 2 + UP * 212, UP, t, (26, 17, L / (m - 1) * 0.94), B)
                w.part = "tile"
                for r in range(2):
                    w.plate(p + t * L / (m - 1) / 2 + v * (24 + 42 * r) + UP * (238 + 19 * r), W.unit(UP - v * 0.45), t, (44, 7, L / (m - 1) * 0.95), C if (k + r) % 2 else B)
        for k in range(m - 1):                                    # painted walls behind
            n += 1
            p = a + t * L * (k + 0.5) / (m - 1) + v * 72
            if math.hypot(float(p @ F), float(p @ S)) > 462:
                continue
            w.part = "wall"
            for h in range(3):
                w.plate(p + UP * (34 + 66 * h), v, t, (63, 8, L / (m - 1) * 0.94), (B, C, C)[h] if h else B)
            w.plate(p - v * 7 + UP * 118, v, t, (38, 4, 40), W.BLUE)


def floor_(w):
    w.part = "floor"
    for i in range(20):
        for k in range(20):
            x, z = 46 * (i - 9.5), 46 * (k - 9.5)
            if math.hypot(x, z) > 446 or (abs(x) < 306 and abs(z) < 222):
                continue
            w.plate(G(x, -4, z), UP, F, (43, 7, 43), W.BLUE if (i + k) % 2 else A)


def farm(w):
    def clear(d, x, z):
        return d @ UP > 0.40

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        if k % 4 == 0:
            home(w, d, f, W.BLUE, C, 1.15, 1, B)
            return
        w.part = "olive"
        for e in (-1, 1):
            p = c + s * 30 * e + f * 12 * e
            stick(w, p, p + d * 32, 9, 9, B)
            for m in range(5):
                q = math.tau * m / 5
                w.plate(p + d * 50 + (f * math.cos(q) + s * math.sin(q)) * 16, W.unit(d * 0.4 + f * math.cos(q) + s * math.sin(q)), d, (22, 9, 30), A)
    spread(w, 122, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.42:
            return ("land", W.BLUE, False, 0)
        return ("land", B if d @ S > 0 else C, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    men(w)
    picture(w)
    house_(w)
    floor_(w)
    farm(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    men(w)
    picture(w)
    house_(w)
    floor_(w)
    farm(w)
    core(w)
    air.fill(w, "button", "steps", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="bucket")
    land.first(w, "wrong", "hat", "arm", "man", "bucket", "tray", "scratch", "square", "plaster", "column", "beam", "tile", "wall", "floor", "olive", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 460 + S * 660 + UP * 1090, UP * 560, 104, UP),
    "above": look(G(-20, 390, 40), G(0, 0, 0), 108, F),
    "men": look(G(90, 120, 90), G(230, 10, 130), 104, UP),
    "along": look(G(-280, 110, 0), G(120, 10, 10), 108, UP),
    "columns": look(G(330, 160, -250), G(-60, 60, -100), 108, UP),
    "far": look(-F * 900 + S * 360 + UP * 760, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Zellige", "cytoplasm": ("Dig", "clumps"), "sky": "Aboutthemenu"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Time", 4), ("Manis", "Mass", 4), ("Scallop", "Space", 4), ("MantisShrimp", "Charge", 4), ("Porpita", "Mass", 4))]
HIVES = []
