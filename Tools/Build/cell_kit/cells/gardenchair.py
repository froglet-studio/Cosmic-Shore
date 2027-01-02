"""He had a garden chair, forty-two balloons and a plan, and the plan was to go up a little bit.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "gardenchair"
SEED = 4132
NAME = "He Only Wanted to See Over the Fence"
DESCRIPTION = "A man in a garden chair tied to a great bunch of weather balloons, much higher than he had meant to be, with two aeroplanes going round him and the pilots looking."
ORIGIN = {
    "maker": "a back garden, and a fence that was a bit too high",
    "today": "forty-two balloons, the sort that they use for the weather",
    "needs": "a way to come down. He had thought about that part least",
}
G0 = 456.0
H = W.frame([0.23, 0.95, 0.21], [0.91, 0.0, -0.41])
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
R = 466.0
SEAT = UP * 700


def globe(w, c, r, col, seed):
    for h in range(4):
        t = (-0.78, -0.27, 0.27, 0.78)[h]
        q = math.sqrt(1 - t * t)
        n = (4, 7, 7, 4)[h]
        for j in range(n):
            g = math.tau * (j + 0.5 * h) / n + seed
            o = (F * math.cos(g) + S * math.sin(g)) * q + UP * t
            w.part = "balloon"
            w.plate(c + o * r, o, turned(o, UP), (r * 0.60, 7, math.tau * r * q / n * 0.80), col)
    w.part = "knot"
    w.plate(c - UP * (r + 7), F, UP, (9, 9, 12), W.BLUE)


def balloons(w):
    k = 0
    P = []
    for h in range(6):
        n = (3, 7, 10, 10, 7, 4)[h]
        r = (52, 128, 176, 178, 132, 62)[h]
        for j in range(n):
            g = math.tau * (j + 0.5 * h) / n + 0.3 * h
            c = UP * (868 + 47 * h + 13 * math.sin(3 * j + h)) + (F * math.cos(g) + S * math.sin(g)) * (r + 8 * math.sin(5 * j))
            if np.linalg.norm(c) > 1140 or any(np.linalg.norm(c - p) < 72 for p in P):
                continue
            P.append(c)
            globe(w, c, 34 + 3 * (k % 2), (C, A, W.BLUE, C, B, A)[k % 6], k)
            k += 1
    for k, c in enumerate(P):                                     # every one of them tied on with a proper knot
        a, b = SEAT + UP * 66 + F * (24 if k % 2 else -24) + S * (24 if k // 2 % 2 else -24), c - UP * 48
        n = max(1, round(np.linalg.norm(b - a) / 62))
        for j in range(n):
            w.part = "string"
            w.plate(a + (b - a) * (j + 0.5) / n, turned(W.unit(b - a), F), W.unit(b - a), (3, 3, np.linalg.norm(b - a) / n * 0.95), W.BLUE)


def chair(w):
    c = SEAT
    w.part = "chair"
    for i in range(5):                                            # an ordinary one. It folds
        w.plate(c + F * (i - 2) * 14, UP, S, (12, 5, 62), C if i % 2 else W.BLUE)
        v = W.unit(UP - F * 0.32)
        w.plate(c - F * 34 + v * (14 + 15 * i), W.unit(F + UP * 0.32), S, (13, 5, 62), C if i % 2 else W.BLUE)
    for m in (-1, 1):
        for e in (-1, 1):
            w.plate(c + S * m * 35 + F * e * 5 - UP * 23, S, W.unit(UP - F * e * 1.0), (6, 6, 66), A)
        w.plate(c + S * m * 35 + UP * 27 + F * 3, UP, F, (9, 6, 74), A)
        for e in (-1, 1):
            w.plate(c + S * m * 35 + F * e * 27 + UP * 47, S, UP, (6, 6, 38), A)
    w.part = "him"                                                # with sandwiches, and a radio, and something to pop them with
    w.plate(c - F * 11 + UP * 36, W.unit(F + UP * 0.2), W.unit(UP - F * 0.2), (36, 22, 47), B)
    w.plate(c - F * 17 + UP * 74, F, UP, (23, 23, 24), W.BLUE)
    w.plate(c - F * 17 + UP * 89, UP, F, (30, 9, 30), C)
    for m in (-1, 1):
        w.plate(c + F * 17 + S * m * 11 + UP * 13, UP, F, (15, 14, 42), W.BLUE)
        w.plate(c + F * 42 + S * m * 11 - UP * 12, F, UP, (13, 13, 44), W.BLUE)
        w.plate(c + F * 50 + S * m * 11 - UP * 37, UP, F, (13, 9, 27), B)
        w.plate(c - F * 1 + S * m * 25 + UP * 41, S, W.unit(F - UP * 0.25), (10, 10, 38), B)
    w.part = "jug"
    for k in range(9):
        g = math.tau * k / 9
        w.plate(c + (F * math.cos(g) + S * math.sin(g)) * 47 - UP * (54 + 9 * (k % 2)), F * math.cos(g) + S * math.sin(g), UP, (17, 17, 26), A if k % 2 else W.BLUE)


def aeroplane(w, a, y, r, way, col):
    """There was nothing about this in the training."""
    o = F * math.cos(a) + S * math.sin(a)
    f = W.unit((S * math.cos(a) - F * math.sin(a)) * way)
    u = W.unit(UP - o * 0.45)
    s = np.cross(u, f)
    c = UP * y + o * r
    K = 1.5
    for i in range(6):
        t = i - 2.5
        q = 1 - 0.09 * max(0, -t) ** 1.6 - (0.25 if i == 5 else 0)
        for j in range(5):
            if j == 1 and i in (3, 4):
                continue
            g = math.tau * (j + 0.25) / 5
            e = s * math.cos(g) + u * math.sin(g)
            w.part = "plane"
            w.plate(c + f * t * 31 * K + e * 19 * K * q, e, f, (22 * K * q, 6, 30 * K), col if j % 2 else W.BLUE)
    for m in (-1, 1):
        for i in range(3):
            w.part = "plane"
            w.plate(c + f * 16 * K + s * m * (34 + 33 * i) * K - u * 5 * K, u, s, (37 * K - 5 * i, 7, 32 * K), col if i != 1 else W.BLUE)
        w.plate(c - f * 80 * K + s * m * 24 * K + u * 8 * K, u, s, (22 * K, 6, 32 * K), col)
    w.plate(c - f * 82 * K + u * 27 * K, s, u, (25 * K, 6, 35 * K), col)
    for j in range(3):
        g = math.tau * j / 3 + a
        e = s * math.cos(g) + u * math.sin(g)
        w.part = "airscrew"
        w.plate(c + f * 96 * K + e * 17 * K, W.unit(f + np.cross(f, e) * 0.5), e, (8 * K, 5, 27 * K), A)
    w.part = "pilot"
    w.plate(c + f * 32 * K + u * 22 * K, W.unit(-o + u * 0.4), u, (13 * K, 13 * K, 17 * K), W.BLUE)
    w.plate(c + f * 32 * K + u * 32 * K, u, f, (15 * K, 7 * K, 15 * K), B)
    for i in range(7):
        b = a - way * (0.42 + 0.13 * i)
        q = F * math.cos(b) + S * math.sin(b)
        w.part = "trail"
        w.plate(UP * (y - 2 * i) + q * r, UP, S * math.cos(b) - F * math.sin(b), (15 + 2 * i, 8, 36), W.BLUE)


def sky(w):
    balloons(w)
    chair(w)
    aeroplane(w, 0.55, 790, 390, 1, C)
    aeroplane(w, 3.60, 660, 440, 1, B)
    for k in range(7):                                            # a few geese, who are not surprised by anything
        t = abs(k - 3)
        c = UP * (610 + 6 * t) + S * (330) + F * (k - 3) * 44 - S * -26 * t
        f = -S
        w.part = "goose"
        w.plate(c, UP, f, (13, 13, 36), W.BLUE)
        w.plate(c + f * 32, UP, f, (7, 7, 30), B)
        for m in (-1, 1):
            w.plate(c + F * m * 27 + UP * 6, W.unit(UP - F * m * 0.35), F, (17, 5, 40), W.BLUE)


def garden(d):
    """whose garden is it?"""
    a = math.atan2(d @ S, d @ F)
    return int((d @ UP + 1) * 7.0), int((a + math.pi) / math.tau * max(4, round(20 * math.sqrt(max(0.0, 1 - (d @ UP) ** 2)))))


def town(w):
    for row in range(1, 14):
        lat = math.pi / 2 - math.pi * row / 14
        n = max(3, round(17 * math.cos(lat)))
        for k in range(n):
            a = math.tau * (k + 0.5 * (row % 2)) / n
            d = UP * math.sin(lat) + (F * math.cos(a) + S * math.sin(a)) * math.cos(lat)
            f = turned(d, UP * (1 if row % 2 else -1))
            s = np.cross(d, f)
            c = d * (R + 1) + f * 12
            j = row * 5 + k
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 21 + d * 19, f, s, (35, 6, 56), W.BLUE)
                w.plate(c + s * m * 31 + d * 19, s, f, (35, 6, 36), W.BLUE)
                w.part = "roof"
                w.plate(c + f * m * 14 + d * 46, W.unit(d + f * m * 0.8), s, (35, 6, 70), (C, B, A)[j % 3])
                w.part = "fence"                                  # that is the fence, there
                w.plate(d * (R + 9) + s * m * 55 - f * 23, s, f, (17, 4, 72), W.BLUE if j % 2 else B)
            g = c - f * 58
            if j % 4 == 0:
                w.part = "pool"
                w.plate(g + d * 3, d, f, (36, 8, 42), A)
                w.plate(g + d * 3 + s * 27, d, f, (13, 9, 42), W.BLUE)
            elif j % 4 == 1:
                w.part = "tree"
                w.plate(g + d * 14, f, d, (8, 8, 26), B)
                for e in range(3):
                    o = f * math.cos(2.1 * e) + s * math.sin(2.1 * e)
                    w.plate(g + d * 40 + o * 12, W.unit(o + d * 0.7), np.cross(d, o), (27, 8, 27), A)
            elif j % 4 == 2:
                w.part = "person"
                person(w, g, W.unit(d - f * 0.1), W.unit(-f + UP * 0.2), (C, A, B)[j % 3], (B, C, A)[j % 3], (2.6, 0.5), 0.40)
            else:
                w.part = "washing"
                for e in (-1, 0, 1):
                    w.plate(g + s * e * 21 + d * 26, f, d, (17, 4, 24), (C, W.BLUE, B)[e + 1])
                w.plate(g + d * 40, f, s, (4, 4, 74), W.BLUE)

    def paint(d, i, h):
        return ("lawn", (A, W.BLUE, B, W.BLUE, C)[sum(garden(d)) % 5], (i + 2 * h) % 5 == 0, 0)
    ground(w, lambda d: R - 3, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sky(w)
    town(w)
    core(w)
    air.fill(w, "chair", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="mushroom")
    land.first(w, "him", "jug", "chair", "string", "knot", "balloon", "pilot", "airscrew", "plane", "trail", "goose", "person", "washing", "pool", "tree", "fence", "roof", "house", "lawn", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 900, UP * 760, 104, UP),
    "him": look(SEAT + F * 215 + S * 70 + UP * 20, SEAT + UP * 40, 104, UP),
    "up": look(SEAT + UP * 118 + F * 34, UP * 1010 - F * 10, 104, F),
    "pilot": look(F * 200 + S * 390 + UP * 850, UP * 760, 104, UP),
    "down": look(UP * 905 - F * 320 + S * 60, SEAT * 0.9, 104, F),
    "far": look(S * -960 + UP * 640 + F * 160, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Chairs", "membrane": "Upperiscope", "cytoplasm": ("Teatime", "streams"), "sky": "Balloons"}
FLORA = [
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "OakSprig", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cicada", "Charge", 5), ("Yi", "Space", 4), ("Drongo", "Time", 4), ("Owlfly", "Mass", 4), ("Draco", "Space", 4))]
HIVES = []
