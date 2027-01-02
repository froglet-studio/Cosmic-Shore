"""A model village in somebody's garden, with people as tall as the church walking through it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sitstillwilliam"
SEED = 4096
NAME = "Sit Still, William, You Are on the Post Office"
DESCRIPTION = "Tiny streets with a tiny train, a small child sitting on a roof, and a gardener cutting a tree with nail scissors."
ORIGIN = {
    "maker": "somebody who had a long garden, and no train to catch",
    "today": "a whole village, up to your knees",
    "needs": "people who paid at the gate to walk down the middle of it",
}
G0 = 456.0
H = W.frame([0.21, 0.93, 0.31], [0.90, 0.04, 0.42])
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
R = 466.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def path(t):
    return 0.16 * math.sin(2 * t)


def big(w, p, u, f, coat, legs, hat, bend=0.0, arms=(0.5, 0.5), K=1.0, step=0.3):
    """Somebody the usual size. It is everything else that is small."""
    s = np.cross(u, f)
    w.part = "giant"
    for m in (-1, 1):
        v = W.unit(u + f * m * step)
        w.plate(p + s * m * 19 * K + f * (-m * step * 60 + 10) * K + u * 8 * K, u, f, (24 * K, 15 * K, 54 * K), W.BLUE)
        for h in range(2):
            w.plate(p + s * m * 19 * K - f * m * step * 60 * K + v * (42 + 56 * h) * K, f, v, (26 * K, 26 * K, 54 * K), legs)
    v = W.unit(u + f * bend)
    q = p + u * 128 * K
    for h in range(2):
        w.plate(q + v * (24 + 50 * h) * K, W.unit(f - u * bend), v, ((66 + 10 * h) * K, 40 * K, 48 * K), coat)
    n = q + v * 104 * K
    w.plate(n + v * 26 * K, W.unit(f - u * bend), v, (39 * K, 39 * K, 41 * K), W.BLUE)
    w.plate(n + v * 50 * K, v, f, (62 * K, 9 * K, 62 * K), hat)
    w.plate(n + v * 62 * K, v, f, (38 * K, 16 * K, 38 * K), hat)
    for m, a in ((-1, arms[0]), (1, arms[1])):
        d = W.unit(-v * math.cos(a) + f * math.sin(a) + s * m * 0.25)
        for h in range(2):
            w.plate(n - v * 10 * K + s * m * 48 * K + d * (22 + 44 * h) * K, s, d, (20 * K, 20 * K, 42 * K), coat if h == 0 else W.BLUE)


def visitors(w):
    P = ((-0.62, 0.02, 1, B, W.BLUE, C, 0.05, (0.5, -0.4), 1.0), (0.36, -0.02, 1, C, B, A, 0.10, (0.3, 1.6), 0.98), (1.55, 0.0, -1, A, B, C, 0.0, (-0.4, 0.5), 1.05), (2.55, 0.0, 1, C, A, B, 0.1, (0.5, 0.2), 0.95))
    for t, y, e, coat, legs, hat, bend, arms, K in P:
        d = at(t, path(t) + y)
        f = turned(d, at(t + 0.05 * e, path(t + 0.05 * e)) - d)
        big(w, d * (R + 4), d, f, coat, legs, hat, bend, arms, 1.42 * K)
    d = at(0.98, path(0.98) - 0.36)                               # the one who does the trees, with nail scissors
    f = turned(d, at(0.98, -1.2) - d)
    big(w, d * (R + 4), d, f, B, A, C, 0.95, (1.3, 1.6), 1.0, 0.1)
    e = d * (R + 60) + f * 158
    for m in (-1, 1):
        w.part = "scissors"
        w.plate(e + np.cross(d, f) * m * 8, np.cross(d, f), W.unit(f + d * 0.3 * m), (9, 5, 44), C)
    d = at(-0.10, path(-0.10) + 0.375)                            # William, and he has only sat on the post office
    f = turned(d, at(-0.10, 0) - d)
    s = np.cross(d, f)
    c = d * (R + 66)
    K = 0.78
    w.part = "giant"
    for m in (-1, 1):
        w.plate(c + s * m * 24 * K + f * 34 * K + d * 14 * K, d, f, (28 * K, 27 * K, 62 * K), C)
        w.plate(c + s * m * 24 * K + f * 66 * K - d * 22 * K, f, d, (25 * K, 25 * K, 50 * K), W.BLUE)
        w.plate(c + s * m * 24 * K + f * 76 * K - d * 50 * K, d, f, (27 * K, 15 * K, 46 * K), A)
        v = W.unit(d * (1.0 if m > 0 else -0.6) + s * m * 0.7 + f * 0.3)
        w.plate(c + s * m * 40 * K + d * 78 * K + v * 24 * K, f, v, (19 * K, 19 * K, 52 * K), C if m > 0 else W.BLUE)
    for h in range(2):
        w.plate(c + d * (30 + 42 * h) * K, f, d, ((66 - 4 * h) * K, 48 * K, 40 * K), B if h else C)
    w.plate(c + d * 118 * K, f, d, (52 * K, 50 * K, 48 * K), W.BLUE)
    w.plate(c + d * 146 * K, d, f, (54 * K, 14 * K, 54 * K), C)
    d = at(-1.28, path(-1.28) + 0.42)                             # the cat, all the way down the high street
    f = turned(d, S1)
    s = np.cross(d, f)
    c = d * (R + 8)
    w.part = "cat"
    for i in range(6):
        w.plate(c + f * (i - 2.5) * 36 + d * (34 + 7 * math.sin(i)), d, f, (62 - 5 * abs(i - 2.5), 54, 33), A if i % 2 else W.BLUE)
    w.plate(c + f * 122 + d * 34, f, s, (48, 44, 58), A)
    for m in (-1, 1):
        w.plate(c + f * 120 + s * m * 18 + d * 66, f, d, (17, 9, 22), C)
        w.plate(c + f * 92 + s * m * 34 + d * 12, d, f, (19, 18, 62), W.BLUE)
    for i in range(5):
        w.plate(c - f * (118 + 16 * math.sin(0.7 * i)) + s * (18 + 34 * i) + d * 18, d, W.unit(s - f * 0.3 * math.cos(0.7 * i)), (20, 20, 33), A if i % 2 else W.BLUE)


def village(w):
    k = 0
    for i in range(400):
        t = math.tau * ((i * 0.618034) % 1.0) - math.pi
        y = -1.22 + 2.44 * ((i * 0.754878) % 1.0)
        q = abs(y - path(t))
        if q < 0.21 or q > 0.95:
            continue
        d = at(t, y)
        if any(d @ g > math.cos(0.128) for g in HOMES):
            continue
        if d @ at(-0.10, path(-0.10) + 0.375) > math.cos(0.12) or d @ at(-1.28, path(-1.28) + 0.42) > math.cos(0.30) or d @ at(0.98, path(0.98) - 0.36) > math.cos(0.16) or d @ CHURCH > math.cos(0.22):
            continue
        HOMES.append(d)
        f = turned(d, at(t, path(t)) - d)
        s = np.cross(d, f)
        c = d * (R + 4)
        H = 25 + 11 * (k % 3)
        col, roof = ((W.BLUE, C), (B, A), (W.BLUE, B), (A, C), (W.BLUE, A))[k % 5]
        for m in (-1, 1):
            w.part = "house"
            w.plate(c + f * m * 17 + d * H / 2, f, s, (H, 6, 44), col)
            w.plate(c + s * m * 22 + d * (H / 2 + 5), s, f, (H + 10, 6, 31), W.BLUE if col is not W.BLUE else B)
            w.part = "roof"
            w.plate(c + f * m * 11 + d * (H + 9), W.unit(d + f * m * 0.9), s, (31, 6, 54), roof)
        w.part = "door"
        w.plate(c + f * 22 + s * 9 + d * 9, f, d, (9, 4, 17), C if roof is not C else A)
        w.plate(c + f * 22 - s * 10 + d * 15, f, s, (9, 4, 11), W.BLUE)
        w.part = "chimney"
        w.plate(c + s * 14 + d * (H + 25), f, d, (8, 8, 15), B)
        k += 1
    for i in range(150):                                          # bonsai, mostly
        a = 2.399963 * i
        z = 1 - 2 * (i + 0.5) / 150
        d = S2 * z + (UP * math.cos(a) + S1 * math.sin(a)) * math.sqrt(1 - z * z)
        t, y = away(d)
        if abs(y - path(t)) < 0.20 or any(d @ g > math.cos(0.075) for g in HOMES) or d @ CHURCH > math.cos(0.17):
            continue
        f = turned(d, S1 + S2 * 0.1)
        s = np.cross(d, f)
        c = d * (R + 4)
        w.part = "tree"
        w.plate(c + d * 9, f, d, (6, 6, 17), B)
        w.plate(c + d * 25, d, f, (29, 17, 29), A)
        w.plate(c + d * 39, d, W.unit(f + s), (20, 12, 20), A if i % 2 else W.BLUE)


HOMES = []
CHURCH = at(0.62, 0.52)


def church(w):
    HOMES.clear()
    d = CHURCH
    f = turned(d, at(0.6, 0) - d)
    s = np.cross(d, f)
    c = d * (R + 4)
    for i in range(4):
        for m in (-1, 1):
            w.part = "church"
            w.plate(c - f * (6 + 26 * i) + s * m * 22 + d * 23, s, f, (44, 7, 24), W.BLUE if i % 2 else B)
            w.plate(c - f * (6 + 26 * i) + s * m * 12 + d * 54, W.unit(d + s * m * 1.1), f, (34, 6, 25), A)
    for h in range(4):
        for j in range(4):
            o = f * math.cos(math.tau * j / 4) + s * math.sin(math.tau * j / 4)
            w.plate(c + f * 26 + o * 15 + d * (16 + 30 * h), o, d, (29, 7, 28), (C if h == 3 else W.BLUE) if h % 2 else B)
    for h in range(4):
        for j in range(4):
            o = f * math.cos(math.tau * j / 4) + s * math.sin(math.tau * j / 4)
            w.plate(c + f * 26 + o * (13 - 3.4 * h) + d * (136 + 25 * h), W.unit(o + d * 0.13), d, (26 - 6.4 * h, 5, 24), C)
    for k in range(5):                                            # the train. It has been past four times
        for i in range(8):
            a = math.tau * (k * 0.03 + i * 0.0) if False else None
    n = 96
    for i in range(n):
        t = -math.pi + math.tau * (i + 0.5) / n
        d = at(t, path(t) - 0.235)
        g = at(t + 0.01, path(t + 0.01) - 0.235)
        f = turned(d, g - d)
        L = np.linalg.norm(at(t + 0.0327, path(t + 0.0327) - 0.235) - at(t - 0.0327, path(t - 0.0327) - 0.235)) * R
        w.part = "track"
        w.plate(d * (R + 6), d, f, (15, 5, L * 0.95), W.BLUE if i % 2 else C)
        if i % 24 < 6:
            q = i % 24
            w.part = "train"
            w.plate(d * (R + 21), d, f, (17, 22 if q else 24, L * 0.80), (C, A, W.BLUE, A, W.BLUE, B)[q])
            if q == 5:
                w.plate(d * (R + 38) + f * 6, f, d, (8, 8, 15), C)


def garden(w):
    def paint(d, i, h):
        t, y = away(d)
        q = abs(y - path(t))
        if q < 0.19:
            return ("path", W.BLUE, False, 0)
        if q > 1.0:
            return ("hedge", A if (i + h) % 3 else B, (i + h) % 2 == 0, 0)
        return ("lawn", (A, B, A, W.BLUE)[int(5 * q + 2.2 * math.sin(3 * t)) % 4], (i + 3 * h) % 7 == 0, 0)
    ground(w, lambda d: R - 2 + (52 * min(1.0, 5 * max(0, abs(away(d)[1] - path(away(d)[0])) - 1.0))), 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    visitors(w)
    church(w)
    village(w)
    garden(w)
    core(w)
    air.fill(w, "tree", "train", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="mushroom")
    land.first(w, "scissors", "door", "chimney", "train", "track", "cat", "giant", "church", "house", "roof", "tree", "path", "lawn", "hedge", "core")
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
    "whole": look(at(0.15, 0.75, 1130), at(0.0, 0.0, 560), 104, UP),
    "william": look(at(-0.12, -0.12, 600), at(-0.10, 0.40, 560), 104, at(-0.1, 0.1)),
    "street": look(at(-0.28, 0.30, 520), at(0.62, 0.50, 540), 104, at(0.2, 0.4)),
    "knees": look(at(0.72, 0.13, 545), at(0.30, 0.04, 600), 104, at(0.5, 0.1)),
    "cat": look(at(-0.92, 0.20, 600), at(-1.34, 0.45, 500), 104, at(-1.1, 0.3)),
    "far": look(-UP * 560 + S1 * 900 + S2 * 300, UP * 40, 104, UP),
}
PARTS = {"nucleus": "Signposts", "membrane": "Snowdome", "cytoplasm": ("Afterrain", "even"), "sky": "Steeples"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Charge", 4), ("OrchidMantis", "Mass", 4), ("Panorpa", "Space", 4), ("WeaverBird", "Time", 4), ("Gallus", "Charge", 4))]
HIVES = []
