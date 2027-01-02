"""An enormous waterfall that somebody has turned off, with people walking about on the edge of it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "turneditoff"
SEED = 4168
NAME = "They Have Turned It Off for the Summer"
DESCRIPTION = "They wanted to have a look at the rocks. So they built a wall across the river with a thousand lorries, and sent the water round by the other way, and it stopped. It went very quiet. Nobody who lived there could get to sleep. There was the cliff, all dry, with nothing on it, and at the top a lot of coins. People came from all over to look at a waterfall that was not there. Go down where the water used to go. In November they are going to turn it on again."
ORIGIN = {
    "maker": "a very large river, until June",
    "today": "a thousand lorries, a wall, and a great deal of quiet",
    "needs": "November",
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
DROP = 296.0


def edge(b):
    """where the edge is. It goes back a bit every year"""
    return 0.13 + 0.105 * math.sin(3 * (b - LEAD) + 1.55) + 0.035 * math.sin(7 * b)


def ang(e):
    return math.atan2(e @ S2, e @ S1) if False else math.atan2(e @ W.unit(np.cross(UP, at(0.0))), e @ at(0.0))


def wet(b):
    """there is another one, round the corner. They have left that one on"""
    q = (b - LEAD + math.pi) % math.tau - math.pi
    return q > 1.75 or q < -2.35


def cliff(w):
    n = 74
    for i in range(n):
        b = math.tau * (i + 0.5) / n
        y0, y1 = edge(b - math.pi / n), edge(b + math.pi / n)
        for h in range(7):
            z = R + 14 + 43.5 * h
            jag = 0.012 * math.sin(5 * i + 2 * h) + 0.010 * math.sin(11 * i) - 0.012 * (6 - h) * 0.55
            p0, p1 = at(b - math.pi / n, y0 + jag) * z, at(b + math.pi / n, y1 + jag) * z
            d = W.unit(p0 + p1)
            v = W.unit(p1 - p0)
            o = W.unit(np.cross(v, d))
            o = o if o @ UP < 0 else -o
            w.part = "cliff"
            w.plate((p0 + p1) / 2, o, W.unit(np.cross(o, v)), (np.linalg.norm(p1 - p0) * 0.94, 14, 42), (C, B, C, W.BLUE, C, B, C)[h] if (i * 3 + h) % 7 else W.BLUE)
            if wet(b):
                w.part = "water"
                w.plate((p0 + p1) / 2 + o * 21, o, W.unit(np.cross(o, v)), (np.linalg.norm(p1 - p0) * 0.8, 9, 42), A if (i + h) % 4 else W.BLUE)
        if wet(b):
            for j in range(3):
                q = at(b + 0.02 * j, edge(b) - 0.10 - 0.05 * j)
                w.part = "spray"
                w.plate(q * (R + 17 + 13 * ((i + j) % 3)), W.unit(q - UP * 0.7), W.unit(np.cross(q, UP)), (32, 11, 30), W.BLUE if (i + j) % 2 else A)


def fallen(w):
    """nobody had ever seen those"""
    for k in range(74):
        q = -1.95 + 3.55 * ((k * 0.618) % 1.0)
        b = LEAD + q
        y = edge(b) - 0.085 - 0.19 * ((k * 0.367) % 1.0) ** 1.4
        d = at(b, y)
        r = 17 + 19 * ((k * 0.781) % 1.0)
        a = W.unit(np.array([math.sin(3 * k), math.cos(5 * k), math.sin(7 * k + 1)]))
        e = turned(a, d)
        w.part = "boulder"
        w.plate(d * (R + r * 0.7), a, e, (r * 1.5, r * 1.3, r * 1.6), C if k % 3 else W.BLUE)
    for k in range(17):                                           # you can walk about on it. It is a bit slippery
        b = LEAD - 1.65 + 0.20 * k
        d = at(b, edge(b) + 0.045 + 0.03 * math.sin(3 * k))
        w.part = "people"
        person(w, d * (R + DROP + 8), d, turned(d, -UP if k % 3 else at(b + 0.1) - at(b)), (A, W.BLUE, B, A)[k % 4], (C, B, W.BLUE)[k % 3], ((0.6, 2.6), (1.4, 0.6), (0.6, 0.6))[k % 3], 0.76)
    for k in range(5):                                            # and down here, in a hard hat, with a bucket of cement
        b = LEAD - 0.9 + 0.42 * k
        d = at(b, edge(b) - 0.16)
        w.part = "people"
        person(w, d * (R + 5), d, turned(d, UP), W.BLUE, A, (2.3, 1.4), 0.86)
        w.part = "rope"
        for h in range(6):
            q = at(b + 0.04, edge(b) - 0.055 - 0.006 * (6 - h))
            w.plate(q * (R + 32 + 46 * h), W.unit(np.cross(q, UP)), q, (5, 5, 44), W.BLUE)
    for k in range(34):                                           # they have come to look at it not being there
        b = LEAD - 1.45 + 0.088 * k
        d = at(b, edge(LEAD) - 0.50 + 0.03 * math.sin(2 * k))
        w.part = "rail"
        w.plate(d * (R + 26), turned(d, UP), W.unit(np.cross(UP, d)), (6, 5, 40), W.BLUE)
        if k % 3 == 2:
            continue
        e = W.unit(d - UP * 0.07)
        w.part = "people"
        col = (A, C, B, W.BLUE)[(k * 3) % 4]
        t = turned(e, UP)
        w.plate(e * (R + 28), t, e, (25, 17, 46), col)
        w.plate(e * (R + 60), t, e, (16, 16, 16), W.BLUE if col is not W.BLUE else C)


def dam(w):
    """a thousand lorries"""
    n = 46
    for i in range(n):
        b = LEAD - 1.95 + 3.6 * (i + 0.5) / n
        for h in range(3):
            for m in ((-1, 0, 1) if h == 0 else (-0.5, 0.5) if h == 1 else (0,)):
                d = at(b + 0.02 * (h % 2), 0.66 + 0.055 * m)
                a = W.unit(d + 0.3 * np.array([math.sin(5 * i + m), math.cos(3 * i + h), math.sin(2 * i)]))
                w.part = "dam"
                w.plate(d * (R + DROP + 13 + 24 * h), a, turned(a, UP), (32, 25, 34), W.BLUE if (i + h) % 3 else B)
        if i % 9 == 4:
            d = at(b, 0.56)
            f = turned(d, at(b + 0.1) - at(b))
            s = np.cross(d, f)
            c = d * (R + DROP + 6)
            w.part = "lorry"
            w.plate(c + d * 34 - f * 14, W.unit(d - f * 0.3), W.unit(f + d * 0.3), (38, 32, 62), C)
            w.plate(c + d * 28 + f * 38, d, f, (36, 40, 25), A)
            for m in (-1, 1):
                for x in (-32, 34):
                    w.plate(c + d * 10 + f * x + s * m * 17, s, f, (19, 9, 19), B)


def ground_rise(e):
    q, b = lat(e), ang(e)
    return R - 6 + (DROP if q > edge(b) + 0.03 else 0)


def rocks(w):
    HERE.clear()
    for k in range(260):                                          # firs, where the ground is
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        if lat(e) > -0.52 or any(e @ v > math.cos(0.24) for v in HERE):
            continue
        HERE.append(e)
        n = len(HERE)
        f = turned(e, UP)
        s = np.cross(e, f)
        c = e * (R + 1)
        for h in range(4):
            r = 40 - 9 * h
            for j in range(5):
                g = math.tau * (j + 0.5 * h) / 5
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "fir"
                w.plate(c + e * (44 + 31 * h) + o * r * 0.85, W.unit(o + e * 0.6), W.unit(e - o * 0.6), (r * 1.12, 6, 37), B if n % 3 else A)
        w.plate(c + e * 15, f, e, (14, 14, 28), W.BLUE)

    def paint(e, i, h):
        q, b = lat(e), ang(e)
        if q > edge(b) + 0.03:
            if q > 0.73 or wet(b) and q < 0.75:
                return ("river", A if (i + 2 * h) % 4 else W.BLUE, q > 1.0 and (i + 2 * h) % 3 == 0, 0)
            return ("bed", (C, W.BLUE, C, B)[(i // 2 + h) % 4], False, 0)
        if q > -0.30:
            return ("pool", (A if wet(b) else B) if (i + h) % 3 else W.BLUE, False, 0)
        return ("grass", (W.BLUE, B, W.BLUE, C)[(i // 2 + h) % 4], q < -0.6 and (i + 2 * h) % 2 == 0, 0)
    ground(w, ground_rise, 46, paint)


HERE = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    fallen(w)
    dam(w)
    cliff(w)
    rocks(w)
    core(w)
    air.fill(w, "ladder", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "rope", "rail", "lorry", "boulder", "spray", "water", "dam", "cliff", "fir", "river", "bed", "pool", "grass", "core")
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
    "whole": look(at(LEAD - 0.35, -0.72, 1130), at(LEAD, 0.05, 610), 104, at(LEAD)),
    "bottom": look(at(LEAD - 0.62, -0.30, 580), at(LEAD, 0.12, 640), 104, at(LEAD - 0.3)),
    "face": look(at(LEAD + 0.85, -0.16, 640), at(LEAD + 0.25, 0.06, 630), 104, at(LEAD + 0.5)),
    "edge": look(at(LEAD - 0.62, 0.30, R + DROP + 118), at(LEAD, 0.20, R + DROP + 10), 104, at(LEAD - 0.3, 0.2)),
    "other": look(at(LEAD + 1.72, -0.34, 620), at(LEAD + 2.35, 0.1, 620), 104, at(LEAD + 2.0)),
    "far": look(at(LEAD + 2.6, -0.80, 1150), at(LEAD + 1.8, 0.0, 600), 104, at(LEAD + 2.1)),
}
PARTS = {"nucleus": "Basalt", "membrane": "Cataract", "cytoplasm": ("Backflip", "clumps"), "sky": "Fjord"}
FLORA = [
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Axolotl", "Time", 3), ("Heron", "Mass", 4), ("Crocodile", "Mass", 1), ("Egret", "Charge", 4), ("Caddis", "Space", 4))]
HIVES = []
