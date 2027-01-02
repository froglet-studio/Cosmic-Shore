"""An old stone bridge with houses built on it all the way along, on both sides of a narrow street.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "notabridge"
SEED = 4026
NAME = "You Would Not Know It Was a Bridge"
DESCRIPTION = "There are houses on both sides, and shops underneath them, and it is only when somebody opens a back window to throw something out that you hear the river."
ORIGIN = {
    "maker": "a river, and nowhere left to build",
    "today": "a street that happens to have a river under it",
    "needs": "somebody to look out of the back",
}
G0 = 456.0
H = W.frame([0.22, 0.92, 0.32], [0.88, 0.30, -0.36])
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


UP = Y                                                            # the bridge goes all the way round
S1, S2 = X, Z
R = 466.0
DECK = 640.0
N = 14                                                            # arches
H = 34                                                            # houses, on each side


def at_(a, y, r):
    """Round the bridge, across it, and how high."""
    return (S1 * math.cos(a) + S2 * math.sin(a)) * r + UP * y


def dirs(a):
    d = S1 * math.cos(a) + S2 * math.sin(a)
    return d, S2 * math.cos(a) - S1 * math.sin(a)


HALF = 122.0


def arches(w):
    """Nobody has ever been able to say how long it took."""
    for k in range(N):
        a0 = math.tau * k / N
        d, f = dirs(a0)
        w.part = "pier"
        for h in range(3):
            r0 = 440 + 40 * h
            for z in (-1, 1):
                for y in range(3):
                    w.plate(at_(a0, (y - 1) * 78, r0 + 18) + f * z * 25, f, UP, (37, 9, 74), W.BLUE if (h + y) % 2 else C)
                    if y == 1:                                    # and a point on it, for the river to split on
                        n = W.unit(f * z + UP * 0.62)
                        for e in (-1, 1):
                            m = W.unit(f * z + UP * e * 0.62)
                            w.plate(at_(a0, e * (HALF + 17), r0 + 18) + f * z * 13, m, np.cross(d, m), (37, 8, 44), A if h == 2 else W.BLUE)
        pts = []
        half = math.pi / N - 0.048
        n = 9
        for i in range(n + 1):
            t = -1 + 2 * i / n
            pts.append((a0 + math.pi / N + t * half, 536 + 74 * math.sqrt(max(0.0, 1 - t * t * 0.985))))
        for i, ((a, r), (b, q)) in enumerate(zip(pts, pts[1:])):
            p0, p1 = at_(a, 0, r), at_(b, 0, q)
            v = W.unit(p1 - p0)
            L = np.linalg.norm(p1 - p0)
            w.part = "arch"
            for y in (-1, 0, 1):
                w.plate((p0 + p1) / 2 + UP * y * 81, W.unit(np.cross(v, UP)), v, (78, 9, L * 0.94), W.BLUE if (i + y) % 2 else B)
            m = (a + b) / 2
            r1 = (r + q) / 2
            for z in (-1, 1):                                     # the side of it
                hi = DECK - 8
                if hi - r1 > 16:
                    w.part = "side"
                    w.plate(at_(m, z * (HALF + 2), (r1 + 8 + hi) / 2), UP * z, dirs(m)[0], ((b - a) * 590 * 0.94, 9, hi - r1 - 10), C if (i + k) % 3 else W.BLUE)


def street(w):
    n = 72
    for i in range(n):
        a = math.tau * i / n
        d, f = dirs(a)
        w.part = "street"
        for y in (-1, 1):
            w.plate(at_(a, y * 18, DECK), d, f, (34, 8, math.tau * DECK / n * 0.95), W.BLUE if (i + (y > 0)) % 3 else B)


def houses(w):
    """That one leans. They have asked it not to."""
    for i in range(H):
        for z in (-1, 1):
            a = math.tau * (i + (0.5 if z > 0 else 0)) / H
            d, f = dirs(a)
            if (z > 0 and i % 9 == 4) or (z < 0 and i % 9 == 0):
                continue                                          # a gap, where you can see what it is
            k = i * 2 + (z > 0)
            n = 2 + (k * 5) % 3
            hue = (B, W.BLUE, C, W.BLUE, B)[k % 5]
            wide = 106
            s = UP * z
            for h in range(n):
                r = DECK + 28 + 51 * h
                y0, y1 = 45 - 6 * h, 126 + (7 if h else 0)       # each floor sticks out a bit more than the one under it
                w.part = "house"
                for m in (-1, 1):
                    w.plate(at_(a, 0, r) + s * (y0 + y1) / 2 + f * m * 46, f, s, (47, 8, y1 - y0 - 11), hue if h else W.BLUE)
                for x in (-1, 1):
                    w.plate(at_(a, 0, r) + s * y1 + f * x * 24, s, f, (47, 8, 44), hue if (x + h) % 2 == 0 or h == 0 else W.BLUE)
                    w.plate(at_(a, 0, r) + s * y0 + f * x * 24, s, f, (47, 8, 44), W.BLUE if h == 0 else hue)
                w.part = "beam"
                if h:
                    w.plate(at_(a, 0, r - 25) + s * (y0 - 7), s, f, (8, 7, 98), A)
                    w.plate(at_(a, 0, r) + s * (y0 - 7), W.unit(s), d, (13, 5, 27), A)
            r = DECK + 6 + 51 * n
            w.part = "roof"
            for m in (-1, 1):
                w.plate(at_(a, 0, r + 25) + s * 82 + f * m * 26, W.unit(d + f * m * 0.95), s, (74, 7, 102), (A, C, B)[k % 3])
            if k % 3 == 0:
                w.part = "chimney"
                w.plate(at_(a, 0, r + 62) + s * 108 + f * 14, f, d, (17, 17, 42), C)
            w.part = "strut"
            for m in (-1, 1):
                bar(w, at_(a, 0, DECK - 38) + s * (HALF + 10) + f * m * 34, at_(a, 0, DECK + 2) + s * 141 + f * m * 34, 1, 9, A)
            w.part = "sign"
            if k % 2:
                w.plate(at_(a, 0, DECK + 78) + s * 26 + f * 30, f, d, (24, 5, 24), (C, A)[k % 4 == 1])
            else:
                w.plate(at_(a, 0, DECK + 47) + s * 33, W.unit(d - s * 0.5), f, (28, 5, 84), (C, B)[k % 4 == 0])
            if k % 7 == 3:                                        # she has not looked
                w.part = "slops"
                for j in range(6):
                    w.plate(at_(a, 0, DECK + 70 - 5 * j * j) + s * (146 + 13 * j), W.unit(s + d * 0.1 * j), W.unit(s - d * 0.35 * j), (15 + 2 * j, 5, 20), A)


def gates(w):
    for k in range(3):                                            # and the street goes underneath these
        a = math.tau * (k + 0.21) / 3
        d, f = dirs(a)
        for z in (-1, 1):
            for m in (-1, 1):
                w.part = "gate"
                drum(w, "gate", at_(a, z * 34, DECK + 134) + f * m * 34, at_(a, z * 34, DECK + 208) + f * m * 34, 17, 17, 7, C, W.BLUE)
                drum(w, "gate", at_(a, z * 34, DECK + 212) + f * m * 34, at_(a, z * 34, DECK + 250) + f * m * 34, 20, 3, 7, A)
        for m in (-1, 1):
            w.plate(at_(a, 0, DECK + 168) + f * m * 40, f, UP, (66, 8, 34), W.BLUE)
        w.plate(at_(a, 0, DECK + 128), d, UP, (92, 8, 104), W.BLUE)


def river(w):
    def paint(d, i, h):
        y = d @ UP
        if abs(y) > 0.80:
            return ("bank", C if (i + h) % 3 == 0 else W.BLUE, (i + 2 * h) % 3 == 0, 0)
        a = math.atan2(d @ S2, d @ S1)
        s = math.sin(N * a) * math.exp(-3 * abs(y)) + 0.7 * math.sin(20 * y)
        return ("river", A if s > 0.45 else W.BLUE if s > -0.6 else B, abs(y) > 0.42 and (i + h) % 4 == 0, 0)
    ground(w, lambda d: R + (12 if abs(d @ UP) > 0.80 else 0), 36, paint)
    for k in range(N):                                            # only fools go under it, and people who are late
        a = math.tau * (k + 0.5) / N
        d, f = dirs(a)
        y = (-150, 0, 170, 60)[k % 4]
        u = W.unit(d * R + UP * y)
        g = turned(u, UP)
        s = np.cross(u, g)
        c = u * (R + 4)
        w.part = "boat"
        for m in (-1, 1):
            w.plate(c + u * 12 + s * m * 14, W.unit(s * m - u * 0.5), g, (24, 6, 92), C)
        w.plate(c + u * 14 - g * 46, g, s, (22, 6, 26), C)
        w.part = "person"
        person(w, c + u * 4 - g * 24, u, g, (A, B)[k % 2], C, (1.0, 1.4), 0.68)
        person(w, c + u * 4 + g * 22, u, -g, (B, A)[k % 2], W.BLUE, (2.7, 2.7) if y == 0 else (0.7, 0.7), 0.68)


def crowd(w):
    """It takes an hour to get across. It is all the shops."""
    for i in range(40):
        a = math.tau * (i + 0.3) / 40
        d, f = dirs(a)
        w.part = "person"
        if i % 8 == 5:
            c = at_(a, 0, DECK + 5)
            w.plate(c + d * 34, d, f, (34, 20, 58), A)
            for m in (-1, 1):
                w.plate(c + d * 16 + UP * m * 20, UP, f, (25, 6, 25), C)
            person(w, c - f * 46, d, f, B, C, (1.1, 1.1), 0.72)
            continue
        person(w, at_(a, 16 * (-1) ** i, DECK + 4), d, f * (-1) ** i, (A, C, B)[i % 3], (C, W.BLUE, A)[(i // 2) % 3], (0.5, 1.2 if i % 3 else 0.4), 0.70)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    gates(w)
    crowd(w)
    houses(w)
    street(w)
    arches(w)
    river(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "slops", "sign", "person", "beam", "strut", "chimney", "gate", "roof", "house", "boat", "street", "arch", "pier", "side", "river", "bank", "core")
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
    "whole": look(at_(0.5, 700, 760), at_(0.5, 0, 100), 104, UP),
    "street": look(at_(0.45, 4, DECK + 66), at_(0.95, 0, DECK + 40), 104, dirs(0.7)[0]),
    "under": look(at_(math.tau * 2.18 / N, 40, 556), at_(math.tau * 3.1 / N, -20, 520), 108, dirs(math.tau * 2.6 / N)[0]),
    "river": look(at_(1.9, 330, 590), at_(2.15, 40, 600), 104, dirs(2.0)[0]),
    "gate": look(at_(math.tau * 0.21 / 3 + 0.46, 30, DECK + 270), at_(math.tau * 0.21 / 3, 0, DECK + 130), 104, dirs(0.6)[0]),
    "far": look(at_(3.9, -620, 820), at_(3.9, 0, 0), 104, UP),
}
PARTS = {"nucleus": "Village", "membrane": "Exactchange", "cytoplasm": ("Bathtime", "streams"), "sky": "Rooftops"}
FLORA = [
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Liverwort", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Egret", "Time", 4), ("Sunbittern", "Charge", 4), ("Calopteryx", "Mass", 4), ("TreeFrog", "Space", 4), ("Gerris", "Time", 4))]
HIVES = []
