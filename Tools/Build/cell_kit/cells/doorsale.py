"""A field full of old doors for sale, all standing up in their frames, and a line of them going off into the air.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "doorsale"
SEED = 4014
NAME = "None of Them Go Anywhere"
DESCRIPTION = "He sells doors. They stand in rows in a field, each in its own frame, and you can go through all of them. He says that none of them go anywhere. There is one at the end of the line that he keeps shut."
ORIGIN = {
    "maker": "a hundred houses that have been pulled down",
    "today": "somebody who kept the doors",
    "needs": "a key",
}
G0 = 456.0
H = W.frame([0.34, 0.88, 0.32], [0.80, -0.36, 0.48])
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


def drum(w, part, p, q, r0, r1, m, hue, other=None):
    """A round thing from p to q, of plates."""
    v = W.unit(q - p)
    e, g = W.tangent_pair(v)
    size = np.linalg.norm(q - p)
    w.part = part
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        o = e * math.cos(b) + g * math.sin(b)
        t = W.unit(v * size + o * (r1 - r0))
        s = np.cross(v, o)
        w.plate((p + q) / 2 + o * (r0 + r1) / 2, W.unit(np.cross(s, t)) * (1 if np.cross(s, t) @ o > 0 else -1), t, (math.tau * (r0 + r1) / 2 / m * 0.93, 6, math.hypot(size, r1 - r0) * 0.96), hue if other is None or i % 2 else other)


def flat(d, f):
    return W.unit(f - d * (f @ d))


UP = Y
S1, S2 = X, Z


def spot(a, lat):
    return W.unit((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))


def rise(d):
    return 468 + 6 * math.sin(5 * (d @ S1) + 1) * math.sin(4 * (d @ S2))


def field(w):
    def paint(d, i, h):
        return ("grass", (W.BLUE, A, W.BLUE, B)[h % 4], (i * 2 + h) % 4 == 0, 0)
    ground(w, rise, 34, paint)


def door(w, c, u, f, K, hue, kind, ajar):
    """c is the middle of the step. f is the way out."""
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.part = "frame"
    for z in (-1, 1):
        w.plate(P(z * 43, 0, 70), f, u, (11 * K, 15 * K, 138 * K), W.BLUE)
    w.plate(P(0, 0, 144), f, s, (13 * K, 17 * K, 102 * K), W.BLUE)
    w.plate(P(0, 0, -1), u, s, (22 * K, 7 * K, 84 * K), W.BLUE)
    if kind == 3:                                                 # with a little window like a fan over the top of it
        for j in range(5):
            b = math.pi * (j + 0.5) / 5
            o = s * math.cos(b) + u * math.sin(b)
            w.plate(P(0, 0, 151) + o * 32 * K, f, o, (17 * K, 6 * K, 30 * K), A if j % 2 else hue)
    hinge = P(-37, 0, 0)
    v = W.unit(s * math.cos(ajar) + f * math.sin(ajar))           # across the door
    n = np.cross(v, u)
    D = lambda x, z, y=0.0: hinge + (v * x + u * z + n * y) * K
    w.part = "door"
    if kind == 0:                                                 # planks
        for j in range(4):
            w.plate(D(9 + 18 * j, 69), n, u, (17 * K, 7 * K, 130 * K), hue)
        w.part = "panel"
        for z in (30, 104):
            w.plate(D(36, z, 6), n, v, (11 * K, 5 * K, 66 * K), W.BLUE)
    else:
        w.plate(D(6, 69), n, u, (11 * K, 8 * K, 130 * K), hue)
        w.plate(D(66, 69), n, u, (11 * K, 8 * K, 130 * K), hue)
        for z, t in ((10, 14), (62, 10), (128, 12)):
            w.plate(D(36, z), n, v, (t * K, 8 * K, 47 * K), hue)
        w.part = "panel"
        w.plate(D(36, 37), n, u, (44 * K, 5 * K, 36 * K), W.BLUE if kind != 2 else hue)
        for z in (-1, 1):
            w.plate(D(36 + z * 12, 95), n, u, (19 * K, 5 * K, 48 * K), A if kind == 1 else W.BLUE)
    w.part = "knob"
    w.plate(D(62, 66, 9), n, u, (9 * K, 9 * K, 9 * K), A if hue != A else C)
    if kind in (1, 2):
        w.plate(D(36, 62, 7), n, v, (6 * K, 5 * K, 24 * K), A if hue != A else C)


def rows(w):
    k = 0
    for h, lat in enumerate((1.02, 0.60, 0.17, -0.27, -0.70, -1.12)):
        n = round(math.tau * 470 * math.cos(lat) / 158)
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = spot(a, lat)
            k += 1
            if d @ HUT > math.cos(0.42) or d @ GATE > math.cos(0.30):
                continue
            f = turned(d, UP * (-1) ** h if abs(lat) < 1.1 else S1)
            door(w, d * (rise(d) + 11), d, f, 0.98 + 0.16 * math.sin(3 * k), (B, C, A, C, B)[(k * 2 + h) % 5], k % 4, (0.0, 0.35, 0.0, 1.0, 0.15, 1.5)[(k * 5) % 6])


HUT = spot(0.5, 0.60)
GATE = spot(3.6, 0.10)


def line(t):
    """Where the doors go. They go round, and up, and that is all he will say."""
    a = 3.6 + 4.6 * t
    lat = 0.10 + 0.55 * math.sin(2.6 * t)
    return spot(a, lat) * (478 + 470 * t ** 0.62)


def away(w):
    n = 23
    for i in range(n):
        t = i / (n - 1)
        c = line(t)
        v = W.unit(line(min(1.0, t + 0.004)) - line(max(0.0, t - 0.004)))
        u = W.unit(c)
        if i == 0:
            v = turned(u, v)
        u = W.unit(u - v * (u @ v))
        last = i == n - 1
        door(w, c - u * (0 if i == 0 else 84), u, v if not last else v, 1.42, (C, B, A)[i % 3] if not last else C, (3, 1, 2, 0)[i % 4], 0.0 if last else 1.72)
        if last:                                                  # there is a light on behind it
            s = np.cross(u, v)
            for j in range(10):
                b = math.tau * j / 10
                o = s * math.cos(b) + u * math.sin(b)
                w.part = "light"
                w.plate(c + u * 14 + v * 26 + o * (150 + 24 * (j % 2)), v, o, (9, 6, 78), A)


def hut(w):
    """He is in the chair. The chair is not for sale."""
    d = HUT
    f = turned(d, spot(0.5, 0.0) - d)
    s = np.cross(d, f)
    c = d * (rise(d) + 8) - f * 46
    w.part = "hut"
    for z in (-1, 1):
        for j in range(3):                                        # it is made of what you would expect
            w.plate(c + s * z * 58 + f * (j - 1) * 38 + d * 57, s, d, (35, 8, 106), (B, C, W.BLUE)[j])
            w.plate(c + f * z * 60 + s * (j - 1) * 37 + d * 57, f, d, (34, 8, 106), (C, W.BLUE, B)[j] if z < 0 or j != 1 else A)
        w.part = "roof"
        w.plate(c + s * z * 35 + d * 134, W.unit(d + s * z * 0.62), f, (82, 8, 148), B)
        w.part = "hut"
    e = W.unit(d * 470 + f * 66 + s * 78)
    g = turned(e, f)
    q = e * (rise(e) + 8)
    r = np.cross(e, g)
    w.part = "man"
    w.plate(q + e * 24, e, g, (36, 6, 34), A)
    w.plate(q + e * 50 - g * 17, g, e, (36, 6, 54), A)
    w.plate(q + e * 47, g, e, (31, 18, 38), C)
    w.plate(q + e * 77, g, e, (19, 19, 19), W.BLUE)
    w.plate(q + e * 92, e, g, (33, 7, 36), B)
    w.plate(q + e * 31 + g * 22, e, g, (26, 13, 30), W.BLUE)
    w.plate(q + e * 13 + g * 38, g, e, (24, 12, 28), W.BLUE)
    e = W.unit(d * 470 + f * 112 + s * 20)                        # knobs, by the bucket
    x, y = W.tangent_pair(e)
    q = e * (rise(e) + 8)
    drum(w, "bucket", q, q + e * 44, 24, 31, 8, W.BLUE)
    for j in range(12):
        b = 2.4 * j
        w.part = "knob"
        w.plate(q + e * (46 + 9 * (1 - j / 12)) + (x * math.cos(b) + y * math.sin(b)) * 7.4 * math.sqrt(j), e, x, (11, 11, 11), A if j % 3 else C)


def lying(w):
    """Those are the ones that have not been stood up yet."""
    for k in range(7):
        a = math.tau * k / 7 + 0.3
        d = spot(a, -1.40)
        f = turned(d, S1 * math.cos(k) + S2 * math.sin(k))
        for j in range(4):
            g = W.unit(f + np.cross(d, f) * 0.18 * math.sin(2.7 * j + k))
            w.part = "pile"
            w.plate(d * (478 + 10 * j), d, g, (64, 8, 118), (C, W.BLUE, B, A)[(j + k) % 4])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    hut(w)
    away(w)
    rows(w)
    lying(w)
    field(w)
    core(w)
    air.fill(w, "key", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="chair")
    land.first(w, "knob", "man", "panel", "door", "bucket", "frame", "light", "roof", "hut", "pile", "grass", "core")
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
    "whole": look(S1 * 760 + UP * 640 + S2 * 540, UP * 60, 106, UP),
    "line": look(line(0.0) + (line(0.0) - line(0.05)) * 1.9 + W.unit(line(0.0)) * 170, line(0.12), 104, W.unit(line(0.05))),
    "through": look(line(0.40) + W.unit(line(0.4)) * 6, line(0.50), 108, W.unit(line(0.42))),
    "hut": look(HUT * 640 + turned(HUT, spot(0.5, 0.0) - HUT) * 270 + spot(2.0, 0.0) * 70, HUT * 540, 100, HUT),
    "last": look(line(0.90) * 0.99, line(1.0), 98, W.unit(line(0.95))),
    "far": look(-S1 * 800 + UP * 520 - S2 * 560, UP * 40, 108, UP),
}
PARTS = {"nucleus": "Village", "membrane": "Scrapyard", "cytoplasm": ("Endgame", "clumps"), "sky": "Windmills"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wasp", "Space", 4), ("OrchidMantis", "Time", 4), ("LeafInsect", "Mass", 4), ("Ichneumon", "Charge", 4), ("Badger", "Mass", 4))]
HIVES = []
