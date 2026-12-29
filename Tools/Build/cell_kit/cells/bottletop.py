"""Beep.
"""
import math

import numpy as np

import land
import world as W

KEY = "bottletop"
SEED = 2531
NAME = "Another Bottle Top"
DESCRIPTION = "A beach goes out from the core like a brim. Ten people in headphones are walking about on the top of it with metal detectors, and every one of them has dug a hole and found nothing much. One is holding up a bottle top. Now fly over the edge and look up from below. All the treasure is on the underneath, chests and crowns and an anchor and a whole gold ship, hanging in the sand by its keel, and one of the holes stops about a hand above it."
ORIGIN = {
    "maker": "pirates, and then a car park, and then the sea",
    "today": "nothing here was ever lost by anybody",
    "needs": "a gale, some gold, and patience",
}
G0 = 456.0
H = W.frame([-0.50, 0.70, 0.52], [0.68, 0.70, -0.22])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
IN, OUT, HALF = 500.0, 1070.0, 34.0
N = 10


def at(e, r, h=0.0):
    g = X * math.cos(e) + Z * math.sin(e)
    return g * r + Y * h, g, Z * math.cos(e) - X * math.sin(e)


def spot(k):
    """Where each of them has dug."""
    return math.tau * (k + 0.5) / N, 660.0 + 250 * (k * 3 % 4) / 3


HOLES = [at(*spot(k))[0] for k in range(N)]


def roll(p):
    return 16 * math.sin(p @ X / 88 + 0.6 * math.sin(p @ Z / 130))


def sand(w):
    w.part = "sand"
    rows = 12
    for j in range(rows):
        r = IN + (OUT - IN) * (j + 0.5) / rows
        n = round(math.tau * r / 60)
        for i in range(n):
            p, g, f = at(math.tau * (i + 0.5 * (j % 2)) / n, r)
            size = (OUT - IN) / rows * 0.95, 10, math.tau * r / n * 0.96
            if min(np.linalg.norm(p - c) for c in HOLES) > 48:
                w.plate(p + Y * (HALF + roll(p)), Y, f, size, C if roll(p) > 11.5 else W.BLUE)
            w.plate(p - Y * HALF, -Y, f, size, W.BLUE)
            if j in (1, 10) and i % 9 == 2:
                w.sow(p + Y * (HALF + 14), Y, W.BED)
                w.sow(p - Y * (HALF + 6), -Y, W.LEDGE)
    w.part = "edge"
    for i in range(96):
        p, g, f = at(math.tau * (i + 0.5) / 96, OUT + 8)
        w.plate(p, g, f, (2 * HALF + 20, 9, math.tau * OUT / 96 * 0.95), (A, W.BLUE)[i % 2])


def hunters(w):
    K = 1.75
    for k in range(N):
        e, r = spot(k)
        c, g, f = at(e, r)
        w.part = "hole"
        for i in range(10):                                      # the sides of it, and what came out
            a = math.tau * i / 10
            d = g * math.cos(a) + f * math.sin(a)
            w.plate(c + d * 45 + Y * 14, d, Y, (27, 7, 46), W.BLUE)
        for i in range(9):
            a = math.tau * i / 9
            for j in range(3):
                d = g * math.cos(a) + f * math.sin(a)
                w.plate(c - f * 104 + d * (38 - 13 * j) + Y * (HALF + 16 + 15 * j), W.unit(d + Y * 0.9), f * math.cos(a) - g * math.sin(a), (24, 9, math.tau * (38 - 13 * j) / 9 * 0.9), C)
        w.part = "people"
        hue, hat = (A, B)[k % 2], (B, C, A)[k % 3]
        p = c + f * 118 + Y * (HALF + 10)
        q = W.unit(-f + g * 0.2)
        if k % 3 == 1:                                           # holding it up to have a look
            person(w, p, Y, q, hue, hat, (2.7, 0.3), K)
            s = np.cross(Y, q)
            t = p + (Y * 128 - s * 26 + q * 14) * K
            for i in range(8):
                a = math.tau * i / 8
                w.plate(t + (s * math.cos(a) + Y * math.sin(a)) * 17, q, Y * math.cos(a) - s * math.sin(a), (14, 8, 12), C)
            w.plate(t, q, Y, (22, 7, 22), A)
        else:
            person(w, p, Y, q, hue, hat, (0.9, 1.0), K)
            s = np.cross(Y, q)
            a0, a1 = p + (Y * 62 + q * 18 + s * 14) * K, p + (q * 62 + s * 14) * K + Y * 14
            w.plate((a0 + a1) / 2, s, a1 - a0, (9, 9, np.linalg.norm(a1 - a0)), C if hue != C else A)
            for i in range(10):
                a = math.tau * i / 10
                d = q * math.cos(a) + s * math.sin(a)
                w.plate(a1 + d * 34, Y, q * math.sin(a) - s * math.cos(a), (17, 9, 19), B if hue != B else A)
        for z in (-1, 1):                                        # headphones
            w.plate(p + (Y * 81 + np.cross(Y, q) * 13 * z) * K, np.cross(Y, q), Y, (15 * K, 7 * K, 15 * K), C if hat != C else A)


def chest(w, c, u, f, hue, K=1.5):
    s = np.cross(u, f)
    for z in (-1, 1):
        w.plate(c + (f * z * 34 + u * 26) * K, f, s, (50 * K, 8 * K, 104 * K), hue)
        w.plate(c + (s * z * 52 + u * 26) * K, s, f, (50 * K, 8 * K, 60 * K), hue)
    w.plate(c + (u * 4) * K, u, s, (68 * K, 8 * K, 104 * K), hue)
    for j in range(4):                                           # the lid, thrown back
        a = 0.35 + 0.45 * j
        w.plate(c + (- f * (44 + 30 * math.sin(a)) + u * (60 + 38 * math.cos(a) - 8)) * K, W.unit(-f * math.sin(a) + u * math.cos(a)), s, (19 * K, 8 * K, 104 * K), hue)
    for i in range(15):
        w.plate(c + (s * (-38 + 19 * (i % 5)) + f * (-18 + 18 * (i // 5)) + u * (52 + 9 * (i % 3))) * K, W.unit(u + s * math.sin(i) * 0.5 + f * math.cos(2 * i) * 0.5), s, (17 * K, 6 * K, 17 * K), C)


def crown(w, c, u, hue, K):
    s, f = W.tangent_pair(u)
    for i in range(12):
        a = math.tau * i / 12
        d = s * math.cos(a) + f * math.sin(a)
        w.plate(c + (d * 38 + u * 14) * K, d, u, (18 * K, 7 * K, 26 * K), C)
        if i % 2:
            for j in range(2):
                w.plate(c + (d * (40 + 4 * j) + u * (36 + 18 * j)) * K, d, u, ((14 - 5 * j) * K, 7 * K, 18 * K), C)
            w.plate(c + (d * 46 + u * 68) * K, d, u, (11 * K, 11 * K, 11 * K), hue)


def ship(w, c, u, f):
    """Hull down to the sand by its keel, sails and all."""
    s = np.cross(u, f)
    L = 230.0
    for j in range(6):
        h = 12 + 21 * j
        wide = 58 * math.sin(math.pi / 2 * min(1, (j + 0.8) / 4.2))
        for i in range(13):
            x = (i + 0.5) / 13 * 2 - 1
            beam = wide * max(0.10, 1 - abs(x) ** 2.6)
            for z in (-1, 1):
                w.plate(c + f * x * L * (0.86 + 0.03 * j) + s * z * beam + u * (h + 26 * x ** 4), W.unit(s * z - u * 0.35 + f * x * 0.6), f, (20, 8, 2 * L / 13 * 0.95), C if j % 3 else B)
    for i in range(9):
        w.plate(c + f * (-160 + 40 * i) + u * 124, u, f, (82 * (1 - abs(i - 4) / 7), 8, 37), W.BLUE)
    for m, (x, tall) in enumerate(((-105, 230), (20, 280), (130, 210))):
        for j in range(7):
            w.plate(c + f * x + u * (130 + tall * (j + 0.5) / 7), f, u, (12, 12, tall / 7 * 0.95), W.BLUE)
        for y in range(2):
            wide, drop = 86 - 22 * y, tall * 0.36
            base = 165 + (drop + 14) * y
            for j in range(4):
                for i in range(4):
                    b = math.sin(math.pi * (j + 0.5) / 4) * 26
                    w.plate(c + f * (x + 12 + b) + s * wide * ((i + 0.5) / 2 - 1) + u * (base + drop * (j + 0.5) / 4), W.unit(f + u * 0.5 * math.cos(math.pi * (j + 0.5) / 4)), s, (drop / 4 * 0.93, 6, wide / 2 * 0.94), A if (i + j) % 2 or m == 1 else W.BLUE)


def treasure(w):
    u = -Y
    w.part = "treasure"
    c, g, f = at(spot(4)[0], 790, -HALF - 6)
    ship(w, c, u, f)
    for k in range(N):
        if k in (4, ):
            continue
        e, r = spot(k)
        c, g, f = at(e + 0.05, r + 20, -HALF - 6)
        if k % 3 == 0:
            chest(w, c, u, g, (B, A)[k % 2])
            crown(w, at(e + 0.24, 1000 - 0.35 * (r - 660), -HALF - 6)[0], u, A, 1.0)
        elif k % 3 == 1:
            crown(w, c, u, B, 1.7)
            chest(w, at(e - 0.20, 620, -HALF - 6)[0], u, f, A)
        else:                                                    # an anchor
            for j in range(6):
                w.plate(c + u * (20 + 32 * j), g, u, (17, 17, 30), A)
            for i in range(11):
                a = math.pi * (i + 0.5) / 11
                w.plate(c + u * (96 - 78 * math.sin(a)) + f * 82 * math.cos(a), g, f * math.sin(a) + u * math.cos(a), (17, 17, 24), A)
            w.plate(c + u * 178, g, f, (17, 17, 96), A)
            for i in range(8):
                a = math.tau * i / 8
                w.plate(c + u * (222 + 18 * math.sin(a)) + f * 18 * math.cos(a), g, u * math.cos(a) - f * math.sin(a), (10, 10, 14), B)
    for i in range(60):                                          # loose change
        e = i * 2.39996
        r = 560 + 470 * ((i * 7 % 60) / 60)
        p, g, f = at(e, r, -HALF - 15)
        w.plate(p, W.unit(u + g * math.sin(i) * 0.6), f, (23, 7, 23), C)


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


def core(w):
    """The sun going down on one side of it and coming up on the other."""
    ball(w, 30, 12, lambda lat, q: ((C, 4) if lat > 0 and int(q / math.tau * 24) % 2 else (W.BLUE, 0)) if abs(lat) < 1.0 else ((C, 4) if lat > 0 else (B, 4)))


def build(w):
    treasure(w)
    hunters(w)
    core(w)
    sand(w)
    land.first(w, "people", "treasure", "hole", "core", "sand", "edge")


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


E4 = spot(4)[0]
SHOTS = {
    "whole": look(Y * 640 + at(1.2, 860)[0], at(1.2, 200)[0], 96),
    "below": look(-Y * 720 + at(E4 - 0.7, 760)[0], at(E4, 520, -40)[0], 96, -Y),
    "ship": look(at(E4 - 0.42, 1010, -330)[0], at(E4, 780, -170)[0], 90, -Y),
    "beep": look(at(spot(0)[0] + 0.02, 1040, 230)[0], at(spot(0)[0] + 0.07, 690, 70)[0], 86),
    "bottletop": look(at(spot(1)[0] - 0.20, spot(1)[1] - 40, 220)[0], at(spot(1)[0] + 0.12, spot(1)[1], 170)[0], 88),
    "chests": look(at(spot(6)[0] - 0.45, 860, -240)[0], at(spot(6)[0], 700, -60)[0], 92, -Y),
}
PARTS = {"nucleus": "Peel", "membrane": "Giveitabang", "cytoplasm": ("Waiting", "streams"), "sky": "Whichwayisit"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "SeaPen", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Hare", "Time", 4), ("Ray", "Mass", 3), ("Firefly", "Charge", 5))]
HIVES = []
