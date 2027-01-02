"""A mill where rainbows are washed, rolled flat and hung over rails to dry.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hangthemupbycolour"
SEED = 4582
NAME = "The Violet Always Comes Out Last"
DESCRIPTION = "They arrive in a heap, all wet, from wherever it has been raining. First they go through the mangle, which has rollers as big as buses, and then seven people take one stripe each and walk backwards with it, and then it is hung up over the high rails, right across the shed, until it has stopped dripping. Then it is folded and it goes back. Fly between the stripes from the red end to the violet end."
ORIGIN = {
    "maker": "seven people who each have their own stripe",
    "today": "a mangle with rollers as big as buses",
    "needs": "somewhere for the drips to go",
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
    return table(d, 474, 0.95)


SW, SL = 196, 392                                                 # the shed: half as wide, half as long
RAILS = [-190 + 74 * i for i in range(8)]
STRIPE = (C, C, W.BLUE, A, A, B, B)                               # as near as they have got


def line(i):
    """stripe number i, across the shed"""
    return -153 + 51 * i


def shed(w):
    w.part = "post"
    for x in (-352, -176, 0, 176, 352):
        for e in (-1, 1):
            for h in range(6):
                w.plate(G(x, 24 + 47 * h, SW * e), F, UP, (17, 17, 46), B if h % 2 else W.BLUE)
        for k in range(8):                                        # the frame of a roof, and it lets the sun in
            a0, a1 = math.pi * k / 8, math.pi * (k + 1) / 8
            p = G(x, 296 + 108 * math.sin(a0), SW * math.cos(a0))
            q = G(x, 296 + 108 * math.sin(a1), SW * math.cos(a1))
            v = W.unit(q - p)
            w.plate((p + q) / 2, F, v, (18, 15, np.linalg.norm(q - p) * 1.0), B if k % 2 else W.BLUE)
    w.part = "roof"
    for i in range(13):
        for k in (0, 1, 3, 4, 6, 7):
            a = math.pi * (k + 0.5) / 8
            n = W.unit(UP * math.sin(a) / 108 + S * math.cos(a) / SW)
            if (i + k) % 4 == 0:
                continue
            w.plate(G(-360 + 60 * i, 306 + 108 * math.sin(a), (SW + 9) * math.cos(a)), n, F, (56 if k in (1, 6) else 44, 6, 56), W.BLUE if (i + k) % 2 else B)
    w.part = "floor"
    for i in range(16):
        for j in range(8):
            if j in (3, 4) and i % 5 == 2:
                continue
            x, z = -375 + 50 * i, -171 + 49 * j
            if math.hypot(x, z) < 425:
                w.plate(G(x, 5, z), UP, F, (47, 7, 48), W.BLUE if (i + j) % 2 else A)


def hung(w):
    w.part = "bar"
    for x in RAILS:
        for j in range(8):
            w.plate(G(x, 283, -SW + 24 + 49 * j), UP, S, (9, 9, 48), C)
    w.part = "stripe"
    for i, hue in enumerate(STRIPE):
        z = line(i)
        P_ = []
        for a, b in zip(RAILS[:-1], RAILS[1:]):
            deep = 118 + 22 * math.sin(2 * i + a / 40)
            for k in range(9):                                    # over one, and down, and up again
                t = k / 8
                P_.append((a + 11 + (b - a - 22) * t, 299 - deep * (1 - (2 * t - 1) ** 4)))
        P_.append((RAILS[-1] + 10, 299))
        for k in range(26):                                       # and out at the end, still coming
            t = (k + 1) / 26
            P_.append((RAILS[-1] + 10 + 30 * math.sin(math.pi * t * 0.5) + 20 * t, 299 - 262 * t))
        for (xa, ya), (xb, yb) in zip(P_[:-1], P_[1:]):
            p, q = G(xa, ya, z), G(xb, yb, z)
            v = W.unit(q - p)
            L = np.linalg.norm(q - p)
            w.plate((p + q) / 2, np.cross(S, v), v, (46, 5, L * 1.01), hue)
    w.part = "drip"
    for i in range(80):
        k = int((i * 0.618 % 1) * 7)
        x = RAILS[0] + (RAILS[-1] - RAILS[0]) * ((i * 0.754877) % 1)
        w.plate(G(x, 26 + 128 * ((i * 0.569) % 1), line(k) + 13 * math.sin(i)), F, UP, (6, 6, 13), STRIPE[k])


def mangle(w):
    for y, x in ((46, 312), (112, 326)):
        w.part = "roller"
        for j in range(9):
            hoop(w, G(x, y, -172 + 43 * j), S, UP, 32, 10, 41, 8, (A, W.BLUE) if j % 2 else (A,), off=0.5 * (j % 2))
    w.part = "frame"
    for e in (-1, 1):
        for h in range(4):
            w.plate(G(320, 24 + 42 * h, 204 * e), S, UP, (52, 15, 41), C)
        hoop(w, G(322, 112, 226 * e), S, UP, 58, 16, 13, 13, (C, B))
        for k in range(3):
            a = math.pi * k / 3
            o = UP * math.cos(a) + F * math.sin(a)
            w.plate(G(322, 112, 226 * e), S, o, (9, 9, 100), W.BLUE)
        w.part = "crew"
        person(w, G(322, 9, 262 * e), UP, -S * e, B, C, (2.2, 2.2), 1.15)
        w.part = "frame"
    w.part = "heap"                                               # just as it came
    for i in range(44):
        q, r = 2.39996 * i, 12.6 * math.sqrt(i)
        y = 16 + 58 * (1 - r / 86)
        d = W.unit(UP + F * 0.35 * math.sin(3 * i) + S * 0.35 * math.cos(5 * i))
        w.plate(G(404 + 0.55 * r * math.cos(q), y, 1.9 * r * math.sin(q)), d, turned(d, F * math.cos(i) + S), (21, 6, 27), STRIPE[i % 7])
    w.part = "crew"                                               # one each, and walk backwards
    for i, hue in enumerate(STRIPE):
        x = -262 - 16 * (i % 3)
        w.part = "crew"
        person(w, G(x, 9, line(i)), UP, F, B if hue in (C, W.BLUE) else C, hue, (1.7, 1.7), 0.92)
        w.part = "stripe"
        p, q = G(x + 24, 62, line(i)), G(RAILS[0], 299, line(i))
        for k in range(6):
            a = p + (q - p) * k / 6 - UP * 40 * math.sin(math.pi * k / 6)
            b = p + (q - p) * (k + 1) / 6 - UP * 40 * math.sin(math.pi * (k + 1) / 6)
            v = W.unit(b - a)
            w.plate((a + b) / 2, np.cross(S, v), v, (46, 5, np.linalg.norm(b - a) * 1.01), hue)


def weather(w):
    """and some that have been put back"""
    w.part = "bow"
    for ax, r0, lo, hi in ((W.unit(F * 0.9 + UP * 0.1 + S * 0.55), 0.62, 0.45, 2.7), (W.unit(F * 0.35 - S), 0.7, 3.5, 5.9)):
        a = W.unit(np.cross(ax, UP))
        b = np.cross(a, ax)
        for i, hue in enumerate(STRIPE):
            r = 640 + 27 * i
            m = 40
            for j in range(m):
                q = lo + (hi - lo) * (j + 0.5) / m
                o = a * math.cos(q) + b * math.sin(q)
                w.plate(o * r, ax, np.cross(ax, o), (25, 7, r * (hi - lo) / m * 0.99), hue)

    def clear(d, x, z):
        return d @ UP > 0.6

    def put(k, d, x, z):
        f = turned(d, UP)
        if k % 3 == 0:
            home(w, d, f, (B, C)[k % 2], (C, A)[k % 2], 1.1, 1 + k % 2, A)
            return
        c = d * rise(d)
        w.part = "tree"
        w.plate(c + d * 20, f, d, (12, 12, 38), W.BLUE)
        for h in range(3):
            hoop(w, c + d * (50 + 22 * h), d, f, (24, 31, 16)[h], (6, 7, 5)[h], 25, 8, (A, B, W.BLUE)[: 2 + (h == 1)], tilt=(-0.5, 0.2, 1.0)[h])
    spread(w, 100, clear, put)

    def paint(d, i, h):
        return ("wet", W.BLUE if (i + 2 * h) % 3 else (A, B)[(i + h) % 2], (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C, W.BLUE, A, B)[int((lat + 1.6) * 5) % 4], 0) if int((lat + 1.6) * 5) % 4 != 1 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    mangle(w)
    hung(w)
    shed(w)
    weather(w)
    core(w)
    air.fill(w, "button", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "crew", "drip", "heap", "stripe", "roller", "frame", "bar", "post", "roof", "bow", "floor", "tree", "window", "house", "wet", "core", "core")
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
    "whole": look(F * 520 - S * 700 + UP * 900, UP * 640, 104, UP),
    "hung": look(G(-204, 71, -46), G(200, 200, -14), 108, UP),
    "across": look(G(-116, 96, -178), G(-116, 210, 120), 106, UP),
    "mangle": look(G(440, 170, -120), G(300, 100, 40), 104, UP),
    "up": look(G(-79, 40, -128), G(-60, 380, 60), 108, F),
    "far": look(-F * 640 + S * 700 + UP * 760, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Drizzle", "cytoplasm": ("Drop", "streams"), "sky": "Allofithis"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonwing", "Space", 4), ("Merops", "Charge", 4), ("Yi", "Mass", 4), ("Colugo", "Time", 4), ("Tipula", "Time", 4))]
HIVES = []
