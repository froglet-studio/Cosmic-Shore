"""A town where somebody has knitted a cover for everything, in one night.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everythingknitted"
SEED = 4148
NAME = "Nobody Saw Them Do It"
DESCRIPTION = "It was only a lamp post at first. Then it was all of the lamp posts, and the railings, and the tank outside the town hall, and in the morning there was a bus with sleeves. The general on his horse has a bobble hat, and so has the horse. Nobody has said who it was, but there are nine old ladies who have all been very tired this week. The wool goes on up the street and round the corner, and it is still moving. Follow the wool from the bus to the tank, and find out who has got hold of the other end."
ORIGIN = {
    "maker": "a town, that went to bed as usual",
    "today": "nine old ladies, and a great deal of wool",
    "needs": "one more lamp post, and then they will stop",
}
G0 = 456.0
H = W.frame([0.23, 0.94, 0.25], [0.92, 0.03, -0.39])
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


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def knit(w, c, n, u, wide, high, cols, rows, paint, thick=8):
    """a piece of it. Every stitch is a letter V"""
    s = np.cross(u, n)
    a, b = wide / cols, high / rows
    for j in range(rows):
        for i in range(cols):
            q = c + s * (i - (cols - 1) / 2) * a + u * (j - (rows - 1) / 2) * b
            for m in (-1, 1):
                w.plate(q + s * m * a * 0.245, n, W.unit(u * 1.0 + s * m * 0.42), (a * 0.36, thick, b * 0.98), paint(i, j))


def tube(w, c, u, r, high, n, rows, paint, thick=7):
    f = turned(u, F if abs(u @ F) < 0.9 else S)
    s = np.cross(u, f)
    b = high / rows
    for j in range(rows):
        for i in range(n):
            g = math.tau * (i + 0.5) / n
            o = f * math.cos(g) + s * math.sin(g)
            t = np.cross(u, o)
            a = math.tau * r / n
            for m in (-1, 1):
                w.plate(c + u * (j + 0.5) * b + o * r + t * m * a * 0.245, o, W.unit(u + t * m * 0.42), (a * 0.36, thick, b * 0.98), paint(i, j))


def bobble(w, c, u, r, col):
    for j in range(7):
        g = 2.4 * j
        o = W.unit(turned(u, F if abs(u @ F) < 0.9 else S) * math.cos(g) + np.cross(u, turned(u, F if abs(u @ F) < 0.9 else S)) * math.sin(g) + u * (j / 3 - 1))
        w.plate(c + o * r * 0.7, o, turned(o, u + o * 0.1 + F * 0.01), (r * 0.8, r * 0.5, r * 0.8), col)


def general(w):
    """nobody has ever dared do that to him before"""
    K = 1.5
    c = UP * (R + 4)
    for h in range(4):
        for j in range(4):
            o = (F, S, -F, -S)[j]
            L = 176 if j % 2 else 92
            w.part = "plinth"
            w.plate(c + o * (46 if j % 2 else 88) + UP * (17 + 33 * h), o, UP, (L * 0.95, 9, 31), W.BLUE if h % 2 else B)
    t = c + UP * 139
    w.part = "horse"
    for m in (-1, 1):
        for e in (-1, 1):
            up = m > 0 and e > 0
            tube(w, t + F * e * 48 + S * m * 19 + UP * (0 if not up else 26), W.unit(UP + F * (0.8 if up else 0)), 11, 66 if not up else 46, 4, 3, lambda i, j: (C, A, B)[j % 3])
    for m in (-1, 1):
        knit(w, t + UP * 92 + S * m * 34, S * m, UP, 136, 58, 6, 4, lambda i, j: (C, A, W.BLUE, A)[j % 4])
    knit(w, t + UP * 124, UP, F, 60, 132, 3, 6, lambda i, j: (C, A)[j % 2])
    for e in (-1, 1):
        knit(w, t + UP * 92 + F * e * 70, F * e, UP, 58, 54, 3, 4, lambda i, j: (C, A, W.BLUE, A)[j % 4])
    nk = W.unit(UP + F * 0.55)
    tube(w, t + UP * 118 + F * 58, nk, 21, 72, 5, 4, lambda i, j: (B, C)[j % 2])
    h = t + UP * 196 + F * 112
    w.plate(h, W.unit(UP + F * 0.5), W.unit(F - UP * 0.5), (31, 32, 66), W.BLUE)
    tube(w, h + UP * 10 - F * 16, W.unit(UP - F * 0.1), 20, 28, 5, 2, lambda i, j: A)
    bobble(w, h + UP * 51 - F * 18, UP, 15, C)
    for i in range(4):
        w.plate(t + UP * (108 - 21 * i) - F * (84 + 6 * i), F, UP, (17, 15, 25), B if i % 2 else C)
    g = t + UP * 132 - F * 8
    w.part = "general"
    tube(w, g, UP, 27, 72, 6, 5, lambda i, j: (B, B, A)[j % 3])
    for m in (-1, 1):
        tube(w, g + UP * 8 + S * m * 31, W.unit(-UP + F * 0.7 + S * m * 0.3), 11, 58, 4, 3, lambda i, j: (A, C)[j % 2])
    tube(w, g + UP * 62 + S * 24, W.unit(F * 0.8 + UP * 0.8 + S * 0.3), 10, 66, 4, 4, lambda i, j: (C, B)[j % 2])
    w.plate(g + UP * 143 + F * 74 + S * 46, S, W.unit(UP + F * 0.5), (11, 7, 92), W.BLUE)
    tube(w, g + UP * 58 - S * 26, W.unit(F * 0.8 - UP * 0.5), 10, 50, 4, 3, lambda i, j: (C, B)[j % 2])
    w.plate(g + UP * 86, F, UP, (25, 25, 26), W.BLUE)
    for m in (-1, 1):
        w.plate(g + UP * 84 + F * 15 + S * m * 9, F, W.unit(S * m - UP * 0.2), (6, 7, 18), W.BLUE)
    tube(w, g + UP * 97, UP, 22, 36, 6, 3, lambda i, j: (C, A, C)[j])
    bobble(w, g + UP * 148, UP, 19, A)


def tank(w):
    """it has not been able to do anything about it"""
    d = spot(0.0, 0.62)
    f = turned(d, S)
    s = np.cross(d, f)
    c = d * (R + 4)
    w.part = "tank"
    for m in (-1, 1):
        knit(w, c + s * m * 71 + d * 39, s * m, d, 236, 46, 9, 3, lambda i, j: (C, A, C)[j])
        for i in range(8):
            w.part = "track"
            w.plate(c + s * m * 53 + f * (i - 3.5) * 31 + d * 9, d, f, (36, 12, 28), B)
            w.part = "tank"
    knit(w, c + d * 66, d, f, 134, 232, 5, 9, lambda i, j: (A, A, C)[j % 3])
    for e in (-1, 1):
        knit(w, c + f * e * 118 + d * 40, f * e, d, 132, 46, 5, 3, lambda i, j: (C, A, C)[j])
    tube(w, c + d * 72 - f * 8, d, 53, 50, 9, 3, lambda i, j: (B, A, B)[j])
    knit(w, c + d * 126 - f * 8, d, f, 74, 74, 3, 3, lambda i, j: C)
    tube(w, c + d * 98 + f * 47, W.unit(f + d * 0.12), 13, 164, 5, 9, lambda i, j: (C, B, A)[j % 3])
    bobble(w, c + d * 122 + f * 226, f, 19, A)
    q = c + d * 131 - f * 8
    w.part = "soldier"
    person(w, q - d * 22, d, f, W.BLUE, B, (2.4, 2.4), 0.70)


def bus(w):
    d = spot(math.tau / 3, 0.64)
    f = turned(d, np.cross(d, UP))
    s = np.cross(d, f)
    c = d * (R + 10)
    L, D = 246.0, 88.0
    for m in (-1, 1):
        w.part = "bus"
        knit(w, c + s * m * D / 2 + d * 33, s * m, d, L, 44, 9, 3, lambda i, j: (B, B, C)[j])
        knit(w, c + s * m * D / 2 + d * 117, s * m, d, L, 26, 9, 2, lambda i, j: (A, B)[j])
        for i in range(8):
            w.plate(c + s * m * D / 2 + f * (i - 3.5) * L / 8.3 + d * 79, s, d, (9, 8, 44), C)
        for e in (-1, 1):                                         # with sleeves
            for t in (0, 1):
                g = math.pi / 4 * t
                w.plate(c + f * e * 76 + s * m * (D / 2 + 13) + d * 9, s, f * math.cos(g) + d * math.sin(g), (32, 8, 32), W.BLUE)
        tube(w, c + s * m * (D / 2 + 5) + f * 88 + d * 104, W.unit(s * m - d * 0.7), 18, 92, 5, 5, lambda i, j: (A, C)[j % 2])
        w.plate(c + s * m * (D / 2 + 92) + f * 88 + d * 41, s, d, (30, 21, 32), W.BLUE)
        for i in range(4):
            if (i + m) % 3:
                w.part = "rider"
                q = c + s * m * 21 + f * (i - 1.5) * 52 + d * 63
                w.plate(q, f, d, (25, 16, 32), (C, A, W.BLUE)[i % 3])
                w.plate(q + d * 26, f, d, (16, 16, 16), W.BLUE if i % 3 != 2 else B)
    w.part = "bus"
    knit(w, c + d * 135, d, f, D, L, 4, 9, lambda i, j: (B, A, B)[j % 3])
    for e in (-1, 1):
        knit(w, c + f * e * L / 2 + d * 33, f * e, d, D * 0.9, 44, 4, 3, lambda i, j: (B, B, C)[j])
        knit(w, c + f * e * L / 2 + d * 117, f * e, d, D * 0.9, 26, 4, 2, lambda i, j: (A, B)[j])
    tube(w, c + d * 143 + f * 20, d, 26, 34, 6, 3, lambda i, j: (C, A, C)[j])
    bobble(w, c + d * 192 + f * 20, d, 20, C)


def ladies(w):
    """no, they have not heard anything either"""
    b = 2 * math.tau / 3
    for k in range(9):
        a = b - 0.62 + 0.155 * k
        d = spot(a, 0.66 + 0.10 * math.sin(math.pi * k / 8))
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 4)
        w.part = "chair"
        w.plate(c + d * 25, d, s, (40, 8, 46), B)
        w.plate(c + d * 57 - f * 23, f, s, (62, 7, 46), B)
        for m in (-1, 1):
            w.plate(c + d * 12 + s * m * 21, s, f, (20, 6, 42), W.BLUE)
        w.part = "lady"
        col = (C, W.BLUE, A)[k % 3]
        w.plate(c + d * 49 - f * 7, f, d, (39, 23, 42), col)
        w.plate(c + d * 34 + f * 17, W.unit(d + f * 0.2), f, (41, 14, 38), col)
        w.plate(c + d * 81 - f * 6, f, d, (19, 19, 20), W.BLUE if col is not W.BLUE else C)
        w.plate(c + d * 98 - f * 11, d, f, (15, 14, 16), W.BLUE)
        for m in (-1, 1):
            w.part = "needle"
            w.plate(c + d * 65 + f * 33 + s * m * 15, f, W.unit(s * m + d * 0.7), (5, 5, 70), W.BLUE)
            w.part = "lady"
            w.plate(c + d * 52 + f * 13 + s * m * 22, s, f, (10, 10, 37), col)
        w.part = "knitting"
        knit(w, c + d * 37 + f * 43, W.unit(f + d * 0.5), W.unit(d - f * 0.5), 46, 50, 3, 3, lambda i, j: (A, C, B)[(j + k) % 3], 6)


def wool(w):
    """it is still moving"""
    n = 190
    P = []
    for i in range(n + 1):
        t = i / n
        a = 2 * math.tau / 3 + 0.8 + math.tau * 3.0 * t
        r = 0.98 + 1.35 * t + 0.07 * math.sin(math.tau * 9 * t)
        P.append(spot(a, r) * (R + 14))
    for i in range(n):
        w.part = "wool"
        v = P[i + 1] - P[i]
        w.plate((P[i] + P[i + 1]) / 2, W.unit(P[i]), W.unit(v), (14, 12, np.linalg.norm(v) * 0.92), C)


def lamps(w):
    for k in range(15):
        a = math.tau * k / 15 + 0.1
        d = spot(a, 0.93 if k % 2 else 0.33)
        if k % 2 == 0:
            d = spot(a, 1.02)
        f = turned(d, UP)
        c = d * (R + 3)
        w.part = "lamppost"
        tube(w, c, d, 11, 168, 4, 9, lambda i, j: ((C, A), (B, C), (A, B))[k % 3][j // 2 % 2])
        w.plate(c + d * 188, f, d, (27, 27, 30), A if k % 3 else C)
        bobble(w, c + d * 218, d, 13, (B, A, C)[k % 3])


def town(w):
    SEEN.clear()
    for k in range(300):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > math.cos(1.18) or any(d @ q > math.cos(0.215) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 3)
        H = 1 + n % 3
        for h in range(H):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 30 + d * (31 + 44 * h), f, s, (42, 7, 70), W.BLUE if n % 2 else B)
                w.plate(c + s * m * 38 + d * (31 + 44 * h), s, f, (42, 7, 54), W.BLUE if n % 2 else B)
        for m in (-1, 1):
            w.part = "roof"
            if n % 3 == 0:                                        # they have started on the roofs
                knit(w, c + f * m * 19 + d * (44 * H + 25), W.unit(d + f * m * 0.8), s, 46, 86, 2, 4, lambda i, j: (C, A)[j % 2])
            else:
                w.plate(c + f * m * 19 + d * (44 * H + 25), W.unit(d + f * m * 0.8), s, (46, 7, 86), (B, C, A)[n % 3] if n % 2 else C)

    def paint(d, i, h):
        return ("street", (W.BLUE, B, W.BLUE, W.BLUE)[(i // 2 + h // 2) % 4], d @ UP < 0.32 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    general(w)
    tank(w)
    bus(w)
    ladies(w)
    lamps(w)
    wool(w)
    town(w)
    core(w)
    air.fill(w, "sock", "washing", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="button")
    land.first(w, "needle", "lady", "knitting", "chair", "rider", "soldier", "general", "horse", "tank", "bus", "track", "lamppost", "plinth", "wool", "roof", "house", "street", "core")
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
    "whole": look(F * 640 + S * 520 + UP * 900, UP * 470, 104, UP),
    "general": look(F * 330 + S * 150 + UP * (R + 330), UP * (R + 235), 104, UP),
    "tank": look(spot(0.42, 0.80) * 690, spot(0.05, 0.60) * 530, 104, UP),
    "bus": look(spot(math.tau / 3 + 0.42, 0.86) * 660, spot(math.tau / 3, 0.62) * 540, 104, UP),
    "ladies": look(spot(2 * math.tau / 3, 0.28) * 620, spot(2 * math.tau / 3, 0.72) * 510, 104, UP),
    "far": look(F * -760 + S * 300 + UP * 760, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Reels", "membrane": "Gables", "cytoplasm": ("Linen", "clumps"), "sky": "Patchwork"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Charge", 4), ("Caprella", "Space", 4), ("Tarsier", "Time", 4), ("Corgi", "Mass", 4), ("Tapirus", "Charge", 2))]
HIVES = []
