"""A street with far too many scooters on it, each one with something enormous tied on the back.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "alsothewardrobe"
SEED = 4098
NAME = "And the Wardrobe Is Coming on the Next One"
DESCRIPTION = "Scooters carrying a wardrobe, a pig, a family of five, forty chickens, a tree and a bath, all of them going round the same corner at once."
ORIGIN = {
    "maker": "a street that was made for people and one buffalo",
    "today": "everything anybody has ever bought, on two wheels",
    "needs": "somebody to be first at the corner",
}
G0 = 456.0
H = W.frame([0.18, 0.95, 0.25], [0.93, -0.10, -0.36])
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
WIDE = 0.355


def at(b, y=0.0, r=1.0):
    return ((S1 * math.cos(b) + S2 * math.sin(b)) * math.cos(y) + UP * math.sin(y)) * r


def seat(b, y, way):
    d = at(b, y)
    f = turned(d, at(b + 0.02 * way, y) - d)
    return d * (R + 7), d, f, np.cross(d, f)


def load(w, p, u, f, s, k):
    """What is on the back. p is the top of the back seat."""
    P = w.plate
    kind = k % 11
    if kind == 0:                                                 # a wardrobe
        P(p + u * 56, f, u, (62, 34, 108), C)
        for m in (-1, 1):
            P(p + u * 56 - f * 20 + s * m * 15, f, u, (26, 5, 94), B)
        P(p + u * 114, u, s, (42, 9, 74), W.BLUE)
    elif kind == 1:                                               # a pig, who is enjoying it
        P(p + u * 22, u, s, (40, 36, 74), C)
        P(p + u * 28 + s * 48, s, u, (30, 24, 30), C)
        P(p + u * 26 + s * 63, s, u, (15, 7, 13), B)
        for m in (-1, 1):
            for e in (-1, 1):
                P(p + u * 48 + s * e * 24 + f * m * 11, f, u, (9, 9, 20), W.BLUE)
            P(p + u * 48 + s * 44 + f * m * 11, s, W.unit(u + f * m * 0.4), (11, 5, 13), B)
    elif kind == 2:                                               # the family. There is another one in front
        for j in range(3):
            person(w, p + u * (2 + 9 * j) - f * (14 * j - 8), u, f, (A, B, C)[j], (C, A, B)[j], ((0.6, 0.6), (2.7, 0.6), (2.6, 2.6))[j], 0.50 - 0.06 * j)
    elif kind == 3:                                               # chickens
        for h in range(3):
            for m in (-1, 1):
                P(p + u * (18 + 33 * h) + s * m * 27, u, f, (46, 24, 52), A if (h + m) % 4 else W.BLUE)
                P(p + u * (22 + 33 * h) + s * m * 56 + f * 8, s, u, (10, 9, 15), C)
    elif kind == 4:                                               # a tree
        P(p + u * 16, u, f, (38, 30, 38), C)
        P(p + u * 48, f, u, (9, 9, 40), B)
        for h in range(3):
            for j in range(3):
                g = math.tau * (j + 0.5 * h) / 3
                o = f * math.cos(g) + s * math.sin(g)
                P(p + u * (74 + 28 * h) + o * (20 - 5 * h), W.unit(u + o * 0.6), W.unit(o - u * 0.6), (40 - 6 * h, 9, 42 - 6 * h), A)
    elif kind == 5:                                               # a bath
        P(p + u * 14, u, s, (42, 8, 92), W.BLUE)
        for m in (-1, 1):
            P(p + u * 33 + f * m * 25, W.unit(f * m - u * 0.2), s, (38, 8, 100), W.BLUE)
            P(p + u * 33 + s * m * 52, W.unit(s * m - u * 0.2), f, (38, 8, 46), W.BLUE)
        P(p + u * 58 + s * 50, s, u, (8, 12, 22), C)
    elif kind == 6:                                               # a ladder, sideways
        for m in (-1, 1):
            for j in (-1, 0, 1):
                P(p + u * 20 + f * m * 14 + s * j * 78, u, s, (7, 7, 74), C)
        for j in range(7):
            P(p + u * 20 + s * (j - 3) * 34, u, f, (6, 6, 20), B)
    elif kind == 7:                                               # some balloons
        for j in range(13):
            z = 1 - 2 * (j + 0.5) / 13
            g = 2.399963 * j
            o = u * z + (f * math.cos(g) + s * math.sin(g)) * math.sqrt(1 - z * z)
            P(p + u * 104 + o * 44, o, W.unit(np.cross(o, f + u * 0.3)), (34, 26, 34), (C, A, B)[j % 3])
        P(p + u * 34, f, u, (5, 5, 48), W.BLUE)
    elif kind == 8:                                               # mattresses
        for h in range(5):
            P(p + u * (12 + 21 * h) + s * 5 * math.sin(3 * h), u, s, (58, 17, 124), (A, W.BLUE, C, W.BLUE, B)[h])
    elif kind == 9:                                               # a grandfather clock
        P(p + u * 58, f, u, (30, 26, 100), B)
        P(p + u * 124, f, u, (42, 32, 34), C)
        P(p + u * 124 - f * 18, f, u, (27, 5, 27), W.BLUE)
        P(p + u * 58 - f * 15, f, u, (13, 5, 60), A)
    else:                                                         # a cow would be silly. Six bottles of water
        for h in range(2):
            for j in range(3):
                P(p + u * (22 + 46 * h) + s * (j - 1) * 36, s, u, (31, 31, 40), A)


def scooter(w, b, y, way, k):
    p, u, f, s = seat(b, y, way)
    lean = 0.12 * math.sin(2.3 * k)
    u = W.unit(u + s * lean)
    s = np.cross(u, f)
    col = (C, B, A, W.BLUE)[(k // 2 + k) % 4]
    w.part = "scooter"
    for e in (-1, 1):
        for t in (0, 1):
            g = math.pi / 4 * t
            w.plate(p + f * e * 37 + u * 13, s, f * math.cos(g) + u * math.sin(g), (24, 8, 24), W.BLUE)
    w.plate(p + u * 17, u, f, (22, 7, 44), col)
    w.plate(p + u * 32 - f * 26, u, f, (24, 23, 44), col)
    w.plate(p + u * 36 + f * 29, W.unit(f + u * 0.3), W.unit(u - f * 0.3), (32, 6, 48), col)
    w.plate(p + u * 64 + f * 22, f, s, (7, 7, 48), W.BLUE)
    w.plate(p + u * 66 + f * 32, f, u, (13, 9, 13), C if col is not C else A)
    w.part = "rider"
    shirt = (A, C, W.BLUE, B)[k % 4]
    for m in (-1, 1):
        w.plate(p + u * 44 + f * 2 + s * m * 9, u, f, (11, 12, 30), W.BLUE)
        w.plate(p + u * 72 + f * 6 + s * m * 17, s, W.unit(f - u * 0.3), (8, 8, 32), shirt)
    w.plate(p + u * 68 - f * 10, f, u, (30, 18, 38), shirt)
    w.plate(p + u * 96 - f * 7, f, u, (18, 18, 18), W.BLUE)
    w.plate(p + u * 107 - f * 7, u, f, (36, 6, 36), (C, W.BLUE, B)[k % 3])
    w.plate(p + u * 113 - f * 7, u, W.unit(f + s), (17, 7, 17), (C, W.BLUE, B)[k % 3])
    w.part = "load"
    load(w, p + u * 44 - f * 38, u, f, s, k)


def street(w):
    k = 0
    for j in range(5):
        y = -0.262 + 0.131 * j
        for i in range(13):
            b = math.tau * (i + 0.37 * j + 0.10 * math.sin(3 * i + 2 * j)) / 13
            way = -1 if j == 3 and i % 6 == 1 else 1              # there is always one
            scooter(w, b, y, way, k)
            k += 5 if i % 2 else 3
    for i in range(7):                                            # and one person who would like to cross
        b = math.tau * (i + 0.3) / 7
        for m in (-1, 1):
            d = at(b, m * (WIDE + 0.006))
            w.part = "person"
            person(w, d * (R + 14), d, turned(d, -UP * m), (B, C, A)[i % 3], (A, B, C)[i % 3], ((2.7, 0.4), (1.5, 1.5))[i % 2], 0.62)


def houses(w):
    for m in (-1, 1):
        for row, (y, n) in enumerate(((0.485, 40), (0.76, 30))):
            for i in range(n):
                b = math.tau * (i + 0.5 * row) / n
                d = at(b, m * y)
                f = turned(d, -UP * m)
                s = np.cross(d, f)
                c = d * (R + 2)
                wd = math.tau * R * math.cos(y) / n * 0.90
                H = 3 + (i * 7 + 3 * row + (m > 0)) % 4 - row
                col = (B, A, W.BLUE, C, B)[(i * 3 + row + (m > 0)) % 5]
                for h in range(H):
                    w.part = "house"
                    q = c + d * (28 + 54 * h)
                    w.plate(q + f * 38, f, s, (51, 7, wd), col)
                    w.plate(q - f * 38, f, s, (51, 7, wd), col)
                    if row == 0 and h:
                        w.part = "window"
                        for e in (-1, 1):
                            w.plate(q + f * 43 + s * e * wd * 0.23, f, d, (wd * 0.26, 4, 30), W.BLUE if col is not W.BLUE else C)
                        w.plate(q + f * 52 - d * 20, d, s, (22, 5, wd * 0.8), (C, W.BLUE, B, A)[(i + h) % 4])
                    elif row == 0:
                        w.part = "window"
                        w.plate(q + f * 43, f, s, (38, 4, wd * 0.6), C if col is not C else W.BLUE)
                        w.plate(q + f * 60 + d * 30, W.unit(d + f * 0.4), s, (40, 5, wd * 0.95), (A, C, B)[i % 3])
                w.part = "roof"
                w.plate(c + d * (54 * H + 6), d, s, (84, 8, wd), W.BLUE if i % 2 else (A, C, B)[i % 3])
                if row == 0 and i % 3 == 0:
                    w.plate(c + d * (54 * H + 34), f, d, (30, 30, 40), C if i % 2 else A)


def wires(w):
    for i in range(10):                                           # nobody knows which one is theirs
        b = math.tau * (i + 0.5) / 10
        for m in (-1, 1):
            d = at(b, m * (WIDE + 0.02))
            w.part = "pole"
            for h in range(4):
                w.plate(d * (R + 32 + 56 * h), turned(d, UP), d, (13, 13, 53), W.BLUE)
            w.plate(d * (R + 214), turned(d, UP), at(b + math.pi / 2), (17, 9, 62), B)
        for c in range(4):
            P0, P1 = at(b - 0.05 + 0.033 * c, -WIDE - 0.02, R + 222), at(b + 0.05 - 0.033 * c, WIDE + 0.02, R + 214)
            pts = [P0 + (P1 - P0) * t / 6 for t in range(7)]
            pts = [W.unit(p) * (np.linalg.norm(P0) * 1.0 - (22 + 9 * c) * math.sin(math.pi * t / 6)) for t, p in enumerate(pts)]
            w.part = "wire"
            for t in range(6):
                v = pts[t + 1] - pts[t]
                L = np.linalg.norm(v)
                w.plate((pts[t] + pts[t + 1]) / 2, turned(W.unit(v), pts[t]), W.unit(v), (5, 5, L * 0.93), W.BLUE if c % 2 else B)

    def paint(d, i, h):
        y = math.asin(max(-1.0, min(1.0, d @ UP)))
        if abs(y) < WIDE:
            return ("road", W.BLUE if abs(abs(y) - 0.06) > 0.03 or i % 2 else B, False, 0)
        if abs(y) > 1.0:
            return ("lake", A if abs(y) > 1.17 else B, abs(y) < 1.17 and (i + h) % 2 == 0, 0)
        return ("yard", B if (i + h) % 3 else C, (i + 2 * h) % 3 == 0, 0)
    ground(w, lambda d: R - 2, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    street(w)
    wires(w)
    houses(w)
    core(w)
    air.fill(w, "case", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="bed")
    land.first(w, "load", "rider", "scooter", "person", "window", "wire", "pole", "roof", "house", "road", "yard", "lake", "core")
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
    "whole": look(at(0.2, 0.55, 1130), at(0.2, 0.0, 470), 104, UP),
    "street": look(at(0.0, 0.0, 640), at(0.52, 0.02, 545), 104, at(0.2)),
    "behind": look(at(2.0, 0.06, 562), at(2.45, 0.0, 545), 104, at(2.2)),
    "over": look(at(3.6, 0.30, 830), at(3.8, 0.0, 500), 104, UP),
    "balcony": look(at(4.6, -0.27, 640), at(4.95, 0.03, 530), 104, at(4.8)),
    "far": look(at(5.4, -0.9, 1120), at(5.4, -0.1, 440), 104, UP),
}
PARTS = {"nucleus": "Luggage", "membrane": "Shutitquickly", "cytoplasm": ("Zipalong", "layers"), "sky": "Upstairsatthefront"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Sunflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Caddis", "Mass", 4), ("Matamata", "Charge", 4), ("WaterBug", "Time", 4), ("Phoenicopterus", "Space", 4), ("Symphysodon", "Charge", 4))]
HIVES = []
