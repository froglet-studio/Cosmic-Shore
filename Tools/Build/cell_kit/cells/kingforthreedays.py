"""A wild goat with a crown on, at the top of a very tall scaffold, being king.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "kingforthreedays"
SEED = 4149
NAME = "He Did Not Ask for It"
DESCRIPTION = "Once a year they go up the mountain and catch the wildest goat there is. They wash him, and give him a crown, and a girl from the school who is queen says that he is king, and they put him right at the top of a tower in the middle of the square, where everybody can see him. He has cabbages. Nobody may tell him what to do. There is dancing, and all the pubs stay open until three in the morning. After three days they take the crown off and he goes home. Go up the tower, all three floors, and bow, and then go round the square."
ORIGIN = {
    "maker": "a small town, for three days in August",
    "today": "a goat, off the mountain, who had other plans",
    "needs": "a crown, a tower, and as many cabbages as he likes",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.91, 0.02, 0.41])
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
R = 460.0
FLOORS = (150.0, 300.0, 440.0)
HALF = (92.0, 74.0, 56.0)


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def tower(w):
    low, wide = 0.0, 108.0
    for k, (y, h) in enumerate(zip(FLOORS, HALF)):
        H = y - low
        for a in (-1, 1):
            for b in (-1, 1):                                     # four legs, leaning in a bit
                p, q = F * a * wide + S * b * wide, F * a * h + S * b * h
                v = UP * H + q - p
                for i in range(3):
                    w.part = "pole"
                    w.plate(UP * (R + low) + p + v * (i + 0.5) / 3, turned(W.unit(v), F), W.unit(v), (15, 15, np.linalg.norm(v) / 3 * 0.95), W.BLUE)
        for o, t in ((F, S), (S, F), (-F, S), (-S, F)):           # and crosses, or it would fold up
            for m in (-1, 1):
                p, q = o * wide + t * m * wide, o * h - t * m * h
                v = UP * H + q - p
                L = np.linalg.norm(v)
                for i in range(2):
                    w.part = "brace"
                    w.plate(UP * (R + low) + p + v * (0.27 + 0.46 * i) + o * 5 * m, o, W.unit(v), (9, 7, L * 0.40), B)
        for i in range(4):
            for j in range(4):
                w.part = "floor"
                w.plate(UP * (R + y) + F * (i - 1.5) * h * 0.58 + S * (j - 1.5) * h * 0.58, UP, F, (h * 0.55, 9, h * 0.55), A if (i + j) % 2 else W.BLUE)
        for o, t in ((F, S), (S, F), (-F, S), (-S, F)):
            w.part = "rail"
            w.plate(UP * (R + y + 40) + o * (h + 16), o, t, (8, 8, 2 * h + 24), W.BLUE)
            for i in range(3 - (k == 2)):
                w.part = "swag"
                w.plate(UP * (R + y + 22) + o * (h + 17) + t * (i - (1 if k < 2 else 0.5)) * 2 * h / 3, o, t, (24, 5, 2 * h / 3 * 0.9), (C, B, C)[i])
        low, wide = y, h
    for a in (-1, 1):
        for b in (-1, 1):
            w.part = "pole"
            for i in range(3):
                w.plate(UP * (R + FLOORS[2] + 27 + 48 * i) + F * a * 52 + S * b * 52, F, UP, (10, 10, 46), W.BLUE)
            for i in range(2):
                w.part = "swag"
                w.plate(UP * (R + FLOORS[2] + 160 - 24 * i) + F * a * 52 + S * b * (52 + 30), F, S, (22, 5, 56), (C, W.BLUE)[i])


def goat(w):
    """long live him"""
    c = UP * (R + FLOORS[2] + 8)
    K = 1.18
    u, f, s = UP, F, S
    w.part = "goat"
    b = c + u * 67 * K
    for h in range(2):
        for m in (-1, 1):
            w.plate(b + s * m * 15 * K + u * (h - 0.5) * 25 * K, W.unit(s * m + u * (h - 0.5) * 0.8), f, (28 * K, 10 * K, 82 * K), W.BLUE if h else B)
    w.plate(b + f * 40 * K, f, u, (44 * K, 9 * K, 32 * K), W.BLUE)
    w.plate(b - f * 41 * K, f, u, (44 * K, 9 * K, 32 * K), B)
    w.plate(b - f * 52 * K + u * 19 * K, f, W.unit(u - f * 0.4), (12 * K, 9 * K, 29 * K), W.BLUE)
    for m in (-1, 1):
        for e in (-1, 1):
            w.plate(c + s * m * 13 * K + f * e * 32 * K + u * 27 * K, s, u, (12 * K, 12 * K, 38 * K), B)
            w.plate(c + s * m * 13 * K + f * e * 33 * K + u * 5 * K, s, f, (10 * K, 13 * K, 16 * K), W.BLUE)
    n = W.unit(u + f * 0.75)
    w.plate(b + f * 47 * K + u * 32 * K, W.unit(f - u * 0.75), n, (28 * K, 27 * K, 46 * K), W.BLUE)
    h = b + f * 77 * K + u * 60 * K
    w.plate(h, W.unit(u + f * 0.4), W.unit(f - u * 0.4), (27 * K, 26 * K, 52 * K), W.BLUE)
    w.plate(h + f * 17 * K - u * 32 * K, f, W.unit(u + f * 0.2), (15 * K, 9 * K, 40 * K), B)
    for m in (-1, 1):
        w.plate(h + s * m * 16 * K + f * 2 * K + u * 6 * K, s, f, (10 * K, 5 * K, 12 * K), A)
        w.plate(h + s * m * 26 * K - f * 14 * K + u * 2 * K, u, W.unit(s * m - u * 0.3), (13 * K, 6 * K, 27 * K), B)
        w.part = "horn"
        for i in range(6):                                        # they were not made with a crown in mind
            g = 0.30 + 0.33 * i
            q = h - f * 13 * K + u * 17 * K + s * m * (9 + 9 * i) * K + (u * math.sin(g) * 1.45 - f * (1 - math.cos(g)) * 1.25) * 48 * K
            w.plate(q, s, W.unit(u * math.cos(g) * 1.45 - f * math.sin(g) * 1.25 + s * m * 0.35), (15 * K - 1.5 * i, 13 * K - 1.3 * i, 27 * K), C)
        w.part = "goat"
    w.part = "crown"
    for j in range(8):
        g = math.tau * j / 8
        o = f * math.cos(g) + s * math.sin(g)
        w.plate(h + u * 40 * K - f * 2 * K + o * 21 * K, W.unit(o - u * 0.15), u, (15 * K, 5 * K, (36 if j % 2 else 24) * K), A)
    w.part = "cabbage"
    for i in range(6):
        g = math.tau * i / 6 + 0.5
        q = c + (f * math.cos(g) + s * math.sin(g)) * 47 + u * 11
        for j in range(3):
            o = f * math.cos(2.1 * j) + s * math.sin(2.1 * j)
            w.plate(q + o * 6 + u * 2, W.unit(o + u * 0.6), np.cross(u, o), (15, 6, 16), A)


def court(w):
    """a queen, a policeman, and a man to fetch more cabbages"""
    for i in range(6):
        g = math.tau * i / 6 + 0.3
        o = F * math.cos(g) + S * math.sin(g)
        w.part = "courtier"
        person(w, UP * (R + FLOORS[1] + 6) + o * 46, UP, o, (C, W.BLUE, A, B, C, W.BLUE)[i], (A, B, C)[i % 3], ((2.8, 0.7), (1.4, 1.4), (2.8, 2.8))[i % 3], 0.88)
    for i in range(8):
        g = math.tau * i / 8
        o = F * math.cos(g) + S * math.sin(g)
        w.part = "courtier"
        person(w, UP * (R + FLOORS[0] + 6) + o * 62, UP, o, (B, C, W.BLUE, A)[i % 4], (C, W.BLUE, A)[i % 3], ((1.3, 1.6), (1.7, 0.9))[i % 2], 0.88)
        w.part = "fiddle"
        w.plate(UP * (R + FLOORS[0] + 62) + o * 88, W.unit(o + UP), W.unit(np.cross(UP, o)), (15, 7, 46), C if i % 2 else A)


def dancing(w):
    for ring, (r, n) in enumerate(((0.40, 22), (0.55, 30), (0.70, 38))):
        for k in range(n):
            a = math.tau * k / n
            d = spot(a, r)
            f = turned(d, np.cross(d, UP) * (1 if ring % 2 else -1)) if ring < 2 else turned(d, UP)
            w.part = "dancer"
            u = W.unit(d + np.cross(d, f) * 0.16 * (-1) ** k)
            person(w, d * (R + 5), u, f, (C, A, B, W.BLUE)[(k + ring) % 4], (A, W.BLUE, C)[k % 3], ((2.4, 2.4), (2.9, 0.7), (1.6, 2.9))[(k + ring) % 3], 0.72)
    for k in range(20):                                           # flags on strings, from the tower to the pubs
        a = math.tau * k / 20
        p = UP * (R + FLOORS[1] - 8) + (F * math.cos(a) + S * math.sin(a)) * 96
        q = spot(a, 0.92) * (R + 175)
        for i in range(9):
            t = (i + 0.5) / 9
            c = p + (q - p) * t - UP * 70 * t * (1 - t) * 2
            w.part = "bunting"
            w.plate(c - UP * 11, S * math.cos(a) - F * math.sin(a), UP, (15, 4, 22), (A, C, B)[(i + k) % 3])


def pubs(w):
    SEEN.clear()
    for k in range(20):
        a = math.tau * (k + 0.5) / 20
        d = spot(a, 0.93)
        SEEN.append(d)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        H = 3 + k % 2
        col = (C, W.BLUE, B, A, W.BLUE)[k % 5]
        for h in range(H):
            for m in (-1, 1):
                w.part = "pub"
                w.plate(c + f * m * 31 + d * (24 + 46 * h), f, s, (44, 8, 96), col if h else W.BLUE if col is not W.BLUE else C)
                w.plate(c + s * m * 49 + d * (24 + 46 * h), s, f, (44, 7, 54), col)
                if h:
                    w.part = "pane"
                    w.plate(c + f * 38 + s * m * 24 + d * (24 + 46 * h), f, d, (18, 5, 27), A if col is not A else B)
        for m in (-1, 1):
            w.part = "roof"
            w.plate(c + f * m * 20 + d * (46 * H + 14), W.unit(d + f * m * 0.8), s, (47, 7, 108), B if col is not B else C)
        w.part = "sign"
        w.plate(c + f * 62 + s * 30 + d * 62, s, d, (34, 6, 36), (A, C)[k % 2])
    for k in range(260):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > math.cos(1.16) or any(d @ q > math.cos(0.205) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        if n % 3 == 0:                                            # his cousins, who were too quick
            K = 0.8
            w.part = "cousin"
            c = c + d * 30
            w.plate(c + d * 30 * K, d, f, (24 * K, 30 * K, 60 * K), W.BLUE if n % 2 else B)
            w.plate(c + d * 56 * K + f * 34 * K, W.unit(d + f * 0.4), f, (17 * K, 19 * K, 31 * K), W.BLUE if n % 2 else B)
            for m in (-1, 1):
                w.plate(c + d * 78 * K + f * 20 * K + s * m * 9 * K, s, W.unit(d - f * 0.7), (7 * K, 7 * K, 32 * K), C)
                for e in (-1, 1):
                    w.plate(c + s * m * 9 * K + f * e * 23 * K + d * 5 * K, s, d, (8 * K, 8 * K, 24 * K), B if n % 2 else W.BLUE)
            w.part = "rock"
            for j in range(4):
                g = math.tau * j / 4 + n
                o = f * math.cos(g) + s * math.sin(g)
                w.plate(c - d * 21 + o * 21, W.unit(d + o * 0.6), np.cross(d, o), (33, 14, 37), B if j % 2 else W.BLUE)
        else:
            for j in range(4):
                g = math.tau * j / 4 + n
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "rock"
                w.plate(c + d * (34 + 9 * (n % 3)) + o * 24, W.unit(o + d * 0.45), W.unit(d - o * 0.45), (47, 9, 72 + 16 * (n % 3)), (A, W.BLUE, B, A)[(j + n) % 4])

    def paint(d, i, h):
        return ("square", W.BLUE if (i + 2 * h) % 3 else B, False, 0) if d @ UP > math.cos(0.86) else ("hill", (A, B, W.BLUE, C)[(i // 2 + h) % 4], d @ UP < 0.3 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    goat(w)
    tower(w)
    court(w)
    dancing(w)
    pubs(w)
    core(w)
    air.fill(w, "crown", "rope", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="bell")
    land.first(w, "crown", "horn", "cabbage", "goat", "fiddle", "courtier", "swag", "rail", "brace", "pole", "floor", "bunting", "dancer", "sign", "pane", "cousin", "pub", "roof", "rock", "square", "hill", "core")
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
    "whole": look(F * 620 + S * 480 + UP * 900, UP * 600, 104, UP),
    "him": look(UP * (R + 560) + F * 260 + S * 90, UP * (R + 540), 104, UP),
    "square": look(spot(0.6, 0.80) * 535, UP * 720, 104, UP),
    "up": look(UP * (R + 30) + F * 30 + S * 10, UP * (R + 400), 104, F),
    "down": look(UP * (R + 640) - F * 180, UP * R + F * 160, 104, F),
    "far": look(F * -860 + S * 560 + UP * 420, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Crowns", "membrane": "Familytree", "cytoplasm": ("Coronation", "layers"), "sky": "Sundown"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Peafowl", "Time", 4), ("Kentrosaurus", "Space", 2), ("Argusianus", "Mass", 4), ("LaceBug", "Charge", 4), ("Skunk", "Mass", 2))]
HIVES = []
