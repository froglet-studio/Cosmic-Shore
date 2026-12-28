"""On Tuesday one person started dancing in the street, and it is now Friday.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cannotstop"
SEED = 4122
NAME = "She Only Started on Tuesday"
DESCRIPTION = "A small town with steep roofs where everybody is dancing and nobody is able to stop, with a band on a stage that somebody thought would help."
ORIGIN = {
    "maker": "a very small town, and a hot week in the summer",
    "today": "a fiddler, who somebody had sent for",
    "needs": "somewhere to sit down",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.92, 0.04, -0.39])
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
R = 468.0
TURNS = 4.6                                                       # one line of them, from the square to the other end of the world


def on(q):
    """q from 0 to 1 down the line. Gives the direction, and the way it is going."""
    a = 0.30 + 2.42 * q
    g = math.tau * TURNS * q
    d = UP * math.cos(a) + (X * math.cos(g) + Z * math.sin(g)) * math.sin(a)
    e = 0.002
    a1, g1 = 0.30 + 2.42 * (q + e), math.tau * TURNS * (q + e)
    d1 = UP * math.cos(a1) + (X * math.cos(g1) + Z * math.sin(g1)) * math.sin(a1)
    return d, W.unit(d1 - d - d * ((d1 - d) @ d))


def dancer(w, d, f, k, K):
    """The feet have not asked anybody."""
    s = np.cross(d, f)
    m = 1 if k % 2 else -1
    u = W.unit(d + f * 0.22 * m + s * 0.16 * math.sin(2.1 * k))
    v = W.unit(f - u * (f @ u))
    s = np.cross(u, v)
    c = d * (R + 5 + (17 if k % 3 == 0 else 4) * K)
    shirt = C                                                     # all one colour, so that you can follow the line of them
    legs = W.BLUE
    w.part = "dancer"
    w.plate(c + s * 9 * K + u * 20 * K, v, u, (12 * K, 12 * K, 39 * K), legs)
    t = W.unit(s * -m * 0.45 + v * 0.8 - u * 0.25)                # and the other one goes up
    w.plate(c - s * 9 * K + u * 39 * K + t * 13 * K, np.cross(t, s), t, (12 * K, 12 * K, 27 * K), legs)
    w.plate(c - s * 9 * K + u * 39 * K + t * 27 * K - u * 14 * K, v, W.unit(u - t * 0.3), (11 * K, 11 * K, 24 * K), legs)
    if k % 2:
        for j in range(3):
            o = v * math.cos(math.tau * j / 3) + s * math.sin(math.tau * j / 3)
            w.plate(c + u * 48 * K + o * 19 * K, W.unit(o + u * 0.8), np.cross(u, o), (23 * K, 5 * K, 34 * K), shirt)
    w.plate(c + u * 66 * K, v, u, (29 * K, 17 * K, 37 * K), shirt)
    w.plate(c + u * 98 * K + s * 3 * K * m, v, u, (21 * K, 20 * K, 23 * K), W.BLUE)
    w.plate(c + u * 113 * K + s * 3 * K * m, u, v, (25 * K, 7 * K, 25 * K), (B, C, B)[k % 3])
    for e in (-1, 1):
        q = W.unit(v * e + u * 0.72)
        w.plate(c + u * 82 * K + v * e * 15 * K + q * 18 * K, s, q, (9 * K, 9 * K, 37 * K), shirt)


def line(w):
    q, k = 0.0, 0
    while q < 1.0:
        d, f = on(q)
        K = 1.26 - 0.12 * (k % 3) / 2
        dancer(w, d, f, k, K)
        q += 88.0 / (R * math.hypot(2.42, math.tau * TURNS * math.sin(0.30 + 2.42 * q)))
        k += 1


def band(w):
    """The doctor said, more music."""
    f, s = X, Z
    for i in range(3):
        for j in range(3):
            w.part = "stage"
            w.plate(UP * (R + 38) + f * (i - 1) * 50 + s * (j - 1) * 50, UP, f, (47, 11, 47), B if (i + j) % 2 else W.BLUE)
    for i in range(8):
        g = math.tau * i / 8
        o = f * math.cos(g) + s * math.sin(g)
        w.part = "post"
        for h in range(3):
            w.plate(UP * (R + 66 + 42 * h) + o * 84, o, UP, (9, 9, 41), C if (i + h) % 2 else W.BLUE)
        w.plate(UP * (R + 13) + o * 70, o, np.cross(UP, o), (33, 8, 50), B)
        for h in range(2):
            w.part = "canopy"
            w.plate(UP * (R + 204 + 33 * h) + o * (74 - 39 * h), W.unit(UP + o * 0.75), np.cross(UP, o), (47, 7, 58 - 29 * h), C if i % 2 else A)
    for i, (x, z) in enumerate(((-40, -36), (-40, 36), (42, -34), (42, 36), (0, 0))):
        u, v = UP, W.unit(f * x + s * z + X * 0.01)
        c = UP * (R + 45) + f * x + s * z
        w.part = "player"
        person(w, c, u, v, (A, C, B, A, C)[i], (C, B, A, B, A)[i], ((2.0, 1.2), (1.5, 1.5), (0.6, 2.2), (1.5, 1.4), (2.2, 2.2))[i], 0.74)
        t = np.cross(u, v)
        w.part = "fiddle"
        if i % 2:
            w.plate(c + v * 25 + u * 34, v, t, (34, 23, 38), C if i == 3 else A)
        else:
            w.plate(c + v * 22 + u * 68 + t * 9, W.unit(u + v * 0.3), W.unit(v + t), (17, 6, 28), B)
            w.plate(c + v * 31 + u * 77, u, t, (3, 3, 50), W.BLUE)


HOUSES = []


def town(w):
    HOUSES.clear()
    for k in range(420):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        g = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (X * math.cos(g) + Z * math.sin(g)) * math.sqrt(1 - z * z)
        a = math.acos(max(-1.0, min(1.0, z)))
        q = (a - 0.30) / 2.42
        if q < 0.115:
            continue
        # how far from the line of dancers, in turns of the line, along the way down
        off = ((math.atan2(d @ Z, d @ X) / math.tau - TURNS * q) % 1.0)
        off = min(off, 1 - off) * 2.42 / TURNS
        if off < 0.155 or any(d @ e > math.cos(0.185) for e in HOUSES):
            continue
        HOUSES.append(d)
        n = len(HOUSES)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        H = 2 + n % 3
        for h in range(H):
            x = 1 + 0.10 * h                                      # each floor leans out a bit more than the last
            b = c + d * (22 + 44 * h)
            for m in (-1, 1):
                w.part = "house"
                w.plate(b + f * m * 29 * x, f, s, (41, 7, 48 * x), W.BLUE)
                w.plate(b + s * m * 25 * x, s, f, (41, 7, 51 * x), W.BLUE)
                w.part = "timber"
                w.plate(b + f * m * 34 * x, f, W.unit(d + s * (0.7 if h % 2 else -0.7)), (6, 4, 46), B)
                w.plate(b + s * m * 30 * x + f * 16, s, W.unit(d + f * (0.7 if h % 2 else -0.7)), (6, 4, 40), B)
        x = 1 + 0.10 * H
        for m in (-1, 1):
            for h in range(2):
                w.part = "roof"
                w.plate(c + d * (44 * H + 20 + 36 * h) + s * m * (24 - 17 * h) * x, W.unit(s * m + d * 0.48), f, (40, 7, 70 * x), (B, W.BLUE, B)[n % 3])
        if n % 3 == 0:                                            # everybody else is only looking. So far
            w.part = "looking"
            person(w, c + d * 14 + s * 34 + f * 6, W.unit(d + s * 0.5), s, C if n % 2 else A, B, (2.4, 0.9), 0.46)

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        q = (a - 0.30) / 2.42
        off = ((math.atan2(d @ Z, d @ X) / math.tau - TURNS * q) % 1.0)
        off = min(off, 1 - off) * 2.42 / TURNS
        if a < 0.52:
            return ("street", A if (i + h) % 3 == 0 else W.BLUE, False, 0)
        if off < 0.115:
            return ("street", A if (i + 2 * h) % 4 else W.BLUE, False, 0)
        return ("yard", W.BLUE if (i + h) % 4 else B, (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 2, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    band(w)
    line(w)
    town(w)
    core(w)
    air.fill(w, "note", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boot")
    land.first(w, "fiddle", "player", "dancer", "stage", "post", "canopy", "looking", "timber", "house", "roof", "street", "yard", "core")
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
    "whole": look(UP * 820 + X * 560 + Z * 260, UP * 300, 104, UP),
    "square": look(UP * 690 + X * 330 - Z * 90, UP * 550, 104, UP),
    "line": look(on(0.285)[0] * 700, on(0.345)[0] * 530, 104, on(0.32)[0]),
    "street": look(on(0.53)[0] * 625, on(0.555)[0] * 545, 104, on(0.54)[0]),
    "stage": look(UP * 545 + X * 205 + Z * 130, UP * 580, 104, UP),
    "far": look(X * 900 + UP * 420 - Z * 500, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Luggage", "membrane": "Danse", "cytoplasm": ("Ballgown", "clumps"), "sky": "Rooftops"}
FLORA = [
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MoonMoth", "Time", 4), ("StarMole", "Space", 4), ("Caligo", "Charge", 4), ("Harvestman", "Mass", 4), ("Opabinia", "Charge", 4))]
HIVES = []
