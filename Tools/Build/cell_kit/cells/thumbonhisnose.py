"""Statues of dinosaurs in a park, made before anybody knew what one looked like.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thumbonhisnose"
SEED = 4153
NAME = "They Put the Thumb on His Nose"
DESCRIPTION = "Somebody had found some bones, and a tooth, and there was one bit left over that was like a spike, so they put it on the end of his nose. It was his thumb. They made thirty of them out of bricks and cement, as big as buses, and stood them round a lake, and then they had a dinner party for twenty one people inside one, on New Year's Eve, with waiters. Everything about them is wrong. Nobody has had the heart to tell them. Go round the lake between their legs, and in through the back of the one that is laid for dinner."
ORIGIN = {
    "maker": "a park with a lake in it, a long time ago",
    "today": "some bones, a great deal of cement, and one bit left over",
    "needs": "a dinner party, inside the biggest one",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.92, 0.03, -0.39])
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


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def beast(w, c, u, f, K, prof, col, belly, open_top=(), legs=(), foot=C):
    """prof is a list of (along, up, half width, half height). It is all hoops, and cement"""
    s = np.cross(u, f)
    n = len(prof) - 1
    for i in range(n):
        x0, y0, a0, b0 = prof[i]
        x1, y1, a1, b1 = prof[i + 1]
        p, q = c + (f * x0 + u * y0) * K, c + (f * x1 + u * y1) * K
        v = W.unit(q - p)
        up = W.unit(u - v * (u @ v))
        a, b = (a0 + a1) / 2 * K, (b0 + b1) / 2 * K
        L = np.linalg.norm(q - p)
        m = 10 if a > 30 else 6
        for j in range(m):
            g = math.tau * (j + 0.5) / m
            if i in open_top and math.sin(g) > 0.45:
                continue
            o = W.unit(s * math.cos(g) * b + up * math.sin(g) * a)
            t = W.unit(np.cross(v, o))
            w.part = "beast"
            w.plate((p + q) / 2 + s * math.cos(g) * a + up * math.sin(g) * b, o, v, (math.tau * math.sqrt((a * a + b * b) / 2) / m * 0.90, 9 * max(K, 0.7), L * 0.95), belly if math.sin(g) < -0.5 else col)
    for x, y, z, h, r in legs:                                    # like an elephant's. It seemed the most likely
        for m in (-1, 1):
            for h2 in range(2):
                w.part = "leg"
                w.plate(c + (f * (x + 5 * (h2 - 0.5)) + u * (h * (0.27 + 0.5 * h2)) + s * m * z) * K, W.unit(f + s * m * 0.2), u, (r * 1.8 * K, r * 2.0 * K, h * 0.48 * K), col)
            for e in (-1, 0, 1):
                w.part = "claw"
                w.plate(c + (f * (x + r + 6) + u * 6 + s * (m * z + e * r * 0.7)) * K, u, W.unit(f + s * e * 0.4), (r * 0.6 * K, 11 * K, 26 * K), foot)


def head(w, c, u, f, K, col, horn):
    s = np.cross(u, f)
    w.part = "head"
    for m in (-1, 1):
        w.plate(c + (s * m * 19 + u * 6) * K, W.unit(s * m + u * 0.25), f, (38 * K, 9 * K, 84 * K), col)
        w.plate(c + (s * m * 26 + u * 17 - f * 9) * K, s, u, (17 * K, 7 * K, 17 * K), A if col is not A else C)
    w.plate(c + (u * 27 - f * 2) * K, W.unit(u + f * 0.2), f, (36 * K, 9 * K, 82 * K), col)
    w.plate(c - (u * 17 - f * 4) * K, W.unit(u - f * 0.2), f, (32 * K, 8 * K, 76 * K), W.BLUE)
    for i in range(4):
        for m in (-1, 1):
            w.part = "tooth"
            w.plate(c + (s * m * 14 - u * 8 + f * (4 + 11 * i)) * K, s, u, (6 * K, 5 * K, 11 * K), W.BLUE)
    if horn:                                                      # it was the only place left
        w.part = "thumb"
        for i in range(3):
            w.plate(c + (f * (34 + 3 * i) + u * (43 + 17 * i)) * K, f, W.unit(u + f * 0.15), ((19 - 5 * i) * K, (19 - 5 * i) * K, 17 * K), A)


LIZARD = [(-235, 26, 7, 7), (-190, 34, 15, 15), (-140, 66, 28, 30), (-90, 98, 49, 53), (-35, 112, 62, 66), (25, 112, 62, 66), (80, 108, 50, 55), (125, 118, 34, 37), (160, 134, 27, 27)]


def dinner(w):
    """twenty one of them, and the waiters came up a ladder"""
    c = UP * (R + 2)
    f = F
    K = 1.30
    beast(w, c, UP, f, K, LIZARD, B, W.BLUE, (3, 4, 5), ((-62, 0, 52, 82, 19), (68, 0, 46, 82, 17)), C)
    head(w, c + (f * 205 + UP * 144) * K, UP, f, K, B, True)
    for i in range(13):
        x = -205 + 31 * i
        if -88 < x < 88:
            continue
        y = 150 if x > 0 else 178 - 0.62 * abs(x) + 8
        w.part = "spine"
        w.plate(c + (f * x + UP * (y + 21)) * K, S, W.unit(UP - f * 0.3), (22 * K, 6 * K, 28 * K), A)
    t = c + UP * 128 * K
    for i in range(5):                                            # the table goes the whole length of the back
        w.part = "table"
        w.plate(t + f * (i - 2) * 41 + UP * 25, UP, f, (43, 7, 39), W.BLUE)
        w.plate(t + f * (i - 2) * 41 + UP * 34 + S * 7 * (-1) ** i, UP, f, (17, 8, 17), A if i % 2 else C)
        for m in (-1, 1):
            w.part = "guest"
            q = t + f * (i - 2) * 41 + S * m * 41
            w.plate(q + UP * 27, S, UP, (27, 17, 39), C if (i + m) % 3 else A)
            w.plate(q + UP * 57, S, UP, (17, 17, 17), W.BLUE)
            if (i + m) % 2:
                w.plate(q + UP * 72, S, UP, (15, 15, 17), B)
            else:
                w.plate(q + UP * 60 - S * m * 17, W.unit(UP), W.unit(UP - S * m * 0.6), (7, 7, 38), C)
        w.part = "lamp"
    for i in range(6):
        for m in (-1, 1):
            w.part = "lamp"                                       # a tent over the top, in case
            w.plate(c + (f * (i - 2.5) * 32 + UP * 278) * K + S * m * 34, W.unit(UP + S * m * 0.5), f, (72, 6, 38), C if i % 2 else W.BLUE)
    for a in (-1, 1):
        for m in (-1, 1):
            for h in range(3):
                w.plate(c + (f * a * 88) * K + S * m * 72 + UP * (175 + 58 * h), f, UP, (8, 8, 56), W.BLUE)
    for i in range(9):
        w.part = "ladder"
        w.plate(c + F * -20 + S * (208 - 13 * i) + UP * (14 + 21 * i), UP, F, (9, 7, 40), W.BLUE)
    for m in (-1, 1):
        for i in range(4):
            a, b = c + F * (-20 + 21 * m) + S * 212 + UP * 4, c + F * (-20 + 21 * m) + S * 100 + UP * 186
            w.plate(a + (b - a) * (i + 0.5) / 4, F, W.unit(b - a), (7, 7, 52), C)
    p = c + F * -20 + S * 262
    w.part = "guest"
    person(w, W.unit(p) * (R + 4), W.unit(p), turned(W.unit(p), -S), W.BLUE, B, (2.7, 1.2), 0.86)


def others(w):
    KIND = [(0.55, 0.90, 0, C), (1.75, 1.00, 1, A), (2.95, 0.94, 2, C), (4.15, 1.02, 3, A), (5.30, 0.92, 0, W.BLUE)]
    for k, (a, r, kind, col) in enumerate(KIND):
        d = spot(a, r)
        AT.append(d)
        t = W.unit(np.cross(d, UP))
        f = turned(d, t * (1 if k % 2 else -1))
        c = d * (R + 2)
        s = np.cross(d, f)
        belly = W.BLUE if col is not W.BLUE else B
        if kind == 0:                                             # they thought that he went about on all fours
            beast(w, c, d, f, 0.84, LIZARD, col, belly, (), ((-62, 0, 52, 82, 19), (68, 0, 46, 82, 17)), B)
            head(w, c + (f * 205 + d * 144) * 0.84, d, f, 0.84, col, k == 4)
            for m in (-1, 1):
                w.part = "spine"
            for i in range(6):
                w.plate(c + (f * (-100 + 38 * i) + d * (184 + 4 * math.sin(2 * i))) * 0.84, s, d, (24, 6, 28), B)
        elif kind == 1:                                           # and that this was a frog
            beast(w, c, d, f, 0.86, [(-120, 42, 22, 20), (-85, 62, 56, 46), (-30, 78, 78, 62), (30, 76, 74, 56), (70, 70, 58, 42)], col, belly, (), ((-60, 0, 74, 60, 21), (42, 0, 66, 54, 15)), C)
            head(w, c + (f * 112 + d * 70) * 0.86, d, f, 1.05, col, False)
        elif kind == 2:                                           # neck a bit long. They ran out of cement for the body
            pr = [(-170, 30, 8, 8), (-120, 40, 22, 20), (-60, 52, 48, 36), (0, 54, 54, 38), (50, 60, 36, 30), (75, 100, 19, 19), (90, 150, 15, 15), (112, 196, 13, 13), (148, 222, 13, 13)]
            beast(w, c, d, f, 0.86, pr, col, belly)
            head(w, c + (f * 172 + d * 224) * 0.86, d, f, 0.62, col, False)
            for m in (-1, 1):
                for x in (-62, 34):
                    w.part = "leg"
                    for i in range(3):
                        w.plate(c + (f * (x - 13 * i) + d * (26 - 7 * i) + s * m * (62 + 30 * i)) * 0.86, W.unit(d + s * m * 0.3), W.unit(s * m - f * 0.5), ((38 - 8 * i) * 0.86, 9, 34 * 0.86), B)
        else:                                                     # wings, on this one. Not very good ones
            beast(w, c, d, f, 0.80, [(-70, 60, 12, 12), (-30, 74, 27, 30), (15, 92, 25, 30), (50, 122, 15, 17), (78, 152, 13, 13)], col, belly, (), ((-22, 0, 24, 58, 9),), C)
            head(w, c + (f * 108 + d * 160) * 0.80, d, f, 0.66, col, False)
            for m in (-1, 1):
                for i in range(5):
                    w.part = "leg"
                    w.plate(c + (f * (6 - 7 * i) + d * (106 + 19 * i - 2.4 * i * i) + s * m * (44 + 36 * i)) * 0.80, W.unit(d - s * m * 0.4 + f * 0.3), f, (33 * 0.80, 7, (92 - 13 * i) * 0.80), C if i % 2 else col)


def park(w):
    SEEN.clear()
    SEEN.extend(AT)
    for k in range(24):                                           # people have come on the train, to see
        a = math.tau * k / 24
        d = spot(a, 0.60 + 0.03 * math.sin(3 * k))
        w.part = "visitor"
        person(w, d * (R + 4), d, turned(d, UP if k % 3 else -UP), (A, W.BLUE, C, B)[k % 4], (B, C, W.BLUE)[k % 3], ((0.6, 2.7), (0.6, 0.6), (2.8, 1.4))[k % 3], 0.72)
        if k % 4 == 0:
            w.part = "parasol"
            for j in range(6):
                g = math.tau * j / 6
                o = F * math.cos(g) + S * math.sin(g)
                o = W.unit(o - d * (o @ d))
                w.plate(d * (R + 112) + o * 19, W.unit(d + o * 0.5), W.unit(o - d * 0.5), (18, 4, 30), C if j % 2 else W.BLUE)
    for k in range(300):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.32 or any(d @ q > math.cos(0.215) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        if n % 3 == 0:                                            # tree ferns. Those are right
            for h in range(4):
                w.part = "fern"
                w.plate(c + d * (17 + 32 * h), f, d, (17, 17, 31), B)
            for j in range(7):
                g = math.tau * j / 7
                o = f * math.cos(g) + s * math.sin(g)
                for i in range(2):
                    w.plate(c + d * (138 - 13 * i) + o * (25 + 41 * i), W.unit(d + o * (0.2 + 0.7 * i)), W.unit(o - d * (0.2 + 0.7 * i)), (19 - 5 * i, 5, 41), A)
        else:
            for h in range(4):
                r = 38 - 8 * h
                for j in range(5):
                    g = math.tau * (j + 0.5 * h) / 5
                    o = f * math.cos(g) + s * math.sin(g)
                    w.part = "tree"
                    w.plate(c + d * (52 + 31 * h) + o * r * 0.85, W.unit(o + d * 0.5), W.unit(d - o * 0.5), (r * 1.08, 6, 35), B if n % 2 else C)
            w.plate(c + d * 17, f, d, (14, 14, 33), W.BLUE)

    def paint(d, i, h):
        r = math.acos(max(-1, min(1, d @ UP)))
        if 0.70 < r < 1.16:
            return ("lake", A if (i + 2 * h) % 5 else W.BLUE, False, 0)
        return ("grass", (W.BLUE, B, W.BLUE, C)[(i // 3 + h) % 4], r > 1.25 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 6, 46, paint)


def beasts(w):
    AT.clear()
    others(w)


AT, SEEN = [], []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dinner(w)
    beasts(w)
    park(w)
    core(w)
    air.fill(w, "tree", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="book")
    land.first(w, "thumb", "tooth", "lamp", "guest", "table", "ladder", "spine", "head", "claw", "leg", "beast", "visitor", "parasol", "fern", "tree", "lake", "grass", "core")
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
    "whole": look(F * 640 + S * 620 + UP * 900, UP * 560, 104, UP),
    "nose": look(UP * (R + 260) + F * 520 + S * 90, UP * (R + 190) + F * 120, 104, UP),
    "table": look(UP * (R + 260) + F * -128 + S * 8, UP * (R + 200) + F * 90, 104, UP),
    "under": look(UP * (R + 60) - F * 330 + S * 40, UP * (R + 70) + F * 90, 104, UP),
    "neck": look(spot(2.50, 0.78) * 620, spot(2.95, 0.94) * 590, 104, spot(2.8, 0.9)),
    "far": look(F * -700 + S * -720 + UP * 560, UP * 400, 104, UP),
}
PARTS = {"nucleus": "Tortoises", "membrane": "Dinosaurs", "cytoplasm": ("Longago", "layers"), "sky": "Longnecks"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Koala", "Space", 2), ("Platypus", "Mass", 1), ("Argyroneta", "Time", 4), ("Apalone", "Charge", 4), ("Jacana", "Time", 4))]
HIVES = []
