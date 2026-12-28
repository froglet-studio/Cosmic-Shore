"""A lighthouse in a storm with a wave bigger than it is breaking all the way round it, and the keeper at the door.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlycameout"
SEED = 4082
NAME = "He Only Came Out to See What the Noise Was"
DESCRIPTION = "He has got the door open and a cup of tea. He is going to shut the door now."
ORIGIN = {
    "maker": "a storm that had come three thousand miles without meeting anybody",
    "today": "one tower, as thick as a house at the bottom",
    "needs": "a cup of tea",
}
G0 = 456.0
H = W.frame([0.23, 0.93, 0.29], [0.89, 0.02, -0.45])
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


UP = Y                                                            # the tower. The wave has come from S1
S1, S2 = X, Z
R = 470.0
HEAD = 1010.0


def around(b):
    return S1 * math.cos(b) + S2 * math.sin(b)


def at(a, b, r=1.0):
    return (UP * math.cos(a) + around(b) * math.sin(a)) * r


def fat(z):
    """An oak tree upside down is what they were thinking of."""
    return 40 + 34 * (1 - z) ** 2.6


def tower(w):
    n, m = 11, 12
    H = (HEAD - 110 - R) / n
    for h in range(n):
        for j in range(m):
            g = math.tau * (j + 0.5 * (h % 2)) / m
            o = around(g)
            if h == 1 and o @ S1 < -0.93:                         # the door is on the other side, thank goodness
                continue
            r = fat((h + 0.5) / n)
            w.part = "tower"
            w.plate(UP * (R + 6 + H * (h + 0.5)) + o * r, o, UP, (math.tau * r / m * 0.88, 11, H * 0.95), C if (h // 2) % 2 else W.BLUE)
    w.part = "gallery"
    z = HEAD - 104
    for j in range(12):
        o = around(math.tau * j / 12)
        w.plate(UP * z + o * 58, UP, np.cross(UP, o), (36, 9, 28), B)
        w.plate(UP * (z + 28) + o * 74, o, np.cross(UP, o), (5, 5, 36), C)
        w.plate(UP * (z + 15) + o * 74, o, UP, (5, 5, 24), C)
    w.part = "lamp"
    for j in range(8):
        o = around(math.tau * (j + 0.5) / 8)
        w.plate(UP * (z + 44) + o * 30, o, UP, (5, 5, 70), W.BLUE)
        w.plate(UP * (z + 92) + o * 19, W.unit(o + UP * 0.9), W.unit(UP - o * 0.9), (13, 6, 40), C)
    w.plate(UP * (z + 44), S1, UP, (26, 26, 42), C)
    for m2 in (-1, 1):                                            # round it goes, whatever happens
        v = W.unit(S2 * m2 + S1 * 0.35 * m2)
        for i in range(9):
            for k in (-1, 0, 1):
                if (i + k) % 2:
                    continue
                w.part = "beam"
                w.plate(UP * (z + 44 + 7 * k * (1 + 0.35 * i)) + v * (66 + 38 * i), UP, v, (9 + 3.4 * i, 5, 34), C if k else W.BLUE)


def keeper(w):
    o = -S1
    z = R + 6 + (HEAD - 110 - R) / 11 * 1.0
    r = fat(0.12)
    w.part = "step"
    for h in range(5):
        w.plate(UP * (z - 7 - 14 * h) + o * (r + 18 + 17 * h), UP, S2, (17, 11, 58), W.BLUE if h % 2 else B)
    w.part = "person"
    person(w, UP * z + o * (r + 14), UP, W.unit(o + S2 * 0.5), C, B, (1.5, 0.6), 0.62)
    w.part = "door"
    w.plate(UP * (z + 34) + o * (r + 12) + S2 * 32, S2, UP, (30, 6, 62), A)


def crest(b):
    """How high it stands at b, and how far out. It has gone round both sides and it is about to meet itself."""
    q = abs(math.atan2(math.sin(b), math.cos(b))) / math.pi
    return (24 + 530 * (0.5 + 0.5 * math.cos(math.pi * min(1.0, 1.12 * q))) ** 0.85) * (0.94 + 0.06 * math.sin(9 * b)), 196 + 34 * q + 12 * math.sin(7 * b)


def wave(w):
    n, m = 58, 11
    for i in range(n):
        b = math.tau * (i + 0.5) / n
        H, r0 = crest(b)
        o = around(b)
        P = []
        for h in range(m + 1):
            z = h / m
            r = r0 + (120 + 0.10 * H) * (1 - z) ** 2.6 + 0.07 * H * math.sin(math.pi * z) - 0.21 * H * (max(0.0, z - 0.68) / 0.32) ** 1.5
            y = H * math.sin(math.pi / 2 * min(1.0, z / 0.86)) ** 1.15 - 0.10 * H * max(0.0, z - 0.86) / 0.14
            p = UP * R + o * r
            d = W.unit(p)
            base = d * (R + 4)
            P.append(base + UP * y)
        for h in range(m):
            a, c = P[h], P[h + 1]
            L = np.linalg.norm(c - a)
            if L < 8:
                continue
            v = W.unit(c - a)
            e = np.cross(UP, o)
            r = min(abs(a @ o), abs(c @ o))
            w.part = "wave"
            w.plate((a + c) / 2, W.unit(np.cross(e, v)), v, (math.tau * r / n * 0.90, 8, L * 0.95), W.BLUE if h > m - 3 or (i * 2 + 3 * h) % 7 == 0 else (A, A, B, A, A, W.BLUE, A, C)[(i + h // 5) % 8])
        k = 3 + round(H / 170)
        for j in range(k):                                        # with fingers on
            p = P[-1] - o * (7 + 11 * j) + UP * (12 + 30 * j - 7 * j * j) + np.cross(UP, o) * 7 * math.sin(3 * i + 2 * j)
            w.part = "foam"
            w.plate(p, W.unit(o + UP * 0.3), W.unit(UP * (1 - 0.45 * j) - o * 0.6), (11 - j, 8, 26), W.BLUE if (i + j) % 3 else A)


def sea(w):
    def rise(d):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        if a < 0.62:
            return R - 14
        return R + 40 * math.sin(6.2 * a + 1.2 * math.sin(2 * math.atan2(d @ S2, d @ S1))) + 12 * math.sin(9 * (d @ S1) + 5 * (d @ S2))

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        if a < 0.17:
            return ("rock", B, False, 0)
        z = rise(d) - R
        if a > 0.3 and abs(d @ W.unit(S2 + S1 * 0.35)) < 1.0 and abs(d @ W.unit(S1 - S2 * 0.35)) < 0.15:
            return ("glint", C, False, 0)                         # where the light has just been
        return ("sea", W.BLUE if z > 32 else (A if z > -14 else B), z < -30, 0)
    ground(w, rise, 48, paint)
    for k in range(30):
        b = 2.399963 * k
        a = 0.09 + 0.10 * ((k * 0.618) % 1.0)
        d = at(a, b)
        w.part = "rock"
        w.plate(d * (R + 7), W.unit(d + around(b) * 0.8 * math.sin(k)), W.unit(around(b) + UP * 0.4), (36, 28, 42), B if k % 3 else W.BLUE)
    for k in range(26):                                           # gulls. They do not mind
        b = 0.9 * k
        a = 0.75 + 0.5 * ((k * 0.7549) % 1.0)
        d = at(a, b)
        f = np.cross(UP, around(b))
        s = np.cross(d, turned(d, f))
        c = d * (700 + 120 * ((k * 0.618) % 1.0))
        w.part = "gull"
        w.plate(c, d, turned(d, f), (9, 9, 30), W.BLUE)
        for m in (-1, 1):
            w.plate(c + s * m * 20 + d * 7, W.unit(d - s * m * 0.5), W.unit(s * m + d * 0.5), (12, 4, 34), W.BLUE)
            w.plate(c + s * m * 44 + d * 11, W.unit(d + s * m * 0.35), W.unit(s * m - d * 0.35), (9, 4, 22), C)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    keeper(w)
    tower(w)
    wave(w)
    sea(w)
    core(w)
    air.fill(w, "anchor", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "person", "door", "lamp", "beam", "gallery", "step", "tower", "foam", "gull", "wave", "rock", "glint", "sea", "core")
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
    "whole": look(-S1 * 520 + UP * 860 + S2 * 700, UP * 720, 104, UP),
    "front": look(-S1 * 640 + UP * 640 - S2 * 130, UP * 760, 104, UP),
    "door": look(UP * (R + 80) - S1 * 215 + S2 * 60, UP * (R + 130), 104, UP),
    "inside": look(UP * (R + 120) + around(2.2) * 105, UP * (R + 330) + around(0.4) * 60, 104, UP),
    "lamp": look(UP * 1100 - S1 * 190, UP * 800 + S1 * 40, 104, UP),
    "far": look(S1 * 900 + UP * 700 + S2 * 420, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Lightkeepers", "membrane": "Breakers", "cytoplasm": ("Overboard", "streams"), "sky": "Comeforsomebody"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Albatross", "Space", 2), ("Tursiops", "Charge", 2), ("WhaleShark", "Mass", 2), ("SpanishDancer", "Time", 4), ("Eunice", "Charge", 4))]
HIVES = []
