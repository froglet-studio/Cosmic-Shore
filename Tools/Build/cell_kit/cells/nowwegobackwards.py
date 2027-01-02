"""A mountain railway that climbs a cliff in zigzags, going forwards and then backwards into each dead end.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nowwegobackwards"
SEED = 4085
NAME = "Now We Go Backwards"
DESCRIPTION = "It was too steep to go round, so the train goes past the points, stops, and goes up the next bit backwards. It does it nine times."
ORIGIN = {
    "maker": "a mountain that was too steep to go round",
    "today": "a train with an engine at only one end of it",
    "needs": "somebody with a flag, at every corner",
}
G0 = 456.0
H = W.frame([0.23, 0.93, 0.29], [0.90, 0.02, -0.44])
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


UP = Y                                                            # the cliff faces S1
S1, S2 = X, Z
R = 466.0
TOP = 1060.0
LEVELS = 5


def spot(z, x):
    """Out on the face, z of the way up it and x across, from -1 to 1. The mountain is round, so the face is as well."""
    b = x * (0.86 + 0.34 * z)
    d = UP * 0.0 + S1 * math.cos(b) + S2 * math.sin(b)
    r = 330 * (1 - z) ** 0.80 + 52
    return UP * (330 + (TOP - 330) * z) + d * r, d


def track(q):
    """q goes from 0 to LEVELS. Over and back, and up a little all the time."""
    k = min(LEVELS - 1, int(q))
    u = q - k
    x = -1 + 2 * u if k % 2 == 0 else 1 - 2 * u
    over = 1.0 + 0.0 * k                                          # each end sticks out, for the train to stop in
    z = 0.02 + 0.90 * (k + u) / LEVELS
    return spot(z, x * over)


def shelf(q):
    p, d = track(q)
    a, _ = track(max(0.0, q - 0.02))
    b, _ = track(min(LEVELS - 1e-4, q + 0.02))
    f = W.unit(b - a)
    n = W.unit(d - f * (d @ f))
    u = np.cross(f, n)
    u = u if u @ UP > 0 else -u
    return p + d * 24, u, f, n


def line(w):
    n = 27
    for k in range(LEVELS):
        for i in range(n):
            q = k + (i + 0.5) / n
            p, u, f, o = shelf(q)
            L = np.linalg.norm(track(k + (i + 0.95) / n)[0] - track(k + (i + 0.05) / n)[0])
            w.part = "bed"
            w.plate(p - u * 8, u, f, (60, 9, L * 1.02), C)
            for m in (-1, 1):
                w.part = "rail"
                w.plate(p + u * 4 + o * m * 13, u, f, (6, 7, L * 0.98), W.BLUE)
            w.part = "wall"                                       # hand made, all of it
            w.plate(p - u * 34 + o * 22, W.unit(o + u * 0.15), f, (40, 9, L * 0.95), W.BLUE if i % 3 else C)
        for e in (0, 1):                                          # the dead ends, and somebody with a flag
            q = k + (0.004 if e == 0 else 0.996)
            if (k == 0 and e == 0) or (k == LEVELS - 1 and e == 1):
                continue
            p, u, f, o = shelf(q)
            g = f if e else -f
            if e:
                for j in range(3):
                    w.part = "bed"
                    w.plate(p + g * (24 + 40 * j) - u * 8, u, g, (56, 9, 37), C)
                w.part = "buffer"
                w.plate(p + g * 140 + u * 16, g, o, (36, 11, 56), A)
                w.plate(p + g * 128 + u * 24, g, o, (9, 11, 44), W.BLUE)
                w.part = "person"
                person(w, p + g * 70 + o * 38 - u * 2, u, -g, (A, B, C)[k % 3], (C, A, B)[k % 3], (2.9, 0.6), 0.66)
                w.part = "flag"
                w.plate(p + g * 70 + o * 62 + u * 98, o, u, (26, 4, 20), (B, C, A)[k % 3])


def train(w, q0, way, col, trim, cars):
    """The engine pushes on every other one."""
    k = int(q0)
    step = 70 / sum(np.linalg.norm(track(k + (j + 1) / 20 * 0.999)[0] - track(k + j / 20)[0]) for j in range(20))
    for i in range(cars):
        q = q0 - way * step * i
        if not 0.02 < q < LEVELS - 0.02 or int(q) != int(q0):
            continue
        p, u, f, o = shelf(q)
        f = f * way
        p = p + u * 8
        if i == 0:
            w.part = "engine"
            w.plate(p + u * 34 + f * 8, u, f, (30, 30, 50), col)
            w.plate(p + u * 44 - f * 27, u, f, (38, 56, 20), trim)
            w.plate(p + u * 66 + f * 24, f, u, (12, 12, 30), B if col is not B else C)
            w.plate(p + u * 12 + f * 4, u, f, (40, 11, 74), B)
            w.part = "lamp"
            w.plate(p + u * 34 + f * 38, f, u, (13, 7, 13), C)
            for j in range(15):                                   # it is working very hard
                z = j / 15
                a = 2.4 * j
                x = p + u * (92 + 118 * z) + f * (24 - 95 * z) + (o * math.cos(a) + f * math.sin(a)) * (5 + 23 * z) + o * 34 * z
                w.part = "steam"
                w.plate(x, W.unit(u + o * math.cos(a)), W.unit(f + o * 0.3 * math.sin(a)), (17 + 20 * z, 12, 18 + 20 * z), W.BLUE if j % 3 else A)
        else:
            w.part = "coach"
            w.plate(p + u * 24, u, f, (40, 26, 58), trim if i % 2 else col)
            w.plate(p + u * 62, u, f, (46, 7, 62), col if i % 2 else trim)
            for m in (-1, 1):
                for y in (-22, 0, 22):
                    w.part = "window"
                    w.plate(p + u * 47 + o * m * 18 + f * y, o, u, (6, 5, 20), W.BLUE)
            if i % 2:                                             # you are allowed to lean out. It is only slow
                w.part = "person"
                person(w, p + u * 26 + o * 24, u, W.unit(o + f * 0.4), C if col is not C else A, B, (2.6, 0.7), 0.44)


def trains(w):
    train(w, 0.86, 1, A, B, 6)
    train(w, 1.12, -1, B, A, 5)
    train(w, 2.70, 1, B, A, 5)
    train(w, 3.92, 1, A, B, 5)


def face(w):
    n, m = 26, 34
    for i in range(n):                                            # the rock, and it goes all the way round
        z = (i + 0.5) / n
        r = (330 * (1 - z) ** 0.80 + 52) * 0.94
        y = 330 + (TOP - 330) * z
        k = max(8, round(math.tau * r / 62))
        for j in range(k):
            b = math.tau * (j + 0.5 * (i % 2)) / k
            o = S1 * math.cos(b) + S2 * math.sin(b)
            p = UP * y + o * (r + 7 * math.sin(3.7 * j + 2 * i))
            if np.linalg.norm(p) < R - 14:
                continue
            w.part = "rock"
            w.plate(p, W.unit(o + UP * 0.45 + S2 * 0.12 * math.sin(5 * j)), W.unit(np.cross(UP, o)), ((TOP - 330) / n * 1.12, 10, math.tau * r / k * 0.92), W.BLUE if (i + j) % 3 else B)
    for j in range(5):                                            # snow, for as long as it lasts
        w.part = "snow"
        for i in range(6):
            o = S1 * math.cos(math.tau * i / 6 + j) + S2 * math.sin(math.tau * i / 6 + j)
            w.plate(UP * (TOP - 6 + 16 * j) + o * (42 - 8 * j), W.unit(o + UP * 0.8), np.cross(UP, o), (22, 9, 42 - 7 * j), W.BLUE)


def below(w):
    for k in range(46):                                           # tea, up to where it gets too cold
        b = 2.399963 * k
        a = 0.98 + 0.9 * ((k * 0.618) % 1.0)
        d = UP * math.cos(a) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(a)
        f = turned(d, UP)
        s = np.cross(d, f)
        for j in range(-2, 3):
            w.part = "tea"
            w.plate(d * (R + 14) + s * j * 27, d, f, (22, 18, 78), A if k % 2 else B)
        if k % 3 == 0:
            w.part = "person"
            person(w, d * (R + 6) + f * 54, d, -f, C, B, (1.4, 1.4), 0.7)
    b = -1.15                                                     # the station at the bottom
    a = 0.93
    d = UP * math.cos(a) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(a)
    f = turned(d, S1)
    s = np.cross(d, f)
    c = d * (R + 4)
    w.part = "station"
    w.plate(c + d * 10, d, f, (110, 16, 190), C)
    for i in range(4):
        w.plate(c + d * 46 + f * (i - 1.5) * 42 - s * 26, s, f, (54, 9, 39), W.BLUE if i % 2 else B)
        w.plate(c + d * 84 + f * (i - 1.5) * 42, d, f, (100, 8, 40), C if i % 2 else A)
    for i in range(4):
        w.part = "person"
        person(w, c + d * 18 + f * (i - 1.5) * 44 + s * 24, d, s, (A, B, C)[i % 3], (B, C, A)[i % 3], (0.6, 2.4 if i == 2 else 0.6), 0.6)

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        if a < 0.55:
            return None
        return ("hill", (B, W.BLUE, C, W.BLUE)[int(a * 6 + 0.8 * math.sin(3 * math.atan2(d @ S2, d @ S1))) % 4], (i + 2 * h) % 4 == 0, 0)
    ground(w, lambda d: R, 42, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    trains(w)
    line(w)
    below(w)
    face(w)
    core(w)
    air.fill(w, "case", "train", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="cup")
    land.first(w, "person", "flag", "lamp", "window", "steam", "engine", "coach", "buffer", "rail", "bed", "wall", "snow", "tea", "station", "rock", "hill", "core")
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
    "whole": look(S1 * 930 + UP * 760 - S2 * 180, UP * 690 + S1 * 100, 104, UP),
    "face": look(S1 * 640 + UP * 700 + S2 * 260, UP * 760 + S1 * 60, 104, UP),
    "up": look(S1 * 600 + UP * 500 - S2 * 330, UP * 800 + S1 * 100, 104, UP),
    "engine": look(shelf(2.98)[0] + shelf(2.98)[3] * 60 + shelf(2.98)[1] * 74, shelf(2.45)[0] + shelf(2.45)[1] * 30, 104, UP),
    "top": look(UP * 1120 + S1 * 190 + S2 * 60, UP * 760 + S1 * 240, 104, UP),
    "far": look(-S1 * 900 + UP * 560 + S2 * 420, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Peaks", "membrane": "Onetopofanother", "cytoplasm": ("Trainset", "even"), "sky": "Sierra"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Diplodocus", "Mass", 2), ("Weta", "Charge", 4), ("Llama", "Space", 2), ("Stegosaur", "Time", 2), ("Badger", "Time", 4))]
HIVES = []
