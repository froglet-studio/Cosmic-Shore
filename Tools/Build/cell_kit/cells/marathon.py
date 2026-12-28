"""A long race on a road through a town, with a great many runners, one of them dressed as a rhinoceros.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "marathon"
SEED = 4015
NAME = "Is He Allowed to Do That"
DESCRIPTION = "They all set off at once, over the bridge and round the town. The one in front has been in front all the way. The one at the back is in a rhinoceros, and has stopped for a sandwich."
ORIGIN = {
    "maker": "a road, a starting pistol, and an idea about charity",
    "today": "a town with a race going round it",
    "needs": "a rhinoceros that you can see out of",
}
G0 = 456.0
H = W.frame([0.10, 0.96, -0.24], [0.66, -0.42, 0.62])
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


def course(t):
    """Up and over and under and back, the way that the stitching goes round a ball."""
    a = math.tau * t
    p, q = 0.80, 0.20
    return W.unit(X * (p * math.cos(a) + q * math.cos(3 * a)) + Y * (p * math.sin(a) - q * math.sin(3 * a)) + Z * 0.80 * math.sin(2 * a))


STEPS = 150
ROAD = [course(i / STEPS) for i in range(STEPS)]
ROADS = np.array(ROAD)
TOP = ROAD[0]


def off(d):
    return math.acos(min(1.0, float((ROADS @ d).max())))


def rise(d):
    return 466.0


def frame_at(t):
    d = course(t)
    v = turned(d, course(t + 0.003) - d)
    return d, v, np.cross(d, v)


def town(w):
    def paint(d, i, h):
        q = off(d)
        if q < 0.135:
            return ("road", W.BLUE, False, 0)
        if q < 0.20:
            return ("kerb", B, (i + h) % 5 == 0, 0)
        return ("park", A if h % 3 == 0 else W.BLUE, (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 38, paint)


def runner(w, c, u, f, K, hue, short, k):
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    z = (-1) ** k
    up = W.unit(u + f * 0.22)
    w.plate(P(0, 0, 60), W.unit(f - u * 0.22), up, (28 * K, 16 * K, 34 * K), hue)
    w.plate(P(0, 8, 87), f, up, (17 * K, 17 * K, 18 * K), W.BLUE)
    w.plate(P(0, 0, 38), f, u, (27 * K, 17 * K, 13 * K), short)
    w.plate(P(7 * z, 17, 25), s, W.unit(f * 0.9 - u * 0.55), (10 * K, 10 * K, 34 * K), W.BLUE)
    w.plate(P(-7 * z, -13, 19), s, W.unit(-f * 0.6 - u), (10 * K, 10 * K, 38 * K), W.BLUE)
    for m in (-1, 1):
        w.plate(P(19 * m, 10 * m * z, 60), s, W.unit(f * (0.8 * m * z) - u * 0.6), (8 * K, 8 * K, 28 * K), hue)


def field(w):
    n = 128
    for i in range(n):
        t = 0.030 + 0.80 * (i / n) ** 1.35
        d, v, s = frame_at(1.0 - t)
        x = ((i * 0.6180339) % 1.0 - 0.5) * 82
        q = W.unit(d * 470 + s * x)
        w.part = "runner"
        runner(w, q * 476, q, turned(q, v), 0.92 + 0.10 * math.sin(3 * i), (C, C, B, C, A)[i % 5], (B, W.BLUE, C)[i % 3], i)


def rhino(w):
    """He is on for just under nine hours."""
    d, v, s = frame_at(0.125)
    c = d * 476
    K = 1.55
    P = lambda x, y, z: c + (v * x + s * y + d * z) * K
    w.part = "rhino"
    for i, (x, r) in enumerate(((-52, 25), (-28, 34), (0, 36), (28, 33))):
        for j in range(8):
            b = math.tau * (j + 0.5) / 8
            o = s * math.cos(b) + d * math.sin(b)
            w.plate(P(x, 0, 58) + o * r * K, o, v, (r * 0.76 * K, 6 * K, 24 * K), B)
    w.plate(P(-66, 0, 60), v, d, (42 * K, 6 * K, 42 * K), B)
    f = W.unit(v - d * 0.28)
    n = W.unit(d + v * 0.28)
    w.plate(P(56, 0, 62), n, f, (40 * K, 36 * K, 38 * K), B)
    w.plate(P(88, 0, 51), n, f, (32 * K, 28 * K, 30 * K), B)
    w.part = "horn"
    for j, (x, z, r, h) in enumerate(((97, 74, 13, 22), (101, 93, 9, 18), (103, 109, 5, 14), (74, 82, 10, 16))):
        w.plate(P(x, 0, z), s, W.unit(d + v * 0.1), (r * K, r * K, h * K), W.BLUE)
    for z in (-1, 1):
        w.plate(P(44, z * 20, 90), W.unit(v + s * z * 0.4), d, (13 * K, 6 * K, 22 * K), C)
        w.plate(P(68, z * 20, 70), s, d, (7 * K, 5 * K, 7 * K), A)
        w.part = "legs"                                           # and those are his own
        w.plate(P(z * 12, z * 11, 12), s, W.unit(d + v * 0.3 * z), (11 * K, 11 * K, 32 * K), C)
        w.plate(P(z * 12 + 7 - 6 * z, z * 11, -2), d, v, (12 * K, 7 * K, 24 * K), A)
        w.part = "horn"
    w.part = "sandwich"
    e = P(92, 34, 34)
    for j in range(3):
        w.plate(e + d * (j - 1) * 9, d, v, (30, 7, 34), (W.BLUE, A, W.BLUE)[j])
    bar(w, P(60, 29, 42), e, 2, 9, C)


def finish(w):
    """The clock says two hours and four minutes, and then for a long time it does not say anything."""
    d, v, s = frame_at(0.0)
    c = d * 474
    w.part = "arch"
    for z in (-1, 1):
        for j in range(5):
            w.plate(c + s * z * 88 + d * (22 + 44 * j), v, d, (31, 31, 42), C if j % 2 else W.BLUE)
    for j in range(5):
        w.plate(c + s * (j - 2) * 44 + d * 240, v, s, (42, 32, 42), C if j % 2 else B)
    w.plate(c + d * 280, v, s, (34, 14, 92), W.BLUE)
    for k, x in enumerate((-30, -12, 12, 30)):
        w.plate(c + d * 280 + s * x + v * 10, v, d, (11, 6, 22), A)
    for i in range(7):                                            # squares, so that you know that it is over
        for j in range(3):
            w.part = "line"
            w.plate(c + s * (i - 3) * 22 + v * (j - 1) * 21 + d * 7, d, v, (20, 6, 19), C if (i + j) % 2 else W.BLUE)
    d, v, s = frame_at(0.983)                                     # he is not even breathing hard
    w.part = "winner"
    runner(w, d * 476, d, v, 1.35, A, C, 0)
    for z in (-1, 1):
        w.plate(d * 476 + (s * z * 26 + d * 112) * 1.35, s, W.unit(d + s * z * 0.4), (10, 10, 48), A)


def bridges(w):
    for t in (0.25, 0.5, 0.75):
        d, v, s = frame_at(t)
        for z in (-1, 1):
            for m in (-1, 1):
                w.part = "tower"
                e = W.unit(d * 470 + s * z * 72 + v * m * 86)
                for j in range(5):
                    w.plate(d * (500 + 44 * j) + s * z * 72 + v * m * 86, v, d, (28 - 3 * j, 28 - 3 * j, 42), B if j % 2 else W.BLUE)
            for j in range(12):
                x = -165 + 30 * j
                y = 660 - 118 * (1 - ((abs(x) - 86) / 86) ** 2 if abs(x) < 86 else min(1.0, (abs(x) - 86) / 80))
                q = d * y + s * z * 72 + v * x
                w.part = "cable"
                x1 = x + 30
                y1 = 660 - 118 * (1 - ((abs(x1) - 86) / 86) ** 2 if abs(x1) < 86 else min(1.0, (abs(x1) - 86) / 80))
                bar(w, q, d * y1 + s * z * 72 + v * x1, 1, 8, A)
        w.part = "tower"
        for m in (-1, 1):
            w.plate(d * 645 + v * m * 86, d, s, (17, 17, 122), C)


def crowd(w):
    """WELL DONE, says the sign. NEARLY THERE, says the one that he passed three hours ago."""
    for i in range(96):
        t = (i + 0.5) / 96
        d, v, s = frame_at(t)
        z = (-1) ** i
        q = W.unit(d * 470 + s * z * (86 + 10 * (i % 3)))
        if off(q) < 0.15:
            continue
        w.part = "crowd"
        person(w, q * 474, q, turned(q, -s * z), (A, W.BLUE, B, C)[i % 4], W.BLUE if i % 4 != 1 else A, (0.5 + 2.1 * (i % 2), 0.5 + 2.1 * (i % 3 == 0)), 0.72)
        if i % 8 == 0:
            w.part = "sign"
            w.plate(q * 474 + q * 104, s, turned(q, v), (30, 5, 60), C)
            w.plate(q * 474 + q * 78 + turned(q, v) * 16, s, q, (5, 5, 44), W.BLUE)


def houses(w):
    for k in range(150):
        d = W.unit(np.array(W.fibonacci(150)[k]))
        d = X * d[0] + Y * d[1] + Z * d[2]
        if off(d) < 0.27:
            continue
        near = ROAD[int(np.argmax(ROADS @ d))]
        f = turned(d, near - d)
        s = np.cross(d, f)
        h = 62 + 44 * ((k * 7) % 4) / 3
        c = d * 472
        hue = (B, W.BLUE, C)[k % 3]
        for z in (-1, 1):
            w.part = "house"
            w.plate(c + f * z * 25 + d * h / 2, f, d, (52, 7, h), hue)
            w.plate(c + s * z * 26 + d * h / 2, s, d, (42, 7, h), hue)
            for j in range(int(h // 34)):
                w.part = "window"
                w.plate(c + f * 30 + s * z * 12 + d * (22 + 32 * j), f, d, (12, 4, 18), A)
            w.part = "roof"
            w.plate(c + s * z * 16 + d * (h + 15), W.unit(d + s * z * 0.85), f, (42, 6, 62), C if hue != C else B)


def balloons(w):
    for k in range(9):
        d, v, s = frame_at((k + 0.5) / 9 + 0.02)
        q = W.unit(d * 470 + s * 104 * (-1) ** k)
        x, y = W.tangent_pair(q)
        for j in range(7):
            b = 2.4 * j
            c = q * (700 + 26 * (j % 3)) + (x * math.cos(b) + y * math.sin(b)) * 17 * math.sqrt(j)
            w.part = "balloon"
            w.plate(c, x, q, (24, 24, 30), (C, B, A)[(j + k) % 3])
        w.part = "string"
        bar(w, q * 480, q * 684, 4, 4, W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rhino(w)
    finish(w)
    field(w)
    bridges(w)
    crowd(w)
    balloons(w)
    houses(w)
    town(w)
    core(w)
    air.fill(w, "bottle", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boot")
    land.first(w, "sandwich", "horn", "legs", "rhino", "winner", "line", "runner", "arch", "sign", "crowd", "cable", "tower", "balloon", "string", "window", "roof", "house", "kerb", "road", "park", "core")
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
    "whole": look(TOP * 700 + Y * 560 + Z * 560, TOP * 40, 104, TOP),
    "finish": look(frame_at(0.93)[0] * 640, frame_at(0.0)[0] * 610, 104, frame_at(0.96)[0]),
    "rhino": look(frame_at(0.125)[0] * 640 + frame_at(0.125)[1] * 260 + frame_at(0.125)[2] * 150, frame_at(0.125)[0] * 550, 96, frame_at(0.125)[0]),
    "pack": look(frame_at(0.90)[0] * 600, frame_at(0.80)[0] * 510, 104, frame_at(0.87)[0]),
    "bridge": look(frame_at(0.45)[0] * 620, frame_at(0.5)[0] * 590, 104, frame_at(0.47)[0]),
    "far": look(-TOP * 900 + Y * 320 - Z * 480, TOP * 0, 108, Y),
}
PARTS = {"nucleus": "Village", "membrane": "Highstreet", "cytoplasm": ("Prizegiving", "streams"), "sky": "Rooftops"}
FLORA = [
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Charge", 4), ("PeacockSpider", "Time", 4), ("ViolinBeetle", "Mass", 4), ("Paradisaea", "Space", 4), ("Gallus", "Space", 4))]
HIVES = []
