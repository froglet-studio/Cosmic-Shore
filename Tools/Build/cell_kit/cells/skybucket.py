"""A forest fire with aeroplanes scooping up a lake to drop on it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "skybucket"
SEED = 4060
NAME = "They Drank the Lake Again"
DESCRIPTION = "Each one skims the lake for twelve seconds, and comes up six tons heavier."
ORIGIN = {
    "maker": "a dry summer, and one match",
    "today": "four yellow aeroplanes with a hole in the floor",
    "needs": "a lake that does not mind",
}
G0 = 456.0
H = W.frame([0.26, 0.90, 0.34], [0.90, 0.10, -0.42])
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


UP = Y                                                            # the fire is on S1's side and the lake is on the other
S1, S2 = X, Z
R = 470.0


def ang(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


LAKE = at(-1.05)
FIRE = at(0.98)


def wet(d):
    return math.acos(max(-1, min(1, d @ LAKE))) < 0.62 + 0.07 * math.sin(3 * math.atan2(d @ S2, d @ UP))


def rise(d):
    if wet(d):
        return R - 6
    return R + 24 + 26 * math.sin(3.2 * (d @ S1) + 2.4 * (d @ S2)) + 16 * math.sin(5.1 * (d @ S2) - 2 * (d @ UP))


def burn(d):
    """0 is what has not gone up yet, 1 is where it is, and 2 is where it was."""
    a = math.acos(max(-1, min(1, d @ FIRE)))
    e = 0.60 + 0.09 * math.sin(5 * math.atan2(d @ S2, d @ np.cross(FIRE, S2)))
    return 0 if a > e + 0.13 else 1 if a > e - 0.13 else 2


def wood(w):
    k = 0
    for i in range(520):
        z = 1 - 2 * (i + 0.5) / 520
        b = 2.399963 * i
        d = UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)
        if math.acos(max(-1, min(1, d @ LAKE))) < 0.74 or d @ HUT > 0.975:
            continue
        k += 1
        g = rise(d)
        f = turned(d, S2 * math.cos(i) + S1 * math.sin(i))
        s = np.cross(d, f)
        st = burn(d)
        h = 62 + 22 * math.sin(2.7 * i)
        if st == 2:                                               # only the poles are left
            w.part = "trunk"
            w.plate(d * (g + h * 0.55), f, W.unit(d + f * 0.10 * math.sin(i)), (9, 9, h), W.BLUE if i % 3 else B)
            continue
        w.part = "tree"
        w.plate(d * (g + 11), f, d, (11, 11, 26), W.BLUE)
        for j in range(4):
            o = f * math.cos(math.tau * j / 4) + s * math.sin(math.tau * j / 4)
            w.plate(d * (g + 26 + h * 0.38) + o * 17, W.unit(o + d * 0.36), W.unit(d - o * 0.36), (21, 5, h * 0.74), B if (j + i) % 2 else W.BLUE)
        if st == 1:
            for j in range(5):
                o = f * math.cos(math.tau * j / 5 + i) + s * math.sin(math.tau * j / 5 + i)
                q = 54 + 30 * ((j * 0.618034 + i * 0.3) % 1.0)
                w.part = "flame"
                w.plate(d * (g + 34 + q * 0.6) + o * 31, W.unit(o + d * 0.25), W.unit(d - o * 0.30 + f * 0.2 * math.sin(j)), (21, 6, q), C if j % 4 else A)
        elif k % 5 == 0:
            w.sow(d * (g + 4) + f * 40, d, W.BED)


def smoke(w):
    """You can see it from three counties."""
    wind = W.unit(S2 * 0.8 - S1 * 0.35)
    for k in range(92):
        q = ((k * 0.618034) % 1.0)
        b = 2.399963 * k
        d = at(0.98 + 0.30 * math.cos(b), 0.30 * math.sin(b))
        f = turned(d, wind)
        s = np.cross(d, f)
        c = d * (R + 150 + 350 * q) + f * 330 * q * q + s * 60 * q * math.sin(b)
        w.part = "smoke"
        w.plate(c, W.unit(d + f * math.cos(b) + s * math.sin(b)), W.unit(f + d * 0.6 * math.cos(2 * b)), (40 + 44 * q, 9, 54 + 52 * q), B if k % 3 == 0 else W.BLUE)


def plane(w, c, f, u, hue=C, K=1.25):
    f = W.unit(f)
    u = W.unit(u - f * (u @ f))
    s = np.cross(u, f)
    w.part = "plane"
    for x in range(5):
        r = (15, 19, 19, 16, 10)[x] * K
        p = c + f * (62 - 34 * x) * K + u * (0, 0, 0, 3, 9)[x] * K
        for m in (-1, 1):
            w.plate(p + s * m * r, s, f, (r * 1.7, 5, 32 * K), hue if x != 2 else A)
            w.plate(p + u * m * r, u, f, (r * 1.6, 5, 32 * K), hue if m > 0 else W.BLUE)
    w.plate(c + f * 86 * K, f, u, (26 * K, 8, 26 * K), A)
    for m in (-1, 1):
        for j in range(3):
            w.plate(c + f * 16 * K + s * m * (36 + 36 * j) * K + u * 25 * K, u, s, (32 * K, 7 * K, 34 * K), hue if j < 2 else A)
        w.plate(c + f * 30 * K + s * m * 48 * K + u * 34 * K, u, f, (14 * K, 14 * K, 42 * K), W.BLUE)
        for j in range(2):
            w.plate(c + f * 54 * K + s * m * 48 * K + u * 34 * K, f, W.unit(u * math.cos(1.57 * j + 0.5) + s * math.sin(1.57 * j + 0.5)), (6, 5, 46 * K), W.BLUE)
        w.plate(c - f * 82 * K + s * m * 24 * K + u * 34 * K, u, s, (24 * K, 6, 40 * K), hue)
    w.plate(c - f * 82 * K + u * 32 * K, s, u, (26 * K, 6, 50 * K), A)


def flight(w):
    d = at(-1.05, 0.10)                                           # twelve seconds
    f = turned(d, at(-0.8, 0.10) - d)
    plane(w, d * (R + 50), f, d)
    s = np.cross(d, f)
    for k in range(34):
        m = 1 if k % 2 else -1
        q = (k // 2) / 17
        w.part = "spray"
        w.plate(d * (R + 14 + 46 * math.sin(math.pi * min(1, q * 1.15)) * (0.6 + 0.4 * math.sin(k))) - f * (10 + 210 * q) + s * m * (26 + 62 * q), W.unit(s * m + d * 0.6), W.unit(d - f * 0.9 + s * m * 0.4), (15, 5, 40 - 14 * q), A if k % 5 else W.BLUE)
    d = at(-0.30, -0.12)                                          # that one is full
    plane(w, d * (R + 235), turned(d, S1) + d * 0.32, d)
    d = at(0.52, 0.06)                                            # and that one is not, now
    f = turned(d, S1)
    s = np.cross(d, f)
    plane(w, d * (R + 330), f, d)
    for k in range(96):
        q = ((k * 0.618034) % 1.0)
        z = ((k * 0.754877) % 1.0) - 0.5
        w.part = "drop"
        w.plate(d * (R + 292 - 200 * q ** 1.5) - f * (260 * q - 30) + s * z * (26 + 88 * q), W.unit(s * z + f * 0.4), W.unit(d + f * 0.7 * (1 - q)), (13, 6, 40), A if k % 5 else W.BLUE)
    d = at(-1.62, -0.72)                                          # round again
    plane(w, d * (R + 260), turned(d, -S2 * 0.2 - UP), W.unit(d + turned(d, S2) * 0.7))


HUT = at(0.05, -0.62)


def hut(w):
    d = HUT
    f = turned(d, FIRE)
    s = np.cross(d, f)
    c = d * rise(d)
    w.part = "hut"
    for m in (-1, 1):
        for h in range(2):
            w.plate(c + f * m * 38 + d * (18 + 34 * h), f, s, (33, 7, 104), A if h else W.BLUE)
            w.plate(c + s * m * 55 + d * (18 + 34 * h), s, f, (33, 7, 68), A)
        w.plate(c + f * m * 22 + d * 90, W.unit(d + f * m * 0.8), s, (54, 7, 122), C)
    w.part = "person"                                             # with a garden hose
    p = c + f * 88
    person(w, p, d, f, B, C, (1.5, 1.5), 1.05)
    for k in range(9):
        q = k / 9
        w.part = "drop"
        w.plate(p + f * (34 + 74 * q) + d * (52 + 74 * q * (1 - q) * 2 - 30 * q), s, W.unit(f + d * (0.8 - 1.8 * q)), (8, 6, 13), A)
    w.part = "person"
    person(w, c + s * 96 + f * 20, d, turned(d, LAKE), A, C, (2.8, 2.8), 1.0)


def ground_(w):
    def paint(d, i, h):
        if wet(d):
            return ("lake", A, False, 0)
        st = burn(d)
        return ("land", (W.BLUE, C, B)[st] if (i + h) % 3 else W.BLUE, False, 0)
    ground(w, rise, 40, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    flight(w)
    hut(w)
    wood(w)
    smoke(w)
    ground_(w)
    core(w)
    air.fill(w, "plane", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="tree")
    land.first(w, "person", "plane", "hut", "spray", "drop", "flame", "tree", "trunk", "smoke", "lake", "land", "core")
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
    "whole": look(UP * 960 - S2 * 800, UP * 260, 104, UP),
    "scoop": look(at(-0.62, 0.36, 620), at(-1.08, 0.08, 520), 104, at(-0.8, 0.3)),
    "drop": look(at(0.10, 0.40, 800), at(0.50, 0.02, 700), 104, at(0.3, 0.2)),
    "fire": look(at(0.18, -0.10, 640), at(0.62, 0.0, 540), 104, at(0.4)),
    "hose": look(at(-0.22, -0.78, 640), HUT * (rise(HUT) + 60), 104, HUT),
    "far": look(UP * 620 + S2 * 940 + S1 * 180, UP * 120 + S1 * 60, 104, UP),
}
PARTS = {"nucleus": "Peaks", "membrane": "Firebird", "cytoplasm": ("Kindling", "streams"), "sky": "Ladderup"}
FLORA = [
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shoebill", "Mass", 4), ("Catfish", "Time", 4), ("Anhinga", "Charge", 4), ("Gerris", "Space", 4), ("Hydrochoerus", "Time", 4))]
HIVES = []
