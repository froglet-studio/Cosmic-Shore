"""A village where the border goes straight through the middle of everybody's house.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "kitcheninanother"
SEED = 4145
NAME = "The Kitchen Is in Another Country"
DESCRIPTION = "Nobody can remember why. The line is made of white crosses, and it goes up the street, in at a front door, across the table, through a bed, and out by the window. You live in whichever country your front door is in, so one man has moved his door. The cafe used to have to shut an hour earlier on one side, so everybody picked up their glasses and moved to the other. There are two postmen, two flags, and one cat. Follow the crosses through all the houses, and count how many times you have been abroad."
ORIGIN = {
    "maker": "two countries, that were drawn on a map by somebody who had not been there",
    "today": "a line, straight through everybody's house",
    "needs": "a cat, that has never had a passport",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.92, 0.02, 0.39])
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
R = 468.0


def at(b, y=0.0, r=1.0):
    return ((S1 * math.cos(b) + S2 * math.sin(b)) * math.cos(y) + UP * math.sin(y)) * r


def seat(b, y=0.0, way=1):
    d = at(b, y)
    f = turned(d, at(b + 0.02 * way, y) - d)
    return d * (R + 5), d, f, np.cross(d, f)


def lat(d):
    return math.asin(max(-1.0, min(1.0, d @ UP)))


N = 14


def parlour(w, b, k):
    """one house. Half of it is abroad"""
    p, u, f, s = seat(b, 0.0)
    s = s if s @ UP > 0 else -s
    c = p + u * 6
    L, D, H = 140.0, 172.0, 96.0
    side = {1: C, -1: A}
    for m in (-1, 1):
        for i in range(3):                                        # along the street
            w.part = "wall"
            x = (i - 1) * L / 3
            if i == 1:
                w.plate(c + f * x + s * m * D / 2 + u * 13, s, f, (25, 8, L / 3 * 0.95), side[m])
                w.plate(c + f * x + s * m * D / 2 + u * (H - 11), s, f, (21, 8, L / 3 * 0.95), side[m])
            else:
                w.plate(c + f * x + s * m * D / 2 + u * H / 2, s, u, (L / 3 * 0.95, 8, H * 0.96), side[m])
        for e in (-1, 1):                                         # and across it, with a hole for the line to go through
            w.plate(c + f * e * L / 2 + s * m * 62 + u * H / 2, f, u, (47, 8, H * 0.96), side[m])
            w.plate(c + f * e * L / 2 + s * m * 18 + u * (H + 1), f, s, (17, 8, 35), side[m])
            w.plate(c + f * e * L / 2 + s * m * 30 + u * (H + 30), f, s, (32, 7, 58), side[m])
        for i in range(3):
            w.part = "roof"
            w.plate(c + f * (i - 1) * 50 + s * m * 66 + u * (H + 21), W.unit(u + s * m * 0.75), f, (71, 8, 48), side[m] if i != 1 else W.BLUE)
        w.part = "ridge"
        w.plate(c + s * m * 33 + u * (H + 47), u, f, (12, 10, 150), W.BLUE)
        w.part = "floor"
        for i in range(2):
            w.plate(c + f * (i - 0.5) * L / 2 + s * m * 52, u, f, (66, 6, L / 2 * 0.95), W.BLUE if (i + k) % 2 else B)
    j = k % 7
    w.part = "bed"
    if j == 0:                                                    # his head is abroad
        for m in (-1, 1):
            w.plate(c + s * m * 26 + u * 16 + f * 10, u, s, (56, 17, 49), side[-m] if m > 0 else W.BLUE)
            w.plate(c + s * m * 53 + u * 26 + f * 10, s, f, (43, 7, 60), B)
        w.plate(c + s * 39 + u * 31 + f * 10, u, f, (22, 13, 23), W.BLUE)
        w.plate(c + s * 9 + u * 32 + f * 10, u, s, (33, 14, 36), C)
        w.plate(c - s * 28 + u * 31 + f * 10, u, s, (31, 13, 34), A)
    elif j == 1:                                                  # dinner. The salt is on the other side
        w.part = "table"
        for m in (-1, 1):
            w.plate(c + s * m * 28 + u * 39 + f * 0, u, s, (47, 7, 53), side[m])
            w.plate(c + s * m * 46 + u * 18, s, u, (9, 9, 34), B)
            w.plate(c + s * m * 28 + u * 45, u, f, (19, 4, 19), W.BLUE)
            w.part = "person"
            person(w, c + s * m * 72 + u * 3 - f * 0, u, -s * m, side[-m], B, (1.6, 1.6), 0.60)
            w.part = "table"
        w.plate(c + s * 4 + u * 48, f, u, (9, 9, 13), W.BLUE)
    elif j in (2, 5):                                             # the cafe. After ten, everybody moves over
        for m in (-1, 1):
            for e in (-1, 1):
                w.part = "table"
                w.plate(c + s * m * 47 + f * e * 37 + u * 32, u, f, (27, 6, 27), side[m])
                w.plate(c + s * m * 47 + f * e * 37 + u * 15, f, u, (7, 7, 27), B)
                if m > 0 or j == 2:
                    w.part = "person"
                    person(w, c + s * m * (68 if e > 0 else 26) + f * e * 37 + u * 3, u, s * m * (-1 if e > 0 else 1), (B, side[m])[(e + 1) // 2], W.BLUE, (1.7, 0.8), 0.53)
    elif j == 3:                                                  # a bath, with both feet in the other one
        w.part = "table"
        for m in (-1, 1):
            w.plate(c + f * m * 24 + u * 22, f, s, (36, 6, 98), W.BLUE)
            w.plate(c + s * m * 50 + u * 22, s, f, (36, 6, 48), side[m])
        w.plate(c + u * 29, u, s, (42, 5, 90), A)
        w.part = "person"
        w.plate(c + s * 33 + u * 47, s, u, (24, 15, 30), W.BLUE)
        w.plate(c + s * 33 + u * 71, s, u, (15, 15, 15), C)
        w.plate(c - s * 31 + u * 39, u, f, (13, 15, 25), W.BLUE)
    elif j == 4:                                                  # a piano. You can hear the low notes from here
        w.part = "table"
        for m in (-1, 1):
            w.plate(c + s * m * 27 + f * 33 + u * 33, f, s, (60, 17, 52), side[m])
            for i in range(4):
                w.plate(c + s * m * (7 + 13 * i) + f * 16 + u * 39, u, f, (10, 6, 18), W.BLUE if i % 2 else B)
        w.part = "person"
        person(w, c - f * 24 + u * 3, u, f, B, C, (1.6, 1.6), 0.60)
    else:                                                         # a shop, that sells stamps for both
        w.part = "table"
        for m in (-1, 1):
            w.plate(c + s * m * 34 + u * 22 + f * 18, f, s, (40, 21, 60), side[m])
            w.plate(c + s * m * 34 + u * 46 + f * 18, u, s, (27, 6, 63), W.BLUE)
            w.part = "person"
            person(w, c + s * m * 34 + u * 3 + f * 47, u, -f, side[-m], side[m], (0.6, 1.4), 0.58)
            w.part = "table"


def line(w):
    n = 100
    for i in range(n):
        b = math.tau * i / n
        p, u, f, s = seat(b, 0.0)
        for e in (-1, 1):
            w.part = "cross"
            v = W.unit(f + s * e)
            if e > 0:
                w.plate(p + u * 12, u, v, (6, 5, 23), W.BLUE)
            else:
                for m in (-1, 1):
                    w.plate(p + u * 12 + v * m * 8, u, v, (6, 5, 8), W.BLUE)
    for k in range(N):
        parlour(w, math.tau * k / N, k)
    for k in range(N):                                            # and between the houses, the usual people
        b = math.tau * (k + 0.5) / N
        p, u, f, s = seat(b, 0.0)
        s = s if s @ UP > 0 else -s
        j = k % 5
        if j == 0:                                                # both postmen
            for m in (-1, 1):
                w.part = "person"
                person(w, p + s * m * 34 + u * 5, u, -s * m, C if m > 0 else A, C if m > 0 else A, (1.5, 0.5), 0.78)
                w.part = "bag"
                w.plate(p + s * m * 52 + u * 38, s, f, (27, 13, 31), W.BLUE)
        elif j == 1:                                              # the cat
            w.part = "cat"
            w.plate(p + u * 27, u, s, (21, 22, 46), B)
            w.plate(p + u * 47 + s * 27, u, s, (22, 21, 21), B)
            w.plate(p + u * 45 - s * 27, s, W.unit(u - s * 0.3), (8, 8, 48), B)
            for m in (-1, 1):
                w.plate(p + s * m * 15 + f * 6 + u * 10, s, u, (9, 9, 17), W.BLUE)
                w.plate(p + u * 61 + s * 27 + f * m * 7, f, u, (7, 6, 10), C)
        elif j == 2:                                              # a soldier each. They play cards
            for m in (-1, 1):
                w.part = "person"
                person(w, p + s * m * 62 + u * 5, u, -s * m, C if m > 0 else A, B, (1.6, 1.6), 0.86)
                w.part = "table"
                w.plate(p + s * m * 14 + u * 37, u, f, (25, 5, 48), C if m > 0 else A)
            w.plate(p + u * 19, f, u, (9, 9, 30), B)
        elif j == 3:
            for m in (-1, 1):
                w.part = "flag"
                for h in range(5):
                    w.plate(p + s * m * 26 + u * (24 + 40 * h), f, u, (8, 8, 38), W.BLUE)
                for h in range(2):
                    w.plate(p + s * m * 64 + u * (186 - 27 * h), W.unit(f + s * 0.2), s, (25, 5, 66), (C if m > 0 else A) if h == 0 else W.BLUE)
        else:
            w.part = "person"
            person(w, p + s * 21 + u * 5, u, f, W.BLUE, B, (2.8, 2.8), 0.82)


def abroad(w):
    SEEN.clear()
    for k in range(260):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        if abs(lat(e)) < 0.40 or any(e @ q > math.cos(0.20) for q in SEEN):
            continue
        SEEN.append(e)
        n = len(SEEN)
        col = C if z > 0 else A
        f = turned(e, -UP * np.sign(z))
        s = np.cross(e, f)
        c = e * (R + 1)
        if z > 0:                                                 # they have pointed roofs over there
            if n % 2:
                for h in range(3):
                    for j in range(4):
                        o = (f, s, -f, -s)[j]
                        w.part = "house"
                        if h < 2:
                            w.plate(c + o * 29 + e * (22 + 42 * h), o, e, (52, 7, 40), W.BLUE)
                        else:
                            w.plate(c + o * 17 + e * 113, W.unit(o + e * 0.4), W.unit(e - o * 0.4), (40, 7, 64), col)
            else:
                for j in range(6):
                    g = math.tau * j / 6
                    o = f * math.cos(g) + s * math.sin(g)
                    w.part = "tree"
                    w.plate(c + e * 66 + o * 21, W.unit(o + e * 0.3), W.unit(e - o * 0.3), (22, 7, 88), B)
                w.plate(c + e * 12, f, e, (13, 13, 24), W.BLUE)
        else:                                                     # and round ones over here
            if n % 2:
                for j in range(7):
                    g = math.tau * j / 7
                    o = f * math.cos(g) + s * math.sin(g)
                    w.part = "house"
                    w.plate(c + o * 34 + e * 26, o, e, (27, 7, 50), W.BLUE)
                    w.plate(c + o * 24 + e * 64, W.unit(e + o * 0.9), W.unit(o - e * 0.9), (24, 7, 37), col)
            else:
                for j in range(8):
                    g = 2.4 * j
                    o = f * math.cos(g) + s * math.sin(g)
                    w.part = "tree"
                    w.plate(c + e * (54 + 8 * j) + o * (28 - 2.5 * j), W.unit(o + e * 0.4), np.cross(e, o), (28, 8, 31), B)
                w.plate(c + e * 21, f, e, (13, 13, 40), W.BLUE)

    def paint(e, i, h):
        return ("land", (C if e @ UP > 0 else A) if (i + 2 * h) % 3 else B, abs(lat(e)) > 0.35 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    line(w)
    abroad(w)
    core(w)
    air.fill(w, "cup", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "cat", "bag", "person", "cross", "bed", "table", "flag", "wall", "ridge", "roof", "floor", "tree", "house", "land", "core")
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
    "whole": look(at(0.4, 0.42, 1130), at(0.4, 0.0, 480), 104, at(0.4)),
    "along": look(at(0.20, 0.0, 545), at(0.75, 0.0, 512), 104, at(0.4)),
    "dinner": look(at(0.33, 0.0, 550), at(0.449, 0.0, 510), 104, at(0.4)),
    "street": look(at(0.02, 0.33, 640), at(0.45, 0.04, 520), 104, at(0.2)),
    "cat": look(at(0.50, 0.09, 545), at(0.673, 0.0, 512), 104, at(0.6)),
    "far": look(at(3.4, -0.35, 1150), at(3.4, 0.0, 480), 104, at(3.4)),
}
PARTS = {"nucleus": "Chairs", "membrane": "Stitches", "cytoplasm": ("Supper", "layers"), "sky": "Fromtheroof"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dryocopus", "Space", 4), ("Gallus", "Mass", 4), ("Earwig", "Charge", 4), ("Poodle", "Time", 4), ("Harvestman", "Time", 4))]
HIVES = []
