"""The biggest bell in the world, sitting on the ground, with a piece broken out of it as big as a house.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thebitthatfelloff"
SEED = 4165
NAME = "The Bit That Fell Off Is Bigger Than Yours"
DESCRIPTION = "It weighs two hundred tons. They were still finishing it off, in the pit, when there was a fire, and somebody threw cold water at it, and a piece fell out of the side. The piece on its own is heavier than any bell that you have ever heard. It was a hundred years before anybody could lift it out of the hole. So it sits there. For a while it was a chapel, and you went in where the crack is. It has never made a sound. Go in through the gap and look up, and say something, quietly."
ORIGIN = {
    "maker": "a pit, a very long time ago, and a fire",
    "today": "two hundred tons of bell, and a bucket of cold water",
    "needs": "one note",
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
FOOT = R + 40.0
GAP = 0.30                                                        # which way the hole is


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


PROFILE = [(0, 236), (34, 226), (72, 207), (114, 192), (158, 181), (202, 173), (244, 164), (282, 147), (312, 116), (330, 70), (338, 24)]


def bell(w):
    c = UP * FOOT
    for h in range(len(PROFILE) - 1):
        z0, r0 = PROFILE[h]
        z1, r1 = PROFILE[h + 1]
        r = (r0 + r1) / 2
        n = max(6, round(math.tau * r / 42))
        t0 = W.unit(np.array([z1 - z0, r1 - r0]))
        L = math.hypot(z1 - z0, r1 - r0)
        for j in range(n):
            g = math.tau * (j + 0.5 * (h % 2)) / n
            q = (g - GAP + math.pi) % math.tau - math.pi
            if h < 5 and abs(q + 0.05 * h) < 0.36 - 0.062 * h:
                continue
            o = F * math.cos(g) + S * math.sin(g)
            up = UP * t0[0] + o * t0[1]
            w.part = "bell"
            w.plate(c + UP * (z0 + z1) / 2 + o * r, W.unit(np.cross(np.cross(UP, o), up) * 1), up, (math.tau * r / n * 0.95, 20 if h < 2 else 13, L * 0.95), A if h in (1, 6) else C)
            if h in (0, 7) or (h in (3, 4) and j % 7 == 0):       # an emperor, and an empress, and some writing
                w.part = "relief"
                w.plate(c + UP * (z0 + z1) / 2 + o * (r + 15), o, up, (math.tau * r / n * 0.5, 8, L * 0.62), W.BLUE)
    for j in range(6):
        g = math.tau * j / 6
        o = F * math.cos(g) + S * math.sin(g)
        w.part = "crown"
        w.plate(c + UP * 358 + o * 23, o, UP, (17, 13, 38), A)
    w.plate(c + UP * 388, UP, F, (52, 14, 52), C)
    w.plate(c + UP * 424, F, UP, (13, 13, 56), W.BLUE)
    w.plate(c + UP * 432 + S * 0, F, S, (12, 11, 50), W.BLUE) if False else None


def piece(w):
    """eleven tons and a half"""
    o = F * math.cos(GAP + 0.12) + S * math.sin(GAP + 0.12)
    t = np.cross(UP, o)
    c = UP * (FOOT - 34) + o * 372
    v = W.unit(UP - o * 0.38)
    n = W.unit(o + UP * 0.38)
    for h in range(4):
        k = 4 - h
        for j in range(k):
            x = (j - (k - 1) / 2) * 43 + 7 * h
            w.part = "piece"
            w.plate(c + v * (22 + 42 * h) + t * x - n * 0.0016 * x * x, W.unit(n - t * x * 0.004), v, (41, 17, 40), A if h == 1 else C)


def inside(w):
    c = UP * (FOOT - 3)
    for h in range(4):                                            # the floor, in rings
        r = 28 + 50 * h
        m = max(5, round(math.tau * r / 48))
        for j in range(m):
            g = math.tau * j / m
            o = F * math.cos(g) + S * math.sin(g)
            w.part = "floor"
            w.plate(c + o * r, UP, o, (math.tau * r / m * 0.88, 9, 46), W.BLUE if (j + h) % 2 else B)
    o = F * math.cos(GAP) + S * math.sin(GAP)
    t = np.cross(UP, o)
    b = c - o * 128                                               # it was a chapel for a bit
    w.part = "altar"
    w.plate(b + UP * 24, o, t, (38, 27, 86), W.BLUE)
    w.plate(b + UP * 48, UP, t, (33, 6, 96), A)
    for m in (-1, 0, 1):
        w.part = "candle"
        w.plate(b + UP * 70 + t * m * 32, o, UP, (9, 9, 34 + 14 * (m == 0)), W.BLUE)
        w.plate(b + UP * (97 + 7 * (m == 0)) + t * m * 32, o, UP, (8, 8, 13), C)
    for i in range(3):
        for m in (-1, 1):
            for j in (0, 1):
                p = c - o * (58 - 46 * i) + t * m * (38 + 42 * j)
                if (i * 3 + j + m) % 4 == 0:
                    continue
                w.part = "people"
                w.plate(p + UP * 26, o, UP, (24, 18, 38), (A, B, C, B)[(i + j + m) % 4])
                w.plate(p + UP * 54, o, UP, (15, 15, 15), W.BLUE)
    for h in range(5):                                            # the clapper. It has never hit anything
        w.part = "clapper"
        w.plate(c + UP * (318 - 42 * h), o, UP, (13 + 3 * h, 13 + 3 * h, 39), B)
    w.plate(c + UP * 104, UP, o, (56, 46, 56), B)


def plinth(w):
    for h in range(3):
        r = 266 + 17 * (2 - h)
        n = 36
        for j in range(n):
            g = math.tau * (j + 0.5 * h) / n
            q = (g - GAP + math.pi) % math.tau - math.pi
            o = F * math.cos(g) + S * math.sin(g)
            w.part = "plinth"
            if abs(q) < 0.20:
                continue
            w.plate(UP * (FOOT - 78 + 31 * h) + o * r, o, W.unit(np.cross(UP, o)), (29, 17, math.tau * r / n * 0.93), W.BLUE if (j + h) % 3 else B)
    o = F * math.cos(GAP) + S * math.sin(GAP)
    t = np.cross(UP, o)
    for h in range(5):                                            # steps
        w.part = "plinth"
        w.plate(UP * (FOOT - 14 - 15 * h) + o * (238 + 24 * h), UP, t, (23, 13, 104), W.BLUE if h % 2 else C)
    for k in range(17):
        a = GAP + 0.55 + k * 0.325
        d = spot(a, 0.80 + 0.07 * math.sin(3 * k))
        w.part = "people"
        person(w, d * (R + 4), d, turned(d, UP), (A, W.BLUE, B, C)[k % 4], (C, B, A)[k % 3], ((0.6, 0.6), (2.6, 0.6), (1.4, 1.4))[k % 3], 0.70)


def towers(w):
    SEEN.clear()
    for k in range(300):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.42 or any(d @ q > math.cos(0.29) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        if n % 3:                                                 # a cathedral, with an onion on every corner
            H = 2 + n % 3
            for h in range(H):
                for m in (-1, 1):
                    w.part = "wall"
                    w.plate(c + d * (24 + 47 * h) + f * m * 33, f, d, (72, 8, 45), W.BLUE if n % 2 else B)
                    w.plate(c + d * (24 + 47 * h) + s * m * 37, s, d, (56, 8, 45), W.BLUE if n % 2 else B)
                w.part = "slit"
                w.plate(c + d * (24 + 47 * h) + f * 39, f, d, (13, 5, 29), A)
            t = c + d * 47 * H
            col = (C, A)[n % 2]
            for h, r in enumerate((21, 33, 29, 15)):
                for j in range(6):
                    g = math.tau * (j + 0.5 * h) / 6
                    o = f * math.cos(g) + s * math.sin(g)
                    w.part = "onion"
                    w.plate(t + d * (13 + 23 * h) + o * r, W.unit(o + d * (h - 1.4) * 0.5), d, (r * 1.08, 7, 22), col if (j + h) % 2 else W.BLUE if n % 4 == 0 else col)
            w.plate(t + d * 114, f, d, (8, 8, 38), W.BLUE)
        else:
            for h in range(4):
                r = 36 - 9 * h
                for j in range(5):
                    g = math.tau * (j + 0.5 * h) / 5
                    o = f * math.cos(g) + s * math.sin(g)
                    w.part = "fir"
                    w.plate(c + d * (41 + 30 * h) + o * r * 0.85, W.unit(o + d * 0.6), W.unit(d - o * 0.6), (r * 1.1, 6, 36), B)
            w.plate(c + d * 14, f, d, (13, 13, 26), W.BLUE)

    def paint(d, i, h):
        z = d @ UP
        return ("square", (W.BLUE, B, W.BLUE, A)[(i // 2 + h) % 4], z < 0.3 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    bell(w)
    piece(w)
    inside(w)
    plinth(w)
    towers(w)
    core(w)
    air.fill(w, "bell", "rope", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "candle", "altar", "clapper", "people", "relief", "crown", "piece", "bell", "floor", "plinth", "slit", "onion", "wall", "fir", "square", "core")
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
    "whole": look(F * 820 + S * 180 + UP * 800, UP * 600, 104, UP),
    "gap": look(UP * (FOOT + 70) + (F * math.cos(GAP - 0.42) + S * math.sin(GAP - 0.42)) * 500, UP * (FOOT + 110), 104, UP),
    "inside": look(UP * (FOOT + 62) + (F * math.cos(GAP) + S * math.sin(GAP)) * 205, UP * (FOOT + 90) - (F * math.cos(GAP) + S * math.sin(GAP)) * 100, 104, UP),
    "up": look(UP * (FOOT + 24) - F * 95 + S * 40, UP * (FOOT + 250) + F * 10, 104, F),
    "out": look(UP * (FOOT + 80) - (F * math.cos(GAP) + S * math.sin(GAP)) * 95 + S * 46, UP * (FOOT + 60) + (F * math.cos(GAP) + S * math.sin(GAP)) * 200, 104, UP),
    "far": look(F * -700 - S * 760 + UP * 380, UP * 400, 104, UP),
}
PARTS = {"nucleus": "Bells", "membrane": "Carillon", "cytoplasm": ("Ringing", "even"), "sky": "Goingupslowly"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bromeliad", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chlamydoselachus", "Time", 4), ("Mammuthus", "Space", 2), ("Uroplatus", "Mass", 4), ("Theraphosa", "Charge", 4), ("Toucan", "Charge", 4))]
HIVES = []
