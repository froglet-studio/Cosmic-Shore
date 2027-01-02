"""A giant sitting in a cliff beside a river with his hands on his knees, and people walking about on his feet.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mindhisfoot"
SEED = 4171
NAME = "Mind His Foot"
DESCRIPTION = "It took them ninety years. Three rivers meet here and the water used to break up the boats, so a monk decided that somebody ought to sit there and keep an eye on it. You could have a picnic on his big toenail. There are a thousand curls on his head and every one of them is a separate stone, and there are drains behind his ears for the rain. And it did work. All the stone that they cut out went in the river, and that calmed it down. Come in by boat, go up past his knee, and look him in the eye."
ORIGIN = {
    "maker": "a cliff where three rivers meet",
    "today": "ninety years, and a very patient monk",
    "needs": "nobody else to try and have a picnic on his toe",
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
F, S = X, Z
R = 464.0
LEV = R + 14.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def drum(w, part, x, z, h0, h1, rx, rz, n, col, fold=0, a0=-1.75, a1=1.75):
    """the front of something round, as somebody would cut it"""
    rows = max(1, round((h1 - h0) / 44))
    H = (h1 - h0) / rows
    for i in range(rows):
        for j in range(n):
            g = a0 + (a1 - a0) * (j + 0.5) / n
            o = W.unit(F * math.cos(g) / rx + S * math.sin(g) / rz)
            t = W.unit(np.cross(UP, o))
            L = (a1 - a0) / n * math.hypot(rx * math.sin(g), rz * math.cos(g))
            w.part = part
            w.plate(P(x, z, h0 + H * (i + 0.5)) + F * rx * math.cos(g) + S * rz * math.sin(g), o, t, (H * 0.95, 13, L * 0.95), W.BLUE if fold and (i + j) % fold == 0 else col)


def giant(w):
    """he sat down, and that was that"""
    for m in (-1, 1):
        for i in range(3):                                        # that is his foot
            w.part = "foot"
            w.plate(P(150 + 38 * i, m * 76, 24 - 3 * i), W.unit(UP + F * 0.12 * i), F, (72, 38 - 5 * i, 36), C)
        for i in range(5):
            z = m * (76 + (i - 2) * 16)
            w.part = "nail"
            w.plate(P(252 - 4 * abs(i - 2), z, 27), UP, F, (11, 5, 13), A)
            w.part = "foot"
            w.plate(P(248 - 4 * abs(i - 2), z, 15), UP, F, (14, 19, 28), C)
        drum(w, "leg", 96, m * 78, 32, 208, 42, 46, 5, C, 3)
        for i in range(4):                                        # you could land something on his knee
            w.part = "leg"
            w.plate(P(116 - 44 * i, m * 80, 222), UP, F, (86, 26, 42), C)
        w.part = "hand"
        w.plate(P(98, m * 76, 241), UP, F, (50, 13, 58), W.BLUE)
        for i in range(4):
            w.plate(P(142, m * 76 + (i - 1.5) * 13, 236), W.unit(UP + F * 0.5), W.unit(F - UP * 0.5), (11, 11, 32), W.BLUE)
        for i in range(5):                                        # his arms come down the outside
            q = i / 4
            w.part = "arm"
            w.plate(P(6 + 60 * q ** 2, m * (146 - 40 * q ** 2), 424 - 172 * q), W.unit(F + S * m * 0.8), W.unit(-UP + F * 0.5 * q - S * m * 0.2 * q), (47, 38, 46), C)
        w.part = "ear"
        for i in range(3):
            w.plate(P(-2, m * 72, 548 - 27 * i), S, UP, (24 - 6 * i, 12, 26), W.BLUE)
    drum(w, "chest", 0, 0, 236, 452, 58, 122, 9, C, 0)
    for i in range(9):                                            # and that is the edge of what he has got on
        g = -1.0 + 0.25 * i
        w.part = "robe"
        w.plate(P(66, -92 + 21 * i, 432 - 17 * i), F, W.unit(S * 21 - UP * 17), (17, 12, 26), A)
    drum(w, "chest", -4, 0, 452, 486, 36, 48, 5, C)
    rad = lambda h: 68 * math.sqrt(max(0.05, 1 - ((h - 556) / 84) ** 2))
    for i in range(5):                                            # his head is as big as a block of flats
        h = 498 + 32 * i
        r = rad(h)
        for j in range(9):
            g = -1.7 + 3.4 * (j + 0.5) / 9
            o = W.unit(F * math.cos(g) + S * math.sin(g) + UP * (h - 556) / 110)
            if i >= 3 or abs(g) > 1.25:
                w.part = "curl"                                   # there are a thousand of these
                w.plate(P(r * math.cos(g), r * math.sin(g), h), o, W.unit(np.cross(UP, o)), (28, 21, r * 3.4 / 9 * 0.86), B)
            else:
                w.part = "face"
                w.plate(P(r * math.cos(g), r * math.sin(g), h), o, W.unit(np.cross(UP, o)), (30, 12, r * 3.4 / 9 * 0.95), C)
    for j in range(6):
        g = math.tau * j / 6
        w.part = "curl"
        w.plate(P(-8 + 21 * math.cos(g), 21 * math.sin(g), 655), UP, F, (19, 27, 19), B)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(P(70, m * 25, 562), W.unit(F + S * m * 0.3), S, (8, 7, 30), W.BLUE)
        w.plate(P(72, m * 25, 576), W.unit(F + S * m * 0.3), W.unit(S + UP * m * 0.12), (6, 9, 36), B)
    w.part = "eye"
    w.plate(P(80, 0, 546), F, UP, (16, 14, 40), C)
    w.plate(P(76, 0, 516), F, S, (9, 9, 40), A)


def cliff(w):
    for h in range(13):
        z = 22 + 45 * h
        for i in range(12):
            x = (i - 5.5) * 48
            if abs(x) < 130 and 230 < z < 440 and False:
                continue
            w.part = "rock"
            w.plate(P(-86 + 5 * math.sin(3 * i + 2 * h), x, z), F, S, (43, 16, 46), B if (i * 3 + h) % 4 else W.BLUE)
        for m in (-1, 1):
            for i in range(4):
                w.part = "rock"
                w.plate(P(-52 + 47 * i, m * (292 + 5 * math.sin(2 * i + h)), z), S, F, (43, 16, 45), B if (i + h) % 3 else W.BLUE)
            for i in range(3):                                    # a stair, all the way up. It is nine bends
                y = m * (318 + 47 * i)
                zz = z - 7 * i
                w.part = "rock"
                w.plate(P(112 - 31 * i, y, zz), W.unit(F + S * m * 0.55), W.unit(S * m - F * 0.55), (43, 16, 52), B if (i * 2 + h) % 3 else W.BLUE)
    for m in (-1, 1):
        for k in range(7):
            for i in range(5):
                q = (i + 0.5) / 5
                q = q if k % 2 else 1 - q
                y = m * (316 + 92 * q)
                x = 138 - 62 * q * 0.98
                hh = 20 + 76 * k + 76 * (i + 0.5) / 5
                w.part = "stair"
                w.plate(P(x, y, hh), UP, S, (30, 7, 19), A)
                if (i + 2 * k) % 4 == 0:
                    w.part = "people"
                    col = (C, W.BLUE, A)[k % 3]
                    w.plate(P(x, y, hh + 18), F, UP, (11, 9, 26), col)
                    w.plate(P(x, y, hh + 36), F, UP, (9, 9, 9), W.BLUE if col is not W.BLUE else C)
    for i in range(8):                                            # and trees along the top, looking over
        x = (i - 3.5) * 74
        w.part = "tree"
        for h in range(3):
            for j in range(4):
                g = math.tau * (j + 0.5 * h) / 4
                o = F * math.cos(g) + S * math.sin(g)
                w.plate(P(-96, x * 0.86, 596 + 22 * h) + o * (23 - 6 * h), W.unit(o + UP * 0.7), W.unit(UP - o * 0.7), (30 - 6 * h, 6, 30), A if i % 2 else B)


def visitors(w):
    for k in range(9):                                            # they were told
        m = 1 if k % 2 else -1
        w.part = "people"
        q = P(176 + 19 * (k % 4), m * (52 + 13 * (k // 2 % 4)), 44 - 3 * (k % 4))
        col = (W.BLUE, A, B)[k % 3]
        w.plate(q + UP * 17, F, UP, (13, 10, 28), col)
        w.plate(q + UP * 37, F, UP, (10, 10, 10), W.BLUE if col is not W.BLUE else A)
    for i in range(6):
        for j in range(13):
            w.part = "floor"
            w.plate(P(-40 + 47 * i, (j - 6) * 47, -5) if i < 4 or abs(j - 6) < 7 else P(0, 0, 0), UP, F, (45, 12, 45), W.BLUE if (i + j) % 3 else C)
    for k, (a, r) in enumerate([(0.0, 0.92), (0.55, 1.05), (-0.62, 1.0), (0.2, 1.42), (-0.4, 1.55)]):
        d = spot(a, r)                                            # best seen from a boat
        f = turned(d, spot(a + 0.3, r) - d)
        s = np.cross(d, f)
        c = d * (R + 1)
        for i in range(6):
            w.part = "boat"
            w.plate(c + f * (i - 2.5) * 31 + d * (15 + 1.6 * (i - 2.5) ** 2), d, f, (46 - 5 * abs(i - 2.5), 22, 30), C if k % 2 else B)
            if 0 < i < 5:
                w.plate(c + f * (i - 2.5) * 31 + d * 66, d, f, (50, 6, 30), A if i % 2 else W.BLUE)
                for m in (-1, 1):
                    w.part = "people"
                    w.plate(c + f * (i - 2.5) * 31 + d * 38 + s * m * 12, f, d, (13, 11, 24), (A, W.BLUE, C)[(i + m) % 3])


def rivers(w):
    SEEN.clear()
    for k in range(300):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.55 or water(d) or any(d @ q > math.cos(0.25) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        r = 44 + 13 * (n % 3)
        for h in range(3):
            for j in range(6 - h):
                g = math.tau * (j + 0.5 * h) / (6 - h)
                o = f * math.cos(g) + s * math.sin(g)
                q = r * (1 - 0.3 * h)
                w.part = "hill"
                w.plate(c + d * (17 + 34 * h) + o * q, W.unit(o + d * 0.6), W.unit(np.cross(d, o)), (42, 10, math.tau * q / (6 - h) * 0.93), (B, A, W.BLUE)[(n + h) % 3])

    def paint(d, i, h):
        if water(d):
            return ("river", A if (i + 2 * h) % 5 else W.BLUE, False, 0)
        return ("green", (B, W.BLUE, B, C)[(i // 2 + h) % 4], d @ UP < 0.4 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 6, 46, paint)


def water(d):
    """three of them"""
    x, z = d @ F, d @ S
    if d @ UP > 0.80 or x < 0.1:
        return x < 0.1 and abs(d @ UP + 0.1) < 0.17
    return d @ UP > 0.30 or abs(z) < 0.22 or abs(d @ UP + 0.1) < 0.17


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    giant(w)
    visitors(w)
    cliff(w)
    rivers(w)
    core(w)
    air.fill(w, "shell", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="boot")
    land.first(w, "nail", "eye", "curl", "ear", "hand", "robe", "face", "people", "foot", "arm", "leg", "chest", "stair", "tree", "boat", "rock", "floor", "hill", "river", "green", "core")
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
    "whole": look(F * 960 + S * 120 + UP * 620, UP * (LEV + 290), 104, UP),
    "toe": look(P(330, 40, 62), P(120, -10, 190), 104, UP),
    "face": look(P(250, 60, 600), P(0, 0, 545), 104, UP),
    "knee": look(P(150, -190, 300), P(60, 70, 262), 104, UP),
    "stair": look(P(280, 455, 330), P(80, 330, 420), 104, UP),
    "far": look(F * 640 - S * 820 + UP * 300, UP * (LEV + 180), 104, UP),
}
PARTS = {"nucleus": "Boots", "membrane": "Cataract", "cytoplasm": ("Highfive", "clumps"), "sky": "Redwoods"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Liverwort", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gerris", "Time", 4), ("Mudskipper", "Charge", 4), ("WaterBug", "Mass", 4), ("Otter", "Mass", 2), ("Carassius", "Space", 4))]
HIVES = []
