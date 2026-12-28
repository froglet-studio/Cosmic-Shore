"""A hill covered in painted houses piled one on top of another, with stairs instead of streets.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wrongstairs"
SEED = 4099
NAME = "He Has Taken It Up the Wrong Stairs"
DESCRIPTION = "The postman has climbed four hundred steps with a parcel, and the house he wants is the blue one on the other side."
ORIGIN = {
    "maker": "a hill that nobody was going to build on",
    "today": "a house on top of a house, and stairs in between",
    "needs": "a letter with the right name on it",
}
G0 = 456.0
H = W.frame([0.20, 0.94, 0.28], [0.91, 0.0, -0.41])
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
R = 466.0
STAIRS = 7


def at(a, b, r=1.0):
    return (UP * math.cos(a) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(a)) * r


def angles(d):
    return math.acos(max(-1.0, min(1.0, d @ UP))), math.atan2(d @ S2, d @ S1)


def rise(a):
    return R + 470 * max(0.0, 1 - max(0.0, a - 0.14) / 1.36) ** 1.15


def stair(k, a):
    return math.tau * k / STAIRS + 0.55 * math.sin(1.7 * a + k)


def gap(a, b):
    """How far it is, along the hill, to the nearest stairs."""
    g = min(abs((b - stair(k, a) + math.pi) % math.tau - math.pi) for k in range(STAIRS))
    return g * math.sin(a) * rise(a)


def frame(a, b):
    d = at(a, b)
    f = W.unit(at(a + 0.01, b) - d)
    return d, f, np.cross(d, f)


def houses(w):
    n = 0
    for i in range(14):
        a = 0.235 + 0.0915 * i
        r = rise(a)
        m = max(6, int(math.tau * math.sin(a) * r / 82))
        for j in range(m):
            b = math.tau * (j + 0.5 * (i % 2)) / m
            if gap(a, b) < 68:
                continue
            d, f, s = frame(a, b)
            blue = i == 7 and abs(b - 3.35) < 0.10                 # that one. The blue one
            z = 0.5 + 0.5 * math.sin(3.1 * a + 2 * b) * math.cos(5.3 * b - 4 * a)
            col = A if blue else (C, W.BLUE, B, C, B, W.BLUE)[(n * 5 + int(3 * z)) % 6]
            H = 1 + ((n * 7) % 5 < 2) + 2 * blue
            c = d * (r - 8)
            up = W.unit(d * 0.75 + UP * 0.35)
            f = turned(up, f)
            s = np.cross(up, f)
            for h in range(H):
                q = c + up * (32 + 58 * h) - f * 9 * h + s * 7 * math.sin(n) * h
                k = col if h == 0 or blue else (B, C, W.BLUE, C)[(n + h) % 4]
                w.part = "house"
                w.plate(q + f * 27, f, s, (56, 7, 70), k)
                for m2 in (-1, 1):
                    w.plate(q + s * m2 * 33 - f * 4, s, f, (56, 7, 54), k)
                w.part = "window"
                w.plate(q + f * 32 + s * 16, f, up, (17, 5, 23), W.BLUE if k is not W.BLUE else C)
                if h == 0:
                    w.plate(q + f * 32 - s * 14 - up * 7, f, up, (19, 5, 40), (A if n % 3 == 0 else W.BLUE) if k is not W.BLUE else B)
                else:
                    w.plate(q + f * 32 - s * 16, f, up, (17, 5, 23), W.BLUE if k is not W.BLUE else C)
            w.part = "roof"
            t = c + up * (58 * H + 7) - f * 9 * (H - 1)
            w.plate(t - f * 2, up, s, (64, 6, 76), k)
            if n % 3 == 0:
                w.part = "tank"
                w.plate(t + up * 19 - f * 10 + s * 12, up, f, (27, 27, 27), A)
            elif n % 7 == 1:
                w.part = "person"
                person(w, t + up * 4, up, f, (A, B, C)[n % 3], (C, A, B)[n % 3], ((2.6, 2.6), (0.6, 2.7), (1.4, 1.4))[(n // 7) % 3], 0.46)
            n += 1


def stairs(w):
    for k in range(STAIRS):
        for i in range(44):
            a = 0.175 + 1.30 * i / 43
            b = stair(k, a)
            d = at(a, b)
            c = d * rise(a)
            g = at(a + 0.012, stair(k, a + 0.012)) * rise(a + 0.012) - c
            up = W.unit(d * 0.75 + UP * 0.35)
            f = turned(up, g)
            w.part = "stairs"
            w.plate(c + up * (2 if i % 2 else -3), up, f, (72, 12, 26), W.BLUE if k else C)
        for i in range(6):
            a = 0.30 + 0.20 * i + 0.03 * k
            d = at(a, stair(k, a))
            up = W.unit(d * 0.75 + UP * 0.35)
            g = at(a + 0.012, stair(k, a + 0.012)) * rise(a + 0.012) - d * rise(a)
            f = turned(up, g * (1 if (i + k) % 2 else -1))
            s = np.cross(up, f)
            w.part = "person"
            post = k == 0 and i == 2                              # four hundred steps, with a parcel
            p = d * rise(a) + up * 9 + s * (0 if post else 17)
            person(w, p, up, f, C if post else (A, B, W.BLUE)[(i + k) % 3], A if post else (B, C, A)[(i + 2 * k) % 3], (1.5, 1.5) if post else (0.6, 0.5), 0.80 if post else 0.52)
            if post:
                w.part = "parcel"
                w.plate(p + f * 34 + up * 53, f, s, (30, 26, 40), B)
                w.plate(p + f * 34 + up * 69, up, f, (8, 5, 28), W.BLUE)


def top(w):
    c = UP * (rise(0) + 2)                                        # the only flat bit, so it is for football
    w.part = "pitch"
    for i in range(6):
        for j in range(4):
            w.plate(c + S1 * (i - 2.5) * 40 + S2 * (j - 1.5) * 42, UP, S1, (40, 8, 38), A if i % 2 else W.BLUE)
    for e in (-1, 1):
        w.part = "goal"
        for m in (-1, 1):
            w.plate(c + S1 * e * 112 + S2 * m * 34 + UP * 24, S1, UP, (7, 7, 42), C)
        w.plate(c + S1 * e * 112 + UP * 48, S1, S2, (7, 7, 76), C)
    for k in range(9):
        g = 2.399963 * k
        r = 26 * math.sqrt(k + 0.6)
        p = c + S1 * math.cos(g) * r * 1.15 + S2 * math.sin(g) * r * 0.85 + UP * 5
        w.part = "person"
        person(w, p, UP, turned(UP, S1 * (12 - r * math.cos(g)) - S2 * r * math.sin(g) + S2 * 3), C if k % 2 else B, W.BLUE, ((0.7, 1.2), (2.6, 2.4))[k % 2], 0.50)
    w.plate(c + UP * 78 + S1 * 40, UP, S1, (15, 15, 15), W.BLUE)
    for k in range(11):                                           # kites, off the roofs
        b = 0.57 * k + 0.3
        a = 0.45 + 0.09 * (k % 4)
        d = at(a, b)
        p = d * (rise(a) + 190 + 34 * (k % 3))
        f = turned(d, at(a, b + 0.3) - d)
        s = np.cross(d, f)
        o = W.unit(d * 0.5 + f)
        v = W.unit(d - f * 0.5)
        w.part = "kite"
        w.plate(p, o, W.unit(v + s), (44, 5, 44), (C, A, B)[k % 3])
        for j in range(6):
            w.plate(p - v * (40 + 17 * j) - o * 4 * j + s * 11 * math.sin(1.3 * j), W.unit(o + s * 0.3 * (-1) ** j), v, (17, 4, 9), W.BLUE if j % 2 else (C, A, B)[k % 3])

    def paint(d, i, h):
        a, b = angles(d)
        if a < 1.52:
            return ("hill", B if a > 0.2 else W.BLUE, a < 1.50 and gap(max(a, 0.05), b) > 62 and (i + 2 * h) % 6 == 0, 0)
        if a < 1.86:
            return ("beach", W.BLUE if (i + h) % 2 else C, (i + h) % 3 == 0, 0)
        return ("sea", A if (int(9 * a) % 3) else W.BLUE, (i + 2 * h) % 5 == 0, 0)
    ground(w, lambda d: rise(angles(d)[0]) - 14 if angles(d)[0] < 1.52 else R - 4, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    houses(w)
    stairs(w)
    top(w)
    core(w)
    air.fill(w, "house", "steps", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="pot")
    land.first(w, "parcel", "person", "kite", "goal", "window", "tank", "pitch", "stairs", "roof", "house", "hill", "beach", "sea", "core")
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
    "whole": look(at(1.05, 0.3, 1165), UP * 420, 104, UP),
    "stairs": look(at(1.16, stair(0, 1.16), rise(1.16) + 72), at(0.62, stair(0, 0.62), rise(0.62) + 70), 104, UP),
    "post": look(at(0.55, stair(0, 0.55), rise(0.55) + 95), at(0.80, stair(0, 0.80), rise(0.80) + 45), 104, UP),
    "blue": look(at(1.15, 3.35, 850), at(0.86, 3.35, rise(0.86) + 90), 104, UP),
    "football": look(at(0.24, 1.9, rise(0) + 150), UP * (rise(0) + 25), 104, UP),
    "far": look(at(1.7, 4.4, 1140), UP * 330, 104, UP),
}
PARTS = {"nucleus": "Hats", "membrane": "Puzzle", "cytoplasm": ("Studio", "streams"), "sky": "Leadlight"}
FLORA = [
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Cherry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Space", 4), ("WeaverBird", "Time", 4), ("Pachycephalosaurus", "Mass", 2), ("Tyrannosaurus", "Charge", 2), ("Hedgehog", "Charge", 2))]
HIVES = []
