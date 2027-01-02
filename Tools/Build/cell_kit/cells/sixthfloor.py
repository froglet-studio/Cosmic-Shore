"""A train that goes in at one side of a block of flats and comes out at the other, through the sixth floor.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "sixthfloor"
SEED = 4159
NAME = "It Goes Through the Sixth Floor"
DESCRIPTION = "There was not any room left, because it is a city on the side of a hill, and there was a block of flats just where the railway had to go. So it goes through. It comes in at the sixth floor, stops for people who live there, and goes out at the other side. The people on the seventh floor say that it is quieter than the neighbours. Their washing is out on both sides of it. Come in along the rail behind the train and go straight through the building, and wave to somebody."
ORIGIN = {
    "maker": "a city on the side of a hill, with no room left in it",
    "today": "a railway, a block of flats, and somebody who would not give up",
    "needs": "a ticket to the kitchen",
}
G0 = 456.0
H = W.frame([0.21, 0.95, 0.23], [0.92, 0.03, 0.39])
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


LEAD = 0.5
RAIL = 232.0                                                      # that is how high the sixth floor is


def rail(w):
    n = 92
    for i in range(n):
        b = math.tau * (i + 0.5) / n
        d = at(b, 0.0)
        f = turned(d, at(b + 0.1) - at(b))
        w.part = "beam"
        w.plate(d * (R + RAIL), d, f, (25, 21, math.tau * (R + RAIL) / n * 0.96), W.BLUE)
        q = (b - LEAD + math.pi) % math.tau - math.pi
        if i % 4 == 0 and abs(q) > 0.27:
            for h in range(4):
                w.part = "leg"
                w.plate(d * (R + 26 + 52 * h), f, d, (22 + 9 * (h == 3), 22, 50), W.BLUE if h % 2 else B)


def train(w, b0, n, col):
    for i in range(n):
        b = b0 - 0.152 * i
        d = at(b, 0.0)
        f = turned(d, at(b + 0.1) - at(b))
        s = np.cross(d, f)
        c = d * (R + RAIL + 52)
        L = 100.0
        for m in (-1, 1):
            w.part = "train"
            w.plate(c + s * m * 31 - d * 19, s, f, (34, 8, L), col)
            w.plate(c + s * m * 31 + d * 27, s, f, (12, 8, L), col)
            for j in range(3):
                w.part = "glass"
                w.plate(c + s * m * 32 + d * 9 + f * (j - 1) * 33, s, f, (20, 5, 22), A)
                w.part = "rider"
                w.plate(c + s * m * 15 - d * 7 + f * (j - 1) * 33, s, d, (15, 13, 27), (C, W.BLUE, B)[(i + j + m) % 3] if col is not C else (A, W.BLUE, B)[(i + j) % 3])
                w.plate(c + s * m * 15 + d * 15 + f * (j - 1) * 33, s, d, (12, 12, 13), W.BLUE)
            w.part = "train"
            w.plate(c + s * m * 17 + d * 36, W.unit(d + s * m * 0.4), f, (32, 7, L), W.BLUE)
        w.plate(c - d * 34, d, f, (58, 7, L), col)
        if i in (0, n - 1):
            e = 1 if i == 0 else -1
            w.plate(c + f * e * 53 - d * 12, f, s, (42, 8, 56), col)
            w.part = "glass"
            w.plate(c + f * e * 53 + d * 20, W.unit(f * e + d * 0.4), s, (22, 6, 52), A)
            for m in (-1, 1):
                w.plate(c + f * e * 59 + s * m * 19 - d * 16, f, s, (9, 6, 12), W.BLUE if col is not W.BLUE else C)


def flats(w):
    """fourteen floors. There is a railway station on the sixth"""
    d = at(LEAD)
    f = turned(d, at(LEAD + 0.1) - at(LEAD))
    H = 42.0
    N = 14
    D = 128.0                                                     # half of how thick it is
    for h in range(N):
        z = R + 22 + H * h
        for i in range(8):
            y = (i - 3.5) * 47
            hole = abs(y) < 60 and 5 <= h <= 7
            for e in (-1, 1):
                if hole:
                    continue
                p = d * z + f * e * D + UP * y
                w.part = "wall"
                w.plate(p, f, UP, (39, 9, 45), C if (h + i) % 7 else B)
                w.part = "pane"
                lit = (h * 5 + i * 3 + e) % 4
                w.plate(p + f * e * 7 - UP * 9, f, d, (17, 5, 24), A if lit else W.BLUE)
                if (h + i + e) % 3 == 0:                          # a balcony, and what is on it
                    w.part = "balcony"
                    w.plate(p + f * e * 25 - d * 12, f, UP, (15, 5, 42), W.BLUE)
                    w.plate(p + f * e * 15 - d * 19, d, UP, (22, 5, 42), W.BLUE)
                    w.part = "washing"
                    for j in range(3):
                        w.plate(p + f * e * 33 + UP * (j - 1) * 14 + d * (9 - 3 * (j % 2)), f, d, (11, 3, 20), (A, B, W.BLUE)[(i + j + h) % 3])
        for i in range(5):
            for m in (-1, 1):
                p = d * z + UP * m * 188 + f * (i - 2) * 48
                w.part = "wall"
                w.plate(p, UP, f, (39, 9, 46), C if (h + i) % 5 else W.BLUE)
                if (h + i) % 2:
                    w.part = "pane"
                    w.plate(p + UP * m * 7, UP, d, (18, 5, 22), A)
    for i in range(5):
        for j in range(8):
            w.part = "roof"
            w.plate(d * (R + 8 + H * N) + f * (i - 2) * 49 + UP * (j - 3.5) * 47, d, f, (45, 9, 47), B)
    for j in range(3):
        w.part = "tank"
        for k in range(6):
            g = math.tau * k / 6
            o = f * math.cos(g) + UP * math.sin(g)
            w.plate(d * (R + 40 + H * N) + UP * (j - 1) * 116 + o * 21, o, d, (21, 6, 46), W.BLUE if j % 2 else A)
    for i in range(5):                                            # all the way through
        x = (i - 2) * 48
        for m in (-1, 1):
            w.part = "tunnel"
            w.plate(d * (R + RAIL + 6) + f * x + UP * m * 71, d, f, (56, 9, 46), W.BLUE)
            for h in range(2):
                w.plate(d * (R + RAIL + 36 + 46 * h) + f * x + UP * m * 101, UP, f, (44, 8, 46), B if (i + h) % 2 else W.BLUE)
            w.part = "person"
            person(w, d * (R + RAIL + 11) + f * (x + 9 * m) + UP * m * 78, d, -UP * m, (A, C, W.BLUE)[(i + m) % 3], (B, W.BLUE, C)[i % 3], ((0.6, 0.6), (0.6, 2.7), (1.4, 0.6))[(i + m) % 3], 0.62)
        w.part = "tunnel"
        for j in range(4):
            w.plate(d * (R + RAIL + 110) + f * x + UP * (j - 1.5) * 50, d, f, (47, 9, 46), A if j in (1, 2) and i % 2 else C)
    c = d * (R + RAIL + 104)
    for e in (-1, 1):
        w.part = "sign"
        w.plate(c + f * e * (D + 14) + d * 23, f, UP, (24, 6, 120), W.BLUE)
        w.plate(c + f * e * (D + 19) + d * 23, f, UP, (10, 5, 84), C)


def city(w):
    SEEN.clear()
    for k in range(340):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        q = abs(lat(e))
        if q < 0.23 or e @ at(LEAD) > math.cos(0.56) or any(e @ v > math.cos(0.225) for v in SEEN):
            continue
        SEEN.append(e)
        n = len(SEEN)
        f = turned(e, UP * -np.sign(z))
        s = np.cross(e, f)
        c = e * (R + 1)
        H = 3 + (n * 7) % 6 if q < 0.75 else 2 + n % 3
        col = (B, W.BLUE, B, C)[n % 4]
        for h in range(H):
            t = c + e * (28 + 56 * h)
            for m in (-1, 1):
                w.part = "block"
                w.plate(t + f * m * 33, f, e, (74, 8, 53), col)
                w.plate(t + s * m * 38, s, e, (56, 8, 53), col)
                w.part = "window"
                w.plate(t + f * 39 + s * m * 18, f, e, (18, 5, 27), A if (n + h + m) % 3 else C if col is not C else B)
        w.part = "top"
        w.plate(c + e * (56 * H + 4), e, f, (80, 7, 70), W.BLUE if col is not W.BLUE else B)
        if n % 2:
            w.plate(c + e * (56 * H + 24) + s * 14, f, e, (26, 24, 32), A if n % 4 == 1 else C)

    def paint(e, i, h):
        q = abs(lat(e))
        if q < 0.13:
            return ("street", W.BLUE if (i + h) % 5 else A, False, 0)
        return ("hill", (B, W.BLUE, C, W.BLUE)[(i // 2 + h) % 4], q > 0.7 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)


def trains(w):
    train(w, LEAD + 0.12, 4, B)
    train(w, LEAD - 1.35, 5, A)
    train(w, LEAD + 2.6, 5, C)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    flats(w)
    rail(w)
    trains(w)
    city(w)
    core(w)
    land.first(w, "sign", "rider", "glass", "train", "person", "washing", "balcony", "pane", "tunnel", "tank", "wall", "roof", "beam", "leg", "window", "top", "block", "street", "hill", "core")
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
    "whole": look(at(LEAD - 0.95, 0.42, 1090), at(LEAD, 0.0, 720), 104, at(LEAD)),
    "behind": look(at(LEAD - 0.80, 0.0, 840), at(LEAD - 0.1, 0.0, 745), 104, at(LEAD - 0.4)),
    "through": look(at(LEAD - 0.27, 0.045, 800), at(LEAD + 0.2, 0.0, 765), 104, at(LEAD)),
    "washing": look(at(LEAD + 0.42, 0.20, 960), at(LEAD + 0.1, 0.02, 780), 104, at(LEAD + 0.2)),
    "street": look(at(LEAD - 1.75, 0.03, 540), at(LEAD - 1.1, 0.0, 640), 104, at(LEAD - 1.4)),
    "far": look(at(LEAD + 2.0, -0.62, 1150), at(LEAD + 2.2, 0.0, 600), 104, at(LEAD + 2.1)),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Arches", "cytoplasm": ("Fare", "even"), "sky": "Downtown"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Olm", "Time", 4), ("Earwig", "Space", 4), ("Manis", "Charge", 4), ("Harvestman", "Mass", 4), ("Corgi", "Space", 4))]
HIVES = []
