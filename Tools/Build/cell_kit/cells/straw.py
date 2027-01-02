"""A desert held down with straw, poked into the sand in squares, so that it cannot get to the railway.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "straw"
SEED = 4056
NAME = "Squares, All the Way to the Sky"
DESCRIPTION = "The sand moves ten metres every year. Straw stuck in it in a chequerboard stops it dead."
ORIGIN = {
    "maker": "a desert that is on its way somewhere",
    "today": "forty people, on their knees, for ten years",
    "needs": "a railway that would rather it did not",
}
G0 = 456.0
H = W.frame([0.18, 0.92, 0.35], [0.86, 0.14, -0.48])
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


UP = Y                                                            # the railway goes round along S1
S1, S2 = X, Z
R = 474.0
CELL = 0.118
FAR = 0.80


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def rise(d):
    """Held down near the line. Not held down at all out there."""
    t, y = away(d)
    a = abs(y)
    low = 15 * math.sin(3.0 * t + 4 * y) * min(1.0, max(0.0, a - 0.10) / 0.25)
    if a < FAR:
        return R + low + 20 * max(0.0, a - 0.1)
    p = (a * 3.3 + 0.7 * math.sin(3 * t + (1.1 if y > 0 else 0))) % 1.0
    return R + low + 14 + min(1.0, (a - FAR) / 0.10) * 62 * (p / 0.72 if p < 0.72 else (1 - p) / 0.28)


def squares(w):
    """A metre each way. You poke it in with a spade."""
    n = 53
    rows = int(round((FAR - 0.13) / CELL))
    for m in (-1, 1):
        for j in range(rows + 1):
            y = m * (0.13 + CELL * j)
            k = max(8, int(n * math.cos(y)))
            for i in range(k):
                t = math.tau * (i + 0.5) / k
                gone = j == rows and (i * 5) % 7 < 3               # the edge of it is still being done
                if not gone:
                    d = at(t, y)
                    f = turned(d, at(t + 0.01, y) - d)
                    w.part = "straw"
                    w.plate(d * (rise(d) + 24), W.unit(np.cross(d, f) + d * 0.12 * math.sin(3 * i)), f, (25, 6, math.tau * math.cos(y) * R / k * 0.84), B if i % 4 else W.BLUE)
                if j < rows:
                    y2 = m * (0.13 + CELL * (j + 0.5))
                    d = at(math.tau * i / k, y2)
                    f = turned(d, S2)
                    if j == rows - 1 and (i * 3) % 8 < 3:
                        continue
                    w.part = "straw"
                    w.plate(d * (rise(d) + 24), W.unit(np.cross(d, f) + d * 0.12 * math.cos(2 * i)), f, (25, 6, CELL * R * 0.78), B if i % 3 else W.BLUE)
                    if j < 2 and (i + j) % 3 == 0:                # and after a few years something grows in it
                        c = at(math.tau * (i + 0.5) / k, y2)
                        w.sow(c * (rise(c) + 6), c, W.BED)


def sand(w):
    def paint(d, i, h):
        t, y = away(d)
        if abs(y) < 0.085:
            return ("bed", B, False, 0)
        return ("sand", (C if (i + h) % 4 else A) if abs(y) > FAR else C if (i + 2 * h) % 5 == 0 else W.BLUE, False, 0)
    ground(w, rise, 46, paint)


def railway(w):
    n = 76
    for i in range(n):
        t = math.tau * (i + 0.5) / n
        d = at(t)
        w.part = "sleeper"
        w.plate(d * (R + 10), d, S2, (17, 7, 74), B)
        w.part = "rail"
        for m in (-1, 1):
            w.plate(at(t, m * 0.047, R + 20), d, turned(d, at(t + 0.01) - d), (9, 9, math.tau * R / n * 0.97), A)
    for i in range(12):                                           # the 14.10, which does not stop
        t = 0.62 - 0.196 * i
        d = at(t)
        f = turned(d, at(t + 0.01) - d)
        c = d * (R + 28)
        L = 88
        w.part = "train"
        for m in (-1, 1):
            w.plate(c + S2 * m * 33 + d * 24, S2, f, (34, 7, L), A)
            w.plate(c + S2 * m * 33 + d * 72, S2, f, (18, 7, L), A if i else C)
            for x in range(3):
                w.plate(c + S2 * m * 35 + d * 52 + f * (x - 1) * 28, S2, f, (17, 5, 19), C)
            w.plate(c + S2 * m * 17 + d * 90, W.unit(d + S2 * m * 0.45), f, (38, 7, L), W.BLUE)
        w.plate(c + f * (L / 2 - 2) + d * 48, f, d, (66, 6, 56), C if i == 0 else A)


def people(w):
    k = 0
    for m in (-1, 1):
        for i in range(17):
            t = math.tau * (i + 0.3 * (m > 0)) / 17
            y = m * (FAR + 0.035 + 0.05 * (i % 2))
            d = at(t, y)
            f = turned(d, -S2 * m if i % 3 else at(t + 0.01, y) - d)
            c = d * (rise(d) + 3)
            k += 1
            w.part = "person"
            person(w, c, d, f, (A, B)[k % 2], C if k % 2 else A, (0.9, 0.9) if i % 3 else (0.4, 2.4), 0.95)
            s = np.cross(d, f)
            w.part = "bundle"                                     # there is always more of it
            if i % 3:
                w.plate(c + f * 30 + d * 24, s, W.unit(d + f * 0.25), (6, 6, 52), W.BLUE)
                w.plate(c + f * 37 + d * 3, W.unit(f), d, (17, 5, 17), A)
            else:
                for j in range(4):
                    w.plate(c + s * (44 + 13 * (j % 2)) + d * (9 + 15 * (j // 2)) + f * 6 * j, d, f, (13, 13, 52), B)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    people(w)
    railway(w)
    squares(w)
    sand(w)
    core(w)
    air.fill(w, "cactus", "fence", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="camel")
    land.first(w, "person", "bundle", "train", "rail", "sleeper", "straw", "bed", "sand", "core")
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
    "whole": look(UP * 900 + S2 * 820 + S1 * 60, UP * 220 + S2 * 160, 104, UP),
    "squares": look(at(0.75, 0.50, 640), at(0.15, 0.32, 480), 104, at(0.4, 0.4)),
    "line": look(at(1.22, 0.05, 560), at(0.62, 0.0, 530), 104, at(0.9)),
    "edge": look(at(-0.5, FAR + 0.42, 690), at(-0.2, FAR - 0.15, 500), 104, at(-0.4, 1.0)),
    "kneel": look(at(0.02, FAR - 0.22, 560), at(0.13, FAR + 0.10, 530), 104, at(0.1, FAR)),
    "far": look(S2 * 1080 - UP * 260 + S1 * 380, S2 * 200, 104, UP),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Notscared", "cytoplasm": ("Threshing", "layers"), "sky": "Foothills"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "DragonTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Acacia", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chiton", "Charge", 4), ("Hymenocera", "Time", 4), ("FeatherStar", "Mass", 4), ("Cucumaria", "Space", 4), ("Delphinapterus", "Space", 2))]
HIVES = []
