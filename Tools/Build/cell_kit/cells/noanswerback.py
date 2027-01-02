"""A valley where there are more scarecrows than people.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "noanswerback"
SEED = 4079
NAME = "They Do Not Answer Back"
DESCRIPTION = "A village where somebody made a doll for everybody who left, and put them at the bus stop."
ORIGIN = {
    "maker": "a village where everybody moved away",
    "today": "somebody with a lot of old clothes, and a needle",
    "needs": "a bus, on Thursdays",
}
G0 = 456.0
H = W.frame([0.20, 0.93, 0.31], [0.90, 0.04, -0.43])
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
R = 472.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def road(t):
    return 0.10 * math.sin(2 * t) + 0.05 * math.sin(5 * t + 1)


def rise(d):
    t, y = away(d)
    q = abs(y - road(t))
    return R + 34 * math.floor(max(0.0, q - 0.42) / 0.155)


def spot(t, a=0.0):
    d = at(t, road(t) + a)
    f = turned(d, at(t + 0.01, road(t + 0.01) + a) - d)
    return d, f, np.cross(d, f)


def doll(w, c, u, f, coat, hat, pose="stand", K=1.0, nod=0.0):
    """Rags in old clothes. They are all a little bit too fat, and their hands are gloves."""
    f = turned(u, f)
    s = np.cross(u, f)
    z = 0 if pose == "sit" else 34
    w.part = "doll"
    for m in (-1, 1):
        if pose == "sit":
            w.plate(c + (s * m * 11 + f * 19 + u * 36) * K, u, f, (16 * K, 15 * K, 36 * K), W.BLUE)
            w.plate(c + (s * m * 11 + f * 38 + u * 17) * K, f, u, (14 * K, 14 * K, 34 * K), W.BLUE)
        else:
            w.plate(c + (s * m * 10 + u * 20) * K, f, W.unit(u - s * m * 0.08), (16 * K, 16 * K, 38 * K), W.BLUE)
    b = c + u * (z + 32) * K if pose != "sit" else c + u * 56 * K
    v = W.unit(u + f * nod)
    w.plate(b, f, v, (38 * K, 28 * K, 46 * K), coat)
    for m in (-1, 1):
        a = W.unit(-u + s * m * (0.42 if pose != "work" else 0.2) + f * (0.2 if pose != "work" else 1.2))
        w.plate(b + v * 13 * K + s * m * 24 * K + a * 18 * K, np.cross(a, s), a, (13 * K, 13 * K, 38 * K), coat)
        w.plate(b + v * 13 * K + s * m * 24 * K + a * 42 * K, np.cross(a, s), a, (11 * K, 8 * K, 13 * K), W.BLUE)
    h = b + v * 41 * K + f * nod * 8 * K
    w.plate(h, f, v, (25 * K, 25 * K, 25 * K), W.BLUE)
    w.part = "scarf"
    w.plate(b + v * 26 * K, v, f, (31 * K, 8 * K, 29 * K), hat)
    w.part = "straw"
    for j in range(5):
        o = f * math.cos(math.tau * j / 5) + s * math.sin(math.tau * j / 5)
        w.plate(h + v * 17 * K + o * 13 * K, W.unit(v + o * 0.55), np.cross(v, o), (22 * K, 4 * K, 17 * K), C)


def house(w, d, f, hue, wd=128):
    f = turned(d, f)
    s = np.cross(d, f)
    c = d * (rise(d) + 3)
    for m in (-1, 1):
        w.part = "house"
        w.plate(c + f * m * 42 + d * 25, f, s, (46, 7, wd), hue)
        w.plate(c + s * m * wd / 2 + d * 25, s, f, (46, 7, 78), hue)
        w.plate(c + s * m * wd / 2 + d * 74, s, d, (44, 7, 46), W.BLUE)
        w.part = "roof"                                           # steep, for the snow
        for x in (-1, 1):
            w.plate(c + f * m * 34 + s * x * (wd / 4 + 5) + d * 87, W.unit(d * 0.62 + f * m), W.unit(d - f * m * 0.62), (wd / 2 + 7, 13, 96), C if hue != C else B)
    w.part = "ridge"
    w.plate(c + d * 133, d, s, (17, 9, wd + 24), W.BLUE)
    w.part = "door"
    w.plate(c + f * 48 + d * 22, f, d, (24, 5, 36), A)


def houses(w):
    for k in range(17):
        t = math.tau * k / 17 + 0.1
        if abs(math.atan2(math.sin(t - 0.1), math.cos(t - 0.1))) < 0.2:
            continue
        a = 0.31 * (1 if k % 2 else -1)
        d, f, s = spot(t, a)
        house(w, d, at(away(d)[0], road(away(d)[0])) - d, (B, W.BLUE, A)[k % 3])
        e, f, s = spot(t + 0.11, a * 0.76)                        # and somebody outside it
        doll(w, e * (R + 4), e, at(away(e)[0], 0.0) - e if k % 3 else f, (A, C, B)[k % 3], (B, A, C)[k % 3], "stand" if k % 2 else "work", 0.95, 0.12 * (k % 3))


def busstop(w):
    d, f, s = spot(0.1, 0.20)
    f = turned(d, at(0.1, road(0.1)) - d)
    s = np.cross(d, f)
    c = d * (R + 3)
    w.part = "stop"
    for m in (-1, 1):
        w.plate(c + s * m * 104 - f * 4 + d * 56, s, d, (62, 7, 108), B)
    for x in range(4):
        w.plate(c - f * 38 + s * (x - 1.5) * 52 + d * 56, f, d, (47, 7, 108), W.BLUE if x % 2 else B)
    for x in range(5):
        w.plate(c + s * (x - 2) * 46 + d * 122, W.unit(d + f * 0.16), f, (43, 8, 104), C if x % 2 else W.BLUE)
    w.plate(c - f * 15 + d * 27, d, s, (30, 8, 188), A)
    for x in range(5):                                            # they have been here since two thousand and six
        doll(w, c - f * 17 + s * (x - 2) * 38 + d * 4, d, f, (A, C, B, C, A)[x], (C, B, A, A, B)[x], "sit", 0.88, (0.0, 0.3, 0.05, 0.0, 0.45)[x])
    q = c + s * 142 + f * 22
    w.part = "stop"
    w.plate(q + d * 58, f, d, (7, 7, 112), W.BLUE)
    w.plate(q + d * 120, f, s, (40, 6, 40), C)
    w.plate(q + d * 120 + f * 5, f, s, (24, 5, 24), A)
    d, f, s = spot(0.1 - 0.34, 0.015)                             # it slows down for them. The driver is new
    c = d * (R + 4)
    w.part = "bus"
    for m in (-1, 1):
        for x in range(4):
            w.plate(c + s * m * 32 + f * (x - 1.5) * 40 + d * 32, s, f, (38, 7, 38), C)
            w.plate(c + s * m * 32 + f * (x - 1.5) * 40 + d * 66, s, f, (25, 5, 32), A)
        for x in (-1, 1):
            w.plate(c + s * m * 32 + f * x * 48 + d * 14, s, f, (28, 12, 28), B)
        w.plate(c + f * m * 82 + d * 44, f, s, (62, 7, 60), W.BLUE if m > 0 else C)
    w.plate(c + d * 84, d, f, (68, 8, 166), W.BLUE)


def school(w):
    """Two children, and there used to be two children. They made these themselves."""
    d, f, s = spot(2.45, 0.0)
    for r in range(3):
        for x in range(4):
            if r == 1 and x == 2:
                continue
            e = W.unit(d * R + f * (r * 66 - 40) + s * ((x - 1.5) * 58))
            q = turned(e, f)
            c = e * (R + 4)
            doll(w, c - q * 12 - e * 6, e, q, (A, B, C)[(r + x) % 3], (C, A, B)[(r * 2 + x) % 3], "sit", 0.70, 0.1 + 0.2 * ((r + x) % 2))
            w.part = "desk"
            w.plate(c + q * 24 + e * 41, e, q, (42, 6, 22), W.BLUE)
            w.plate(c + q * 24 + e * 19, q, e, (6, 5, 36), W.BLUE)
    e = W.unit(d * R + f * 176)
    q = turned(e, d - e * (d @ e))
    doll(w, e * (R + 4), e, q, B, A, "work", 1.05)
    e = W.unit(d * R + f * 214)
    q = turned(e, d - e * (d @ e))
    w.part = "board"
    w.plate(e * (R + 74), q, np.cross(e, q), (76, 7, 166), A)
    for j in range(5):
        w.plate(e * (R + 90 - 14 * (j % 2)) + np.cross(e, q) * (j - 2) * 26 + q * 6, q, np.cross(e, q), (5, 4, 19), C)


def fields(w):
    k = 0
    for i in range(46):
        for m in (-1, 1):
            k += 1
            t = math.tau * i / 46 + 0.03 * m
            a = m * (0.53 + 0.155 * ((i * 5 + (m > 0)) % 4))
            d, f, s = spot(t, a)
            if abs(away(d)[1]) > 1.2:
                continue
            c = d * (rise(d) + 4)
            if k % 3 == 0:
                doll(w, c, d, f * math.cos(k) + s * math.sin(k), (C, A, B)[k // 3 % 3], (A, B, C)[k // 3 % 3], "work" if k % 2 else "stand", 0.95, 0.35 if k % 2 else 0.0)
            else:                                                 # rice, tied up to dry
                for j in range(5):
                    o = f * math.cos(math.tau * j / 5) + s * math.sin(math.tau * j / 5)
                    w.part = "rice"
                    w.plate(c + o * 13 + d * 24, W.unit(o + d * 0.3), W.unit(d - o * 0.35), (13, 6, 48), C if k % 2 else B)


def her(w):
    """And this one is real. She is waving."""
    d, f, s = spot(-0.42, -0.16)
    f = turned(d, at(-0.3, 0.05) - d)
    c = d * (R + 5)
    w.part = "person"
    person(w, c, d, f, C, A, (2.9, 0.7), 1.1)
    for j in range(4):
        e = c + np.cross(d, f) * (46 + 12 * (j % 2)) + d * (12 + 15 * j)
        w.part = "scarf"
        w.plate(e, d, W.unit(f + np.cross(d, f) * math.sin(j)), (34, 12, 28), (A, B, C, W.BLUE)[j])


def valley(w):
    def paint(d, i, h):
        t, y = away(d)
        q = abs(y - road(t))
        if q < 0.095:
            return ("road", W.BLUE, False, 0)
        if q < 0.42:
            return ("green", B, (i + h) % 4 == 0, 0)
        g = int((q - 0.42) / 0.155)
        return ("terrace", (A, B, W.BLUE)[(g + (y > 0)) % 3], (i * 3 + h) % 5 == 0, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    her(w)
    busstop(w)
    school(w)
    houses(w)
    fields(w)
    valley(w)
    core(w)
    air.fill(w, "pumpkin", "fence", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "person", "scarf", "doll", "straw", "desk", "board", "stop", "bus", "door", "ridge", "roof", "house", "rice", "road", "green", "terrace", "core")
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
    "whole": look(UP * 980 + S2 * 660, UP * 260, 104, UP),
    "bus": look(spot(0.02, -0.03)[0] * 555, spot(0.1, 0.20)[0] * 535, 104, spot(0.1, 0.1)[0]),
    "school": look(spot(2.22, 0.04)[0] * 610, spot(2.62, 0.0)[0] * 520, 104, spot(2.4)[0]),
    "street": look(spot(0.95, 0.0)[0] * 560, spot(1.5, 0.0)[0] * 530, 104, spot(1.2)[0]),
    "her": look(spot(-0.26, 0.03)[0] * 560, spot(-0.42, -0.16)[0] * 535, 104, spot(-0.3)[0]),
    "far": look(-UP * 700 - S2 * 860, UP * 0, 104, S1),
}
PARTS = {"nucleus": "Hats", "membrane": "Telegraph", "cytoplasm": ("Crowsdontmind", "even"), "sky": "Onemorefurrow"}
FLORA = [
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kudu", "Time", 2), ("Kentrosaurus", "Mass", 2), ("Llama", "Charge", 2), ("Badger", "Space", 4), ("Squirrel", "Space", 2))]
HIVES = []
