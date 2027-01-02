"""A desert of red sand with thousands of bald round patches in the grass, all the same distance apart.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "neverseenthem"
SEED = 4052
NAME = "Nobody Has Ever Seen Them Do It"
DESCRIPTION = "It might be the termites and it might be the grass itself, and it might be somebody dancing."
ORIGIN = {
    "maker": "a red desert that rains once a year",
    "today": "grass, and something underneath it",
    "needs": "somebody to stay up all night and see",
}
G0 = 456.0
H = W.frame([0.20, 0.94, 0.28], [0.88, 0.10, -0.46])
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
S1, S2 = X, Z
R = 482.0
GAP = 0.205


def rise(d):
    return R + 46 * math.sin(2.4 * (d @ S1) + 1.7 * (d @ UP)) + 26 * math.sin(4.1 * (d @ S2) - 2.0 * (d @ S1))


N = 84                                                           # all the same distance apart
RINGS = []
for _k in range(N):
    _z = 1 - 2 * (_k + 0.5) / N
    _b = 2.399963 * _k
    RINGS.append(UP * _z + (S1 * math.cos(_b) + S2 * math.sin(_b)) * math.sqrt(1 - _z * _z))
BIG = RINGS[14]


def wide(k):
    return 0.225 if k == 14 else 0.120 + 0.018 * math.sin(1.9 * k)


def frame(d, a=S1):
    f = turned(d, a)
    return f, np.cross(d, f)


def out(d, b, a, up=0.0, sink=0.0):
    f, s = frame(d)
    q = d * math.cos(a) + (f * math.cos(b) + s * math.sin(b)) * math.sin(a)
    return q, q * (rise(q) + up)


def rings(w):
    for k, d in enumerate(RINGS):
        if k != 14 and d @ BIG > math.cos(0.225 + 0.10):
            continue
        r = wide(k)
        m = 5 if k == 14 else 3
        for i in range(m):                                        # bare red sand, a little hollow
            a0 = r * (i + 0.5) / m
            n = max(5, round(math.tau * a0 * R / 46))
            for j in range(n):
                b = math.tau * (j + 0.5 * (i % 2)) / n
                q, p = out(d, b, a0, -2 - 9 * (1 - i / m))
                o = W.unit(q - d * (q @ d))
                w.part = "sand"
                w.plate(p, W.unit(q - o * 0.12), np.cross(q, o), (r * R / m * 0.90, 7, math.tau * math.sin(a0) * R / n * 0.86), C)
        n = 40 if k == 14 else 22
        for j in range(n):                                        # the grass is tallest all round the edge
            b = math.tau * j / n
            q, p = out(d, b, r + 0.020)
            o = W.unit(q - d * (q @ d))
            h = 24 + 7 * math.sin(2.2 * j + k)
            w.part = "tall"
            w.plate(p + q * h * 0.44, W.unit(o - q * 0.30), W.unit(q + o * 0.30), (13, 5, h), A)
        if k % 2 == 0:
            w.sow(out(d, 1.0, r + 0.055)[1], out(d, 1.0, r + 0.055)[0], W.BED)


def grass(w):
    P = np.array(RINGS)
    Wd = np.array([wide(k) for k in range(N)])
    keep = np.array([k == 14 or RINGS[k] @ BIG <= math.cos(0.325) for k in range(N)])
    for i in range(1500):
        z = 1 - 2 * (i + 0.5) / 1500
        b = 2.399963 * i
        d = UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)
        gap = np.where(keep, np.arccos(np.clip(P @ d, -1, 1)) - Wd, 9).min()
        if gap < 0.052:
            continue
        f, s = frame(d, S1 * math.cos(i) + S2 * math.sin(i))
        p = d * rise(d)
        w.part = "tuft"
        w.plate(p - d * 4, d, f, (41, 8, 41), B)
        if i % 2:
            w.plate(p + d * 9, f, W.unit(d + s * 0.3), (12, 5, 17), W.BLUE)


def dancers(w):
    """Do not tell anybody."""
    d = BIG
    n = 9
    for j in range(n):
        b = math.tau * j / n
        q, p = out(d, b, 0.150, 3)
        q2, p2 = out(d, b + 0.3, 0.150)
        w.part = "person"
        person(w, p, W.unit(q + turned(q, d) * 0.12), turned(q, d) if j % 2 else turned(q, p2 - p), (A, B, W.BLUE)[j % 3], C if j % 3 != 2 else A, (2.6, 2.6) if j % 2 else (2.9, 1.7), 0.98)
    q, p = out(d, 0, 0.0)
    f, s = frame(d)
    for j in range(8):                                            # and a fire to do it round
        b = math.tau * j / 8
        o = f * math.cos(b) + s * math.sin(b)
        w.part = "fire"
        w.plate(p + o * 24 + q * 44, W.unit(o + q * 0.18), W.unit(q - o * 0.18), (12, 6, 50 + 18 * (j % 2)), C)
        w.plate(p + o * 52 + q * 14, q, o, (11, 11, 34), B)


def oryx(w, d, a, hue):
    f, s = frame(d, a)
    c = d * rise(d)
    K = 1.15
    w.part = "oryx"
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(c + (f * x * 25 + s * y * 9 + d * 20) * K, f, d, (7 * K, 7 * K, 44 * K), W.BLUE)
    w.plate(c + d * 53 * K, d, f, (22 * K, 27 * K, 68 * K), hue)
    w.plate(c + (f * 40 + d * 74) * K, s, W.unit(d + f * 0.5), (14 * K, 13 * K, 34 * K), hue)
    w.plate(c + (f * 58 + d * 89) * K, d, W.unit(f - d * 0.45), (12 * K, 12 * K, 28 * K), W.BLUE)
    for y in (-1, 1):                                             # two long straight horns
        w.plate(c + (f * 34 + s * y * 7 + d * 122) * K, s, W.unit(d - f * 0.42), (5 * K, 5 * K, 62 * K), B)
    w.plate(c + (d * 48 - f * 40) * K, f, d, (6 * K, 6 * K, 30 * K), B)


def visitors(w):
    k = 0
    for i, d in enumerate(RINGS):
        if i % 6 != 3 or d @ BIG > 0.86:
            continue
        k += 1
        if k % 3 == 0:                                            # with a tape measure
            q, p = out(d, 0.4, wide(i) * 0.75, 3)
            g, h = out(d, 0.4 + math.pi, wide(i) * 0.75, 3)
            w.part = "person"
            person(w, p, q, turned(q, h - p), B, A, (1.5, 1.5), 0.95)
            person(w, h, g, turned(g, p - h), A, B, (1.5, 1.5), 0.95)
            w.part = "tape"
            v = h - p
            for j in range(3):
                w.plate((p + h) / 2 + d * 60 + v * (j - 1) * 0.24, d, W.unit(v), (9, 4, np.linalg.norm(v) * 0.22), C)
        else:
            oryx(w, d, S2 * math.cos(i) + S1 * math.sin(i), B)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dancers(w)
    visitors(w)
    rings(w)
    grass(w)
    core(w)
    air.fill(w, "flower", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "person", "oryx", "tape", "fire", "tall", "sand", "tuft", "core")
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
    "whole": look(BIG * 1150 + S1 * 80 - UP * 60, BIG * 200, 104, UP),
    "dance": look(out(BIG, 0.5, 0.52, 125)[1], BIG * (rise(BIG) + 50), 104, BIG),
    "low": look(out(BIG, 3.6, 0.66, 78)[1], out(BIG, 3.6, 0.1, 60)[1], 104, BIG),
    "rows": look(-BIG * 640 + UP * 240, -BIG * 380 + S1 * 380, 104, -BIG),
    "oryx": look(out(RINGS[51], 1.2, 0.40, 105)[1], RINGS[51] * (rise(RINGS[51]) + 50), 104, RINGS[51]),
    "far": look(S2 * -860 + UP * 560 - S1 * 420, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Cattle", "membrane": "Dandelions", "cytoplasm": ("Underarock", "even"), "sky": "Fourthattempt"}
FLORA = [
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cordylus", "Space", 4), ("Vinegaroon", "Charge", 4), ("Heloderma", "Time", 4), ("Sidewinder", "Time", 3), ("Myrmecocystus", "Mass", 4))]
HIVES = []
