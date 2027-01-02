"""Three men paddling away from a prison on a rock at night, on a raft made out of raincoats.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stillasleep"
SEED = 4160
NAME = "They Are Still Asleep, Look"
DESCRIPTION = "There are three heads in three beds, and the man with the torch has been past eleven times. They are made of soap and paper, with real hair from the barber's. The other ones, the real ones, went out through the back of the cupboard, up a pipe and over the roof, and now they are out in the bay on a raft they sewed out of fifty raincoats, blown up with an accordion. It is very cold and nobody has ever found out what happened. Stay out of the light. Go out past the raft and look back."
ORIGIN = {
    "maker": "a rock in the middle of a cold bay",
    "today": "fifty raincoats, some glue, and an accordion",
    "needs": "morning, which is when they count them",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.92, 0.04, -0.39])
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
R = 462.0
TOP = R + 120.0                                                   # the top of the rock is flat
RAFT = 0.98


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def rock(w):
    for h in range(4):
        r0, r1 = 292 - 21 * h, 271 - 21 * h
        n = 28
        for j in range(n):
            g = math.tau * (j + 0.5 * h) / n
            o = F * math.cos(g) * 1.0 + S * math.sin(g) * 0.94
            bump = 13 * math.sin(3 * g + h) + 7 * math.sin(7 * g + 2 * h)
            w.part = "rock"
            w.plate(UP * (TOP - 100 + 31 * h) + o * (r0 + bump), W.unit(o + UP * 0.55), W.unit(np.cross(UP, o)), (39, 13, math.tau * r0 / n * 0.93), B if (j + h) % 3 else W.BLUE)
    for i in range(11):
        for j in range(11):
            x, z = (i - 5) * 45, (j - 5) * 45
            if math.hypot(x, z) < 222:
                w.part = "yard"
                w.plate(UP * (TOP - 5) + F * x + S * z, UP, F, (43, 10, 43), W.BLUE if (i + j) % 4 else B)


def cells(w):
    """three of them, side by side, and they all look right through the bars"""
    W0 = 108.0
    for k in range(3):
        c = UP * TOP + F * 96 + S * (k - 1) * W0
        for h in range(3):
            for i in range(3):
                w.part = "wall"
                w.plate(c - F * 118 + S * (i - 1) * 35 + UP * (19 + 38 * h), F, S, (36, 9, 33), B if (h + i) % 2 else W.BLUE)
                w.plate(c + S * (W0 / 2) * (1 if k == 2 else -1) - F * (20 + 38 * i - 0) + UP * (19 + 38 * h), S, F, (36, 9, 36), B)
        for i in range(3):
            w.part = "ceiling"
            w.plate(c - F * (20 + 38 * i) + UP * 119, UP, S, (36, 9, W0 * 0.96), C if i % 2 else W.BLUE)
        w.part = "hole"                                           # where the grille was
        w.plate(c - F * 109 + S * 32 + UP * 21, F, UP, (31, 7, 36), A)
        w.part = "bunk"
        w.plate(c - F * 60 - S * 24 + UP * 22, UP, F, (45, 9, 92), W.BLUE)
        w.part = "blanket"
        for i in range(3):                                        # that is only his coat, rolled up
            w.plate(c - F * (30 + 23 * i) - S * 24 + UP * (36 + (0, 5, 2)[i]), UP, S, (22, 20, 41), C)
        w.part = "dummy"
        q = c - F * 95 - S * 24 + UP * 40
        w.plate(q, UP, F, (28, 24, 26), A if k == 1 else W.BLUE)
        w.plate(q - F * 13, UP, S, (12, 26, 32), B if k != 1 else C)
        w.plate(q + UP * 14 + F * 4, UP, S, (5, 4, 19), B)
        w.plate(q + UP * 15 - F * 3, F, UP, (7, 7, 9), C)
        w.part = "bars"
        for i in range(7):
            if k == 1 and i in (2, 3, 4):
                continue
            w.plate(c + F * 3 + S * (i - 3) * 15 + UP * 57, F, UP, (5, 5, 112), W.BLUE)
    for m in (-1, 1):                                             # eleven times past
        w.part = "guard"
        p = UP * TOP + F * 150 + S * m * 142
        person(w, p, UP, W.unit(-F * 0.3 - S * m), B, B, (1.4, 0.6), 0.84)
        for i in range(3):
            w.part = "torch"
            w.plate(p + UP * 62 - S * m * (42 + 22 * i) - F * (12 + 8 * i), F, W.unit(-F * 0.35 - S * m), (7 + 7 * i, 7 + 7 * i, 20), A)


def prison(w):
    for h in range(4):                                            # the big house
        for i in range(8):
            z = (i - 3.5) * 47
            for e in (0, 1):
                w.part = "house"
                w.plate(UP * (TOP + 24 + 47 * h) - F * (52 + 104 * e) + S * z, F, S, (45, 10, 45), W.BLUE if (h + i) % 3 else B)
                w.part = "window"
                w.plate(UP * (TOP + 27 + 47 * h) - F * (52 + 104 * e) + F * (8 if not e else -8) + S * z, F, UP, (19, 5, 28), C if (h * 3 + i) % 4 else A)
        for m in (-1, 1):
            for i in range(2):
                w.part = "house"
                w.plate(UP * (TOP + 24 + 47 * h) - F * (80 + 48 * i) + S * m * 188, S, F, (45, 10, 46), B)
    for i in range(8):
        for j in range(2):
            w.part = "roof"
            w.plate(UP * (TOP + 196) - F * (79 + 51 * j) + S * (i - 3.5) * 47, UP, F, (45, 9, 49), C)
    L = UP * TOP + F * 60 - S * 205                               # a light, and it goes round
    for h in range(7):
        r = 21 - 1.5 * h
        for j in range(6):
            g = math.tau * j / 6
            o = F * math.cos(g) + S * math.sin(g)
            w.part = "tower"
            w.plate(L + UP * (22 + 42 * h) + o * r, o, UP, (r * 1.06, 6, 40), W.BLUE if h % 2 else C)
    w.part = "lamp"
    w.plate(L + UP * 318, UP, F, (30, 30, 30), A)
    w.plate(L + UP * 343, UP, F, (44, 10, 44), C)
    for (a, sg) in ((0.75, 1), (3.6, 1)):
        v = W.unit(F * math.cos(a) + S * math.sin(a) - UP * 0.42 * sg)
        e1 = turned(v, UP)
        e2 = np.cross(v, e1)
        for i in range(9):                                        # just missed them
            r = 20 + 10 * i
            for j in range(6):
                g = math.tau * j / 6
                o = e1 * math.cos(g) + e2 * math.sin(g)
                w.part = "beam"
                w.plate(L + UP * 318 + v * (48 + 43 * i) + o * r, o, v, (5, 4, 34), A)


def raft(w):
    d = spot(0.12, RAFT)
    f = turned(d, spot(0.12, RAFT + 0.2) - d)
    s = np.cross(d, f)
    c = d * (R + 30)
    for m in (-1, 1):                                             # two long sleeves
        for i in range(8):
            g = (i - 3.5) / 3.5
            w.part = "raft"
            w.plate(c + f * g * 98 + s * m * (54 - 13 * g * g), d, W.unit(f - s * m * 0.25 * g), (35, 31, 28), C if i % 2 else W.BLUE)
    for i in range(6):
        w.part = "raft"
        w.plate(c + f * (i - 2.5) * 34 - d * 6, d, s, (31, 12, 72), B if i % 2 else C)
    for k in range(3):
        p = c + f * (k - 1) * 58 + d * 2
        m = 1 if k % 2 else -1
        w.part = "man"
        w.plate(p + d * 30, f, d, (30, 20, 42), (A, C, A)[k])
        w.plate(p + d * 62, f, d, (18, 18, 19), W.BLUE)
        w.plate(p + d * 75 - f * 2, d, f, (20, 8, 20), B)
        w.plate(p + d * 12 + f * 19, d, f, (26, 14, 34), (A, C, A)[k])
        for h in (0, 1):
            w.plate(p + d * (44 - 9 * h) + s * m * (21 + 9 * h) + f * 14 * h, W.unit(d + f * 0.3), W.unit(s * m + f * 0.7 - d * 0.4), (9, 9, 30), (A, C, A)[k])
        w.part = "paddle"
        for h in range(3):
            w.plate(p + d * (58 - 32 * h) + s * m * (30 + 16 * h) + f * 17, f, W.unit(d - s * m * 0.5), (7, 7, 34), W.BLUE)
        w.plate(p - d * 38 + s * m * 78 + f * 17, f, W.unit(d - s * m * 0.5), (22, 5, 34), C)


def bridge(w):
    """and that is the way out. It is a long way off"""
    c = -UP
    for m in (-1, 1):
        d = W.unit(c + F * m * 0.42)
        f = turned(d, F)
        for e in (-1, 1):
            for h in range(8):
                w.part = "pier"
                w.plate(d * (R + 26 + 48 * h) + S * e * 38, f, d, (28 - 1.6 * h, 28 - 1.6 * h, 46), C)
        for h in range(4):
            w.plate(d * (R + 98 + 96 * h), f, S, (20, 16, 52), C)
    n = 34
    for i in range(n):
        x = (i + 0.5) / n * 2 - 1
        d = W.unit(c + F * x * 0.95)
        f = turned(d, F)
        w.part = "deck"
        w.plate(d * (R + 118), d, f, (62, 12, 1.52 * (R + 118) / n * 1.0), W.BLUE if i % 2 else C)
        q = abs(x) * 0.95 / 0.42
        z = 390 * (0.36 + 0.64 * min(q, 1) ** 2) if q <= 1 else 390 - 262 * min((q - 1) / 1.1, 1)
        for e in (-1, 1):
            w.part = "cable"
            w.plate(d * (R + z) + S * e * 36, S, f, (8, 8, 26), C)
            if i % 2 and z > 190:
                w.plate(d * (R + (z + 124) / 2) + S * e * 36, S, d, (4, 4, z - 138), W.BLUE)


def bay(w):
    for i in range(34):                                           # the lights on the other side
        a = 1.05 + 1.05 * ((i * 0.618) % 1.0) + (math.pi if i % 2 else 0)
        d = spot(a, 1.85 + 0.34 * ((i * 0.37) % 1.0))
        if any(d @ q > math.cos(0.12) for q in SEEN):
            continue
        SEEN.append(d)
        f = turned(d, UP)
        s = np.cross(d, f)
        H = 2 + (i * 5) % 4
        for h in range(H):
            for m in (-1, 1):
                w.part = "city"
                w.plate(d * (R + 26 + 52 * h) + f * m * 22, f, d, (50, 8, 49), B)
                w.plate(d * (R + 26 + 52 * h) + s * m * 27, s, d, (34, 8, 49), B)
                w.part = "light"
                w.plate(d * (R + 26 + 52 * h) + f * 28 + s * m * 12, f, d, (12, 5, 20), A if (i + h + m) % 3 else C)

    def rise(d):
        return R - 8 + 7 * math.sin(9 * (d @ F) + 3 * (d @ S)) + 5 * math.sin(13 * (d @ S) - 4 * (d @ UP))

    def paint(d, i, h):
        return ("sea", (A, W.BLUE, B, W.BLUE)[h % 4] if (i + h) % 9 else A, d @ UP < 0.2 and (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 46, paint)


def sea(w):
    SEEN.clear()
    bay(w)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    cells(w)
    rock(w)
    prison(w)
    raft(w)
    bridge(w)
    sea(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="gulls")
    land.first(w, "dummy", "paddle", "man", "torch", "guard", "hole", "bars", "blanket", "bunk", "lamp", "window", "light", "raft", "cable", "wall", "ceiling", "pier", "deck", "tower", "house", "roof", "beam", "yard", "rock", "city", "sea", "core")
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
    "whole": look(F * 860 + S * 420 + UP * 780, UP * 520 + F * 160, 104, UP),
    "cell": look(UP * (TOP + 88) + F * 175 + S * 6, UP * (TOP + 40) + F * 6, 104, UP),
    "raft": look(spot(0.02, RAFT + 0.42) * 640, spot(0.12, RAFT - 0.1) * 520, 104, spot(0.05, RAFT + 0.2)),
    "back": look(spot(0.22, RAFT + 0.20) * 565, UP * (TOP + 60), 104, spot(0.15, RAFT)),
    "light": look(UP * (TOP + 400) - S * 60 - F * 220, UP * (TOP + 230) - S * 150 + F * 200, 104, UP),
    "far": look(-UP * 760 + S * 760 + F * 240, -UP * 620, 104, -UP),
}
PARTS = {"nucleus": "Knot", "membrane": "Shoal", "cytoplasm": ("Bailing", "clumps"), "sky": "Onlyresting"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "MossCampion", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wolf", "Charge", 2), ("Bison", "Mass", 2), ("LaceBug", "Space", 4), ("Argusianus", "Time", 4), ("Kestrel", "Charge", 2))]
HIVES = []
