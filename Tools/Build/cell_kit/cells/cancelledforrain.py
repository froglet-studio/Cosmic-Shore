"""Rowing boats being run down a dry river by the crews inside them, with their legs sticking out underneath.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cancelledforrain"
SEED = 4155
NAME = "It Was Called Off Once, for Rain"
DESCRIPTION = "There is a river in the middle of the desert, and there is no water in it. There has not been any for years. They have a regatta on it all the same. The boats have no bottoms, so the crew get in, pick it up by the sides, and run. There are eights, and sailing boats, and a bathtub, and a Viking ship. The one time it was called off was because there was water in the river. Run down the sand between the gum trees with your legs sticking out of the bottom."
ORIGIN = {
    "maker": "a river in the middle of a desert, with nothing in it",
    "today": "some boats with the bottoms taken out",
    "needs": "somebody looking up at the sky and shaking their head",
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


def legs(w, p, u, f, k, col, K=1.0):
    s = np.cross(u, f)
    w.part = "legs"
    e = 1 if k % 2 else -1
    for m in (-1, 1):
        a = 0.70 * m * e
        w.plate(p + s * m * 8 * K + f * m * e * 13 * K + u * 30 * K, s, W.unit(u - f * a), (11 * K, 12 * K, 35 * K), W.BLUE)
        w.plate(p + s * m * 8 * K + f * (m * e * 25 + 6) * K + u * 7 * K, u, f, (12 * K, 10 * K, 26 * K), col)


def crew(w, p, u, f, col, hat, K=1.0):
    s = np.cross(u, f)
    w.part = "crew"
    w.plate(p + u * 71 * K + f * 3, f, u, (27 * K, 18 * K, 42 * K), col)
    w.plate(p + u * 102 * K + f * 6, f, u, (17 * K, 17 * K, 17 * K), W.BLUE if col is not W.BLUE else C)
    w.plate(p + u * 115 * K + f * 9, u, f, (19 * K, 8 * K, 26 * K), hat)
    for m in (-1, 1):                                             # you hold it up by the sides
        w.plate(p + s * m * 23 * K + u * 66 * K, s, W.unit(u - s * m * 0.3), (8 * K, 8 * K, 36 * K), col)


def hull(w, p, u, f, n, wide, col, stripe, high=1.0):
    """there is no bottom in it. That is the whole idea"""
    s = np.cross(u, f)
    G = 47.0
    L = (n + 2.4) * G
    m = 2 * n + 6
    for e in (-1, 1):
        for i in range(m):
            x0, x1 = -L / 2 + L * i / m, -L / 2 + L * (i + 1) / m
            h = lambda x: wide * (1 - abs(2 * x / L) ** 3.2)
            r = lambda x: 13 * high * abs(2 * x / L) ** 3
            a, b = f * x0 + s * e * h(x0) + u * r(x0), f * x1 + s * e * h(x1) + u * r(x1)
            v = W.unit(b - a)
            o = np.cross(u, v) * e
            for j in range(2):
                w.part = "hull"
                w.plate(p + (a + b) / 2 + u * (45 + 17 * j), W.unit(o * np.sign(o @ s * e) + u * 0.12), v, (16, 6, np.linalg.norm(b - a) * 0.97), stripe if j else col)
    for e in (-1, 1):
        w.part = "prow"
        w.plate(p + f * e * L / 2 + u * (62 + 14 * high), f, W.unit(u + f * e * 0.4), (10, 10, 44 * high + 8), stripe)


def regatta(w):
    TEAM = [(A, C), (C, W.BLUE), (B, A), (W.BLUE, C), (C, A), (A, B)]
    k = 0
    for i, (db, y, n, kind) in enumerate([(0.0, -0.10, 8, 0), (0.12, 0.11, 8, 0), (-0.80, 0.09, 4, 1), (-0.98, -0.11, 4, 1), (-1.52, 0.02, 2, 2), (-1.98, 0.0, 10, 3), (-2.75, -0.11, 4, 1), (-2.80, 0.10, 4, 0), (-3.45, 0.02, 2, 2), (-4.0, -0.09, 6, 0), (-4.1, 0.11, 6, 0), (-4.75, 0.0, 4, 1)]):
        col, st = TEAM[i % 6]
        G = 47.0
        p0, u0, f0, s0 = seat(LEAD + db, y)
        u, f = u0, f0
        s = np.cross(u, f)
        wide = 28 if kind != 3 else 40
        # the whole boat is one straight thing, and the river is round. They run on their toes at the ends
        lift = 6 + (n * G / 2) ** 2 / (2 * R) * 0.45
        c = p0 + u * lift
        hull(w, c, u, f, n, wide, col, st, 1.0 if kind != 3 else 2.6)
        for j in range(n):
            q = c + f * (j - (n - 1) / 2) * G
            legs(w, q - u * 4, u, f, j + i, st)
            crew(w, q, u, f, st if j % 2 else col, (C, A, B)[(i + j) % 3])
            k += 1
        if kind in (1, 3):                                        # they thought that a sail would help
            w.part = "sail"
            for h in range(5):
                w.plate(c + f * 0 + u * (110 + 37 * h), f, u, (9, 9, 36), W.BLUE)
            for h in range(4):
                for t in range(3):
                    if kind == 1 and t > 3 - h:
                        continue
                    if kind == 1:
                        w.plate(c - f * (22 + 31 * t) + u * (142 + 33 * h) + s * 6 * t, W.unit(s + f * 0.2), u, (29, 4, 31), col if (h + t) % 2 else W.BLUE)
                    else:
                        for e in ((-1, 1) if t else (0,)):
                            w.plate(c + f * (12 + 6 * (1.5 - abs(h - 1.5))) + s * e * t * 40 + u * (138 + 37 * h), f, u, (37, 5, 35), C if (t + e) % 2 else W.BLUE)
        if kind == 3:                                             # it has got a dragon on
            w.part = "prow"
            t = c + f * (n + 2.4) * G / 2
            for h in range(4):
                w.plate(t + u * (112 + 27 * h) + f * 9 * math.sin(1.2 * h), f, W.unit(u + f * 0.3 * math.cos(1.2 * h)), (19, 21, 28), A)
            w.plate(t + u * 214 + f * 24, u, f, (24, 24, 54), A)
            w.plate(t + u * 230 + f * 6, f, u, (8, 8, 24), C)
            for h in range(6):
                for e in (-1, 1):
                    w.part = "shield"
                    w.plate(c + f * (h - 2.5) * 66 + s * e * 50 + u * 62, s, u, (33, 6, 33), C if h % 2 else W.BLUE)
        if kind == 2:                                             # it is a bathtub
            w.part = "prow"
            w.plate(c + f * 107 + u * 104, s, u, (12, 12, 50), W.BLUE)
            w.plate(c + f * 93 + u * 128, s, f, (12, 12, 36), W.BLUE)
            for h in range(7):
                g = 2.4 * h
                w.part = "foam"
                w.plate(c + f * 24 * math.cos(g) * (h % 3) + s * 15 * math.sin(g) + u * (84 + 5 * (h % 3)), W.unit(u + s * 0.5 * math.sin(g)), f, (19, 15, 19), A if h % 2 else W.BLUE)


def banks(w):
    n = 78
    for i in range(n):
        for m in (-1, 1):
            b = math.tau * (i + 0.25 * m) / n
            p, u, f, s = seat(b, m * 0.275)
            w.part = "bank"
            w.plate(p + u * 8, W.unit(u - UP * m * 0.7), f, (40, 15, math.tau * R / n * 0.92), C)
            p, u, f, s = seat(b, m * (0.36 + 0.02 * math.sin(3 * i)))
            if i % 4 == 3:
                continue
            w.part = "crowd"
            v = UP * -m
            col = (A, W.BLUE, B, C)[(i * 3 + m) % 4]
            w.plate(p + u * 34, v, u, (26, 17, 52), col)
            w.plate(p + u * 70, v, u, (16, 16, 16), W.BLUE if col is not W.BLUE else B)
            w.plate(p + u * 82, u, v, (30, 6, 30), C if col is not C else A)
            if i % 3 == 0:
                for e in (-1, 1):
                    w.plate(p + f * e * 20 + u * 72, v, W.unit(u + f * e * 0.4), (8, 8, 38), col)
    p, u, f, s = seat(LEAD + 0.80, 0.0)
    w.part = "banner"
    for m in (-1, 1):
        for h in range(6):
            w.plate(p + UP * m * 122 + u * (20 + 41 * h), f, u, (15, 15, 39), W.BLUE if h % 2 else C)
    for i in range(6):
        for h in range(2):
            w.plate(p + UP * (i - 2.5) * 42 + u * (226 + 32 * h), f, UP, (30, 7, 40), A if (i + h) % 2 else W.BLUE)


def desert(w):
    SEEN.clear()
    for k in range(260):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        if abs(lat(e)) < 0.50 or any(e @ q > math.cos(0.24) for q in SEEN):
            continue
        SEEN.append(e)
        n = len(SEEN)
        f = turned(e, UP * -np.sign(z))
        s = np.cross(e, f)
        c = e * (R + 1)
        if n % 4 == 0:
            for j in range(9):
                g = math.tau * j / 9
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "spinifex"
                w.plate(c + o * 33 + e * 21, np.cross(e, o), W.unit(o + e * 0.8), (6, 13, 40), A if j % 2 else W.BLUE)
            continue
        H = 1 + 0.25 * (n % 3)                                    # a white one, with not much on it
        t = c.copy()
        v = W.unit(e + s * 0.25)
        for h in range(4):
            w.part = "gum"
            v = W.unit(v + s * 0.22 * (-1) ** h)
            w.plate(t + v * 17 * H, s, v, (15 - 2 * h, 15 - 2 * h, 33 * H), W.BLUE)
            t = t + v * 33 * H
        for j in range(4):
            g = math.tau * j / 4 + n
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "gum"
            w.plate(t + (o * 24 + e * 10) * H, W.unit(np.cross(e, o)), W.unit(o + e * 0.5), (7, 7, 46 * H), W.BLUE)
            for q in range(3):
                w.part = "leaves"
                g2 = g + (q - 1) * 0.9
                o2 = f * math.cos(g2) + s * math.sin(g2)
                w.plate(t + (o * 40 + o2 * 21 + e * (23 + 9 * (q % 2))) * H, W.unit(e + o2 * 0.6), W.unit(o2 - e * 0.6), (29, 7, 34), A if n % 2 else B)

    def paint(e, i, h):
        q = abs(lat(e))
        if q < 0.27:
            return ("sand", W.BLUE if (i + h) % 6 else B, False, 0)
        return ("red", (C, B, C, W.BLUE)[(i // 2 + h) % 4] if q > 0.4 else C, q > 0.62 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    regatta(w)
    banks(w)
    desert(w)
    core(w)
    air.fill(w, "brolly", "flags", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="bucket")
    land.first(w, "prow", "shield", "foam", "crew", "legs", "hull", "sail", "banner", "crowd", "bank", "gum", "leaves", "spinifex", "sand", "red", "core")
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
    "whole": look(at(LEAD - 0.2, 0.80, 1130), at(LEAD - 0.4, 0.0, 520), 104, at(LEAD)),
    "coming": look(at(LEAD + 0.40, 0.20, 730), at(LEAD - 0.08, -0.02, 530), 104, at(LEAD)),
    "inside": look(at(LEAD - 0.46, 0.0, 690), at(LEAD - 0.02, -0.02, 530), 104, at(LEAD - 0.3)),
    "viking": look(at(LEAD - 1.38, 0.13, 640), at(LEAD - 1.95, 0.0, 585), 104, at(LEAD - 1.7)),
    "legs": look(at(LEAD - 0.52, 0.0, 510), at(LEAD - 1.0, 0.0, 515), 104, at(LEAD - 0.8)),
    "far": look(at(LEAD - 2.6, -0.60, 1150), at(LEAD - 2.4, 0.0, 480), 104, at(LEAD - 2.5)),
}
PARTS = {"nucleus": "Peel", "membrane": "Greatwave", "cytoplasm": ("Drought", "streams"), "sky": "Wideopen"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Podiceps", "Mass", 4), ("TreeFrog", "Space", 4), ("Argyroneta", "Time", 4), ("Sunbittern", "Charge", 4), ("Betta", "Charge", 4))]
HIVES = []
