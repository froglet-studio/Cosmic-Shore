"""A fort in the shape of a star, with a moat round it in the shape of a bigger star.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "starfort"
SEED = 4065
NAME = "There Is Another One Round the Outside"
DESCRIPTION = "Wherever you stand, somebody behind a wall can see your boots. That is what the points are for."
ORIGIN = {
    "maker": "somebody with a ruler, and an enemy who never came",
    "today": "six points, so that no wall is without another wall to look along it",
    "needs": "sheep, to keep the grass short",
}
G0 = 456.0
H = W.frame([0.18, 0.94, 0.29], [0.88, 0.02, -0.47])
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


UP = Y                                                            # the fort is on the top of the world
S1, S2 = X, Z
R = 482.0
N = 6
ST = math.tau / N
K = 0.84                                                          # so that all of it can be seen from above at once


def at(a, b, r=1.0):
    """a down from the top, b round it."""
    return (UP * math.cos(a) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(a)) * r


def flat(d):
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    b = math.atan2(d @ S2, d @ S1)
    return np.array([a * math.cos(b), a * math.sin(b)])


def P(a, b):
    return np.array([a * math.cos(b), a * math.sin(b)]) * K


def up(p, r=1.0):
    return at(np.linalg.norm(p), math.atan2(p[1], p[0]), r)


STAR = []                                                         # neck, shoulder, point, shoulder, neck
for _k in range(N):
    _b = ST * _k
    STAR += [P(0.50, _b - 0.20), P(0.655, _b - 0.235), P(0.86, _b), P(0.655, _b + 0.235), P(0.50, _b + 0.20)]
OUTER = []                                                        # and the bigger star
for _k in range(N):
    _b = ST * _k
    OUTER += [P(1.06, _b), P(0.90, _b + ST * 0.27), P(1.15, _b + ST * 0.5), P(0.90, _b + ST * 0.73)]
RAV = [[P(0.665, ST * (k + 0.5) - 0.20), P(0.93, ST * (k + 0.5)), P(0.665, ST * (k + 0.5) + 0.20)] for k in range(N)]


def within(p, poly):
    n, on = len(poly), False
    for i in range(n):
        a, b = poly[i], poly[i - 1]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
            on = not on
    return on


def zone(d):
    p = flat(d)
    if np.linalg.norm(p) > 1.2 * K:
        return "land"
    if within(p, STAR):
        return "fort"
    if any(within(p, r) for r in RAV):
        return "island"
    return "moat" if within(p, OUTER) else "land"


HIGH = {"fort": 74, "island": 34, "moat": -46, "land": 0}


def rise(d):
    return R + HIGH[zone(d)]


def rampart(w, poly, lo, hi, hue, top):
    """Every wall in short lengths, leaning back a little, with a line along the top to see it by."""
    n = len(poly)
    mid = sum(poly) / n
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        m = max(1, round(np.linalg.norm(b - a) * R / 46))
        for j in range(m):
            p, q = a + (b - a) * j / m, a + (b - a) * (j + 1) / m
            c = (p + q) / 2
            d = up(c)
            v = turned(d, up(q) - up(p))
            o = np.cross(d, v)
            o = o if o @ (up(c + (c - mid) * 0.01) - d) > 0 else -o
            L = np.linalg.norm(up(q) - up(p)) * R
            h = (hi - lo) / 2
            for k in range(2):
                w.part = "wall"
                w.plate(d * (R + lo + h * (k + 0.5)) - o * 6 * k, W.unit(o + d * 0.16), v, (h * 0.93, 11, L * 0.95), hue if (j + k) % 4 else W.BLUE)
            w.part = "coping"
            w.plate(d * (R + hi + 5) - o * 14, d, v, (34, 8, L * 0.95), top)


def walls(w):
    rampart(w, STAR, -46, 98, C, C)
    for r in RAV:
        rampart(w, r, -46, 50, C, W.BLUE)
    rampart(w, OUTER, -40, 14, A, A)


def guns(w):
    for k in range(N):
        b = ST * k
        for m in (-1, 1):
            for j in range(3):
                q = 0.18 + 0.27 * j
                p = P(0.86, b) * (1 - q) + P(0.655, b + m * 0.235) * q
                p = p * 0.945
                d = up(p)
                o = turned(d, up(p + (P(0.655, b + m * 0.6) - P(0.655, b)) * 0.05) - d)
                c = d * (R + 80)
                w.part = "gun"
                w.plate(c + d * 27 + o * 12, d, W.unit(o + d * 0.1), (12, 12, 58), B)
                for x in (-1, 1):
                    w.plate(c + d * 16 + np.cross(d, o) * x * 12 - o * 4, np.cross(d, o), o, (26, 6, 26), W.BLUE)
        d = up(P(0.715, b))                                       # one to each point, and they are all bored
        w.part = "person"
        person(w, d * (R + 78), d, turned(d, at(1.0, b) - d), (A, B)[k % 2], C, (0.5, 0.5) if k % 3 else (2.7, 0.5), 0.9)
        d = up(P(0.70, b + 0.13))
        w.part = "flag"
        w.plate(d * (R + 130), S1, d, (6, 6, 100), W.BLUE)
        f = turned(d, S2)
        for j in range(3):
            w.plate(d * (R + 162) + f * (20 + 25 * j) + np.cross(d, f) * 5 * math.sin(2 * j), np.cross(d, f), f, (36, 5, 25), (C, W.BLUE, A)[j])


def house(w, d, f, hue, wd, H):
    f = turned(d, f)
    s = np.cross(d, f)
    c = d * (R + 77)
    w.part = "house"
    for m in (-1, 1):
        w.plate(c + f * m * 20 + d * H / 2, f, s, (H, 7, wd), hue)
        w.plate(c + s * m * (wd / 2 - 3) + d * H / 2, s, f, (H, 6, 32), W.BLUE)
        w.part = "roof"
        w.plate(c + f * m * 12 + d * (H + 15), W.unit(d + f * m * 1.1), s, (38, 6, wd + 8), W.BLUE)
        w.part = "house"


def town(w):
    for r, (a, n) in enumerate(((0.175, 6), (0.285, 11))):
        for k in range(n):
            b = math.tau * (k + 0.5) / n
            if abs(math.atan2(math.sin(3 * b), math.cos(3 * b))) < 0.42 and r:    # six streets, to the six points
                continue
            d = at(a, b)
            house(w, d, -at(a + 0.1, b) + d, W.BLUE, (62, 60, 58)[r], 46 + 16 * ((k * 5 + r) % 3))
    c = UP * (R + 77)                                             # the church can see over everything
    for h in range(4):
        for j in range(4):
            o = S1 * math.cos(math.pi * j / 2) + S2 * math.sin(math.pi * j / 2)
            w.part = "church"
            w.plate(c + o * (24 - 2 * h) + UP * (22 + 44 * h), o, UP, (46 - 4 * h, 7, 41), A if h % 2 else W.BLUE)
    for j in range(4):
        o = S1 * math.cos(math.pi * j / 2) + S2 * math.sin(math.pi * j / 2)
        w.plate(c + o * 11 + UP * 224, W.unit(o + UP * 0.25), W.unit(UP - o * 0.25), (30, 6, 92), C)


def bridges(w):
    for k in (0, 2, 4):                                           # in by the back of an island, never straight
        b = ST * (k + 0.5)
        for a0, a1, h0, h1 in ((0.445, 0.665, 74, 42), (0.90, 1.17, 34, 6)):
            for j in range(5):
                q = (j + 0.5) / 5
                d = at((a0 + (a1 - a0) * q) * K, b)
                v = turned(d, at(1.3, b) - d)
                w.part = "bridge"
                w.plate(d * (R + h0 + (h1 - h0) * q + 9), d, v, (40, 8, (a1 - a0) * K * R / 5 * 0.95), W.BLUE if j % 2 else B)
                if j % 2 and a0 > 0.6:
                    w.plate(d * (R - 12), v, d, (34, 10, 40), B)


def boats(w):
    for k in range(N):
        d = at(0.945 * K, ST * k + 0.19)
        f = turned(d, at(0.945 * K, ST * k + 0.3) - d)
        s = np.cross(d, f)
        c = d * (R - 42)
        w.part = "boat"
        for m in (-1, 1):
            w.plate(c + s * m * 13 + d * 12, W.unit(s * m - d * 0.3), f, (22, 6, 62), B)
        w.plate(c + d * 14, d, f, (20, 6, 22), C)
        w.part = "person"
        person(w, c - f * 12 + d * 12, d, f, A, C, (1.7, 1.7), 0.8)


def country(w):
    def paint(d, i, h):
        z = zone(d)
        if z == "moat":
            return ("water", A, False, 0)
        if z in ("fort", "island"):
            return ("grass", B, z == "island" and (i + h) % 2 == 0, 0)
        a = np.linalg.norm(flat(d))
        if a < 1.36 * K:
            return ("glacis", W.BLUE, False, 0)
        return ("field", ((C, B, W.BLUE)[(i // 3 + h // 4) % 3]), (i * 3 + h) % 7 == 0, 0)
    ground(w, rise, 66, paint)
    for k in range(40):                                           # they are the only ones who ever attacked it
        a = 1.04 + 1.5 * ((k * 0.618) % 1.0)
        b = 2.399963 * k
        d = at(a, b)
        f = turned(d, at(a, b + 0.1 if k % 3 else b - 0.1) - d)
        s = np.cross(d, f)
        c = d * (R + 4)
        w.part = "sheep"
        w.plate(c + d * 27, d, f, (28, 26, 42), W.BLUE)
        w.plate(c + d * (17 if k % 2 else 34) + f * 29, d, f, (15, 15, 20), C)
        for x in (-1, 1):
            w.plate(c + d * 8 + f * x * 12, s, d, (20, 6, 15), C)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    guns(w)
    town(w)
    bridges(w)
    boats(w)
    walls(w)
    country(w)
    core(w)
    air.fill(w, "duck", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="balloon")
    land.first(w, "person", "flag", "gun", "church", "roof", "house", "bridge", "boat", "sheep", "coping", "wall", "grass", "water", "glacis", "field", "core")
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
    "whole": look(UP * 1010 + S1 * 60, UP * 200, 104, S2),
    "wall": look(at(0.98 * K, ST * 0.24, 545), at(0.74 * K, ST * 0.60, 505), 104, at(0.98 * K, ST * 0.28)),
    "point": look(at(1.00, 0.08, 600), at(0.5, 0.0, 545), 104, at(0.75, 0.0)),
    "street": look(at(0.52, 0.02, 660), at(0.0, 0.0, 620), 104, at(0.3, 0.0)),
    "side": look(at(1.12, 0.6, 960), UP * 420, 104, UP),
    "far": look(S1 * 1130 + UP * 260, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Castle", "membrane": "Castlecut", "cytoplasm": ("Heraldry", "even"), "sky": "Sierra"}
FLORA = [
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "BleedingHeart", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("BarnOwl", "Space", 4), ("VampireSquid", "Time", 4), ("Vipera", "Charge", 4), ("Duskbat", "Mass", 4), ("Wisp", "Charge", 4))]
HIVES = []
