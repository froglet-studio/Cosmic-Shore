"""Nine thousand geese walking to London in the autumn, and every one of them has got little boots on.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "eightymilesinboots"
SEED = 4257
NAME = "Eighty Miles, and They Have All Got Boots On"
DESCRIPTION = "Nine thousand geese walking to London in the autumn, and every one of them has got little boots on. It is tar and sand. You walk them through the warm tar, and then through the sand, and then it is dry and they have got boots. They go a mile in an hour and they eat whatever is at the side. It takes until October. The turkeys want to go up into the trees at four o'clock, and then that is that for the day, but a goose will walk by moonlight if you ask it."
ORIGIN = {
    "maker": "a dinner that is eighty miles away",
    "today": "warm tar, and dry sand",
    "needs": "one goose who will go first",
}
G0 = 456.0
H = W.frame([0.26, 0.94, 0.22], [0.94, 0.12, 0.30])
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


def bend(t):
    return 0.22 * math.sin(2 * t + 0.6) + 0.10 * math.sin(3 * t)


def side(d):
    t = math.atan2(d @ F, d @ UP)
    return math.asin(max(-1.0, min(1.0, d @ S))) - bend(t), t


def rise(d):
    x, t = side(d)
    k = min(1.0, max(0.0, (abs(x) - 0.24) / 0.3))
    return R + 1 + k * (26 + 22 * math.sin(5 * d @ S + 3 * t))


def way(t, q):
    d = W.unit(L(t, bend(t) + q))
    e = W.unit(L(t + 0.01, bend(t + 0.01) + q))
    return d, turned(d, e - d)


def goose(w, c, d, f, k, i, boots=True, cry=False):
    s = np.cross(d, f)

    def at(x, z, h):
        return c + (f * x + s * z + d * h) * k
    g = 1 if i % 2 else -1
    w.part = "beak"
    y = 128 if cry else 112
    w.plate(at(56, 0, y), W.unit(d + f * (-0.5 if cry else 0.2)), W.unit(f + d * (0.5 if cry else -0.2)), (11 * k, 9 * k, 22 * k), C)
    w.part = "boot"
    for m in (-1, 1):
        x = 14 * g * m
        w.plate(at(x + 6, m * 14, 6), d, f, (17 * k, 11 * k, 31 * k), B if boots else C)
        w.plate(at(x, m * 14, 24), f, d, (9 * k, 9 * k, 22 * k), B if boots else C)
    w.part = "goose"
    w.plate(at(38, 0, y), d, f, (18 * k, 18 * k, 21 * k), W.BLUE)
    w.plate(at(32, 0, 92), W.unit(f - d * 0.15), W.unit(d + f * 0.2), (12 * k, 12 * k, 34 * k), W.BLUE)
    w.plate(at(16, 0, 56), W.unit(d - f * 0.3), W.unit(f + d * 0.3), (38 * k, 36 * k, 32 * k), W.BLUE)
    w.plate(at(-16, 0, 52), d, f, (42 * k, 36 * k, 34 * k), W.BLUE)
    w.plate(at(-46, 0, 60), W.unit(d + f * 0.5), W.unit(d * 0.5 - f), (26 * k, 12 * k, 28 * k), W.BLUE)
    for m in (-1, 1):
        w.plate(at(-10, m * 25, 58), W.unit(s * m + d * 0.3), f, (28 * k, 7 * k, 50 * k), A if k > 1.5 or i % 7 == 0 else W.BLUE)


def flock(w):
    d, f = way(0.0, 0.0)
    goose(w, d * (R + 10), d, f, 2.6, 0, True, True)
    n = 0
    for i in range(46):
        t = 0.50 + 4.55 * i / 46
        for j in range(4):
            q = -0.165 + 0.11 * j + 0.025 * math.sin(i * 2.3 + j)
            u = t + 0.035 * math.sin(j * 2.1 + i)
            if (i * 5 + j * 3) % 13 == 0:
                continue
            d, f = way(u, q)
            n += 1
            goose(w, d * (R + 10), d, turned(d, f + S * 0.35 * math.sin(n * 1.7)), 0.60, n, u > 0.95, n % 9 == 0)


def boots(w):
    # it is tar and sand
    for t, hue, name in ((5.35, B, "tar"), (5.72, C, "sand")):
        d, f = way(t, 0.0)
        s = np.cross(d, f)
        c = d * (R + 3)
        w.part = "tray"
        for m in (-1, 1):
            w.plate(c + s * m * 118 + d * 14, s, f, (30, 9, 124), W.BLUE)
            w.plate(c + f * m * 66 + d * 10, f, s, (20, 9, 226), W.BLUE)
        w.part = name
        for a in range(3):
            for b in range(2):
                w.plate(c + s * (72 * a - 72) + f * (56 * b - 28) + d * 9, d, f, (68, 8, 52), hue)
        for m in (-1, 1):
            goose(w, c + s * m * 46 + f * 12 * m + d * 13, d, f, 0.72, m + 1, name == "sand", True)
        p, g = way(t, 0.32)
        person(w, p * (rise(p) + 3), p, turned(p, -S), (A, C)[name == "sand"], B, (1.5, 1.8), 1.15)
    d, f = way(5.35, -0.36)
    c = d * (rise(d) + 2)
    w.part = "pot"
    hoop(w, c + d * 52, d, f, 36, 10, 46, 9, (B,), 0.0)
    hoop(w, c + d * 80, d, f, 40, 10, 9, 14, (C,), 0.0)
    w.part = "fire"
    for j in range(5):
        g = math.tau * j / 5
        o = f * math.cos(g) + np.cross(d, f) * math.sin(g)
        w.plate(c + o * 16 + d * 14, W.unit(o + d * 0.4), W.unit(d + o * 0.2), (13, 8, 28), C)


def drovers(w):
    for i in range(20):
        t = 0.45 + 4.6 * i / 19
        m = 1 if i % 2 else -1
        d, f = way(t, m * 0.29)
        person(w, d * (rise(d) + 3), d, f, (B, C, A)[i % 3], (C, A, B)[i % 3], (2.2, 0.4) if m > 0 else (0.4, 2.2), 0.95)
        w.part = "stick"
        s = np.cross(d, f)
        c = d * (rise(d) + 3) - s * m * 34 + f * 16
        stick(w, c + d * 4, c + d * 118, 6, 6, C)
        if i % 4 == 1:
            w.part = "milestone"
            e, g = way(t + 0.12, m * 0.30)
            w.plate(e * (rise(e) + 24), g, e, (32, 13, 48), W.BLUE)
            w.plate(e * (rise(e) + 52), g, e, (22, 13, 13), A)


def country(w):
    n = 0
    for i in range(150):
        z = -0.97 + 1.94 * (i + 0.5) / 150
        a = 2.399963 * i
        d = S * z + (UP * math.cos(a) + F * math.sin(a)) * math.sqrt(1 - z * z)
        x, t = side(d)
        if abs(x) < 0.45:
            continue
        n += 1
        f = turned(d, -S * (1 if x > 0 else -1))
        s = np.cross(d, f)
        c = d * (rise(d) + 1)
        if n % 9 == 4:
            w.part = "inn"
            for m in (-1, 1):
                w.plate(c + f * m * 32 + d * 34, f, s, (66, 9, 108), W.BLUE)
                w.plate(c + s * m * 58 + d * 34, s, f, (66, 9, 54), W.BLUE)
                w.plate(c + f * m * 22 + d * 84, W.unit(d + f * m * 0.9), s, (62, 9, 128), C)
            w.plate(c + s * 46 + d * 124, f, d, (18, 18, 52), B)
        elif n % 3 == 0:
            w.part = "tree"                                       # the turkeys want to go up at four o'clock
            w.plate(c + d * 36, f, d, (15, 15, 70), B)
            for h in range(3):
                hoop(w, c + d * (84 + 34 * h), d, f, 33 - 7 * abs(h - 1), 7, 36, 10, (C if n % 2 else A,), (0.5, 0.0, -0.6)[h])
            if n % 2 == 0:
                w.part = "turkey"
                p = c + d * 172
                w.plate(p, d, f, (22, 24, 28), B)
                for j in range(5):
                    g = -1.1 + 0.55 * j
                    v = d * math.cos(g) + s * math.sin(g)
                    w.plate(p - f * 18 + v * 26, f, v, (15, 5, 32), (C, B)[j % 2])
                w.plate(p + f * 20 + d * 20, f, d, (8, 8, 26), A)
        else:
            w.part = "hedge"
            w.plate(c + d * 15, s, f, (29, 22, 60), B)


def road(w):
    def paint(d, i, h):
        x, t = side(d)
        if abs(x) < 0.235:
            return ("road", C if 0.15 < abs(x) else W.BLUE, False, 0)
        k = math.floor(abs(x) * 5) + math.floor(t * 4)
        return ("field", B if k % 3 == 0 else W.BLUE, (i + 2 * h) % 2 == 0 and abs(x) > 0.36, 0)
    ground(w, rise, 56, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    flock(w)
    boots(w)
    drovers(w)
    country(w)
    road(w)
    core(w)
    air.fill(w, "boot", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="leaf")
    land.first(w, "beak", "boot", "goose", "tar", "sand", "tray", "fire", "pot", "stick", "milestone", "man", "turkey", "tree", "inn", "hedge", "road", "field", "core")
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
    "whole": look(S * 640 + UP * 880 - F * 160, UP * 480, 104, UP),
    "goose": look(L(0.62, bend(0.62) - 0.16, 190), L(0.02, bend(0.0), 130), 104, W.unit(L(0.3, 0))),
    "boots": look(L(-1.32, bend(-1.32) + 0.05, 190), L(-0.72, bend(-0.72), 20), 104, W.unit(L(-1.0, 0))),
    "flock": look(L(2.55, bend(2.55), 90), L(1.95, bend(1.95), 40), 104, W.unit(L(2.2, 0))),
    "inns": look(L(1.2, 1.25, 260), L(1.2, 0.5, 30), 104, W.unit(L(1.2, 0.9))),
    "far": look(-F * 860 + S * 560 + UP * 340, -F * 160 + UP * 120, 104, UP),
}
PARTS = {"nucleus": "Boots", "membrane": "Geese", "cytoplasm": ("Splashing", "streams"), "sky": "Knewhewouldcome"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Mass", 4), ("Thunnus", "Space", 4), ("Octopus", "Time", 4), ("Torpedo", "Charge", 4), ("Chelmon", "Charge", 4))]
HIVES = []
