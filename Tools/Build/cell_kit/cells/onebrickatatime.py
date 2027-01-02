"""The tallest factory chimney there is, coming down one brick at a time from the top, with two men sitting on it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onebrickatatime"
SEED = 4090
NAME = "You Are Sitting on the Next One"
DESCRIPTION = "Steeplejacks. The ladders are tied to the side, they drop each brick down the middle, and it has been smaller every evening since March."
ORIGIN = {
    "maker": "a mill that shut, and a chimney that did not know",
    "today": "two men, a plank, and one hammer each",
    "needs": "somebody at the bottom, counting",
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


UP = Y                                                            # it is the tallest one, and it is hollow
S1, S2 = X, Z
R = 470.0
TOP = 1062.0


def around(b):
    return S1 * math.cos(b) + S2 * math.sin(b)


def at(a, b, r=1.0):
    return (UP * math.cos(a) + around(b) * math.sin(a)) * r


def fat(z):
    return 104 - 38 * z ** 0.8


ROWS = 34
ROUND = 16


def chimney(w):
    H = (TOP - R) / ROWS
    for h in range(ROWS):
        z = (h + 0.5) / ROWS
        r = fat(z)
        for j in range(ROUND):
            g = math.tau * (j + 0.5 * (h % 2)) / ROUND
            o = around(g)
            if h < 6 and o @ S1 > 0.86:                           # the way in
                continue
            if h == ROWS - 1 and j > 9 or h == ROWS - 2 and j > 13:
                continue                                          # they got as far as here yesterday
            w.part = "chimney"
            w.plate(UP * (R + H * (h + 0.5)) + o * r, o, UP, (math.tau * r / ROUND * 0.92, 11, H * 0.92), W.BLUE if h % 8 in (3, 4) else (C if (h * 5 + j * 3) % 11 else B))
    for h in (11, 22):                                            # iron, round the middle, in case
        for j in range(ROUND):
            o = around(math.tau * (j + 0.25) / ROUND)
            w.part = "band"
            r = fat(h / ROWS) + 11
            w.plate(UP * (R + H * h) + o * r, o, np.cross(UP, o), (12, 7, math.tau * r / ROUND * 0.95), A)


def ladder(w):
    b = 2.2
    o = around(b)
    s = np.cross(UP, o)
    n = 40
    for i in range(n):
        z = (i + 0.5) / n
        c = UP * (R + (TOP - R) * z) + o * (fat(z) + 20)
        for m in (-1, 1):
            w.part = "ladder"
            w.plate(c + s * m * 13, o, UP, (5, 5, (TOP - R) / n * 0.96), A)
        w.plate(c, UP, s, (5, 5, 20), W.BLUE)
    for z, k in ((0.30, 0), (0.62, 1)):                           # tea
        c = UP * (R + (TOP - R) * z) + o * (fat(z) + 33)
        w.part = "person"
        person(w, c, UP, -o, (C, B)[k], (B, C)[k], (2.6, 2.9), 0.50)


def men(w):
    z = TOP - 14
    w.part = "plank"
    for j in range(9):
        g = math.tau * (j + 0.2) / 14 + 0.3
        o = around(g)
        w.plate(UP * (z - 24) + o * 102, UP, np.cross(UP, o), (42, 7, 43), W.BLUE if j % 2 else A)
        w.plate(UP * (z - 46) + o * 90, W.unit(np.cross(UP, o)), W.unit(UP + o * 0.9), (6, 6, 42), W.BLUE)
    for k, g in enumerate((0.9, 1.75)):                           # and this is what they are sitting on
        o = around(g)
        s = np.cross(UP, o)
        c = UP * (TOP + 4) + o * 66
        w.part = "man"
        w.plate(c + UP * 21, o, UP, (26, 16, 36), (A, B)[k])
        w.plate(c + UP * 49, o, UP, (17, 17, 17), W.BLUE)
        w.plate(c + UP * 60 + o * 3, UP, o, (22, 7, 27), (B, A)[k])
        for m in (-1, 1):
            w.plate(c + s * m * 8 + o * 19 + UP * 4, UP, o, (11, 11, 34), (B, C)[k])
            w.plate(c + s * m * 8 + o * 37 - UP * 14, o, UP, (10, 10, 32), W.BLUE)
        v = W.unit(UP * (1.0 if k else -0.2) + s * 0.6 - o * 0.3)
        w.plate(c + s * 17 + UP * 34 + v * 14, o, v, (8, 8, 32), W.BLUE)
        w.plate(c + s * 17 + UP * 34 + v * 40, o, v, (5, 5, 26), C)
        w.plate(c + s * 17 + UP * 34 + v * 54, v, s, (9, 9, 20), A)


def bricks(w):
    for k in range(30):                                           # straight down the middle. You are supposed to shout
        z = ((k + 0.5) / 30) ** 1.7
        g = 2.399963 * k
        p = UP * (TOP - 20 - (TOP - R - 60) * z) + around(g) * 24
        o = W.unit(around(1.7 * k) + UP * math.sin(3 * k))
        w.part = "brick"
        w.plate(p, o, W.unit(np.cross(o, UP) + 0.01 * S1), (15, 12, 27), C if k % 3 else W.BLUE)
    for k in range(64):
        g = 2.399963 * k
        r = 11 * math.sqrt(k + 0.5)
        x = around(g) * r + S1 * 24
        o = W.unit(UP + around(1.3 * k) * 0.8)
        w.part = "heap"
        w.plate(UP * (R + 4 + max(0, 46 - 0.55 * r)) + x, o, W.unit(np.cross(o, around(k))), (17, 14, 30), C if k % 4 else B)


def town(w):
    for r in range(5):                                            # rows, back to back, all the way up and down
        a = 0.52 + 0.30 * r
        n = max(6, round(math.tau * math.sin(a) * R / 74))
        for j in range(n):
            b = math.tau * (j + 0.5) / n
            if abs(math.atan2(math.sin(b), math.cos(b))) < (0.42 if r == 0 else 0.13) or (j + 2 * r) % 9 == 4:
                continue
            d = at(a, b)
            f = turned(d, UP - d)
            s = np.cross(d, f)
            c = d * (R + 2)
            H = 56 + 8 * ((j + r) % 2)
            w.part = "house"
            for m in (-1, 1):
                w.plate(c + f * m * 25 + d * H / 2, f, d, (67, 7, H), (C, W.BLUE, C, B)[(j + r) % 4])
                w.part = "roof"
                w.plate(c + f * m * 15 + d * (H + 12), W.unit(d + f * m * 0.8), s, (40, 7, 70), W.BLUE if (j + r) % 3 else B)
                w.part = "house"
            w.part = "door"
            w.plate(c + f * 31 + s * 18 + d * 17, f, d, (16, 5, 32), (A, C, B)[(j + r) % 3])
            w.plate(c + f * 31 - s * 14 + d * 36, f, d, (19, 5, 19), W.BLUE)
            w.part = "pot"
            w.plate(c + s * 24 + d * (H + 34), f, d, (15, 15, 26), C)
            if j % 3 == 0:
                for i in range(4):
                    g = 2.4 * i
                    w.part = "smoke"
                    w.plate(c + s * (24 + 9 * i) + d * (H + 60 + 21 * i) + f * 5 * math.sin(g), W.unit(d + f * math.cos(g)), s, (15 + 5 * i, 9, 17 + 5 * i), W.BLUE if i % 2 else B)
    for k in range(4):                                            # there used to be forty of these
        d = at(1.75 + 0.10 * k, 1.1 + 1.6 * k)
        f = turned(d, UP)
        s = np.cross(d, f)
        for h in range(5):
            for j in range(7):
                g = math.tau * j / 7
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "stack"
                rr = 30 - 2.4 * h
                w.plate(d * (R + 24 + 46 * h) + o * rr, o, d, (math.tau * rr / 7 * 0.92, 8, 43), W.BLUE if h == 3 else C if (h + j) % 5 else B)
    for k in range(22):                                           # stand back. No, further than that
        b = -0.55 + 1.1 * ((k * 0.618) % 1.0)
        d = at(0.62 + 0.09 * (k % 3), b)
        w.part = "person"
        person(w, d * (R + 3), d, turned(d, UP - d), (A, B, C)[k % 3], (C, A, B)[k % 3], ((2.7, 0.6), (0.6, 0.6), (1.5, 2.6))[k % 3], 0.62)

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        if a < 0.21:
            return ("yard", W.BLUE, False, 0)
        if a < 1.85:
            return ("street", (W.BLUE, A, W.BLUE, B)[int(a / 0.15) % 4], (i + 3 * h) % 6 == 0, 0)
        return ("hill", (A, W.BLUE, B)[int(3 * a + math.sin(3 * math.atan2(d @ S2, d @ S1))) % 3], (i + 2 * h) % 4 == 0, 0)
    ground(w, lambda d: R - 5, 44, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    men(w)
    bricks(w)
    ladder(w)
    chimney(w)
    town(w)
    core(w)
    air.fill(w, "bucket", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "person", "man", "brick", "door", "pot", "ladder", "band", "plank", "heap", "chimney", "stack", "house", "roof", "smoke", "yard", "street", "hill", "core")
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
    "whole": look(S1 * 820 + UP * 760 + S2 * 420, UP * 700, 104, UP),
    "men": look(UP * 1140 + around(1.35) * 190 + S1 * 50, UP * (TOP - 10) + around(1.2) * 30, 104, UP),
    "inside": look(UP * (R + 150) + S1 * 34, UP * (TOP - 60), 104, S1),
    "down": look(UP * (TOP + 46) - S1 * 46, UP * (R + 100), 104, S1),
    "door": look(at(0.56, 0.05, 540), UP * (R + 190), 104, UP),
    "far": look(-S1 * 960 - S2 * 260 + UP * 520, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Crewoftwelve", "cytoplasm": ("Chimneys", "layers"), "sky": "Notbythehair"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("OrchidMantis", "Mass", 4), ("MoleCricket", "Space", 4), ("LeafInsect", "Time", 4), ("Mantid", "Charge", 4), ("Equus", "Time", 2))]
HIVES = []
