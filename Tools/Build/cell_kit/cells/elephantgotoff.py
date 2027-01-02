"""A railway that hangs upside down over a river through the middle of a town, with an elephant in one of the carriages.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "elephantgotoff"
SEED = 4104
NAME = "The Elephant Got Off Before the Station"
DESCRIPTION = "Carriages hanging from a rail on iron legs that stand with a foot on each bank. In 1950 they gave a young elephant a ride, and it did not like it, and it jumped out into the river and was quite all right."
ORIGIN = {
    "maker": "a river with a town squashed in on both sides of it",
    "today": "a railway, and nowhere to put it but in the air",
    "needs": "an elephant, once, and never again",
}
G0 = 456.0
H = W.frame([0.21, 0.94, 0.27], [0.91, 0.02, -0.41])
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


TOP = 905.0
WET = 0.25
JUMP = 0.92


def beam(w, p, q, wide, team, face, n=None):
    v = q - p
    L = np.linalg.norm(v)
    n = n or max(1, round(L / 58))
    for i in range(n):
        w.plate(p + v * (i + 0.5) / n, turned(W.unit(v), face), W.unit(v), (wide, wide, L / n * 0.95), team)


def rail(w):
    N = 90
    for i in range(N):
        b, c = math.tau * i / N, math.tau * (i + 1) / N
        f = at((b + c) / 2 + math.pi / 2)
        d = at((b + c) / 2)
        L = math.tau * TOP / N
        w.part = "rail"
        w.plate(d * TOP, d, f, (15, 15, L * 0.96), C)
        w.plate(d * (TOP + 58), d, f, (34, 11, L * 0.96), W.BLUE)
        p, q = (at(b, 0, TOP + 8), at(c, 0, TOP + 50))
        if i % 2:
            p, q = at(b, 0, TOP + 50), at(c, 0, TOP + 8)
        beam(w, p, q, 9, B, UP, 1)
    for i in range(18):                                           # one foot on each bank
        b = math.tau * (i + 0.5) / 18
        for m in (-1, 1):
            p, q = at(b, m * 0.315, R + 4), at(b, m * 0.016, TOP + 72)
            w.part = "leg"
            for e in (-1, 1):
                x = at(b + math.pi / 2) * e
                beam(w, p + x * 26, q + x * 9, 15, B, x)
            for h in range(1, 7):
                c = p + (q - p) * h / 7
                w.plate(c, W.unit(c), at(b + math.pi / 2), (10, 10, 46 - 4 * h), W.BLUE)
            w.plate(p + W.unit(p) * 9, W.unit(p), at(b + math.pi / 2), (52, 24, 84), W.BLUE)


def carriage(w, b, k, hole=False):
    """Everybody in it is looking at the elephant, or at where the elephant was."""
    d = at(b)
    f = at(b + math.pi / 2)
    s = np.cross(d, f)
    c = d * (TOP - 78)
    col = (C, A)[k % 2]
    for i in range(4):
        x = (i - 1.5) * 47
        for m in (-1, 1):
            if hole and m > 0 and i in (1, 2):
                w.part = "car"
                v = W.unit(s + d * 0.2 * (i - 1.5) + f * (i - 1.5))
                w.plate(c + f * x * 1.7 + s * 52 - d * 12, W.unit(np.cross(v, d)), d, (34, 6, 52), col)
                continue
            w.part = "car"
            w.plate(c + f * x + s * m * 31 - d * 24, s, f, (31, 7, 45), col)
            w.plate(c + f * x + s * m * 31 + d * 36, s, f, (13, 7, 45), col)
            w.part = "passenger"
            w.plate(c + f * (x + 5) + s * m * 25 + d * 10, f, d, (17, 14, 24), (W.BLUE, B, W.BLUE, C if col is A else A)[(i + k + m) % 4])
            w.part = "car"
            w.plate(c + f * (x + 23) + s * m * 31 + d * 10, s, d, (6, 6, 34), W.BLUE)
        w.plate(c + f * x - d * 42, d, f, (58, 7, 45), W.BLUE)
        w.plate(c + f * x + d * 45, d, f, (64, 7, 45), col)
    for e in (-1, 1):
        w.plate(c + f * e * 97, f, s, (76, 7, 58), col)
        w.plate(c + f * e * 102 + d * 13, f, s, (28, 4, 42), W.BLUE)
        w.part = "wheel"
        w.plate(c + f * e * 52 + d * 60, f, d, (12, 12, 30), B)
        for h in (0, 1):
            g = math.pi / 4 * h
            w.plate(c + f * e * 52 + d * 92 + s * 0, s, d * math.cos(g) + f * math.sin(g), (27, 9, 27), W.BLUE)


def elephant(w):
    p, d, f, s = seat(JUMP + 0.03)
    f = W.unit(f * 0.75 + s * 0.65)
    s = np.cross(d, f)
    K = 1.75
    c = p + d * 40
    w.part = "elephant"
    for i in range(3):
        w.plate(c + f * (i - 1) * 36 * K + d * (26 + 5 * (i == 1)) * K, d, f, ((56, 62, 54)[i] * K, 44 * K, 34 * K), B)
    h = c + f * 74 * K + d * 48 * K
    w.plate(h, f, d, (42 * K, 38 * K, 46 * K), B)
    for m in (-1, 1):
        w.plate(h + s * m * 42 * K - f * 6 * K + d * 2 * K, W.unit(f + s * m * 0.35), d, (42 * K, 6 * K, 50 * K), C)
        w.plate(h + s * m * 12 * K + f * 22 * K + d * 8 * K, f, d, (7 * K, 4 * K, 8 * K), A)
        w.plate(h + s * m * 14 * K + f * 32 * K - d * 14 * K, s, W.unit(f + d * 0.3), (6 * K, 6 * K, 26 * K), W.BLUE)
    for j in range(6):                                            # quite all right
        g = -0.6 + 0.42 * j
        r = h + f * (28 + 13 * j) * K + d * (-16 + 2.3 * j * j) * K
        w.plate(r, W.unit(d * math.cos(g) - f * math.sin(g)), W.unit(f * math.cos(g) + d * math.sin(g)), ((19 - 1.6 * j) * K, (18 - 1.5 * j) * K, 14 * K), B)
    for j in range(8):
        w.part = "drop"
        w.plate(h + f * (100 + 9 * j) * K + d * (46 + 20 * j - 2.4 * j * j) * K + s * 8 * math.sin(3 * j), f, d, (11, 11, 15), A)
    for r, n, q, z in ((168, 18, 0.35, 15), (222, 24, 0.75, 16)):
        for j in range(n):
            g = math.tau * j / n
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "splash"
            H = z + 26 * math.sin(2.7 * j) ** 2
            w.plate(p + o * r + d * H * 0.5 - d * r * r / (2 * R), W.unit(o + d * q * 0.4), W.unit(d + o * q), (math.tau * r / n * 0.72, 8, H * 1.7), W.BLUE if j % 3 else A)


def town(w):
    elephant(w)
    for k in range(7):
        b = JUMP - 0.10 + math.tau * k / 7
        carriage(w, b, k, k == 0)
        carriage(w, b - 0.247, k, False)
    for m in (-1, 1):
        for row, (y, n) in enumerate(((0.50, 36), (0.72, 31), (0.95, 23))):
            for i in range(n):
                b = math.tau * (i + 0.5 * row) / n
                d = at(b, m * y)
                f = turned(d, -UP * m)
                s = np.cross(d, f)
                c = d * (R + 1)
                wd = math.tau * R * math.cos(y) / n * 0.86
                H = 2 + (i * 7 + row) % 3 - (row == 2)
                col = (W.BLUE, C, W.BLUE, B, C)[(i * 2 + row) % 5]
                for h in range(H):
                    q = c + d * (24 + 46 * h)
                    w.part = "house"
                    w.plate(q + f * 28, f, s, (43, 7, wd), col)
                    for e in (-1, 1):
                        w.plate(q + s * e * wd * 0.46 - f * 4, s, f, (43, 7, 52), col)
                    if row < 2:
                        w.part = "window"
                        for e in (-1, 1):
                            w.plate(q + f * 33 + s * e * wd * 0.22, f, d, (15, 4, 25), W.BLUE if col is not W.BLUE else B)
                w.part = "roof"
                for e in (-1, 1):
                    w.plate(c + f * e * 15 + d * (46 * H + 18), W.unit(d + f * e * 0.95), s, (44, 7, wd * 1.04), A if (i + row) % 3 == 0 else (C if col is not C else B))
        for i in range(34):                                       # it was in all of the newspapers
            b = JUMP + (0.095 * (i - 17) if i % 3 else 0.37 * i)
            d = at(b, m * (0.355 + 0.028 * (i % 2)))
            w.part = "person"
            person(w, d * (R + 3), d, turned(d, -UP * m + at(JUMP) * 0.6), (C, B, A)[i % 3], (A, C, B)[(i // 2) % 3], ((2.7, 2.7), (1.5, 0.5), (0.5, 2.6))[i % 3], 0.60)

    def paint(d, i, h):
        y = abs(lat(d))
        if y < WET:
            return ("river", A if (i // 2 + h) % 5 else W.BLUE, False, 0)
        if y < 0.31:
            return ("bank", W.BLUE, False, 0)
        return ("yard", B if (i + h) % 4 else W.BLUE, (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - (18 if abs(lat(d)) < WET else 2), 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rail(w)
    town(w)
    core(w)
    land.first(w, "elephant", "drop", "splash", "passenger", "wheel", "car", "person", "window", "leg", "rail", "roof", "house", "river", "bank", "yard", "core")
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
    "whole": look(at(JUMP + 0.75, 0.42, 1140), at(JUMP, 0.0, 660), 104, UP),
    "elephant": look(at(JUMP + 0.50, 0.13, 690), at(JUMP + 0.03, 0.0, 590), 104, at(JUMP + 0.3)),
    "along": look(at(JUMP + 2.2, 0.06, 700), at(JUMP + 2.75, 0.0, 740), 104, at(JUMP + 2.5)),
    "hole": look(at(JUMP - 0.02, 0.38, 860), at(JUMP - 0.08, 0.0, 790), 104, at(JUMP)),
    "street": look(at(4.2, 0.40, 570), at(4.7, 0.1, 720), 104, at(4.4)),
    "far": look(at(3.4, -0.8, 1150), at(3.4, 0.0, 560), 104, UP),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Wrongwayround", "cytoplasm": ("Trainset", "layers"), "sky": "Warmerbynow"}
FLORA = [
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Betta", "Time", 4), ("Waterscorpion", "Charge", 4), ("Mudskipper", "Mass", 4), ("Manatee", "Space", 2), ("Dytiscus", "Charge", 4))]
HIVES = []
