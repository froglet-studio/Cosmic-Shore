"""It depends how long your legs are.
"""
import math

import numpy as np

import land
import world as W

KEY = "tenpaces"
SEED = 2333
NAME = "Ten Paces from the Dead Tree"
DESCRIPTION = "An old map has been rolled into a hoop with the ink on the inside, and the things drawn on it have started to stand up. There is an island with mountains and palms, a sea with a serpent in it, a ship that has nearly got there, and a row of dashes that goes the long way round to a large X. Somebody is already standing on the X, in a very deep hole, looking at the map. The core is the compass. Follow the dashes."
ORIGIN = {
    "maker": "a captain who did not trust the others",
    "today": "there is treasure here already, and nobody has ever drawn a map to it",
    "needs": "a dead tree, some ink, and a long memory",
}
G0 = 456.0
H = W.frame([0.42, 0.70, 0.58], [0.80, -0.59, 0.13])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]                              # Y is the axle of the hoop
A, B, C = W.TEAMS                                                # the sea, ink, land and gold
RL = 1010.0
WIDE = 330.0
N = 88


def at(e, y, h=0.0):
    """(place, up off the paper, on round the hoop, across it)"""
    g = X * math.cos(e) + Z * math.sin(e)
    return g * (RL - h) + Y * y, -g, Z * math.cos(e) - X * math.sin(e), Y


def coast(e, y):
    """More than nought on land. Two islands: the long one with everything on it, and a small one."""
    q = math.remainder(e - 1.45, math.tau)
    big = 1 - (q / 1.12) ** 2 - (y / 262) ** 2 + 0.22 * math.sin(5.1 * q + 0.011 * y) + 0.13 * math.sin(0.031 * y - 6 * q)
    p = math.remainder(e - 4.35, math.tau)
    small = 1 - (p / 0.36) ** 2 - ((y + 70) / 170) ** 2 + 0.18 * math.sin(9 * p + 0.02 * y)
    return max(big, small)


def paper(w):
    rows = 13
    step = 2 * WIDE / rows
    for i in range(N):
        e = math.tau * (i + 0.5) / N
        for j in range(rows):
            y = -WIDE + step * (j + 0.5)
            torn = j in (0, rows - 1) and math.sin(i * 1.9 + j) + math.sin(i * 0.63) > 0.7
            if torn or (5 < i % 29 < 8 and j > rows - 3):
                continue
            curl = 34 * max(0, abs(y) / WIDE - 0.78) ** 1.0 * 4
            p, u, f, s = at(e, y, curl)
            c = coast(e, y)
            w.part = "paper"
            line = 0 < c < 0.13
            w.plate(p, W.unit(u - s * math.copysign(0.5 if curl else 0, y)), f, (step * 0.95, 9, math.tau * RL / N * 0.95), B if line else (C if c > 0 else (A if c > -0.24 else W.BLUE)))
            if c > 0.2 and (3 * i + 5 * j) % 11 == 0:
                w.sow(p + u * 6, u, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
            if c < -0.25 and (i * 5 + j * 7) % 13 == 0:          # waves, as they draw them
                w.part = "wave"
                for m in (-1, 1):
                    w.plate(p + u * 12 + f * m * 13, W.unit(s + u * 0.2), W.unit(f - u * m * 0.55), (6, 7, 30), A)


ROUTE = ((-0.42, -150), (0.10, -60), (0.42, 90), (0.80, 150), (1.12, 20), (1.40, -140), (1.78, -120), (1.98, 40), (2.12, 120))


def route(t):
    """A smooth line through the places the captain could remember."""
    k = min(len(ROUTE) - 2, int(t * (len(ROUTE) - 1)))
    q = t * (len(ROUTE) - 1) - k
    pts = [ROUTE[max(0, min(len(ROUTE) - 1, k + m))] for m in (-1, 0, 1, 2)]
    return [0.5 * (2 * b + (c - a) * q + (2 * a - 5 * b + 4 * c - d) * q * q + (3 * b - a - 3 * c + d) * q ** 3) for a, b, c, d in zip(*pts)]


def dashes(w):
    w.part = "dash"
    n = 46
    for i in range(n):
        t = (i + 0.5) / n * 0.955
        a, b = at(*route(t - 0.007), 20)[0], at(*route(t + 0.007), 20)[0]
        p, u, f, s = at(*route(t), 20)
        w.plate(p, u, b - a, (20, 9, 37), B)
    e, y = ROUTE[-1]                                             # X
    p, u, f, s = at(e, y, 16)
    w.part = "cross"
    for m in (-1, 1):
        v = W.unit(f + s * m * 0.9)
        for k in (-3, -2, 2, 3):
            w.plate(p + v * k * 44, u, v, (38, 18, 42), B)
    for i in range(12):                                          # the hole, and what came out of it
        a = math.tau * i / 12
        g = f * math.cos(a) + s * math.sin(a)
        w.plate(p + g * 66 + u * (12 + 6 * (i % 3)), W.unit(u + g * 0.5), np.cross(u, g), (20, 22, 30), C)
    person(w, p + u * 8, u, f, C, B, (1.3, 1.3), 1.5)
    w.plate(p + u * 104 + f * 44, W.unit(u - f * 0.6), s, (40, 3, 58), A)


def tree(w):
    """Dead, and pointing the wrong way."""
    w.part = "tree"
    e, y = 1.86, 66
    p, u, f, s = at(e, y, 6)

    def limb(q, v, L, r, k):
        w.plate(q + v * L / 2, W.unit(np.cross(v, s + f * 0.3)), v, (r, r, L), B)
        if k:
            for m, a in ((-1, 0.62), (1, 0.45)):
                side = W.unit(np.cross(v, f if k % 2 else s))
                limb(q + v * L * 0.98, W.unit(v + side * m * a), L * 0.74, r * 0.66, k - 1)
    limb(p, W.unit(u + s * 0.12), 112, 26, 4)


def mountains(w):
    w.part = "hill"
    for e, y, h, r in ((0.92, -96, 176, 88), (1.10, -176, 132, 70), (1.30, 60, 206, 98), (1.52, 150, 142, 76), (0.70, -20, 112, 62)):
        p, u, f, s = at(e, y, 4)
        for j in range(6):
            q = (j + 0.5) / 6
            rr = r * (1 - q) ** 0.9 + 4
            n = max(5, round(math.tau * rr / 34))
            for i in range(n):
                a = math.tau * (i + 0.5 * (j % 2)) / n
                g = f * math.cos(a) + s * math.sin(a)
                w.plate(p + u * h * q + g * rr, W.unit(g * h + u * r), np.cross(u, g), (h / 6 * 1.12, 8, math.tau * rr / n * 0.92), W.BLUE if j == 5 else C)
    w.part = "palm"
    for k, (e, y) in enumerate(((0.52, -100), (0.60, 20), (1.70, -20), (2.30, 30), (2.24, -60), (4.28, -50), (4.42, -130), (4.40, 10))):
        p, u, f, s = at(e, y, 4)
        q = p
        for j in range(6):
            v = W.unit(u + (f if k % 2 else s) * (0.05 + 0.09 * j))
            w.plate(q + v * 14, f, v, (13 - j, 13 - j, 27), B)
            q = q + v * 28
        for i in range(7):
            a = math.tau * i / 7
            g = f * math.cos(a) + s * math.sin(a)
            w.plate(q + g * 26 + u * 6, W.unit(u - g * 0.2), W.unit(g + u * 0.25), (17, 5, 44), A)
            w.plate(q + g * 62 - u * 4, W.unit(u + g * 0.7), W.unit(g - u * 0.7), (13, 5, 36), A)


def serpent(w):
    """Here be."""
    w.part = "serpent"
    n = 74
    pts = []
    for i in range(n + 1):
        q = i / n
        e = 5.98 - 1.02 * q
        y = 95 + 78 * math.sin(7 * q)
        h = 10 + 105 * math.sin(math.pi * 3.5 * q) ** 2 + max(0, q - 0.86) * 900
        pts.append((at(e, y, h)[0], q))
    for i in range(n):
        (a, q), (b, _) = pts[i], pts[i + 1]
        v = b - a
        L = np.linalg.norm(v)
        v = v / L
        r = 42 * (1 - 0.86 * (1 - q) ** 3)
        e1 = W.unit(np.cross(v, Y))
        e2 = np.cross(v, e1)
        if np.linalg.norm((a + b) / 2 @ X * X + (a + b) / 2 @ Z * Z) > RL - 24:
            continue
        for k in range(6):
            t = math.tau * k / 6
            g = e1 * math.cos(t) + e2 * math.sin(t)
            w.plate((a + b) / 2 + g * r, g, v, (r * 1.0, 10, L * 0.95), A)
    a, b = pts[-3][0], pts[-1][0]
    v = W.unit(b - a)
    p, u, f, s = at(4.96, 95, 0)
    fwd = W.unit(-f + u * 0.15)
    w.part = "beast"
    c = b + v * 20
    w.plate(c + fwd * 28, u, fwd, (58, 26, 88), A)
    w.plate(c + fwd * 46 - u * 34, W.unit(u + fwd * 0.4), W.unit(fwd - u * 0.35), (46, 12, 78), A)
    for x in (-1, 1):
        w.plate(c + s * x * 24 + u * 21 + fwd * 6, W.unit(s * x + u), fwd, (18, 14, 18), C)
        w.plate(c + s * x * 28 - fwd * 34 + u * 12, s, W.unit(-fwd + u * 0.7), (18, 6, 52), B)
        for k in range(3):
            w.plate(c + s * x * 22 + fwd * (28 + 18 * k) - u * 18, s, u, (8, 6, 15), W.BLUE)


def ship(w):
    w.part = "hull"
    p, u, f, s = at(-0.62, -165, 8)
    v = W.unit(f + s * 0.22)
    t = np.cross(u, v)
    K = 1.35
    P = lambda a, b, h: p + (t * a + v * b + u * h) * K
    m = 8
    for j in range(3):
        for i in range(m):
            q = (i + 0.5) / m * 2 - 1
            wide = (17 + 8 * j) * (1 - abs(q) ** 3) + 3
            sl = -(17 + 8 * j) * 3 * q * abs(q) / 88
            for x in (-1, 1):
                w.plate(P(x * wide, q * 88, 10 + 17 * j + 10 * abs(q) ** 3), W.unit(t * x - u * 0.4), W.unit(v + t * x * sl), (16 * K, 6 * K, 176 / m * K * 0.96), C if j != 1 else B)
    w.part = "sail"
    for b, tall in ((-48, 150), (4, 186), (52, 148)):
        w.plate(P(0, b, 34 + tall / 2), v, u, (6 * K, 6 * K, tall * K), B)
        for j in range(3):
            h = 66 + (tall - 44) * j / 3
            for x in (-1, 0, 1):
                w.plate(P(x * (24 - 4 * j), b + 13 - 6 * abs(x), h), W.unit(v + t * x * 0.36), t, ((tall - 44) / 3 * 0.86 * K, 4 * K, (23 - 4 * j) * K), W.BLUE if x else A)


def compass(w):
    """The core: a card with thirty-two points on it, both sides, and a needle that swings clear of it."""
    w.part = "card"
    m = 34
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(8, 8 * round(math.tau * r / 50 / 8))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t = Z * math.cos(q) - X * math.sin(q)
            z = (math.pi / 2 - abs(lat)) / (math.pi / 2)
            far = abs(math.remainder(q, math.tau / 4)) / (math.pi / 4)
            near = abs(math.remainder(q + math.pi / 4, math.tau / 4)) / (math.pi / 4)
            star = far < 0.62 * (1 - z / 0.92)
            half = near < 0.50 * (1 - z / 0.66)
            side = math.remainder(q, math.tau / 4) > 0
            hue = (C if side else W.BLUE) if star else (B if half else W.BLUE)
            ring = 0.92 < z < 0.985
            w.plate(d * (G0 - 12 + (5 if star else 0)), d, t, (math.pi * G0 / m * 0.93, 8, math.tau * r / n * 0.93), (B if i % 4 == 0 else C) if ring else hue)
    w.part = "needle"
    a = 1.86
    v = X * math.cos(a) + Z * math.sin(a)
    t = np.cross(Y, v)
    for m in (-1, 1):
        for i in range(9):
            q = (i + 0.5) / 9
            for x in (-1, 1):
                r = 560
                th = m * (0.10 + 0.86 * q)
                d = Y * math.cos(th) + v * math.sin(th)
                e = v * math.cos(th) - Y * math.sin(th)
                wide = 52 * (1 - q) + 5
                w.plate(d * r + t * x * wide * 0.5, W.unit(d + t * x * 0.35), e, (wide * 0.95, 9, 52), (B if x > 0 else A) if m > 0 else (W.BLUE if x > 0 else C))
    for j in range(4):
        w.plate(Y * (470 + 24 * j), Y, v, (54 - 11 * j, 20, 54 - 11 * j), C)


def build(w):
    dashes(w)
    tree(w)
    ship(w)
    serpent(w)
    mountains(w)
    compass(w)
    paper(w)
    land.first(w, "cross", "dash", "beast", "tree", "sail", "hull", "serpent", "palm", "hill", "needle", "card", "paper", "wave")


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
    "whole": look(Y * 930 - X * 420, Y * 0.0 + X * 60, 96, X),
    "cross": look(at(2.30, 250, 330)[0], at(2.08, 100, 20)[0], 84, at(2.2, 0)[1]),
    "island": look(at(0.10, 40, 330)[0], at(1.05, 0, 70)[0], 90, at(0.6, 0)[1]),
    "serpent": look(at(4.62, -150, 250)[0], at(5.20, 95, 110)[0], 88, at(4.95, 0)[1]),
    "ship": look(at(-0.98, 60, 260)[0], at(-0.55, -140, 110)[0], 84, at(-0.8, 0)[1]),
    "compass": look(Y * 1000 + X * 260, Y * 0.0, 74, X),
}
PARTS = {"nucleus": "Armillary", "membrane": "Pawprints", "cytoplasm": ("Endgame", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ivy", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Space", 5), ("Firefly", "Charge", 5), ("Beetle", "Mass", 4), ("Swallow", "Time", 4))]
HIVES = []
