"""A wooden track down a hill through a wood, and a wooden ball that plays a tune on it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "rolldownthehill"
SEED = 4567
NAME = "It Is Bach If You Let It Go Gently"
DESCRIPTION = "Four hundred and thirteen wooden steps down a hillside, each one cut to a different length so that it is a different note, and one wooden ball that is let go at the top and plays the whole tune by falling off one on to the next. Fly down behind the ball."
ORIGIN = {
    "maker": "a carpenter, a composer, and a telephone company",
    "today": "four hundred bits of wood, no two the same length",
    "needs": "one good ball, and nobody to cough",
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


def lift(a):
    return 250 * (1 - smooth(0.05, 1.35, a))


def rise(d):
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 8 + lift(a) + 9 * math.sin(7 * (d @ X)) * math.cos(8 * (d @ Z)) * smooth(0.5, 1.0, a)


TURNS = 4.1


def track(t, up=0.0, side=0.0):
    """t is nought at the top and one at the bottom"""
    a = 0.20 + 1.72 * t
    q = math.tau * TURNS * t ** 0.86
    d = UP * math.cos(a) + (F * math.cos(q) + S * math.sin(q)) * math.sin(a)
    a2, q2 = a + 1.72 * 0.001, math.tau * TURNS * (t + 0.001) ** 0.86
    e = UP * math.cos(a2) + (F * math.cos(q2) + S * math.sin(q2)) * math.sin(a2)
    v = W.unit(e * (R + lift(a2)) - d * (R + lift(a)))
    s = W.unit(np.cross(d, v))
    n = np.cross(v, s)
    return d * (R + 62 + lift(a) + 16 * (1 - t)) + n * up + s * side, n, v, s


TUNE = (0, 4, 7, 12, 7, 4, 5, 9, 12, 17, 12, 9, 7, 11, 14, 19, 14, 11, 4, 7, 12, 16, 12, 7)


def steps():
    """evenly along the track, which is not evenly in t"""
    ts, L, last = [], 0.0, None
    for i in range(6001):
        t = i / 6000
        p = track(t)[0]
        if last is not None:
            L += np.linalg.norm(p - last)
        last = p
        if L >= 15.6 * len(ts):
            ts.append(t)
    return ts


def tune(w):
    T = steps()
    for i, t in enumerate(T):
        note = TUNE[(i // 2) % 24]
        c, n, v, s = track(t)
        w.part = "key"                                            # the short ones are the high ones
        w.plate(c, W.unit(n + v * 0.16), s, (13.4, 6, 74 - 2.3 * note), (C, C, A)[i % 3] if i % 24 else B)
        w.part = "post"
        if i % 6 == 0:
            for e in (-1, 1):
                q = c + s * 23 * e - n * 9
                g = W.unit(q) * rise(W.unit(q))
                stick(w, q, g + s * 9 * e, 7, 7, W.BLUE)
        if i % 3 == 0:
            for e in (-1, 1):
                w.part = "beam"
                w.plate(c + s * 14 * e - n * 9, n, v, (6, 7, 44), W.BLUE)
    w.part = "ball"
    c, n, v, s = track(T[int(len(T) * 0.27)])
    o = c + n * 34
    for j in range(7):
        q = -1.2 + 2.4 * j / 6
        hoop(w, o + n * 28 * math.sin(q), n, v, 28 * max(0.3, math.cos(q)), max(5, int(11 * math.cos(q))), 11, 7, (B, B, W.BLUE), tilt=math.tan(q) * 0.8)
    w.part = "note"                                               # the ones that it has just played
    for i in range(34):
        k = int(len(T) * 0.27) - 3 - i
        c, n, v, s = track(T[k])
        q = c + n * (32 + 5.5 * i + 1.6 * TUNE[(k // 2) % 24]) + s * 14 * math.sin(i)
        w.plate(q, v, W.unit(s + n * 0.4), (10, 7, 14), (A, C, B)[i % 3])
        w.plate(q + s * 7 + n * 15, v, n, (4, 4, 28), (A, C, B)[i % 3])


def people(w):
    w.part = "man"
    T = steps()
    for i in range(26):
        t = T[int(len(T) * (0.03 + 0.95 * i / 26))]
        e = 1 if i % 2 else -1
        d = W.unit(track(t, 0, 76 * e)[0])
        person(w, d * (rise(d) + 2), d, turned(d, track(t)[0] - d * 500), (B, A, C)[i % 3], (A, C, W.BLUE)[i % 3], (2.4, 2.4) if i % 5 == 0 else (0.4, 0.4), 0.82 if i % 3 else 0.52)
    d = UP                                                        # do not push it. Just let go
    person(w, G(-6, 0, 0) * 0 + UP * (rise(UP) + 2), UP, F, B, C, (1.5, 1.5), 1.1)


def wood(w):
    T = steps()
    near = np.array([W.unit(track(t)[0]) for t in T[::5]])

    def clear(d, x, z):
        return (near @ d).max() > math.cos(0.105) or d @ UP > 0.985

    def put(k, d, x, z):
        f = turned(d, F if abs(d @ F) < 0.9 else S)
        c = d * rise(d)
        g = 0.85 + 0.5 * ((k * 0.37) % 1)
        hue = (B, A, B, C)[k % 4]
        w.part = "trunk"
        w.plate(c + d * 20 * g, f, d, (10 * g, 10 * g, 38 * g), W.BLUE)
        w.part = "tree"
        if k % 4 == 3:
            for h in range(3):
                hoop(w, c + d * (54 + 24 * h) * g, d, f, (23, 30, 17)[h] * g, (6, 7, 5)[h], 25 * g, 7, (hue, W.BLUE), tilt=(-0.4, 0.2, 0.9)[h])
        else:
            for h in range(4):
                hoop(w, c + d * (44 + 25 * h) * g, d, f, (27, 21, 14, 7)[h] * g, (7, 6, 5, 4)[h], 26 * g, 7, (hue, hue, W.BLUE) if h == 1 else (hue,), tilt=0.75)
    spread(w, 380, clear, put)

    def paint(d, i, h):
        return ("floor", (C if d @ F > 0.2 else A if d @ F > -0.4 else B) if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(((q / math.tau * 4 + lat * 1.3) % 1) - 0.5) < 0.09 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tune(w)
    people(w)
    wood(w)
    core(w)
    land.first(w, "hat", "man", "ball", "note", "key", "post", "beam", "trunk", "tree", "floor", "core", "core")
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
    "whole": look(F * 520 + S * 520 + UP * 960, UP * 420, 104, UP),
    "behind": look(track(0.17, 92)[0], track(0.235, 36)[0], 104, track(0.2)[1]),
    "top": look(track(0.02, 120, 60)[0], track(0.12, 0)[0], 106, UP),
    "low": look(track(0.54, 87, 37)[0], track(0.6, 10)[0], 106, track(0.57)[1]),
    "above": look(UP * 1080 + F * 60, UP * 500, 104, F),
    "far": look(-F * 760 + S * 420 + UP * 560, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Cupfinal", "cytoplasm": ("Latenightjazz", "streams"), "sky": "Itwasntverysteep"}
FLORA = [
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Mass", 4), ("Llama", "Charge", 2), ("Cacatua", "Space", 4), ("Carnotaurus", "Time", 2), ("Toucan", "Time", 4))]
HIVES = []
