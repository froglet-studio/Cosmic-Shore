"""A vineyard on a black volcano, with every vine at the bottom of its own round pit behind a little half moon wall.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "oneeach"
SEED = 4047
NAME = "They Have Each Got Their Own Hole"
DESCRIPTION = "Nothing ought to grow here, because it is all ash and the wind never stops. So somebody dug a hole, and put one vine in it, and built a small wall to keep the wind off. Then they did it again. They have done it ten thousand times, and it is delicious."
ORIGIN = {
    "maker": "a hill that went off, three hundred years ago, for six years",
    "today": "ash, and a stubborn person",
    "needs": "a camel",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.28], [0.72, 0.20, 0.66])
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
R = 545.0
DEEP = 74.0
WIND = W.unit(S1 * 0.8 + S2 * 0.6)


def cone(t):
    """That is the hill. It is only asleep."""
    if t > 0.62:
        return 0.0
    return 330 * (1 - t / 0.62) ** 1.25 if t > 0.17 else 330 * (1 - 0.17 / 0.62) ** 1.25 - 900 * (0.17 - t)


N = 150
PITS = []
for _k in range(N):
    _z = 0.80 - 1.77 * (_k + 0.5) / N
    _b = 2.399963 * _k
    PITS.append(UP * _z + (S1 * math.cos(_b) + S2 * math.sin(_b)) * math.sqrt(1 - _z * _z))
WIDE = 0.104


def pits(w):
    for k, d in enumerate(PITS):
        f = turned(d, WIND - d * 0.01)
        s = np.cross(d, f)
        for n, ro, ri in ((10, 54, 36), (6, 33, 15)):
            for j in range(n):
                b = math.tau * (j + 0.5) / n
                o = f * math.cos(b) + s * math.sin(b)
                p, q = d * (R - DEEP * (54 - ro) / 39) + o * ro, d * (R - DEEP * (54 - ri) / 39) + o * ri
                v = W.unit(q - p)
                w.part = "pit"
                w.plate((p + q) / 2, W.unit(np.cross(v, np.cross(d, o))) * -1, v, (math.tau * ri / n * 0.92, 6, np.linalg.norm(q - p) * 0.93), W.BLUE if j % 2 else B)
        w.sow(d * (R - DEEP + 6), d, W.BED) if k % 2 else None
        for h in range(2):                                        # on the side that the wind comes from
            for j in range(7 - h):
                b = -1.25 + 2.5 * (j + 0.5 + 0.5 * h) / 7
                o = f * math.cos(b) + s * math.sin(b)
                w.part = "wall"
                w.plate(d * (R + 8 + 17 * h) + o * 64, o, np.cross(d, o), (15, 17, 20.5), A if (j + h + k) % 6 == 0 else W.BLUE)
        w.part = "vine"
        w.plate(d * (R - DEEP + 20), f, W.unit(d + s * 0.4 * math.sin(k)), (9, 9, 42), B)
        for j in range(8):
            b = 2.399963 * j + k
            r = 7 + 7.5 * math.sqrt(j)
            o = f * math.cos(b) + s * math.sin(b)
            w.part = "vine"
            w.plate(d * (R - DEEP + 50 - 1.1 * r + 6 * (j % 2)) + o * r * 1.15, W.unit(d + o * 0.7), W.unit(np.cross(d, o) + d * 0.2), (19, 5, 21), A)
        for j in range(3):
            b = math.tau * j / 3 + 0.5 * k
            o = f * math.cos(b) + s * math.sin(b)
            w.part = "grape"
            w.plate(d * (R - DEEP + 28) + o * 17, o, d, (12, 12, 19), C)


def ash(w):
    n = 900
    P = np.array(PITS)
    for k in range(n):
        z = 1 - 2 * (k + 0.5) / n
        b = 2.399963 * k
        d = UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)
        t = math.acos(max(-1.0, min(1.0, z)))
        if t < 0.60 or np.min(np.linalg.norm(P - d, axis=1)) < 0.122:
            continue
        w.part = "ash"
        w.plate(d * (R - 3), d, turned(d, WIND), (43, 8, 60), B if k % 5 else W.BLUE)
    core = 260                                                    # it is black all the way down
    for k in range(core):
        z = 1 - 2 * (k + 0.5) / core
        b = 2.399963 * k
        d = UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)
        w.part = "under"
        w.plate(d * 448, d, turned(d, WIND), (84, 9, 88), W.BLUE if k % 3 else A)


def volcano(w):
    ts = [0.62 - 0.45 * i / 9 for i in range(10)] + [0.12, 0.07]
    for i, (t0, t1) in enumerate(zip(ts, ts[1:])):
        r0, r1 = R + cone(t0), R + cone(t1)
        n = max(8, round(math.tau * (r0 + r1) / 2 * math.sin((t0 + t1) / 2) / 66))
        for j in range(n):
            b = math.tau * (j + 0.5 * (i % 2)) / n
            o = S1 * math.cos(b) + S2 * math.sin(b)
            p = (UP * math.cos(t0) + o * math.sin(t0)) * r0
            q = (UP * math.cos(t1) + o * math.sin(t1)) * r1
            v = W.unit(q - p)
            s = np.cross(UP, o)
            nn = np.cross(s, v)
            nn = nn if nn @ UP > 0 else -nn
            inside = i >= 9
            run = (j * 7 // n) in (1, 4) and i > 1                # it did this last time
            w.part = "crater" if inside else "cone"
            w.plate((p + q) / 2, W.unit(nn), v, (math.tau * np.linalg.norm((p + q) / 2 - UP * ((p + q) / 2 @ UP)) / n * 0.95, 12, np.linalg.norm(q - p) * 0.96), C if inside or run else B if i % 3 else W.BLUE)
    for k in range(16):
        t = k / 16
        b = 2.399963 * k
        o = S1 * math.cos(b) + S2 * math.sin(b)
        w.part = "puff"
        w.plate(UP * (R + 215 + 330 * t) + o * (16 + 40 * t) - WIND * -170 * t * t, W.unit(o + UP * 0.4), W.unit(UP + o * 0.6), (32 + 28 * t, 9, 46), A if k % 3 == 0 else W.BLUE)


def camel(w, d, f, hue):
    f = turned(d, f)
    s = np.cross(d, f)
    c = d * R
    K = 1.25
    w.part = "camel"
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(c + (f * x * 24 + s * y * 10 + d * 20) * K, f, d, (8 * K, 8 * K, 44 * K), C)
    w.plate(c + d * 54 * K, d, f, (26 * K, 26 * K, 66 * K), C)
    for h in range(2):
        w.plate(c + d * (72 + 13 * h) * K, d, f, ((22 - 7 * h) * K, 12 * K, (32 - 13 * h) * K), C)
    for j in range(3):
        w.plate(c + (f * (40 + 6 * j) + d * (58 + 18 * j)) * K, s, W.unit(d + f * 0.35), (12 * K, 12 * K, 18 * K), C)
    w.plate(c + (f * 66 + d * 110) * K, d, f, (15 * K, 14 * K, 28 * K), C)
    for y in (-1, 1):                                             # a basket on each side
        w.plate(c + (s * y * 25 + d * 56) * K, s, f, (30 * K, 17 * K, 38 * K), hue)


def people(w):
    P = np.array(PITS)
    k = 0
    for i in range(400):
        z = 0.72 - 1.6 * (i + 0.5) / 400
        b = 2.399963 * i + 1.0
        d = UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)
        if np.min(np.linalg.norm(P - d, axis=1)) < 0.150:
            continue
        k += 1
        if k % 9 == 1:
            camel(w, d, S1 * math.sin(i) + S2, A)
        elif k % 9 == 5:
            w.part = "picker"
            person(w, d * (R + 2), d, turned(d, S1 + UP * math.sin(i)), (A, C)[k % 2], (C, W.BLUE)[k % 2], (2.3, 1.2), 0.95)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    people(w)
    pits(w)
    volcano(w)
    ash(w)
    core(w)
    air.fill(w, "barrel", "fence", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, 26, 6, second="cactus")
    land.first(w, "picker", "camel", "grape", "vine", "wall", "crater", "cone", "puff", "pit", "ash", "under", "core")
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
    "whole": look(S1 * 660 + UP * 860 + S2 * 560, UP * 120, 104, UP),
    "pits": look(PITS[70] * 760 + UP * 40, PITS[70 + 21] * 560, 104, PITS[70]),
    "low": look(PITS[60] * 610, PITS[60 + 34] * 560, 104, PITS[64]),
    "crater": look(UP * 1080 + S1 * 210 - S2 * 60, UP * 760, 104, S2),
    "one": look(PITS[88] * 700 + W.unit(np.cross(UP, PITS[88])) * 80, PITS[88] * 480, 104, UP),
    "far": look(-S1 * 780 + UP * 480 - S2 * 700, UP * 100, 104, UP),
}
PARTS = {"nucleus": "Peaks", "membrane": "Grapes", "cytoplasm": ("Bullseye", "layers"), "sky": "Notyetthought"}
FLORA = [
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Birch", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tipula", "Time", 4), ("Merops", "Mass", 4), ("Spoonwing", "Space", 4), ("Owlfly", "Charge", 4), ("Draco", "Mass", 4))]
HIVES = []
