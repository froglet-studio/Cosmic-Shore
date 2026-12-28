"""They are going to stop a river, and they are doing it with a bucket.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onebucketatime"
SEED = 4127
NAME = "It Will Not Be Dry for a Hundred Years"
DESCRIPTION = "A great curved wall being built across a gorge out of tall blocks, with buckets of wet concrete flying in on cables and men on ropes along the cliffs."
ORIGIN = {
    "maker": "a river, and a city a long way off that was thirsty",
    "today": "a plan with a very large number at the bottom",
    "needs": "patience. It has got to set",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.94, 0.02, -0.35])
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
L, S = X, Z                                                       # L is from one cliff to the other, S is up the river
R = 462.0
RIM = 800.0
HALF = 330.0


def low(x, z):
    q = R * R - x * x - z * z
    return math.sqrt(q) if q > 0 else 0.0


def bow(x):
    """the wall leans back against the water, like somebody holding a door shut"""
    return 128 - 0.00118 * (HALF ** 2 - x * x)


def wall(w):
    n = 13
    k = 0
    for i in range(n):
        x = -HALF + 26 + (2 * HALF - 52) * i / (n - 1)
        v = W.unit(L + S * 2 * 0.00118 * x)
        o = W.unit(np.cross(UP, v))
        o = o if o @ S < 0 else -o                                # the dry side
        top = (640, 700, 672, 736, 692, 644, 704, 660, 728, 688, 748, 700, 664)[i]
        z = bow(x)
        lo = low(x, z)
        m = round((top - lo) / 44)
        for h in range(m):
            y0, y1 = lo + (top - lo) * h / m, lo + (top - lo) * (h + 1) / m
            y = (y0 + y1) / 2
            t = 34 + 66 * (1 - (y - 400) / 350)                   # and it is much thicker at the bottom
            for e in (-1, 1):
                w.part = "block"
                w.plate(L * x + S * z + UP * y + o * (t * 0.5 + 10) * e, o, v, ((y1 - y0) * 0.94, 11, 49), C if h == m - 1 else (W.BLUE if (h + i) % 2 else B))
        w.part = "form"                                           # a box for the next bit
        c = L * x + S * z + UP * (top + 20)
        for e in (-1, 1):
            w.plate(c + o * 30 * e, o, v, (33, 5, 47), A)
        w.plate(c - UP * 13, UP, v, (46, 7, 47), W.BLUE)
        for j in range(2):
            w.part = "worker"
            person(w, c - UP * 9 + v * (j * 24 - 12) + o * 9 * (-1) ** j, UP, o * (-1) ** (i + j), (A, B)[(i + j) % 2], C, ((0.8, 0.8), (2.6, 0.7), (1.4, 1.4))[(i + j) % 3], 0.44)
        k += 1


def cliffs(w):
    for m in (-1, 1):
        for i in range(17):
            z = -416 + 52 * i
            for h in range(12):
                y = 268 + 47 * h
                if y + 26 < low(HALF, z):
                    continue
                x = HALF + 30 + 13 * math.sin(1.7 * i + 0.9 * h) + 0.06 * (y - 500)
                w.part = "cliff"
                w.plate(L * m * x + S * z + UP * y, W.unit(L * m + S * 0.25 * math.sin(2.2 * i + h) - UP * 0.05), S, (44, 21, 49), (C, W.BLUE, B, C, W.BLUE, C)[h % 6])
        for i in range(17):
            for j in range(3):
                z = -416 + 52 * i
                w.part = "rim"
                w.plate(L * m * (HALF + 62 + 50 * j) + S * z + UP * (RIM + 8 + 4 * math.sin(i + j)), UP, S, (47, 13, 49), A if (i + j) % 3 == 0 else W.BLUE)
    for k in range(16):                                           # knocking off all of the loose bits, so that they do not fall off by themselves
        m = 1 if k % 2 else -1
        z = -390 + 52 * k
        y = 566 + 190 * ((k * 0.618) % 1.0)
        c = L * m * (HALF - 12) + S * z + UP * y
        if abs(z - bow(HALF)) < 70:
            continue
        w.part = "scaler"
        person(w, c, W.unit(UP - L * m * 0.55), L * m, (A, B)[k // 2 % 2], C, ((1.6, 2.4), (2.6, 1.2))[k % 2], 0.74)
        a, b = c + UP * 64 - L * m * 20, L * m * (HALF + 14) + S * z + UP * (RIM + 16)
        n = max(1, round(np.linalg.norm(b - a) / 56))
        for j in range(n):
            w.part = "rope"
            w.plate(a + (b - a) * (j + 0.5) / n, S, W.unit(b - a), (4.5, 4.5, np.linalg.norm(b - a) / n * 0.95), A)


def cables(w):
    for q, z in enumerate((-46, 62, 176)):
        def at(x):
            return L * x + S * z + UP * (960 - 74 * (1 - (x / 430) ** 2))
        for e in (-1, 1):
            c = L * e * 430 + S * z
            for h in range(4):
                for m in (-1, 1):
                    w.part = "tower"
                    w.plate(c + S * m * (26 - 5 * h) + UP * (RIM + 36 + 40 * h), L, UP, (11, 11, 40), B)
                w.plate(c + UP * (RIM + 52 + 40 * h), L, W.unit(S + UP * (0.6 if h % 2 else -0.6)), (8, 8, 42), B)
        for i in range(17):
            a, b = at(-425 + 50 * i), at(-375 + 50 * i)
            w.part = "cable"
            w.plate((a + b) / 2, S, W.unit(b - a), (6, 6, 48), W.BLUE)
        for j in range(2):
            x = ((-180, 205), (40, -290), (120, -96))[q][j]
            drop = ((150, 60), (92, 120), (168, 50))[q][j]
            p = at(x)
            w.part = "bucket"
            for e in (-1, 1):
                w.plate(p + L * e * 15 - UP * 6, S, L, (17, 8, 17), A)
            for h in range(3):
                w.plate(p - UP * (16 + drop * (h + 0.5) / 3), S, UP, (5, 5, drop / 3 * 0.95), W.BLUE)
            c = p - UP * (drop + 52)
            for h in range(2):
                for t in range(6):
                    g = math.tau * t / 6
                    o = L * math.cos(g) + S * math.sin(g)
                    w.plate(c + o * (30 - 7 * h) - UP * (32 * h - 14), W.unit(o - UP * 0.18), np.cross(UP, o), (31, 8, 31 - 6 * h), C)
            for t in range(3):
                g = math.tau * t / 3
                o = L * math.cos(g) + S * math.sin(g)
                w.plate(c + o * 15 + UP * 41, np.cross(UP, o), W.unit(UP * 22 - o * 27), (6, 6, 34), W.BLUE)
            w.part = "bucketman"                                  # it is quicker than the stairs
            person(w, c + UP * 28 + L * 20, UP, S, A, B, (2.7, 0.8), 0.50)


def river(w):
    for i in range(13):                                           # it goes round by a hole in the hill, for now
        z = 230 + 26 * i if i < 7 else None
        if z is None:
            break
        for j in range(5):
            x = (j - 2) * 58
            y = low(x, z)
            if y < 90:
                continue
            w.part = "lake"
            w.plate(L * x + S * z + UP * max(y + 12, 505 - 0.0 * z), UP, S, (55, 9, 24), A)
    for m in (-1, 1):                                             # and out of it again, in a hurry
        c = L * m * (HALF + 8) - S * 190 + UP * 505
        for j in range(9):
            g = math.tau * j / 9
            o = S * math.cos(g) + UP * math.sin(g)
            w.part = "tunnel"
            w.plate(c - L * m * 14 + o * 42, o, L, (30, 11, 36), B)
        for j in range(9):
            t = j / 8
            for e in (-1, 0, 1):
                w.part = "jet"
                p = c - L * m * (40 + 150 * t) + UP * (-10 + 10 * t - 78 * t * t) + S * e * (17 + 17 * t) - S * 40 * t * t
                w.plate(p, W.unit(UP + L * m * t), W.unit(-L * m - UP * t * 0.9), (24, 12, 21), A if (j + e) % 3 else W.BLUE)
    for i in range(14):                                           # a railway, to bring the river something to be stopped with
        z = -430 + 38 * i
        x = -150 + 30 * math.sin(0.4 * i)
        y = low(x, z)
        if y < 120 or z > 60:
            continue
        d = W.unit(L * x + S * z + UP * y)
        f = turned(d, S)
        s = np.cross(d, f)
        w.part = "track"
        for m in (-1, 1):
            w.plate(d * (R + 7) + s * m * 17, d, f, (6, 6, 44), B)
        w.plate(d * (R + 3), d, s, (12, 5, 54), W.BLUE)
        if i % 2 == 0:
            w.part = "truck"
            for m in (-1, 1):
                w.plate(d * (R + 32) + s * m * 23, W.unit(s * m - d * 0.25), f, (29, 6, 47), C)
                w.plate(d * (R + 32) + f * m * 27, f, s, (27, 6, 38), C)
            w.plate(d * (R + 46), d, f, (32, 13, 42), W.BLUE)
    for k in range(34):
        g = 2.399963 * k
        d = W.unit(UP * (-0.05 - 0.9 * ((k * 0.377) % 1.0)) + (L * math.cos(g) + S * math.sin(g)) * 0.8)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        if k % 3 == 0:                                            # a town, of huts, for the people who are doing it
            for m in (-1, 1):
                w.part = "hut"
                w.plate(c + s * m * 27 + d * 21, s, f, (40, 6, 92), W.BLUE)
                w.plate(c + f * m * 47 + d * 21, f, s, (40, 6, 48), W.BLUE)
                w.plate(c + s * m * 16 + d * 51, W.unit(d + s * m * 0.7), f, (40, 6, 102), (B, A, C)[(k // 3) % 3])
        else:
            for h in range(3):
                for j in range(3):
                    q = math.tau * (j + 0.5 * h) / 3
                    o = f * math.cos(q) + s * math.sin(q)
                    w.part = "tree"
                    w.plate(c + d * (30 + 30 * h) + o * (17 - 4 * h), W.unit(o + d * 0.5), W.unit(d - o * 0.5), (35 - 8 * h, 7, 44), A)

    def paint(d, i, h):
        if d @ UP > 0.25:
            return ("bed", W.BLUE if (i + h) % 3 else B, abs(d @ L) > 0.3 and (i + h) % 3 == 0, 0)
        return ("desert", (C, W.BLUE, B, W.BLUE)[(i // 2 + h // 2) % 4], (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 3, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    wall(w)
    cliffs(w)
    cables(w)
    river(w)
    core(w)
    air.fill(w, "bucket", "rope", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="hat")
    land.first(w, "bucket", "bucketman", "worker", "scaler", "form", "block", "cable", "rope", "tower", "tunnel", "jet", "cliff", "rim", "truck", "track", "lake", "hut", "tree", "bed", "desert", "core")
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
    "whole": look(S * -820 + UP * 1000 + L * 180, UP * 640 + S * 60, 104, UP),
    "bucket": look(S * -230 + UP * 850 + L * 40, L * -150 + UP * 730 + S * -30, 104, UP),
    "foot": look(S * -390 + UP * 420 + L * 60, UP * 640 + S * 60, 104, UP),
    "cliff": look(L * 120 + S * -330 + UP * 690, L * 330 + S * -60 + UP * 670, 104, UP),
    "top": look(L * -250 + UP * 850 + S * 60, L * 180 + UP * 690 + S * 20, 104, UP),
    "far": look(L * 760 - S * 700 + UP * 620, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Peaks", "membrane": "Strata", "cytoplasm": ("Bailing", "layers"), "sky": "Nearlythrough"}
FLORA = [
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cotylorhiza", "Mass", 4), ("Scallop", "Charge", 4), ("Remora", "Time", 4), ("Apalone", "Space", 4), ("Flounder", "Mass", 4))]
HIVES = []
