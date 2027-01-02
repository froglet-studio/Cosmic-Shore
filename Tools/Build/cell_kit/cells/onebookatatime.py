"""The library is moving. It is only over the road, but there are ninety thousand of them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onebookatatime"
SEED = 4130
NAME = "Pass It On and Do Not Read It"
DESCRIPTION = "Everybody in the town standing in one long line from the old library to the new one, passing books from hand to hand, and nearly all of them have started reading."
ORIGIN = {
    "maker": "an old library, with a hole in the roof",
    "today": "a new library, just over the road",
    "needs": "two hundred people who have promised not to read them",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.22], [0.91, -0.02, -0.42])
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
L, S = X, Z
R = 466.0
OLD, NEW = W.unit(UP * 0.62 - L * 0.78), W.unit(UP * 0.62 + L * 0.78)


def line_at(q):
    """The line. It goes from the one to the other, and it is not a straight one."""
    t = -0.60 + 1.20 * q
    y = 0.46 * math.sin(math.tau * 1.5 * q) * math.sin(math.pi * q) ** 0.6
    return W.unit((UP * math.cos(t) + L * math.sin(t)) * math.cos(y) + S * math.sin(y))


def round_at(q):
    """and the ones who could not fit in it go all the way round the back"""
    t = 1.15 + (math.tau - 2.30) * q
    y = 0.42 * math.sin(math.tau * 3 * q)
    return W.unit((UP * math.cos(t) + L * math.sin(t)) * math.cos(y) + S * math.sin(y))


def book(w, c, u, f, s, k, K=1.0, open_=False):
    col = (C, A, B)[k % 3]
    w.part = "book"
    if open_:
        for m in (-1, 1):
            w.plate(c + s * m * 13 * K, W.unit(u - f * 0.6 - s * m * 0.3), W.unit(s * m + u * 0.25), (30 * K, 5 * K, 24 * K), W.BLUE)
            w.plate(c + s * m * 14 * K - (u - f * 0.6) * 5 * K, W.unit(u - f * 0.6 - s * m * 0.3), W.unit(s * m + u * 0.25), (34 * K, 3 * K, 27 * K), col)
    else:
        w.plate(c, u, f, (26 * K, 13 * K, 34 * K), col)
        w.plate(c + s * 15 * K, u, f, (4 * K, 9 * K, 31 * K), W.BLUE)


def people(w, at, n, k0, K):
    P = [at(i / 1600) for i in range(1601)]
    D = [0.0]
    for a, b in zip(P, P[1:]):
        D.append(D[-1] + np.linalg.norm(b - a) * R)
    i = 0
    for k in range(n):
        while D[i] < D[-1] * (k + 0.5) / n:
            i += 1
        d = P[i]
        go = turned(d, P[min(i + 1, 1600)] - P[max(i - 1, 0)])
        s = np.cross(d, go)
        side = 1 if k % 2 else -1
        j = k + k0
        reading = j % 5 == 3
        w.part = "person"
        person(w, d * (R + 2) + s * side * 13, d, W.unit(-s * side + go * (0 if reading else 0.35)), (A, C, B, W.BLUE)[j % 4], (B, W.BLUE, C, A)[j % 4], (1.5, 1.5) if reading else ((1.7, 1.4), (1.3, 1.8))[k % 2], K)
        book(w, d * (R + 2 + (72 if reading else 62 + 7 * math.sin(2 * k)) * K) + s * side * (-17 if reading else -13), d, go if not reading else -s * side, s if not reading else go, j, K * 0.92, reading)


def cases(w, c, u, f, s, n, full, seed):
    """a bookcase, with some of its books"""
    for h in range(6):
        w.part = "shelf"
        w.plate(c + u * (4 + 43 * h), u, f, (25, 7, 124), B)
    for m in (-1, 1):
        for h in range(5):
            w.part = "shelf"
            w.plate(c + f * m * 66 + u * (25 + 43 * h), f, u, (25, 7, 41), B)
    for h in range(5):
        x = -52
        j = 0
        while x < 54:
            t = 11 + (j * 7 + h * 5 + seed) % 8
            H = 23 + (j * 5 + h * 3 + seed) % 10
            if (h * 9 + j) < full * 45:
                w.part = "volume"
                w.plate(c + f * (x + t / 2) + u * (9 + 43 * h + H / 2), s, u, (t * 0.9, 19, H), (C, A, W.BLUE, C, B, A)[(j + 2 * h + seed) % 6])
            x += t + 1
            j += 1


def libraries(w):
    for q, d in enumerate((OLD, NEW)):
        f0 = turned(d, UP)
        s0 = np.cross(d, f0)
        n = 9
        for j in range(n):
            g = math.tau * (j + 0.5) / n
            if math.cos(g) > 0.92:
                continue
            o = f0 * math.cos(g) + s0 * math.sin(g)
            u = d
            c = d * (R - 26) + o * 226
            cases(w, c, u, np.cross(u, o), -o, 0, (0.30, 0.62)[q] + 0.10 * math.sin(3 * j), 3 * j + q)
        for j in range(18):
            g = math.tau * (j + 0.5) / 18
            o = f0 * math.cos(g) + s0 * math.sin(g)
            for h in range(6 if abs(g - math.pi) < 2.6 else 0):
                w.part = "wall"
                w.plate(d * (R - 14 + 50 * h) + o * 254, o, np.cross(d, o), (48, 9, 80), (B if q == 0 else C) if (j + h) % 3 == 0 else W.BLUE)
            r = 1.0
            for h in range(4):
                if q == 0 and (j * 5 + h * 3) % 7 < 3:             # that is why we are moving
                    continue
                a0 = 0.32 * h + 0.16
                w.part = "dome"
                w.plate(d * (R + 262 + 190 * math.sin(a0)) + o * 248 * math.cos(a0), W.unit(o * math.cos(a0) + d * math.sin(a0)), W.unit(d * math.cos(a0) - o * math.sin(a0)), (math.tau * 248 * math.cos(a0) / 18 * 0.88, 9, 66), (B if q == 0 else A) if (j + h) % 2 else W.BLUE)
        for m in (-1, 1):                                         # and a stone lion on each side of the door
            c = d * (R - 4) + f0 * 292 + s0 * m * 96
            w.part = "lion"
            w.plate(c + d * 20, d, f0, (44, 34, 92), W.BLUE)
            w.plate(c + d * 56 - f0 * 12, d, f0, (32, 33, 62), A)
            w.plate(c + d * 88 + f0 * 24, f0, d, (46, 26, 46), C)
            w.plate(c + d * 88 + f0 * 42, f0, d, (26, 15, 28), A)
            w.plate(c + d * 43 + f0 * 32, d, f0, (30, 11, 34), A)


def outside(w):
    DONE.clear()
    people(w, line_at, 40, 0, 0.92)
    people(w, round_at, 78, 3, 0.80)
    for k in range(150):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = S * z + (L * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z)
        if abs(z) < 0.52 or any(d @ e > math.cos(0.24) for e in DONE) or d @ OLD > math.cos(0.62) or d @ NEW > math.cos(0.62):
            continue
        DONE.append(d)
        n = len(DONE)
        f = turned(d, -S * np.sign(z))
        s = np.cross(d, f)
        c = d * (R + 1)
        H = 2 + n % 3
        for h in range(H):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 32 + d * (23 + 45 * h), f, s, (43, 7, 78), W.BLUE if n % 2 else B)
                w.plate(c + s * m * 42 + d * (23 + 45 * h), s, f, (43, 7, 56), W.BLUE if n % 2 else B)
        for m in (-1, 1):
            w.part = "roof"
            w.plate(c + f * m * 19 + d * (45 * H + 14), W.unit(d + f * m * 0.8), s, (48, 7, 92), (C, A)[n % 2])

    def paint(d, i, h):
        if abs(d @ S) < 0.50:
            return ("square", W.BLUE if (i + h) % 4 else A, abs(d @ S) > 0.44 and (i + h) % 2 == 0, 0)
        return ("yard", (B, W.BLUE, A, W.BLUE)[(i // 2 + h) % 4], (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 3, 46, paint)


DONE = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    libraries(w)
    outside(w)
    core(w)
    air.fill(w, "chair", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="book")
    land.first(w, "book", "person", "lion", "volume", "shelf", "dome", "wall", "roof", "house", "square", "yard", "core")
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
    "whole": look(S * 780 + UP * 980, UP * 470, 104, UP),
    "line": look(line_at(0.30) * 640 + S * 40, line_at(0.52) * 530, 104, line_at(0.4)),
    "old": look(OLD * 610 + turned(OLD, UP) * 330, OLD * 600, 104, OLD),
    "inside": look(NEW * 560 + turned(NEW, UP) * 90, NEW * 610 - turned(NEW, UP) * 120, 104, NEW),
    "reader": look(line_at(0.72) * 590, line_at(0.86) * 530, 104, line_at(0.8)),
    "far": look(S * -820 + UP * 760 + L * 420, UP * 430, 104, UP),
}
PARTS = {"nucleus": "Books", "membrane": "Bookstacks", "cytoplasm": ("Reading", "streams"), "sky": "Stormfront"}
FLORA = [
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Earwig", "Space", 4), ("Corgi", "Charge", 4), ("Greyhound", "Time", 4), ("Fox", "Time", 2), ("Dryocopus", "Mass", 4))]
HIVES = []
