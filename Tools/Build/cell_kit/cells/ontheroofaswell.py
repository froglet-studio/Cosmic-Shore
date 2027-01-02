"""A train that is full inside, full in the doors and full on the roof, and here are some more people.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "ontheroofaswell"
SEED = 4116
NAME = "There Is Still Room on the Top"
DESCRIPTION = "A long train coming over a river with people sitting all along its roof, in every window and on the front of the engine, and a family running after it with a mattress."
ORIGIN = {
    "maker": "a train, and a holiday, and everybody's cousin",
    "today": "a flat roof with a good view",
    "needs": "somebody who will shout when there is a tunnel",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.22], [0.90, -0.02, 0.43])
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


LIFT = 96.0                                                       # the line runs on arches, over the river
FRONT = 4.95
HAT = ((2.7, 0.7), (0.5, 0.5), (1.5, 1.5), (0.4, 2.6))


def rail(b, y=0.0):
    p, u, f, s = seat(b, y)
    return p + u * LIFT, u, f, s


def coach(w, b, k):
    p, u, f, s = rail(b)
    col = (B, W.BLUE, B, A)[k % 4]
    HX, HY, H = 214, 78, 92
    for e in (-1, 1):
        for i in range(2):
            w.part = "wheel"
            for m in (-1, 1):
                for t in (0, 1):
                    g = math.pi / 4 * t
                    w.plate(p + f * e * (HX * 0.33 + 20 * (i * 2 - 1)) + s * m * 27 + u * 16, s, f * math.cos(g) + u * math.sin(g), (26, 8, 26), W.BLUE if col is not W.BLUE else B)
    n = 5
    for i in range(n):
        x = (i - (n - 1) / 2) * HX / n
        w.part = "coach"
        w.plate(p + f * x + u * 34, u, f, (HY, 9, HX / n * 0.95), col)
        for m in (-1, 1):
            w.plate(p + f * x + s * m * HY / 2 + u * 53, s, f, (30, 7, HX / n * 0.95), col)
            w.plate(p + f * x + s * m * HY / 2 + u * (H + 25), s, f, (17, 7, HX / n * 0.95), col)
            w.plate(p + f * (x + HX / n / 2) + s * m * HY / 2 + u * 87, s, u, (9, 7, 40), col)
            if (i + k) % 5 != 4:                                  # somebody in every window
                w.part = "window"
                w.plate(p + f * x + s * m * (HY / 2 + 3) + u * 77, s, u, (24, 22, 21), (C, W.BLUE, A, C)[(i + k + m) % 4])
                w.plate(p + f * x + s * m * (HY / 2 + 6) + u * 96, W.unit(s * m + u * 0.2), u, (17, 17, 16), W.BLUE if (i + k + m) % 4 != 1 else C)
                if i % 2:
                    w.plate(p + f * (x + 8) + s * m * (HY / 2 + 25) + u * 80, u, W.unit(s * m + f * 0.5), (7, 7, 27), C)
        w.part = "roof"
        w.plate(p + f * x + u * (H + 38), u, f, (HY + 12, 9, HX / n * 0.95), W.BLUE if col is not W.BLUE else B)
    for i in range(7):                                            # and then the ones who like the view
        for m in (-1, 1):
            q = p + f * ((i - 3) * HX / 7.2 + 5 * m) + s * m * 24 + u * (H + 44)
            j = i + 3 * k + (m > 0) * 2
            if j % 9 == 8:
                w.part = "bundle"
                w.plate(q + u * 15, u, f, (27, 27, 25), C)
                w.plate(q + u * 34, u, s, (17, 11, 17), W.BLUE)
            else:
                w.part = "person"
                person(w, q, u, W.unit(s * m + f * (0.8 if j % 3 else -0.4)), (C, A, B, C, W.BLUE)[j % 5], (A, B, C)[j % 3], HAT[j % 4], 0.50 + 0.05 * (j % 3))
    for m in (-1, 1):                                             # and the ones on the step
        for i in range(2):
            q = p + f * (i * 2 - 1) * HX * 0.42 + s * m * (HY / 2 + 17) + u * 30
            w.part = "step"
            w.plate(q - u * 4, u, f, (30, 7, 34), W.BLUE)
            person(w, q, u, W.unit(s * m + f * 0.6), (C, A)[(i + k) % 2], (B, C)[(i + k) % 2], (0.4, 2.6), 0.52)


def engine(w):
    p, u, f, s = rail(FRONT)
    p = p + u * 4
    for i in range(6):
        c = p + f * (i * 38 - 70) + u * 66
        for j in range(8):
            g = math.tau * (j + 0.5) / 8
            o = s * math.cos(g) + u * math.sin(g)
            w.part = "engine"
            w.plate(c + o * 34, o, f, (27, 8, 36), C if i != 5 else W.BLUE)
    w.plate(p + f * 141 + u * 66, f, u, (50, 7, 50), B)
    w.part = "lamp"
    w.plate(p + f * 152 + u * 92, f, u, (24, 18, 24), A)
    for i in range(4):
        for m in (-1, 1):
            w.part = "wheel"
            for t in (0, 1):
                g = math.pi / 4 * t
                w.plate(p + f * (i * 49 - 62) + s * m * 32 + u * 23, s, f * math.cos(g) + u * math.sin(g), (43, 10, 43), B)
            if i < 3:
                w.plate(p + f * (i * 49 - 38) + s * m * 42 + u * 17, s, f, (8, 6, 44), W.BLUE)
    w.part = "engine"
    for m in (-1, 1):
        w.plate(p + f * -112 + s * m * 41 + u * 66, s, f, (66, 7, 44), C)
        w.plate(p + f * 158 + s * m * 13 + u * 20, W.unit(f + s * m * 0.7 + u * 0.3), u, (34, 7, 36), W.BLUE)
    w.plate(p + f * -112 + u * 130, u, f, (98, 8, 62), B)
    for h in range(3):
        w.part = "chimney"
        w.plate(p + f * 104 + u * (110 + 20 * h), f, u, (24 + 5 * h, 24 + 5 * h, 19), B if h != 2 else W.BLUE)
    for j in range(13):
        w.part = "smoke"
        q = p + f * (104 - 37 * j) + u * (178 + 15 * j - 0.35 * j * j) + s * (14 * math.sin(1.3 * j) + 6 * j)
        w.plate(q, W.unit(u + s * math.sin(2 * j)), f, (28 + 6 * j, 23 + 3 * j, 31 + 1.5 * j), W.BLUE if j % 3 else B)
    for k in range(6):                                            # there was a bit of room left on the front
        m = 1 if k % 2 else -1
        w.part = "person"
        if k < 4:
            person(w, p + f * (20 + 35 * (k // 2)) + s * m * 34 + u * 92, W.unit(u + s * m * 0.3), W.unit(s * m + f), (A, B, W.BLUE, A)[k], C, HAT[k % 4], 0.50)
        else:
            person(w, p + f * 160 + s * m * 27 + u * 34, u, f, (A, B)[k % 2], C, HAT[k % 4], 0.50)


def line(w):
    n = 84
    for i in range(n):
        b = math.tau * i / n
        p, u, f, s = rail(b)
        w.part = "track"
        for m in (-1, 1):
            w.plate(p + s * m * 27 + u * 1, u, f, (8, 8, math.tau * (R + LIFT) / n * 0.96), A)
        w.plate(p - u * 9, u, s, (17, 8, 84), W.BLUE)
        w.part = "arch"
        w.plate(p - u * 21, u, f, (66, 10, math.tau * (R + LIFT) / n * 0.95), W.BLUE if i % 4 else B)
    for i in range(28):
        b = math.tau * (i + 0.5) / 28
        p, u, f, s = rail(b)
        for m in (-1, 1):
            w.part = "arch"
            w.plate(p + s * m * 20 - u * 65, f, u, (25, 22, 74), W.BLUE if i % 2 else B)
            for e in (-1, 1):
                w.plate(p + s * m * 20 - u * 36 + f * e * 23, W.unit(u - f * e * 0.9), W.unit(f * e + u * 0.9), (24, 9, 30), W.BLUE)
    engine(w)
    for k in range(13):
        coach(w, FRONT - 0.545 - 0.405 * k, k)


def run_for_it(w):
    """He has the front of the mattress. She has the back. They do not have the same idea about left."""
    b = FRONT - 0.70
    for i in range(5):
        p, u, f, s = seat(b - 0.10 * i, -0.30 - 0.012 * i)
        w.part = "family"
        person(w, p + u * 2 + u * 9 * (i % 2), u, W.unit(f + s * 0.45), (C, A, B, C, A)[i], (A, C, C, B, C)[i], (2.6, 2.6), (0.90, 0.86, 0.62, 0.56, 0.5)[i])
    p, u, f, s = seat(b - 0.05, -0.306)
    for i in range(3):
        w.part = "mattress"
        w.plate(p + f * (i - 1) * 41 + u * (108 - 5 * (i - 1) ** 2), u, f, (54, 17, 39), W.BLUE if i != 1 else C)
    for k in range(34):
        m = -1 if k % 2 else 1
        d = at(0.36 + 0.185 * k, m * (0.30 + 0.03 * (k % 4)))
        if abs(((0.36 + 0.185 * k) - (b - 0.2) + math.pi) % math.tau - math.pi) < 0.42 and m < 0:
            continue
        w.part = "person"
        person(w, d * (R + 1), d, turned(d, -UP * m + at(0.36 + 0.185 * k + 1.57) * 0.5), (A, B, C, W.BLUE)[k % 4], (C, A, B)[k % 3], ((0.4, 2.6), HAT[k % 4])[k % 2], 0.60)
    for k in range(64):
        g = 2.399963 * k
        y = (0.50 + 0.70 * ((k * 0.377) % 1.0)) * (1 if k % 2 else -1)
        d = at(g, y)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        if k % 3 == 0:
            w.part = "house"
            for m in (-1, 1):
                w.plate(c + s * m * 26 + d * 22, s, f, (42, 7, 58), W.BLUE)
                w.plate(c + f * m * 30 + d * 22, f, s, (42, 7, 46), W.BLUE)
            for h in range(2):
                for j in range(4):
                    o = f * math.cos(math.tau * j / 4) + s * math.sin(math.tau * j / 4)
                    w.plate(c + o * (27 - 14 * h) + d * (55 + 20 * h), W.unit(o * 0.6 + d), np.cross(d, o), (30, 8, 62 - 28 * h), C if k % 2 else B)
        else:                                                     # palms
            for h in range(4):
                w.part = "palm"
                w.plate(c + d * (22 + 40 * h) + f * 3 * h * h, f, W.unit(d + f * 0.12 * h), (13 - 1.5 * h, 13 - 1.5 * h, 39), C)
            for j in range(6):
                g = math.tau * j / 6 + k
                o = f * math.cos(g) + s * math.sin(g)
                w.plate(c + d * 176 + f * 36 + o * 32, W.unit(d + o * 0.45), W.unit(o - d * 0.45), (15, 5, 56), A)

    def paint(d, i, h):
        y = lat(d) + 0.10 * math.sin(3 * math.atan2(d @ S2, d @ S1))
        if abs(y) < 0.17:
            return ("river", A, False, 0)
        return ("field", (W.BLUE, B, W.BLUE, A)[int(6 * abs(y) + 1.3 * math.atan2(d @ S2, d @ S1) + 12) % 4], (i + 2 * h) % 3 == 0, 0)
    ground(w, lambda d: R - 3, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    line(w)
    run_for_it(w)
    core(w)
    air.fill(w, "case", "train", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "window", "lamp", "chimney", "bundle", "person", "step", "family", "mattress", "roof", "coach", "engine", "wheel", "smoke", "track", "arch", "palm", "house", "river", "field", "core")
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
    "whole": look(at(FRONT - 0.15, -0.55, 1050), at(FRONT - 0.35, 0.0, 640), 104, at(FRONT - 0.25)),
    "engine": look(at(FRONT + 0.46, 0.13, 690), at(FRONT + 0.05, 0.0, 660), 104, at(FRONT + 0.2)),
    "roof": look(at(FRONT - 0.40, 0.03, 850), at(FRONT - 1.15, 0.0, 690), 104, at(FRONT - 0.8)),
    "family": look(at(FRONT - 0.40, -0.44, 580), at(FRONT - 0.80, -0.22, 600), 104, at(FRONT - 0.7, -0.3)),
    "under": look(at(FRONT - 2.0, 0.23, 500), at(FRONT - 2.5, 0.0, 560), 104, at(FRONT - 2.2)),
    "far": look(at(FRONT - 2.4, 0.7, 1130), at(FRONT - 2.3, 0.0, 560), 104, at(FRONT - 2.3)),
}
PARTS = {"nucleus": "Luggage", "membrane": "Heisnothim", "cytoplasm": ("Fare", "streams"), "sky": "Longviaduct"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WeaverBird", "Time", 4), ("Starling", "Space", 4), ("Harvestman", "Charge", 4), ("Corgi", "Mass", 4), ("Earwig", "Time", 4))]
HIVES = []
