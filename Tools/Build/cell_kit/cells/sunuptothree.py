"""A village with a mountain on its south side, which gets the sun again on the third of February.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sunuptothree"
SEED = 4128
NAME = "It Comes at Ten and Goes at Three"
DESCRIPTION = "Three huge mirrors on top of a mountain, turning to follow the sun and sending one bright beam down into the square of a dark village, where everybody has put out a chair."
ORIGIN = {
    "maker": "a village in the bottom of a valley, and a big hill in the way",
    "today": "three mirrors, and a small motor to turn them",
    "needs": "sun glasses. Nobody had any",
}
G0 = 456.0
H = W.frame([0.23, 0.94, 0.25], [0.92, 0.03, -0.39])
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
F, S = X, Z                                                       # the hill is at -F, and the village is at the bottom of it
R = 456.0
TOP = W.unit(UP * 0.80 - F * 0.60)
SQUARE = W.unit(UP * 0.62 + F * 0.78)


def rise(d):
    """One hill, and it is the wrong one"""
    a = math.acos(max(-1.0, min(1.0, d @ TOP)))
    v = max(0.0, 1 - a / 0.88)
    k = 1 + 0.16 * math.sin(5 * math.atan2(d @ S, d @ UP) + 9 * a)
    return R + 300 * v ** 1.35 * (k if a > 0.1 else 1)


def mirror(w, k):
    """They all look at the sun, and then they all look at us."""
    z = (k - 1) * 172
    base = TOP * rise(TOP) + S * z
    base = W.unit(base) * (rise(W.unit(base)) + 2)
    c = base + UP * 176
    goal = SQUARE * (R + 40)
    n = W.unit(W.unit(goal - c) + W.unit(UP * 0.86 - F * 0.36 + S * 0.36) * 0.9)
    a = W.unit(np.cross(n, UP))
    b = np.cross(a, n)
    for i in range(5):
        for j in range(5):
            w.part = "mirror"
            w.plate(c + a * (i - 2) * 38 + b * (j - 2) * 38, n, a, (36, 7, 36), A)
    for i in range(5):
        for m in (-1, 1):
            w.part = "frame"
            w.plate(c + a * m * 99 + b * (i - 2) * 38, a, b, (13, 10, 36), C)
            w.plate(c + b * m * 99 + a * (i - 2) * 38, b, a, (13, 10, 36), C)
    v = W.unit(c - n * 16 - base)
    L = np.linalg.norm(c - n * 16 - base)
    for h in range(4):
        w.part = "mast"
        w.plate(base + v * L * (h + 0.5) / 4, F, v, (26 - 3 * h, 26 - 3 * h, L / 4 * 0.95), B)
    for m in (-1, 1):
        w.plate(base + UP * 34 + a * m * 34 - b * 6, F, W.unit(UP - a * m * 0.9), (11, 11, 74), B)
    for i in range(4):                                            # one of them is always being cleaned
        if k == 1:
            w.part = "ladder"
            w.plate(c - b * 118 + a * 42 + n * 24 + b * i * 34, n, b, (4, 4, 32), W.BLUE)
            w.plate(c - b * 118 + a * 66 + n * 24 + b * i * 34, n, b, (4, 4, 32), W.BLUE)
            w.plate(c - b * 118 + a * 54 + n * 24 + b * (i * 34 + 6), n, a, (4, 4, 20), W.BLUE)
    if k == 1:
        w.part = "cleaner"
        person(w, c + a * 54 + n * 33 - b * 62, W.unit(b + n * 0.1), -n, C, B, (2.5, 2.2), 0.72)
    # and down it comes
    p, q = c + n * 40, goal + S * (k - 1) * 34
    d = W.unit(q - p)
    L = np.linalg.norm(q - p)
    e1 = W.unit(np.cross(d, S))
    e2 = np.cross(d, e1)
    m = round(L / 62)
    for i in range(m):
        t = (i + 0.5) / m
        r = 58 - 22 * t
        for j in range(4):
            g = math.tau * j / 4 + math.pi / 4
            o = e1 * math.cos(g) + e2 * math.sin(g)
            w.part = "sunbeam"
            w.plate(p + (q - p) * t + o * r, o, d, (7, 5, L / m * 0.82), C if k != 1 else W.BLUE)


def mirrors(w):
    for k in range(3):
        mirror(w, k)


def square(w):
    d0 = SQUARE
    f = turned(d0, TOP)
    s = np.cross(d0, f)
    for r in range(4):                                            # it is about as big as a tennis court, and it is ours
        n = max(1, 8 * r)
        for j in range(n):
            g = math.tau * j / n
            o = f * math.cos(g) + s * math.sin(g)
            d = W.unit(d0 + o * 0.103 * r)
            w.part = "sunny"
            w.plate(d * (R + 11), d, turned(d, np.cross(d, o)) if r else f, (44, 11, 44), C if (r + j) % 2 or r == 3 else A)
    k = 0
    for r, n in ((0.10, 5), (0.20, 11), (0.30, 16)):
        for j in range(n):
            g = math.tau * (j + 0.5 * k) / n
            o = f * math.cos(g) + s * math.sin(g)
            d = W.unit(d0 + o * r)
            u = d
            v = turned(d, f)
            t = np.cross(u, v)
            c = d * (R + 18)
            if (j + int(r * 10)) % 3:                             # a deck chair, brought up from the cellar
                w.part = "chair"
                b = W.unit(u * 0.75 - v)
                w.plate(c + u * 21 + v * 9, W.unit(u + v * 0.25), v, (34, 5, 36), (A, B)[j % 2])
                w.plate(c + u * 40 - v * 24, W.unit(np.cross(b, t)), b, (34, 5, 46), (A, B)[j % 2])
                for m in (-1, 1):
                    w.plate(c + u * 12 + t * m * 20, t, W.unit(v + u * 0.55), (5, 5, 46), W.BLUE)
                w.part = "sitter"
                w.plate(c + u * 52 - v * 14, W.unit(np.cross(b, t)), b, (24, 13, 36), (B, W.BLUE, A)[j % 3])
                w.plate(c + u * 78 - v * 30, u, v, (17, 17, 17), W.BLUE)
                w.plate(c + u * 79 - v * 20, v, t, (6, 4, 17), B)
                w.plate(c + u * 31 + v * 16, u, v, (18, 9, 38), W.BLUE)
            else:
                w.part = "sitter"
                person(w, c, u, v, (A, W.BLUE, B)[j % 3], (B, C, A)[j % 3], ((2.7, 2.7), (0.5, 2.4))[j % 2], 0.66)
            k += 1


HOUSES = []


def village(w):
    HOUSES.clear()
    for k in range(320):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = F * z + (S * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z)
        if math.acos(max(-1, min(1, d @ TOP))) < 0.95 or d @ SQUARE > math.cos(0.47) or any(d @ e > math.cos(0.20) for e in HOUSES) or d @ UP < -0.55:
            continue
        HOUSES.append(d)
        n = len(HOUSES)
        f = turned(d, SQUARE)
        s = np.cross(d, f)
        c = d * (R + 1)
        H = 2 + n % 2
        for h in range(H):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 32 + d * (23 + 45 * h), f, s, (43, 7, 74), W.BLUE if n % 3 else B)
                w.plate(c + s * m * 40 + d * (23 + 45 * h), s, f, (43, 7, 56), W.BLUE if n % 3 else B)
                w.part = "window"                                 # they still have the lights on
                w.plate(c + f * 39 + s * m * 18 + d * (24 + 45 * h), f, d, (17, 5, 21), A)
        for m in (-1, 1):
            w.part = "roof"
            w.plate(c + s * m * 23 + d * (45 * H + 15), W.unit(d + s * m * 0.85), f, (60, 8, 84), B if n % 3 else W.BLUE)
            w.plate(c + s * m * 25 + d * (45 * H + 27), W.unit(d + s * m * 0.85), f, (54, 9, 78), W.BLUE)
    for k in range(120):
        g = 2.399963 * k
        a = 0.26 + 0.78 * ((k * 0.377) % 1.0)
        d = W.unit(TOP * math.cos(a) + (turned(TOP, UP) * math.cos(g) + S * math.sin(g)) * math.sin(a))
        if d @ SQUARE > math.cos(0.40):
            continue
        c = d * rise(d)
        u = W.unit(d + UP * 0.6)
        f = turned(u, S)
        s = np.cross(u, f)
        for h in range(3):
            for j in range(3):
                q = math.tau * (j + 0.5 * h) / 3
                o = f * math.cos(q) + s * math.sin(q)
                w.part = "fir"
                w.plate(c + u * (28 + 30 * h) + o * (17 - 4 * h), W.unit(o + u * 0.5), W.unit(u - o * 0.5), (35 - 8 * h, 7, 44), A if h < 2 else W.BLUE)

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ TOP)))
        if a < 0.34:
            return ("snow", W.BLUE, False, 0)
        if a < 0.90:
            return ("hill", B if (i // 2 + h) % 3 else W.BLUE, (i + 2 * h) % 4 == 0, 0)
        return ("valley", (W.BLUE, B, W.BLUE, A)[(i // 2 + h // 2) % 4], (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: rise(d) - 3, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    mirrors(w)
    square(w)
    village(w)
    core(w)
    air.fill(w, "tree", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="sheep")
    land.first(w, "cleaner", "mirror", "frame", "ladder", "mast", "sitter", "chair", "sunny", "sunbeam", "window", "roof", "house", "fir", "snow", "hill", "valley", "core")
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
    "whole": look(S * 900 + UP * 640 + F * 200, UP * 480, 104, UP),
    "mirrors": look(TOP * 900 + F * 330 + UP * 60 + S * 90, TOP * 900 + S * 10, 104, UP),
    "square": look(SQUARE * 700 + S * 220 + UP * 30, SQUARE * 500, 104, SQUARE),
    "beam": look(TOP * 940 + UP * 70, SQUARE * 480, 104, UP),
    "up": look(SQUARE * 545 + F * 90 + S * 30, TOP * 900, 104, SQUARE),
    "far": look(F * 1000 + UP * 480 - S * 420, UP * 440, 104, UP),
}
PARTS = {"nucleus": "Orrery", "membrane": "Snowdome", "cytoplasm": ("Chimneys", "streams"), "sky": "Sierra"}
FLORA = [
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "DragonTree", "element": "Time", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.8},
    {"species": "QuiverTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Warthog", "Time", 4), ("Myrmecocystus", "Mass", 4), ("DesertLocust", "Space", 4), ("Basilisk", "Charge", 4), ("Ostrich", "Charge", 2))]
HIVES = []
