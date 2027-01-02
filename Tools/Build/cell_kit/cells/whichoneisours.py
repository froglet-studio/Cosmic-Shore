"""A square where eleven tram lines meet, with trams crossing each other in every direction and people waiting on islands.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "whichoneisours"
SEED = 4084
NAME = "Which One Is Ours"
DESCRIPTION = "Eleven tram lines, one square and a man with a flag. The points man has been doing this for thirty years and he looks away at the difficult part."
ORIGIN = {
    "maker": "eleven lines that all wanted to go through the middle",
    "today": "a man with a long iron stick, who moves the points",
    "needs": "everybody who got off to have a look",
}
G0 = 456.0
H = W.frame([0.21, 0.93, 0.31], [0.89, 0.03, 0.46])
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


UP = Y                                                            # over the middle of the square
S1, S2 = X, Z
R = 478.0
WAYS = 11


def around(b):
    return S1 * math.cos(b) + S2 * math.sin(b)


def at(a, b, r=1.0):
    return (UP * math.cos(a) + around(b) * math.sin(a)) * r


def line(k, q):
    """Line k comes in from one street and goes out of another. q goes from -1 to 1."""
    b0 = math.tau * k / WAYS
    b1 = math.tau * (k + 4 + k % 3) / WAYS
    a = 1.22
    u, v = around(b0) * a, around(b1) * a
    m = (around(b0) + around(b1)) * 0.16                          # it bends, near the middle
    z = (q + 1) / 2
    p = u * (1 - z) ** 3 + 3 * m * z * (1 - z) ** 2 + 3 * m * z * z * (1 - z) + v * z ** 3
    a = float(np.linalg.norm(p))
    if a < 1e-6:
        return UP.copy()
    return UP * math.cos(a) + W.unit(p) * math.sin(a)


def way(k, q):
    d = line(k, q)
    f = turned(d, line(k, min(1.0, q + 0.01)) - line(k, max(-1.0, q - 0.01)))
    return d, f, np.cross(d, f)


COLS = None


def tram(w, k, q, col, trim, number):
    d, f, s = way(k, q)
    c = d * (R + 13)
    w.part = "tram"
    n = 4
    for i in range(n):
        y = (i - 1.5) * 41
        for m in (-1, 1):
            w.plate(c + f * y + s * m * 27 + d * 20, s, f, (30, 7, 39), col)
            w.part = "window"
            w.plate(c + f * y + s * m * 27 + d * 50, s, f, (22, 5, 30), W.BLUE)
            w.part = "tram"
            w.plate(c + f * y + s * m * 27 + d * 70, s, f, (13, 7, 39), trim)
        w.plate(c + f * y + d * 81, d, f, (62, 7, 39), W.BLUE if i % 2 else col)
    for m in (-1, 1):
        w.plate(c + f * m * 85 + d * 20, f, s, (30, 7, 50), col)
        w.plate(c + f * m * 85 + d * 72, f, s, (15, 7, 50), trim)
        w.part = "window"
        w.plate(c + f * m * 85 + d * 50, f, s, (24, 5, 40), W.BLUE)
        w.part = "lamp"
        w.plate(c + f * m * 91 + d * 25, f, s, (11, 6, 13), C)
        for x in (-1, 1):
            w.part = "wheel"
            w.plate(c + f * m * 46 + s * x * 18 - d * 1, s, f, (15, 7, 34), B)
    w.part = "pole"
    w.plate(c + d * 101 - f * 12, s, W.unit(d + f * 0.7), (5, 5, 42), B)
    w.plate(c + d * 119 + f * 3, d, s, (7, 5, 48), C)
    if number:                                                    # somebody running for it
        w.part = "person"
        person(w, c - f * 128 + s * 8 - d * 6, d, f, trim, col, (2.6, 1.4), 0.56)


def trams(w):
    P = ((A, C), (B, A), (C, B), (A, B), (B, C), (C, A))
    done = []
    for k in range(WAYS):
        for j, q in enumerate((-0.62, -0.26, 0.05, 0.34, 0.68)):
            q = q + 0.05 * math.sin(3 * k + j)
            d, f, s = way(k, q)
            p = d * R
            ends = [p + f * x for x in (-100, -50, 0, 50, 100)]   # they never hit each other. He is very good
            if any(np.linalg.norm(a - b) < 76 for a in ends for e in done for b in e):
                continue
            done.append(ends)
            col, trim = P[(k + 2 * j) % 6]
            tram(w, k, q, col, trim, len(done) % 3 == 0)
    return done


def rails(w):
    n = 54
    for k in range(WAYS):
        for i in range(n):
            q = -1 + 2 * (i + 0.5) / n
            d, f, s = way(k, q)
            L = np.linalg.norm(line(k, q + 1 / n) - line(k, q - 1 / n)) * R
            for m in (-1, 1):
                w.part = "rail"
                w.plate(d * (R + 8) + s * m * 18, d, f, (7, 9, L * 0.9), W.BLUE if m > 0 else A)
        for i in range(17):                                       # and the wire over it
            q = -1 + 2 * (i + 0.5) / 17
            d, f, s = way(k, q)
            L = np.linalg.norm(line(k, q + 1 / 17) - line(k, q - 1 / 17)) * R
            w.part = "wire"
            w.plate(d * (R + 139), d, f, (4, 4, L * 0.97), C)


def square(w):
    d = UP                                                        # the man, on his box, in the only place where nothing goes
    best, b0 = 0, None
    for k in range(160):
        b = 2.399963 * k
        a = 0.05 + 0.45 * k / 160
        p = at(a, b)
        g = min(np.linalg.norm(line(j, q / 14) - p) for j in range(WAYS) for q in range(-10, 11)) - 0.12 * a
        if g > best:
            best, b0 = g, p
    d = b0
    f = turned(d, UP - d + S1 * 0.01)
    s = np.cross(d, f)
    for h in range(3):
        w.part = "island"
        w.plate(d * (R + 10 + 11 * h), d, f, (62 - 14 * h, 9, 62 - 14 * h), W.BLUE if h % 2 else C)
    w.part = "person"
    person(w, d * (R + 38), d, f, C, B, (1.6, 2.7), 0.92)
    w.part = "stick"
    w.plate(d * (R + 80) + s * 40 + f * 10, f, W.unit(d * 0.9 + s * 0.1), (5, 5, 112), W.BLUE)
    for k in range(70):                                           # and everybody else, on what is left
        b = 2.399963 * k
        a = 0.30 + 0.78 * ((k * 0.618) % 1.0)
        p = at(a, b)
        g = min(np.linalg.norm(line(j, q / 24) - p) for j in range(WAYS) for q in range(-24, 25)) * R
        if g < 52 or np.linalg.norm(p - d) < 0.16:
            continue
        f2 = turned(p, UP - p)
        w.part = "island"
        w.plate(p * (R + 9), p, f2, (44, 8, 44), W.BLUE)
        w.part = "person"
        person(w, p * (R + 14), p, f2 if k % 2 else -f2, (A, B, C)[k % 3], (B, C, A)[(k // 2) % 3], ((0.6, 0.6), (0.6, 2.4), (1.6, 1.6))[k % 3], 0.72)
        if k % 4 == 0:
            for j in range(3):
                w.part = "post"
                w.plate(p * (R + 30 + 34 * j) + np.cross(p, f2) * 26, f2, p, (7, 7, 32), B)
            w.plate(p * (R + 128) + np.cross(p, f2) * 26, f2, p, (30, 7, 24), C)


def houses(w):
    for k in range(WAYS):
        b = math.tau * (k + 0.5) / WAYS
        for r in range(2):
            a = 1.24 + 0.34 * r
            d = at(a, b)
            f = turned(d, UP - d)
            s = np.cross(d, f)
            c = d * (R + 4)
            half = 0.40 * math.tau / WAYS * math.sin(a) * R
            floors = 4 + (k * 5 + r) % 3
            col, trim = ((A, B), (B, C), (C, A))[(k + r) % 3]
            for h in range(floors):
                for i in range(4):
                    x = (i - 1.5) / 2 * half
                    w.part = "house"
                    w.plate(c + f * 32 + s * x + d * (24 + 45 * h), f, d, (half / 2 * 0.94, 9, 43), W.BLUE if i % 2 else col)
                    w.part = "window"
                    w.plate(c + f * 39 + s * x + d * (24 + 45 * h), f, d, (half * 0.20, 5, 25), trim if (i * 3 + h * 5 + k) % 4 == 0 else W.BLUE if i % 2 == 0 else B)
                for m in (-1, 1):
                    w.part = "house"
                    w.plate(c + s * m * half + d * (24 + 45 * h), s, d, (62, 9, 43), col)
            for j in range(4):                                    # with a gable
                w.part = "gable"
                w.plate(c + f * 24 + d * (45 * floors + 12 + 20 * j), f, s, (18, 11, 2 * half * (1 - 0.23 * j)), trim if j % 2 else col)
            w.plate(c - f * 6 + d * (45 * floors + 4), d, s, (58, 8, 2 * half), trim)


def town(w):
    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        if a < 1.16:
            return ("cobble", (W.BLUE, W.BLUE, B, W.BLUE)[h % 4], (i * 3 + h) % 6 == 0, 0)
        if a < 2.0:
            return ("street", W.BLUE if (i + h) % 3 else A, False, 0)
        return ("roof", (C, W.BLUE, B, W.BLUE, A, W.BLUE)[(i // 3 + 2 * (h // 2)) % 6], a > 2.2 and (i + h) % 3 == 0, 0)
    ground(w, lambda d: R - 4 + (26 if d @ UP < -0.42 else 0), 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    square(w)
    trams(w)
    houses(w)
    rails(w)
    town(w)
    core(w)
    air.fill(w, "bell", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="case")
    land.first(w, "person", "stick", "lamp", "pole", "wire", "window", "wheel", "tram", "post", "gable", "house", "island", "rail", "cobble", "street", "roof", "core")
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
    "whole": look(UP * 1080 + S1 * 340, UP * 420, 104, S2),
    "square": look(at(0.95, 0.4, 670), at(0.0, 0.0, 510), 104, at(0.5, 0.4)),
    "ride": look(way(2, -0.9)[0] * 600, way(2, -0.3)[0] * 560, 104, way(2, -0.6)[0]),
    "low": look(at(0.52, 3.5, 560), at(0.35, 0.6, 545), 104, UP),
    "street": look(at(1.55, math.tau * 3 / WAYS, 660), at(0.55, math.tau * 3 / WAYS, 560), 104, at(1.0, math.tau * 3 / WAYS)),
    "far": look(-UP * 420 + S1 * 1080, UP * 80, 104, UP),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Stilldrawingit", "cytoplasm": ("Cartload", "clumps"), "sky": "Rooftops"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Anteater", "Mass", 4), ("Latimeria", "Space", 4), ("Uroplatus", "Charge", 4), ("Cyanea", "Time", 4), ("Physalia", "Mass", 4))]
HIVES = []
