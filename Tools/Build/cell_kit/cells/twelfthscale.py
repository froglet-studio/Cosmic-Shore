"""A hall with a small sea in it, a very small lighthouse, and engineers in waders.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "twelfthscale"
SEED = 4554
NAME = "That Would Have Been the Real One"
DESCRIPTION = "A laboratory shed as big as an airship's with a harbour built in the floor, all of it small, sixty paddles along one wall making a storm, and a man in waders standing over the lighthouse up to his knees in the worst sea for a hundred years. Fly in with the waves."
ORIGIN = {
    "maker": "engineers, who would rather find out here",
    "today": "sixty paddles and a good drain",
    "needs": "dry socks",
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
    return table(d, 540, 0.95) + (0 if d @ UP > 0.6 else 14 * math.sin(6 * (d @ X) + 2) * math.cos(6 * (d @ Z)))


def swell(x, z):
    """they come in from the paddles, and get steeper, and bend round the rock"""
    k = math.hypot(x - 150, z + 20)
    calm = 0.25 if x > 210 and z > 40 else 1.0
    p = x / 27 + 0.35 * math.sin(z / 95)
    return calm * (9 + 11 * smooth(-420, 120, x)) * (math.sin(p) + 0.3 * math.sin(2 * p + 0.6)) * (0.45 if k < 70 else 1.0)


def sea(w):
    w.part = "wave"
    for i in range(54):
        x = -404 + 14.4 * i
        for j in range(12):
            z = -176 + 32 * j
            if math.hypot(x - 150, z + 20) < 46 or wall(x, z) < 19:
                continue
            y = 40 + swell(x, z)
            g = (swell(x + 2, z) - swell(x - 2, z)) / 4
            crest_ = y > 54
            w.plate(G(x, y, z), W.unit(UP - F * g), S, (13.5 * math.hypot(1, g) * 0.97, 7, 30.5), A if not crest_ else W.BLUE)


def wall(x, z):
    """the harbour, which nobody has built yet"""
    pts = ((372, -90), (250, -70), (214, 10), (236, 84))
    best = 999.0
    for (a, b), (c, d) in zip(pts[:-1], pts[1:]):
        g = (c - a) ** 2 + (d - b) ** 2
        t = max(0.0, min(1.0, ((x - a) * (c - a) + (z - b) * (d - b)) / g))
        best = min(best, math.hypot(x - a - t * (c - a), z - b - t * (d - b)))
    return best


def harbour(w):
    w.part = "pier"
    pts = ((372, -90), (250, -70), (214, 10), (236, 84))
    for (a, b), (c, d) in zip(pts[:-1], pts[1:]):
        L = math.hypot(c - a, d - b)
        v = (F * (c - a) + S * (d - b)) / L
        m = int(L / 25)
        for i in range(m):
            q = G(a, 0, b) + v * L * (i + 0.5) / m
            w.plate(q + UP * 62, UP, v, (24, 10, L / m * 0.95), C)
            for e in (-1, 1):
                w.plate(q + UP * 40 + np.cross(UP, v) * 17 * e, W.unit(np.cross(UP, v) * e + UP * 0.35), v, (42, 9, L / m * 0.93), C if i % 3 else W.BLUE)
    w.part = "ship"
    for x, z, v, hue in ((302, 40, F, B), (330, 110, W.unit(F + S * 0.4), C), (-60, -110, W.unit(F * 0.9 + S * 0.3), B)):
        y = 44 + swell(x, z)
        for i in range(5):
            b = (7, 11, 12, 11, 5)[i]
            for e in (-1, 1):
                w.plate(G(x, y + 9, z) + v * 19 * (i - 2) + np.cross(UP, v) * b * e, W.unit(np.cross(UP, v) * e - UP * 0.2), v, (20, 6, 18), hue)
        w.plate(G(x, y + 26, z) - v * 14, UP, v, (17, 17, 22), W.BLUE)
        w.plate(G(x, y + 42, z) - v * 14, UP, v, (8, 14, 9), A)
    c = G(150, 30, -20)                                           # the smallest lighthouse in England, and the wettest
    w.part = "light"
    for h in range(7):
        hoop(w, c + UP * (28 + 17 * h), UP, F, 19 - 1.5 * h, 8, 16, 7, (C if h % 2 else W.BLUE,))
    hoop(w, c + UP * 146, UP, F, 9, 6, 15, 5, (A,))
    w.plate(c + UP * 159, UP, F, (20, 8, 20), C)
    w.part = "rock"
    for i in range(13):
        a = 2.4 * i
        r = 9 * math.sqrt(i) + 5
        w.plate(c + UP * (14 - r * 0.25) + F * r * math.cos(a) + S * r * math.sin(a), W.unit(UP + (F * math.cos(a) + S * math.sin(a)) * 0.6), S, (20, 17, 22), B if i % 3 else W.BLUE)
    w.part = "spray"
    for i in range(46):
        a = math.pi / 2 + math.pi * ((i * 0.618) % 1)
        r = 30 + 44 * ((i * 0.381) % 1)
        h = 40 + 104 * ((i * 0.27) % 1) * (1 - (r - 30) / 90)
        v = F * math.cos(a) + S * math.sin(a)
        w.plate(c + v * r + UP * h, W.unit(v + UP * 0.2), W.unit(UP - v * 0.5), (7, 5, 16), A if i % 3 else W.BLUE)


def paddles(w):
    w.part = "paddle"
    for i in range(24):                                           # each one does what the computer says
        z = -184 + 16 * i
        t = 0.32 * math.sin(i / 3.4)
        n = F * math.cos(t) + UP * math.sin(t)
        w.plate(G(-428 + 26 * math.sin(i / 3.4), 48, z), n, UP, (14.5, 7, 82), C if i % 2 else B)
        stick(w, G(-432 + 26 * math.sin(i / 3.4), 74, z), G(-496, 92, z), 5, 5, W.BLUE)
    w.plate(G(-500, 92, 0), F, S, (30, 15, 392), W.BLUE)
    w.part = "tank"
    for e in (-1, 1):
        for i in range(17):
            w.plate(G(-398 + 49 * i, 32, 200 * e), S, F, (58, 9, 46), B if i % 4 else W.BLUE)
    for i in range(8):
        w.plate(G(406, 32, -176 + 50 * i), F, S, (58, 9, 47), B)
    w.part = "stones"
    for i in range(70):                                           # so that nothing comes back
        w.plate(G(376 + 22 * math.sin(i), 34 + 12 * ((i * 0.618) % 1), -188 + 5.4 * i), W.unit(UP - F * math.cos(i)), W.unit(F + S * math.sin(i)), (14, 11, 16), (W.BLUE, C)[i % 2])


def people(w):
    w.part = "man"                                                # in waders
    for i, (x, z, k, a) in enumerate(((96, 56, 1.12, (0.4, 2.2)), (180, -106, 1.05, (1.5, 1.5)), (312, -30, 1.0, (0.6, 1.4)), (-190, 80, 1.08, (0.4, 0.4)))):
        to = W.unit(G(150, 0, -20) - G(x, 0, z))
        person(w, G(x, 14, z), UP, to, (B, C, B, C)[i], (C, A, A, C)[i], a, k * 1.5)
    w.part = "bridge"
    for i in range(18):                                           # and the ones with the clipboards
        w.plate(G(30, 178, -204 + 24 * i), UP, S, (38, 6, 22), W.BLUE)
        for e in (-1, 1):
            w.plate(G(30 + 20 * e, 196, -204 + 24 * i), F, S, (5, 5, 22), C)
    for e in (-1, 1):
        for g in (-1, 1):
            stick(w, G(30 + 18 * g, 6, 214 * e), G(30 + 18 * g, 176, 214 * e), 10, 10, W.BLUE)
    w.part = "man"
    for i in range(4):
        person(w, G(30, 182, -130 + 84 * i), UP, W.unit(F + S * 0.3 * math.sin(i)), (A, B, C)[i % 3], (C, W.BLUE)[i % 2], (1.4, 1.4), 0.75)
    w.part = "gauge"
    for i in range(12):
        x, z = -330 + 54 * i, -120 + 120 * ((i * 0.618) % 1) * 2
        if math.hypot(x - 150, z + 20) < 60 or wall(x, z) < 26:
            continue
        w.plate(G(x, 74, z), F, UP, (4, 4, 90), W.BLUE)
        w.plate(G(x, 122, z), F, UP, (13, 7, 13), A)


def shed(w):
    w.part = "arch"
    for i in range(10):
        x = -480 + 108 * i
        n = 13
        for k in range(n):
            a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
            p, q = G(x, 6 + 352 * math.sin(a0), 330 * math.cos(a0)), G(x, 6 + 352 * math.sin(a1), 330 * math.cos(a1))
            stick(w, p, q, 14, 14, B if i % 2 else W.BLUE, 0.95)
            if i < 9 and k:
                w.plate(p + F * 54, W.unit(p - G(x, 6, 0)), F, (8, 8, 90), W.BLUE)
            if i < 9 and 0 < k < n - 1 and (i + k) % 3 == 0:
                m = (p + q) / 2 + F * 54
                w.plate(m + W.unit(m - G(x + 54, 6, 0)) * 10, W.unit(m - G(x + 54, 6, 0)), F, (62, 6, 96), C if k % 2 else B)
    w.part = "lamp"
    for i in range(9):
        w.plate(G(-426 + 108 * i, 296, 0), UP, F, (22, 9, 60), A)


def country(w):
    def clear(d, x, z):
        return d @ UP > 0.55

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (C, W.BLUE, B)[k % 3], (B, C, C)[k % 3], 1.15, 1 + k % 2, A)
    spread(w, 110, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.64:
            return ("floor", W.BLUE if (i + h) % 3 else B, (i + h) % 4 == 0, 0)
        return ("fields", (C if d @ F > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(math.sin(7 * lat + 0.8 * math.sin(4 * q))) < 0.3 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    people(w)
    harbour(w)
    paddles(w)
    sea(w)
    shed(w)
    country(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="lamp")
    land.first(w, "hat", "man", "gauge", "light", "spray", "ship", "rock", "pier", "paddle", "bridge", "stones", "wave", "tank", "lamp", "arch", "window", "house", "roof", "floor", "fields", "core", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 1040, UP * 560, 104, UP),
    "in": look(G(-396, 86, 30), G(120, 70, -20), 104, UP),
    "light": look(G(300, 150, -120), G(130, 86, 0), 104, UP),
    "waders": look(G(10, 120, 130), G(150, 90, -30), 104, UP),
    "bridge": look(G(-20, 262, -60), G(180, 40, 10), 104, UP),
    "far": look(-F * 740 - S * 560 + UP * 940, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Drizzle", "cytoplasm": ("Puddle", "streams"), "sky": "Goingupslowly"}
FLORA = [
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "SeaHolly", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SlipperLobster", "Space", 4), ("SpinyLobster", "Charge", 4), ("Enhydra", "Mass", 4), ("SeaDragon", "Time", 4), ("Amblyrhynchus", "Mass", 4))]
HIVES = []
