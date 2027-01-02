"""A ditch between two oceans, and as soon as anybody digs a piece of it out the hill falls in again.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itfallsinagain"
SEED = 4266
NAME = "It Has Slid In Again"
DESCRIPTION = "A ditch between two oceans, and as soon as anybody digs a piece of it out the hill falls in again. They have got a hundred steam shovels, and each of them takes a bite the size of a cottage. There are trains on seven shelves one above another to carry it all off. On Tuesday night the whole side came down and buried four trains and the railway, so on Wednesday they started again from the top. The man in charge was asked what they were going to do now. He said, dig it out again."
ORIGIN = {
    "maker": "two oceans, and a hill in between",
    "today": "a hundred steam shovels",
    "needs": "somebody to say, dig it out again",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.26], [0.90, 0.10, 0.42])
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


def L(t, q, h=0.0):
    # round the world at t, and q of the way over to one side
    return ((UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)) * (R + h)


def along(t):
    return F * math.cos(t) - UP * math.sin(t)


SHELF = 0.088
STEP = 34.0


def bend(t):
    return 0.13 * math.sin(2 * t) + 0.05 * math.sin(5 * t + 1)


def side(d):
    t = math.atan2(d @ F, d @ UP)
    return math.asin(max(-1.0, min(1.0, d @ S))) - bend(t), t


def slide(x, t):
    """How much of the hill has come down here, 0 to 1."""
    g = (t - 0.62 + math.pi) % math.tau - math.pi
    return math.exp(-(g / 0.24) ** 2) if x > -0.10 else 0.0


def high(x, t):
    n = min(6, max(0, math.floor((abs(x) - 0.10) / SHELF) + 1))
    h = R - 4 + STEP * n
    if abs(x) > 0.10 + 6 * SHELF:
        h += 16 * (1 + math.sin(7 * x + 4 * t))
    k = slide(x, t)
    if k > 0.03 and x < 0.62:
        smooth = R + 20 + 185 * max(0.0, x + 0.10) / 0.72 + 9 * math.sin(17 * t + 11 * x)
        h = h * (1 - min(1.0, 2.2 * k)) + smooth * min(1.0, 2.2 * k)
    return h


def rise(d):
    return high(*side(d))


def way(t, q):
    d = W.unit(L(t, bend(t) + q))
    e = W.unit(L(t + 0.01, bend(t + 0.01) + q))
    return d, turned(d, e - d)


def shovel(w, t, q, k, hue, swing, up):
    d, f = way(t, q)
    c = d * (rise(d) + 4)
    g = W.unit(f * math.cos(swing) + np.cross(d, f) * math.sin(swing))
    s = np.cross(d, g)
    w.part = "bucket"
    tip = c + (g * (128 + 12 * up) + d * (58 + 46 * up)) * k
    for m in (-1, 1):
        w.plate(tip + s * m * 21 * k, s, d, (34 * k, 7 * k, 38 * k), C)
    w.plate(tip - g * 15 * k, g, d, (34 * k, 7 * k, 40 * k), C)
    w.plate(tip - d * 16 * k, d, g, (34 * k, 7 * k, 34 * k), C)
    if up > 0.4:
        w.plate(tip + d * 13 * k, W.unit(d + g * 0.2), g, (28 * k, 22 * k, 26 * k), B)
    w.part = "shovel"
    a = c + (g * 34 + d * 46) * k
    b = c + (g * 112 + d * 140) * k
    for m in (-1, 1):
        stick(w, a + s * m * 9 * k, b + s * m * 4 * k, 9 * k, 9 * k, hue)
    stick(w, c + (g * 66 + d * 88) * k, tip - g * 20 * k, 11 * k, 11 * k, C)
    stick(w, b, tip + d * 18 * k, 4 * k, 4 * k, W.BLUE)
    w.plate(c + (d * 48 - g * 14) * k, d, g, (54 * k, 50 * k, 88 * k), hue)
    w.plate(c + (d * 79 - g * 14) * k, d, g, (62 * k, 8 * k, 98 * k), W.BLUE)
    for m in (-1, 1):
        w.plate(c + (d * 10 + s * m * 26) * k, d, g, (20 * k, 19 * k, 88 * k), W.BLUE)
    w.plate(c + (d * 104 - g * 40) * k, g, d, (15 * k, 15 * k, 42 * k), C)
    w.part = "smoke"
    for j in range(5):
        r = (20 + 7 * j) * k
        w.plate(c + (d * (142 + 27 * j) - g * (42 + 6 * j * j)) * k, W.unit(d + g * math.sin(2 * j)), W.unit(s + g * math.cos(3 * j)), (r, r * 0.6, r), W.BLUE)


def train(w, t, q, n, hue, lost=False):
    for i in range(n):
        d, f = way(t - i * 0.112, q)
        s = np.cross(d, f)
        c = d * (rise(d) + (4 if not lost else -6 - 5 * i))
        if lost:
            f = W.unit(f + d * 0.5 * math.sin(2 * i + 1) + s * 0.4 * math.cos(3 * i))
            d = W.unit(np.cross(f, s))
            s = np.cross(d, f)
        w.part = "train"
        if i == 0:
            w.plate(c + d * 30 + f * 4, d, f, (24, 25, 44), hue)
            w.plate(c + d * 36 - f * 20, f, d, (28, 15, 44), hue)
            w.plate(c + d * 53 + f * 18, f, d, (10, 10, 24), C)
        else:
            w.plate(c + d * 24, d, f, (30, 22, 44), hue)
            if i % 2:
                w.plate(c + d * 40, d, f, (23, 11, 34), B)
        w.part = "wheel"
        for x in (-14, 14):
            w.plate(c + d * 8 + f * x, s, f, (12, 31, 13), W.BLUE)


def digging(w):
    shovel(w, 0.0, 0.0, 1.75, A, 0.6, 1.0)
    for i in range(12):
        t = 1.20 + 4.55 * i / 11
        n = (0, 2, -3, 4, 0, -1, 3, -4, 1, 0, -2, 5)[i]
        q = 0.0 if n == 0 else (1 if n > 0 else -1) * (0.10 + SHELF * (abs(n) - 0.5))
        shovel(w, t, q, 0.72 if n else 1.0, A if i % 2 else C, 0.8 * math.sin(2.7 * i), (i % 3) / 2)
    for i in range(12):
        n = (1, -2, 3, -4, 5, -1, 2, -3, 4, -5, 1, -4)[i]
        q = (1 if n > 0 else -1) * (0.10 + SHELF * (abs(n) - 0.5))
        t = 1.55 + (4.4 * ((i * 0.618) % 1.0))
        train(w, t, q, 5, (A, W.BLUE, C)[i % 3])
    train(w, 0.86, 0.10 + 1.5 * SHELF, 5, A, True)                # four trains and the railway
    train(w, 0.78, 0.10 + 3.6 * SHELF, 4, C, True)


def men(w):
    for i in range(44):
        t = math.tau * (i + 0.3) / 44
        n = (0, 1, -1, 3, -2, 0, 5, -5)[i % 8]
        q = 0.05 * math.sin(i) if n == 0 else (1 if n > 0 else -1) * (0.118 + SHELF * (abs(n) - 0.5))
        d, f = way(t, q)
        person(w, d * (rise(d) + 4), d, turned(d, f + S * math.sin(3 * i)), (B, W.BLUE, C)[i % 3], C, ((1.4, 1.4), (0.5, 2.5), (2.6, 0.5))[i % 3], 0.62)
    d, f = way(0.40, -0.62)                                       # the man in charge
    c = d * (rise(d) + 4)
    person(w, c, d, turned(d, S), W.BLUE, C, (0.5, 1.6), 1.5)


def jungle(w):
    k = 0
    for i in range(140):
        z = -0.96 + 1.92 * (i + 0.5) / 140
        a = 2.399963 * i
        d = S * z + (UP * math.cos(a) + F * math.sin(a)) * math.sqrt(1 - z * z)
        x, t = side(d)
        if abs(x) < 0.72:
            continue
        k += 1
        f = turned(d, -S * (1 if x > 0 else -1))
        s = np.cross(d, f)
        c = d * (rise(d) + 1)
        w.part = "jungle"
        w.plate(c + d * 34, f, d, (14, 14, 66), B)
        if k % 2:
            for j in range(7):
                g = math.tau * j / 7 + i
                o = f * math.cos(g) + s * math.sin(g)
                v = W.unit(o - d * 0.25)
                w.plate(c + d * 72 + o * 30, np.cross(v, np.cross(d, o)), v, (20, 7, 46), A)
        else:
            for h in range(2):
                hoop(w, c + d * (78 + 34 * h), d, f, 34 - 10 * h, 7, 36, 11, (A,), 0.4 - 0.9 * h)


def hill(w):
    def paint(d, i, h):
        x, t = side(d)
        if abs(x) < 0.10:
            return ("bottom", W.BLUE, False, 0)
        if slide(x, t) > 0.24 and x < 0.62:
            return ("slip", B, False, 0)
        if abs(x) < 0.10 + 6 * SHELF:
            n = math.floor((abs(x) - 0.10) / SHELF)
            return ("shelf", C if n % 3 == 1 else B if n % 3 == 2 else W.BLUE, False, 0)
        return ("top", B if (i + 2 * h) % 3 == 0 else W.BLUE, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 62, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    digging(w)
    men(w)
    jungle(w)
    hill(w)
    core(w)
    air.fill(w, "bucket", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="boat")
    land.first(w, "bucket", "shovel", "hat", "man", "wheel", "train", "smoke", "jungle", "bottom", "shelf", "slip", "top", "core")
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
    "whole": look(S * 420 + F * 480 + UP * 1010, UP * 500, 104, UP),
    "shovel": look(L(0.46, bend(0.46) - 0.06, 210), L(-0.02, bend(0.0), 90), 104, W.unit(L(0.2, 0))),
    "ditch": look(L(2.35, bend(2.35), 170), L(1.80, bend(1.80), 60), 104, W.unit(L(2.0, 0))),
    "slip": look(L(0.72, bend(0.72) - 0.42, 340), L(0.66, bend(0.66) + 0.25, 80), 104, W.unit(L(0.7, -0.2))),
    "above": look(UP * 1140 + F * 60, UP * 480, 104, F),
    "far": look(-F * 900 + S * 480 + UP * 380, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Auger", "membrane": "Tendrils", "cytoplasm": ("Bailing", "layers"), "sky": "Upforamoment"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Charge", 4), ("Chimaera", "Time", 4), ("Heterocentrotus", "Mass", 4), ("Rupicola", "Space", 4), ("Balistoides", "Space", 4))]
HIVES = []
