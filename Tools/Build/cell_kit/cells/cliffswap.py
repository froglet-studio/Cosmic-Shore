"""A village cut into a cliff on both sides of a canyon, with ropes over the gap for sending things across in a basket.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "cliffswap"
SEED = 4057
NAME = "Could You Send Back the Dish"
DESCRIPTION = "One side has the well and the other side has the oven."
ORIGIN = {
    "maker": "a river, and a very long time",
    "today": "ladders on one side, ladders on the other",
    "needs": "a rope",
}
G0 = 456.0
H = W.frame([0.22, 0.93, 0.29], [0.92, -0.12, -0.38])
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


UP = Y                                                            # the canyon goes right round, and the two sides look at each other along UP
S1, S2 = X, Z
LOW, TOP = 474.0, 850.0


def out(b):
    return S1 * math.cos(b) + S2 * math.sin(b)


def gap(b, r):
    """Half of how far it is to next door."""
    return 128 + 34 * (r - LOW) / (TOP - LOW) + 17 * math.sin(3 * b + 0.8) + 9 * math.sin(7 * b + r * 0.013)


LEDGES = (LOW + 62, LOW + 172, LOW + 282)


def on(m, b, r, off=0.0):
    return out(b) * r + UP * m * (gap(b, r) - off)


def walls(w):
    n, rows = 40, 7
    for m in (-1, 1):
        for i in range(n):
            for j in range(rows):
                r = LOW - 6 + (TOP - LOW + 6) * (j + 0.5) / rows
                b = math.tau * (i + 0.5 * (j % 2)) / n
                w.part = "wall"
                w.plate(on(m, b, r, -13 + 5 * math.sin(3 * i + 2 * j)), W.unit(UP * m), out(b + math.pi / 2), ((TOP - LOW) / rows * 0.94, 20, math.tau * r / n * 0.95), (C, W.BLUE, W.BLUE)[(i + 2 * j) % 3] if m > 0 else (B, W.BLUE, W.BLUE)[(i + 2 * j) % 3])
        for i in range(44):                                       # the top, and the long way down the back
            b = math.tau * i / 44
            for j in range(5):
                a, c = j / 5, (j + 1) / 5
                P = lambda q: out(b) * (TOP + 16 - 500 * q ** 1.25) + UP * m * (212 + 330 * q ** 0.75)
                p, q = P(a), P(c)
                v = W.unit(q - p)
                k = np.linalg.norm((p + q) / 2 - UP * ((p + q) / 2 @ UP))
                nn = np.cross(v, out(b + math.pi / 2))
                w.part = "back"
                if (i % 2 and j > 2) or k < 330 and i % 2:
                    continue
                wide = math.tau * k / (22 if j > 2 else 44)
                w.plate((p + q) / 2, W.unit(nn if nn @ out(b) > 0 or nn @ UP * m > 0 else -nn), v, (wide * 0.93, 13, np.linalg.norm(q - p) * 0.95), (C if m > 0 else B) if j < 2 or (i // 2 + j) % 3 == 0 else W.BLUE)
                if j == 1 and i % 4 == 0:
                    w.sow((p + q) / 2 + W.unit(out(b) + UP * m) * 9, W.unit(out(b) + UP * m), W.BED)


def river(w):
    for i in range(72):
        b = math.tau * i / 72
        for j in (-2, -1, 0, 1, 2):
            w.part = "river"
            w.plate(out(b) * (LOW - 14 + 4 * math.sin(3 * i + j)) + UP * j * 44, out(b), out(b + math.pi / 2), (41, 9, math.tau * LOW / 72 * 0.95), A if (i + j) % 3 else W.BLUE)


def homes(w):
    for m in (-1, 1):
        for l, r in enumerate(LEDGES):
            n = 26 + 4 * l
            for i in range(n):
                b = math.tau * (i + 0.5 * (l % 2)) / n
                if (i * 5 + l * 3 + (m > 0)) % 7 == 0:            # nobody has done that one yet
                    continue
                v = out(b + math.pi / 2)
                w.part = "ledge"
                w.plate(on(m, b, r - 6, 20), out(b), v, (40, 11, math.tau * r / n * 0.96), W.BLUE)
                w.part = "door"
                hue = A if (i + l) % 3 else W.BLUE
                w.plate(on(m, b, r + 24, 7), UP, out(b), (25, 7, 44), hue)
                w.plate(on(m, b, r + 54, 8), UP, v, (9, 12, 40), B if m > 0 else C)
                for x in (-1, 1):
                    w.part = "window"
                    w.plate(on(m, b + x * 34 / r, r + 38, 5), UP, v, (15, 6, 15), hue)
            for i in range(9):                                    # up to the next lot
                b = math.tau * (i + 0.31 * l + (0.5 if m > 0 else 0)) / 9
                v = out(b + math.pi / 2)
                w.part = "ladder"
                for x in (-1, 1):
                    w.plate(on(m, b, r + 54, 40 - 8) + v * x * 11, UP, W.unit(out(b)), (5, 5, 122), B if m > 0 else C)
                for k in range(5):
                    w.plate(on(m, b, r + 12 + 22 * k, 32), out(b), v, (5, 5, 17), A)


def swaps(w):
    """Send back the dish."""
    for i in range(22):
        b = math.tau * (i + 0.2) / 22
        r = LEDGES[i % 3] + 74
        p, q = on(1, b, r, 6), on(-1, b + 0.05 * math.sin(i), r - 8, 6)
        rope = lambda t: p + (q - p) * t - out(b) * 26 * 4 * t * (1 - t)
        for j in range(5):
            a, c = rope(j / 5), rope((j + 1) / 5)
            w.part = "rope"
            w.plate((a + c) / 2, out(b), W.unit(c - a), (5, 5, np.linalg.norm(c - a) * 0.96), W.BLUE)
        t = 0.24 + 0.52 * ((i * 0.618034) % 1.0)
        c = rope(t) - out(b) * 27
        v = out(b + math.pi / 2)
        hue = (C, B, A)[i % 3]
        w.part = "basket"
        for x in (-1, 1):
            w.plate(c + v * x * 15, v, UP, (20, 5, 30), hue)
            w.plate(c + UP * x * 15, UP, v, (20, 5, 24), hue)
        w.plate(c - out(b) * 11, out(b), v, (27, 5, 27), hue)
        w.plate(c + out(b) * 3, W.unit(out(b) + v * 0.3), UP, (17, 13, 17), A if hue != A else C)
        for m, z in ((1, p), (-1, q)):                            # one to send it, and one to say what is this
            w.part = "person"
            person(w, on(m, b + 0.045, LEDGES[i % 3] + 1, 27), out(b), W.unit(-UP * m), (A, B)[m > 0], (B, C)[m > 0], (2.6, 1.3) if m > 0 else (2.7, 2.7), 0.8)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    swaps(w)
    homes(w)
    river(w)
    walls(w)
    core(w)
    land.first(w, "person", "basket", "rope", "door", "window", "ladder", "ledge", "river", "wall", "back", "core")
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
    "whole": look(out(0.4) * 1060 + UP * 420, out(0.4) * 200, 104, UP),
    "along": look(out(0.0) * 660 + UP * 10, out(0.75) * 700, 104, out(0.3)),
    "across": look(on(-1, 1.62, LEDGES[1] + 40, 60), on(1, 1.98, LEDGES[1] + 30, 0), 104, out(1.7)),
    "down": look(out(2.6) * 960 + UP * 20, out(2.95) * 520 + UP * 10, 104, out(3.6)),
    "low": look(out(4.1) * 520 + UP * 20, out(4.6) * 660 - UP * 30, 104, out(4.3)),
    "far": look(out(3.6) * 960 - UP * 600, UP * 0, 104, UP),
}
PARTS = {"nucleus": "Peaks", "membrane": "Strata", "cytoplasm": ("Offthecliff", "even"), "sky": "Lookout"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Boojum", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("DesertLocust", "Mass", 4), ("Vinegaroon", "Space", 4), ("Symphysodon", "Time", 4), ("Myrmecocystus", "Charge", 4), ("Deathstalker", "Charge", 4))]
HIVES = []
