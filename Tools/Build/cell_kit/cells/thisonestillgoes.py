"""A muddy ring where old cars drive into each other on purpose until there is only one left going.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thisonestillgoes"
SEED = 4103
NAME = "This One Still Goes"
DESCRIPTION = "Wrecked cars with steam coming out, a caravan which somebody has brought, one on its roof still turning its wheels, and a crowd on the bank all round."
ORIGIN = {
    "maker": "a field that had been ploughed by mistake",
    "today": "fourteen cars that did not pass their test",
    "needs": "somebody to say who won",
}
G0 = 456.0
H = W.frame([0.19, 0.94, 0.28], [0.90, 0.04, 0.44])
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
RING = 0.78


def at(a, b, r=1.0):
    return (UP * math.cos(a) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(a)) * r


def angles(d):
    return math.acos(max(-1.0, min(1.0, d @ UP))), math.atan2(d @ S2, d @ S1)


def bank(a):
    """Flat where the cars are, up where the people are, and down again to the car park."""
    if a < 0.88:
        return R
    if a < 1.28:
        return R + 205 * (a - 0.88) / 0.40
    if a < 1.72:
        return R + 205 * (1 - (a - 1.28) / 0.44)
    return R


def car(w, c, u, f, col, k, K=1.35, smash=1.0):
    s = np.cross(u, f)
    j = lambda t: smash * 0.32 * math.sin(7.1 * k + 3.3 * t)
    P = lambda *q: w.plate(*q)
    w.part = "car"
    for i, x in enumerate((-1, 0, 1)):
        g = W.unit(f + s * j(i) + u * 0.5 * j(i + 5))
        for m in (-1, 1):
            P(c + f * x * 42 * K + s * m * (27 + 5 * j(i)) * K + u * 26 * K, W.unit(s * m + u * j(i + 2)), g, (23 * K, 7 * K, 40 * K), col)
    for e in (-1, 1):                                             # what used to be the bonnet, and the boot
        up = 0.9 * smash * (0.5 + 0.5 * math.sin(3 * k + e)) if (k + e) % 3 else 0.05
        v = W.unit(f * e + u * up)
        P(c + f * e * 38 * K + u * (37 + 14 * up) * K, W.unit(u - f * e * up), v, (50 * K, 6 * K, 40 * K), col)
        P(c + f * e * 66 * K + u * 22 * K + s * 4 * j(e), W.unit(f * e + s * j(e + 7)), s, (19 * K, 8 * K, 58 * K), W.BLUE)
        for m in (-1, 1):
            P(c + s * m * 22 * K + f * e * 2 * K + u * 52 * K + f * e * 17 * K, W.unit(f * e + u * 0.6), u, (6 * K, 6 * K, 28 * K), W.BLUE)
    P(c + u * 66 * K, W.unit(u + s * 0.4 * j(9)), f, (47 * K, 6 * K, 42 * K), C if col is not C else A)
    P(c + u * 71 * K, u, f, (20 * K, 5 * K, 20 * K), W.BLUE)
    for e in (-1, 1):
        for m in (-1, 1):
            w.part = "wheel"
            for t in (0, 1):
                g = math.pi / 4 * t + k
                P(c + f * e * 42 * K + s * m * 33 * K + u * 13 * K, W.unit(s * m + f * 0.6 * j(e + m)), f * math.cos(g) + u * math.sin(g), (24 * K, 11 * K, 24 * K), B if col is not B else W.BLUE)


def derby(w):
    Q = ((0.05, 0.0, 0.4), (0.27, 0.6, 2.2), (0.30, 1.75, 4.4), (0.29, 2.9, 5.7), (0.31, 4.0, 1.0), (0.28, 5.2, 2.6), (0.56, 0.15, 3.4), (0.58, 0.95, 5.2), (0.55, 1.80, 0.3),
         (0.59, 2.55, 1.9), (0.56, 3.3, 3.0), (0.58, 4.05, 4.9), (0.55, 4.85, 0.8), (0.59, 5.6, 2.0))
    for k, (a, b, g) in enumerate(Q):
        d = at(a, b)
        x = turned(d, S1)
        f = x * math.cos(g) + np.cross(d, x) * math.sin(g)
        s = np.cross(d, f)
        c = d * (R + 5)
        col = (C, A)[(k + k // 6) % 2]
        if k == 4:                                                # still going. It has not noticed
            car(w, c + d * 98, -d, f, C, k)
            continue
        if k == 9:                                                # somebody has brought the caravan
            for i in range(3):
                for m in (-1, 1):
                    w.part = "caravan"
                    w.plate(c + f * (i - 1) * 46 + s * m * 41 + d * 54, W.unit(s * m + d * 0.2 * (i - 1)), f, (72, 7, 44), W.BLUE)
                    w.plate(c + f * (i - 1) * 46 + s * m * 46 + d * 62, s, f, (28, 5, 28), A)
                w.plate(c + f * (i - 1) * 46 + d * 96, W.unit(d + f * 0.25 * (i - 1)), f, (78, 7, 44), W.BLUE if i != 1 else C)
            w.plate(c - f * 72 + d * 60, f, s, (60, 7, 74), W.BLUE)
            w.plate(c + f * 90 + s * 40 + d * 40, W.unit(f + s), d, (34, 6, 64), C)
            for m in (-1, 1):
                w.plate(c + s * m * 40 + d * 14, s, f, (26, 9, 26), B)
            continue
        tip = 0.42 if k % 5 == 1 else 0.0
        u = W.unit(d + f * tip)
        car(w, c + d * 24 * (tip > 0), u, turned(u, f), col, k)
        if k % 2:
            for j in range(9):
                w.part = "steam"
                t = 2.2 * j
                w.plate(c + f * 48 + d * (74 + 24 * j) + (s * math.cos(t) + f * math.sin(t)) * (5 + 3.4 * j), W.unit(d + s * math.sin(t)), f, (18 + 4 * j, 12, 18 + 4 * j), W.BLUE if j % 2 else A)
    d = at(0.52, 0.55)
    w.part = "person"
    person(w, at(0.10, 3.2) * (R + 118), at(0.10, 3.2), turned(at(0.10, 3.2), S2), W.BLUE, C, (2.8, 2.8), 0.95)
    for m in (-1, 1):
        d = at(0.10, 3.2)
        s = np.cross(d, turned(d, S2))
        w.part = "flag"
        for i in range(3):
            for h in range(3):
                w.plate(d * (R + 212 + 16 * h) + s * m * (44 + 16 * i), turned(d, S2), d, (15, 5, 15), W.BLUE if (i + h) % 2 else B)


def bowl(w):
    n = 44
    for i in range(n):                                            # tyres, all the way round
        b = math.tau * i / n
        d = at(RING + 0.045, b)
        o = turned(d, UP)
        s = np.cross(d, o)
        for h in range(2):
            c = d * (R + 16 + 25 * h)
            for j in range(1):
                g = math.pi / 4 * (i % 2)
                w.part = "tyre"
                w.plate(c, d, o * math.cos(g) + s * math.sin(g), (43, 22, 43), (B, W.BLUE)[(i // 2 + h) % 2])
    rows = ((0.95, 24), (1.03, 27), (1.11, 29), (1.19, 31))
    for r, (a, n) in enumerate(rows):
        for i in range(n):
            b = math.tau * (i + 0.5 * (r % 2)) / n
            d = at(a, b)
            f = turned(d, UP)
            k = i * 3 + r * 5
            w.part = "person"
            person(w, d * (bank(a) - 1), d, f, (A, C, B, W.BLUE)[k % 4], (C, B, A)[k % 3], ((2.7, 2.7), (1.5, 1.5), (0.5, 2.6), (0.6, 0.6))[(i * 7 + r) % 4], 0.68)
    for k in range(6):                                            # lights
        b = math.tau * (k + 0.5) / 6
        d = at(1.30, b)
        f = turned(d, UP)
        s = np.cross(d, f)
        w.part = "light"
        for h in range(6):
            w.plate(d * (bank(1.3) + 28 + 54 * h), f, d, (15, 15, 52), W.BLUE if h % 2 else B)
        for i in range(3):
            for h in range(2):
                w.plate(d * (bank(1.3) + 338 + 36 * h) + s * (i - 1) * 36 + f * 12, W.unit(f - d * 0.5), s, (31, 11, 31), C if (i + h) % 2 else A)


def carpark(w):
    for r in range(4):                                            # the ones they came in. It is hard to tell
        a = 1.86 + 0.29 * r
        n = max(4, int(math.tau * math.sin(a) * R / 118))
        for i in range(n):
            if (i * 5 + r) % 7 == 0:
                continue
            d = at(a, math.tau * (i + 0.5 * (r % 2)) / n)
            f = turned(d, UP * (1 if (i + r) % 2 else -1))
            car(w, d * (R + 3), d, f, (A, B, W.BLUE, C)[(i * 3 + r) % 4], i + 11 * r, 0.92, 0.12)

    def paint(d, i, h):
        a, b = angles(d)
        if a < RING + 0.02:
            g = (int(9 * a + 3 * math.sin(2 * b + 4 * a)) + (i // 3)) % 4
            return ("mud", (W.BLUE, W.BLUE, W.BLUE, B)[g], False, 0)
        if a < 1.72:
            return ("bank", (W.BLUE, C)[int((a - 0.8) / 0.12) % 2], (i + 2 * h) % 5 == 0, 0)
        return ("park", W.BLUE if int((a - 1.72) / 0.145) % 2 else B, False, 0)
    ground(w, lambda d: bank(angles(d)[0]) - 3, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    derby(w)
    bowl(w)
    carpark(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="cog")
    land.first(w, "flag", "person", "wheel", "car", "caravan", "light", "tyre", "steam", "mud", "bank", "park", "core")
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
    "whole": look(UP * 1080 + S1 * 420, UP * 440, 104, S2),
    "ring": look(at(0.72, 0.9, 580), at(0.15, 3.6, 520), 104, UP),
    "roof": look(at(0.50, 4.5, 570), at(0.31, 3.9, 520), 104, UP),
    "crowd": look(at(0.36, 2.2, 545), at(1.02, 2.2, 580), 104, at(0.5, 2.2)),
    "behind": look(at(1.24, 5.5, 770), at(0.25, 5.3, 500), 104, UP),
    "far": look(at(1.75, 3.7, 1130), at(0.9, 3.7, 520), 104, UP),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Bicycles", "cytoplasm": ("Splashing", "clumps"), "sky": "Murk"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Greyhound", "Charge", 4), ("Musca", "Time", 4), ("Dryocopus", "Space", 4), ("Earwig", "Mass", 4), ("Silverfish", "Mass", 4))]
HIVES = []
