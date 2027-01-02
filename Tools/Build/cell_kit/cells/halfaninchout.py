"""The two halves of a great steel arch leaning out over a harbour from both sides, with one gap left at the top.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "halfaninchout"
SEED = 4095
NAME = "They Are Half an Inch Out"
DESCRIPTION = "A steel arch bridge being built from both ends, with a creeper crane on each half and a man in the middle holding out his hand to another man."
ORIGIN = {
    "maker": "a harbour with a town on each side of it",
    "today": "two halves of a bridge that have not met yet",
    "needs": "one bolt, and a cold night to shrink it all a bit",
}
G0 = 456.0
H = W.frame([0.22, 0.93, 0.30], [0.89, 0.03, -0.46])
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


UP = Y                                                            # the arch goes over the top, along S1
S1, S2 = X, Z
R = 470.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


FOOT = 0.80
GAP = 0.030
N = 15


def low(u):
    """The bottom edge of it. u is -1 at one side of the harbour and 1 at the other."""
    a, b = at(-FOOT, 0, R + 34), at(FOOT, 0, R + 34)
    return a * (1 - u) / 2 + b * (1 + u) / 2 + UP * (1 - u * u) * 560


def deep(u):
    return 74 + 88 * abs(u) ** 2.4


def ring(u, m, top):
    p = low(u)
    q = W.unit(low(u + 0.01) - low(u - 0.01))
    o = W.unit(np.cross(S2, q))
    o = o if o @ UP > 0 else -o
    return p + S2 * m * 52 + o * (deep(u) if top else 0)


def bar(w, p, q, wide, team, face=None):
    v = q - p
    L = np.linalg.norm(v)
    n = max(1, round(L / 62))
    f = S2 if face is None else face
    for i in range(n):
        w.plate(p + v * (i + 0.5) / n, W.unit(np.cross(v, f)) if face is None else f, W.unit(v), (wide, wide, L / n * 0.95), team)


def arch(w):
    for e in (-1, 1):
        col = C if e < 0 else A
        U = [e * (1 - (1 - GAP) * i / N) for i in range(N + 1)]
        for i in range(N):
            for m in (-1, 1):
                w.part = "chord"
                bar(w, ring(U[i], m, 0), ring(U[i + 1], m, 0), 17, col)
                bar(w, ring(U[i], m, 1), ring(U[i + 1], m, 1), 17, col)
                w.part = "strut"
                bar(w, ring(U[i + 1], m, 0), ring(U[i + 1], m, 1), 10, W.BLUE)
                a, b = (0, 1) if i % 2 else (1, 0)
                bar(w, ring(U[i], m, a), ring(U[i + 1], m, b), 10, W.BLUE if i % 3 else col)
            w.part = "strut"
            for t in (0, 1):
                bar(w, ring(U[i + 1], -1, t), ring(U[i + 1], 1, t), 9, B, face=W.unit(np.cross(S2, ring(U[i + 1], 1, 1) - ring(U[i + 1], 1, 0))))
        u = U[-1]                                                 # the crane that built it, sitting on what it built
        p = (ring(u * 3.4, 1, 1) + ring(u * 3.4, -1, 1)) / 2
        f = S1 * -e
        w.part = "crane"
        w.plate(p + UP * 24, UP, S2, (74, 22, 112), C if e > 0 else A)
        w.plate(p + UP * 56 - f * 12, UP, S2, (42, 40, 46), W.BLUE)
        for j in range(4):
            v = W.unit(f + UP * 0.75)
            w.plate(p + UP * 48 + f * 26 + v * (20 + 38 * j), S2, v, (14, 14, 36), B if j % 2 else (C if e > 0 else A))
        w.part = "man"                                            # and here is the half an inch
        q = (ring(u, 1, 1) + ring(u, -1, 1)) / 2 + UP * 9
        g = f
        for m in (-1, 1):
            w.plate(q + S2 * m * 9 + g * 2 + UP * 14, g, UP, (11, 12, 28), W.BLUE)
        w.plate(q + UP * 45 + g * 9, g, W.unit(UP + g * 0.5), (29, 17, 38), B if e < 0 else C)
        w.plate(q + UP * 70 + g * 24, g, UP, (17, 17, 17), W.BLUE)
        w.plate(q + UP * 82 + g * 24, UP, g, (23, 7, 23), C if e < 0 else A)
        w.plate(q + UP * 50 + g * 32 + S2 * 8 * e, UP, g, (8, 8, 32), B if e < 0 else C)
        for k in range(5):                                        # everybody else has stopped to look
            z = 0.12 + 0.13 * k
            p = (ring(e * z, 1, 1) + ring(e * z, -1, 1)) / 2 + S2 * (28 if k % 2 else -28)
            n = W.unit(np.cross(S2, low(e * z + 0.01) - low(e * z - 0.01)))
            n = n if n @ UP > 0 else -n
            w.part = "person"
            person(w, p + n * 9, UP, turned(UP, -S1 * e), (A, B, C)[k % 3], (C, A, B)[k % 3], ((0.6, 2.5), (1.5, 1.5))[k % 2], 0.52)


def shore(w):
    for e in (-1, 1):
        for m in (-1, 1):                                         # a tower at each corner. They do not hold anything up
            d = at(e * (FOOT + 0.10), m * 0.20)
            f = turned(d, S1 * -e)
            for h in range(5):
                for j in range(4):
                    o = f * math.cos(math.tau * j / 4) + np.cross(d, f) * math.sin(math.tau * j / 4)
                    w.part = "tower"
                    w.plate(d * (R + 32 + 46 * h) + o * (31 - 2 * h), o, d, (58 - 4 * h, 10, 44), W.BLUE if h % 2 else B)
            w.plate(d * (R + 262), d, f, (62, 13, 62), C if e > 0 else A)
        for k in range(30):
            y = -1.05 + 2.1 * ((k * 0.618) % 1.0)
            t = e * (1.12 + 0.75 * ((k * 0.7549) % 1.0))
            d = at(t, y)
            f = turned(d, UP)
            s = np.cross(d, f)
            c = d * (R + 16)
            H = 1 + k % 3
            for h in range(H):
                w.part = "house"
                for m in (-1, 1):
                    w.plate(c + f * m * 24 + d * (18 + 36 * h), f, s, (34, 7, 60), (B, W.BLUE, A)[(k + h) % 3] if m > 0 else W.BLUE)
                    w.plate(c + s * m * 30 + d * (18 + 36 * h), s, f, (34, 7, 44), W.BLUE)
            for m in (-1, 1):
                w.part = "roof"
                w.plate(c + f * m * 15 + d * (36 * H + 12), W.unit(d + f * m * 0.8), s, (40, 7, 70), (C, B, A)[k % 3])
        for k in range(20):
            y = -0.66 + 1.32 * (k + 0.5) / 20
            if abs(y) < 0.13:
                continue
            d = at(e * 0.86, y)
            w.part = "person"
            person(w, d * (R + 13), d, turned(d, UP), (C, A, B)[k % 3], (A, B, C)[k % 3], ((2.7, 0.6), (2.6, 2.6), (0.6, 0.6))[k % 3], 0.62)


def boats(w):
    for k in range(9):                                            # and the boats have stopped, right underneath
        t = -0.52 + 0.13 * k
        y = (0.16, -0.30, 0.44, -0.58, 0.72, -0.10, 0.30, -0.44, 0.60)[k]
        d = at(t, y)
        f = turned(d, S2 + S1 * 0.5 * math.sin(2 * k))
        s = np.cross(d, f)
        c = d * (R + 3)
        for i in range(5):
            x = 19 * (1 - 0.15 * (i - 2) ** 2)
            for m in (-1, 1):
                w.part = "boat"
                w.plate(c + f * (i - 2) * 26 + s * m * x + d * 11, W.unit(s * m - d * 0.2), f, (22, 6, 25), (C, B, A)[k % 3])
            w.plate(c + f * (i - 2) * 26 + d * 19, d, f, (2 * x, 5, 25), W.BLUE)
        w.plate(c + d * 34, d, f, (28, 24, 60), W.BLUE)
        w.plate(c + d * 62 - f * 6, f, d, (15, 15, 34), C if k % 3 else A)
        for j in range(5):
            w.part = "smoke"
            w.plate(c + d * (90 + 19 * j) - f * (6 + 13 * j), W.unit(d + s * math.sin(2 * j)), f, (15 + 5 * j, 10, 17 + 5 * j), W.BLUE if j % 2 else B)

    def paint(d, i, h):
        t, y = away(d)
        if abs(t) < 0.83:
            return ("water", A if (i + 2 * h) % 6 else W.BLUE, False, 0)
        return ("land", (W.BLUE, B, W.BLUE, C)[int(5 * abs(t) + 1.3 * math.sin(4 * y)) % 4], (i + 2 * h) % 3 == 0, 0)
    ground(w, lambda d: R + (10 if abs(away(d)[0]) > 0.83 else -5), 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    arch(w)
    shore(w)
    boats(w)
    core(w)
    air.fill(w, "cog", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "person", "man", "crane", "strut", "chord", "smoke", "boat", "roof", "house", "tower", "water", "land", "core")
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
    "whole": look(S2 * 1000 + UP * 760 + S1 * 180, UP * 700, 104, UP),
    "gap": look(low(0.0) + S2 * 250 + UP * 130, low(0.0) + UP * 70, 104, UP),
    "inside": look((ring(-0.80, 0, 0) + ring(-0.80, 0, 1)) / 2, (ring(-0.42, 0, 0) + ring(-0.42, 0, 1)) / 2, 104, UP),
    "under": look(at(-0.62, 0.02, 520), low(0.12), 104, UP),
    "shore": look(at(1.22, 0.34, 640), low(0.1), 104, UP),
    "far": look(-S2 * 860 + S1 * 560 + UP * 420, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Buoys", "cytoplasm": ("Sawmill", "even"), "sky": "Nothingbutagull"}
FLORA = [
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sunbittern", "Mass", 4), ("AngelShark", "Charge", 4), ("Remora", "Time", 4), ("Caddis", "Space", 4), ("Wobbegong", "Time", 4))]
HIVES = []
