"""A town pumping the sea on to a volcano to stop it closing the harbour.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lavadiversion"
SEED = 4063
NAME = "Point It at the Red Bit"
DESCRIPTION = "For five months they hosed it, day and night, and it stopped at the end of the pier."
ORIGIN = {
    "maker": "a hill that was a field in January",
    "today": "the sea, and forty-seven pumps",
    "needs": "somebody who does not know when to stop",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.31], [0.88, 0.04, -0.47])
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


UP = Y                                                            # the hill is towards S1 and the harbour is towards -S1
S1, S2 = X, Z
R = 468.0
HILL = W.unit(S1 * 0.80 + UP * 0.60)


def at(t, y=0.0, r=1.0):
    """t from the hill, over the top, to the harbour."""
    f = turned(HILL, UP)
    d = (HILL * math.cos(t) + f * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    f = turned(HILL, UP)
    return math.atan2(d @ f, d @ HILL), math.asin(max(-1.0, min(1.0, d @ S2)))


FRONT = 1.10                                                      # it stopped here
HARB = 1.42


def tongue(d):
    """0 where it is not, and how thick where it is."""
    t, y = away(d)
    if t < 0.2 or t > FRONT + 0.07 * math.cos(7 * y):
        return 0.0
    wd = 0.20 + 0.34 * (t / FRONT) ** 1.4 + 0.05 * math.sin(9 * t)
    return 0.0 if abs(y - 0.06 * math.sin(3 * t)) > wd else 1.0


def rise(d):
    t, y = away(d)
    a = math.acos(max(-1.0, min(1.0, d @ HILL)))
    if t > HARB and t < 2.9 and abs(y) < 1.15:
        return R - 14
    cone = 300 * max(0.0, 1 - a / 0.66) ** 1.35 if a > 0.15 else 300 * (1 - 0.15 / 0.66) ** 1.35 - 620 * (0.15 - a)
    return R + cone + (58 + 12 * math.sin(13 * t + 5 * y) + 8 * math.sin(17 * y) if tongue(d) else 0)


def paint(d, i, h):
    t, y = away(d)
    a = math.acos(max(-1.0, min(1.0, d @ HILL)))
    if t > HARB and t < 2.9 and abs(y) < 1.15:
        return ("sea", A if (i + h) % 3 else W.BLUE, False, 0)
    if a < 0.17:
        return ("fire", C, False, 0)
    if tongue(d):                                                 # black on top and not black underneath
        return ("lava", C if (i * 7 + h * 3) % 5 < 2 else B, False, 0)
    if a < 0.66:
        return ("ash", B if (i + h) % 2 else W.BLUE, False, 0)
    return ("land", W.BLUE if (i + h) % 3 else A, (i + 2 * h) % 4 == 0 and a > 0.8, 0)


def hill(w):
    ground(w, rise, 50, paint)
    for k in range(60):                                           # and it has not finished
        q = (k * 0.618034) % 1.0
        b = 2.399963 * k
        f = turned(HILL, UP)
        o = f * math.cos(b) + S2 * math.sin(b)
        r = (30 + 210 * ((k * 0.754877) % 1.0)) * math.sqrt(q)
        w.part = "bomb"
        w.plate(HILL * (R + 190 + 380 * q * (1.45 - q)) + o * r, W.unit(o + HILL * 0.3), W.unit(HILL * (0.9 - 1.3 * q) + o * 0.5), (16, 10, 40), C if k % 4 else B)
    n = 21                                                        # the front of it. It is as high as a house
    for i in range(n):
        y = -0.62 + 1.24 * (i + 0.5) / n
        t = FRONT + 0.07 * math.cos(7 * y)
        d = at(t, y)
        if abs(y - 0.06 * math.sin(3 * t)) > 0.60:
            continue
        f = turned(d, at(t + 0.01, y) - d)
        for h in range(3):
            w.part = "front"
            w.plate(d * (R + 14 + 28 * h) + f * (22 - 13 * h + 6 * math.sin(3 * i + h)), W.unit(f + d * (0.25 + 0.2 * h)), S2, (31, 13, 32), C if (i + h) % 3 == 0 else B)


def arc(w, p, q, up, n, part, hue, th):
    L = np.linalg.norm(q - p)
    g = lambda t: p + (q - p) * t + up * L * 0.55 * 4 * t * (1 - t)
    for i in range(n):
        a, b = g(i / n), g((i + 1) / n)
        v = W.unit(b - a)
        w.part = part
        w.plate((a + b) / 2, W.unit(np.cross(v, np.cross(up, v))), v, (th + 9 * i / n, 6 + 4 * i / n, np.linalg.norm(b - a) * 0.86), hue if i % 4 else W.BLUE)


def hoses(w):
    for k in range(13):
        y = -0.60 + 1.20 * (k + 0.5) / 13
        t = FRONT + 0.225
        d = at(t, y)
        f = turned(d, at(t - 0.01, y) - d)
        s = np.cross(d, f)
        c = d * (R + 5)
        w.part = "person"
        person(w, c, d, f, (C, B)[k % 2], A, (1.7, 1.7), 0.95)
        if k % 2:
            person(w, c - f * 36, d, f, (B, C)[k % 2], A, (1.4, 1.4), 0.9)
        w.part = "nozzle"
        w.plate(c + f * 24 + d * 44, s, W.unit(f + d * 0.8), (10, 10, 32), B)
        e = at(FRONT - 0.07 - 0.05 * (k % 3), y * 0.92)
        arc(w, c + f * 38 + d * 60, e * (rise(e) + 22), W.unit(d + e), 13, "water", A, 11)
        for j in range(5):                                        # and up it goes again
            b = 2.399963 * j + k
            g = turned(e, S1)
            o = g * math.cos(b) + np.cross(e, g) * math.sin(b)
            w.part = "steam"
            w.plate(e * (rise(e) + 60 + 38 * j) + o * (13 + 9 * j), W.unit(o + e * 0.4), W.unit(e + o * 0.5), (30 + 8 * j, 7, 40 + 7 * j), W.BLUE if j % 2 else A)
        g = at(HARB + 0.06, y * 1.1)                              # all the way from the sea
        p0, p1 = c - f * 52, g * (R - 4)
        for j in range(3):
            a, b = p0 + (p1 - p0) * j / 3, p0 + (p1 - p0) * (j + 1) / 3
            m = W.unit((a + b) / 2) * (R + 9)
            w.part = "pipe"
            w.plate(m, W.unit(m), W.unit(b - a), (11, 11, np.linalg.norm(b - a) * 0.94), C)


def boat(w, d, f, hue, K=1.0):
    f = turned(d, f)
    s = np.cross(d, f)
    c = d * (R - 8)
    w.part = "boat"
    for m in (-1, 1):
        w.plate(c + s * m * 22 * K + d * 17 * K, W.unit(s * m - d * 0.35), f, (32 * K, 7, 96 * K), hue)
        w.plate(c + s * m * 11 * K + f * 63 * K + d * 20 * K, W.unit(s * m + f * 0.5), W.unit(f - s * m * 0.5), (32 * K, 7, 38 * K), hue)
    w.plate(c + d * 28 * K, d, f, (36 * K, 6, 92 * K), W.BLUE)
    w.plate(c + d * 50 * K - f * 22 * K, d, f, (28 * K, 36 * K, 30 * K), C if hue != C else A)
    w.plate(c + d * 72 * K + f * 24 * K, s, d, (7, 7, 84 * K), B)


def harbour(w):
    for k in range(9):
        boat(w, at(HARB + 0.20 + 0.23 * (k % 3), -0.72 + 0.18 * k), S2 * (1 if k % 2 else -1) + UP * 0.5, (C, B, A)[k % 3], 0.95)
    d = at(HARB + 0.13, 0.05)                                     # the one with the big pump
    e = at(FRONT + 0.0, 0.22)
    arc(w, at(HARB + 0.24, 0.0) * (R + 62), e * (rise(e) + 26), W.unit(d + e), 17, "water", A, 17)
    for m in (-1, 1):
        for j in range(8):
            d = at(HARB + 0.05 + 0.105 * j, m * (0.95 - 0.012 * j * j))
            f = turned(d, at(HARB + 0.06 + 0.105 * j, m * (0.95 - 0.012 * (j + 0.1) ** 2)) - d)
            w.part = "pier"
            w.plate(d * (R + 4), d, f, (40, 34, 47), W.BLUE if j % 2 else B)
        w.plate(d * (R + 48), S2, d, (20, 20, 50), C)


def house(w, d, f, hue, sunk=0.0):
    f = turned(d, f)
    s = np.cross(d, f)
    c = d * (R + 3 - sunk)
    w.part = "house"
    for m in (-1, 1):
        w.plate(c + f * m * 30 + d * 28, f, s, (52, 7, 76), hue)
        w.plate(c + s * m * 41 + d * 28, s, f, (52, 7, 54), W.BLUE)
        w.part = "roof"
        w.plate(c + f * m * 19 + d * 73, W.unit(d + f * m * 0.95), s, (52, 7, 90), C if hue != C else A)
        w.part = "house"


def town(w):
    k = 0
    for i in range(9):
        for j in range(3):
            t, y = FRONT - 0.32 + 0.25 * j, -1.12 + 0.28 * i
            d = at(t, y)
            if tongue(at(t - 0.05, y)) or tongue(at(t + 0.05, y)) or abs(y) < 0.72 and j == 2 or tongue(at(t, y * 0.9)):
                continue
            k += 1
            house(w, d, at(t + 0.1, y) - d, (A, B, C)[k % 3])
    for t, y in ((0.92, 0.30), (0.86, -0.22), (0.98, 0.02)):      # that was the baker's
        d = at(t, y)
        f = turned(d, S2)
        s = np.cross(d, f)
        c = d * (rise(d) + 6)
        w.part = "roof"
        for m in (-1, 1):
            w.plate(c + f * m * 19 + d * 14, W.unit(d + f * m * 0.95), s, (52, 7, 90), A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    hoses(w)
    harbour(w)
    town(w)
    hill(w)
    core(w)
    air.fill(w, "barrel", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "person", "water", "nozzle", "boat", "pier", "house", "roof", "front", "steam", "pipe", "bomb", "fire", "lava", "ash", "sea", "land", "core")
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
    "whole": look(UP * 1080 - S2 * 560 - S1 * 120, UP * 340 + S1 * 80, 104, UP),
    "hose": look(at(HARB + 0.02, -0.42, 640), at(FRONT, -0.02, 560), 104, at(1.2)),
    "red": look(at(0.34, 0.30, 880), at(1.08, 0.0, 500), 104, at(0.6)),
    "under": look(at(FRONT + 0.16, -0.78, 545), at(FRONT + 0.12, 0.10, 610), 104, at(FRONT, -0.4)),
    "harbour": look(at(HARB + 0.85, 0.16, 610), at(HARB - 0.3, 0.0, 590), 104, at(HARB + 0.4)),
    "far": look(HILL * 700 + S2 * 860, HILL * 260 + UP * 60, 104, UP),
}
PARTS = {"nucleus": "Peaks", "membrane": "Foam", "cytoplasm": ("Noongun", "streams"), "sky": "Knockingoff"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "MushroomCoral", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("CombJelly", "Time", 4), ("Firefish", "Space", 4), ("Solaster", "Mass", 4), ("Thunnus", "Charge", 4), ("Scallop", "Space", 4))]
HIVES = []
