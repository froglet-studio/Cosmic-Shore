"""A lace collar that has got out of hand, and the face on top of it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "lastpigeon"
SEED = 3171
NAME = "There Is a Whole Pigeon in There Somewhere"
DESCRIPTION = "It was a small one to begin with. Then somebody at court had one a little bigger, and that was that. It takes forty yards of linen and a bucket of starch and two people with hot irons, and when it is on she can not see her feet, or the floor, or her dinner. They pass her soup over the edge on a spoon with a handle as long as a boat hook. Things roll in. Fly out along any fold, they are as big as railway tunnels, and see what you find. She has been told that it suits her."
ORIGIN = {
    "maker": "somebody who had seen one that was a little bigger",
    "today": "one ribbon, up and down and up and down, and starch",
    "needs": "a fold that leans over both its neighbours",
}
G0 = 456.0
H = W.frame([0.22, 0.60, 0.77], [-0.24, 0.78, -0.58])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

FOLDS = 26
LOW = -205.0                       # how far under her chin's middle it sits


def ruff(q, t):
    """One long ribbon seen from above: t runs from her neck, 0, to the lace, 1."""
    r = 520 + 545 * t
    a = FOLDS * q
    k = t ** 0.55
    turn = q + 0.62 * k / FOLDS * math.sin(2 * a)                 # the folds lean out over each other, a row of eights
    y = LOW + 118 * k * math.sin(a) + 26 * t * math.sin(3 * q + 0.4) - 60 * t * t
    p = X * math.cos(turn) * r + Z * math.sin(turn) * r + Y * y
    return p


def ribbon(w):
    n, m = FOLDS * 12, 7
    for i in range(n):
        q, q2 = math.tau * i / n, math.tau * (i + 1) / n
        for j in range(m):
            t, t2 = 0.05 + 0.95 * j / m, 0.05 + 0.95 * (j + 1) / m
            a, b, c, d = ruff(q, t), ruff(q2, t), ruff(q, t2), ruff(q2, t2)
            v = (c + d - a - b) / 2
            s = (b + d - a - c) / 2
            wide = np.linalg.norm(s)
            if wide < 12 or j == 0 and i % 2:
                continue
            w.part = "lace" if j == m - 1 else "linen"
            hue = C if j == m - 1 else B if j == m - 3 else (A if (i // 6) % 2 else W.BLUE)
            w.plate((a + b + c + d) / 4, np.cross(v, s), v, (wide * 0.96, 7, np.linalg.norm(v) * 0.97), hue)
        if i % 3 == 1:                                            # points on the lace
            w.part = "point"
            c = (ruff(q, 1.0) + ruff(q2, 1.0)) / 2
            v = W.unit(ruff(q, 1.0) - ruff(q, 0.93))
            w.plate(c + v * 15, np.cross(v, ruff(q2, 1.0) - ruff(q, 1.0)), v, (13, 6, 25), C)


at = lambda a, b, r: W.unit(Z * math.cos(a) * math.cos(b) + X * math.sin(a) * math.cos(b) + Y * math.sin(b)) * r


def face(w):
    """She is looking down her nose, because there is nowhere else to look."""
    G = G0 + 8
    w.part = "face"
    for x in (-1, 1):
        for g in range(3):                                        # heavy lids, half shut
            for j in range(6 - g):
                a = x * 0.42 + (j - (5 - g) / 2) * 0.092
                c = at(a, 0.33 + 0.090 * g - 0.012 * (j - (5 - g) / 2) ** 2, G + 10)
                w.plate(c, c, Y, (41, 17, 38), B)
        for j in range(5):
            c = at(x * 0.42 + (j - 2) * 0.092, 0.235, G + 6)
            w.plate(c, c, Y, (41, 12, 42), C if j == 2 else A)
        for j in range(7):                                        # one brow up
            a = x * 0.42 + (j - 3) * 0.085
            c = at(a, 0.68 + (0.10 if x > 0 else 0) - 0.012 * (j - 3) ** 2, G + 10)
            w.plate(c, c, Y + X * 0.3 * (j - 3) * -0.4, (39, 14, 20), C)
        for g in range(5):                                        # a pearl on a pearl on a pearl
            c = at(x * 1.42, 0.10, G0 + 20) - Y * (30 * g) + X * x * 14
            r = (9, 10, 12, 15, 21)[g]
            for d in W.fibonacci(8):
                d = np.asarray(d, float)
                w.plate(c + d * r * 0.7, d, W.tangent_pair(d)[0], (r, r * 0.6, r), A if g < 4 else C)
    for g in range(7):                                            # the nose, which is long
        c = at(0, 0.34 - 0.075 * g, G + 14 + 15 * g)
        w.plate(c, c + Y * 60, Y, (27 + 5 * g, 26 + 9 * g, 36), A if g < 6 else B)
    for j in range(5):                                            # a very small mouth
        c = at((j - 2) * 0.062, -0.27 - 0.016 * abs(j - 2), G + 10)
        w.plate(c, c, Y, (28, 16, 40 - 8 * abs(j - 2)), C)
    c = at(0.50, -0.10, G + 8)                                    # one spot, on purpose
    w.plate(c, c, Y, (28, 9, 28), C)
    w.part = "crown"
    for j in range(16):
        q = math.tau * j / 16
        o = X * math.cos(q) + Z * math.sin(q)
        c = Y * (G0 + 24) * 0.955 + o * 150
        w.plate(c + Y * 22, o, Y, (56, 11, 40), C)
        for g in range(3 if j % 2 else 1):
            w.plate(c + Y * (56 + 25 * g) + o * 5 * g, o, Y, (34 - 10 * g, 10, 24), C if g % 2 == 0 else B)
        if j % 2:
            w.plate(c + Y * 132 + o * 16, o, Y + X * 0.7 + Z * 0.7, (17, 17, 17), A)
    w.part = "bead"                                               # hair in rolls with beads between
    for k in range(5):
        b = 0.62 + 0.13 * k
        n = max(8, int(34 * math.cos(b)))
        for j in range(n):
            a = math.pi + math.pi * 0.80 * (2 * (j + 0.5) / n - 1)
            c = at(a, b, G0 + 20 + 8 * (k % 2))
            w.plate(c, c + Y * 100, np.cross(Y, c), (30, 30, math.tau * 0.8 * math.cos(b) * G0 / n * 0.9), C if (j + k) % 4 else A)


def pigeon(w):
    """In a fold behind her left ear, on its back, with a sprig of something."""
    q = math.tau * (17.75 / FOLDS)
    c = (ruff(q - 0.03, 0.62) + ruff(q + 0.03, 0.62)) / 2 + Y * 58
    o = W.unit(np.array([c[0], 0, c[2]]))
    s = np.cross(Y, o)
    w.part = "pigeon"
    for g in range(5):
        r = (18, 31, 35, 29, 17)[g]
        for j in range(8):
            a = math.tau * j / 8
            e = s * math.cos(a) + Y * math.sin(a)
            w.plate(c + o * (g - 2) * 24 + e * r, e, o, (r * 0.80, 9, 24), C if g % 4 else B)
    for x in (-1, 1):
        for g in range(3):
            w.plate(c + s * x * (18 + 6 * g) + Y * (36 + 13 * g) + o * (34 + 9 * g), s, Y + o * 0.8, (17 - 5 * g, 15 - 4 * g, 23), C if g < 2 else W.BLUE)
    for g in range(4):
        w.plate(c - o * (62 + 8 * g) + Y * (6 + 9 * g) + s * 6 * (-1) ** g, Y, -o + Y + s * (-1) ** g, (9, 5, 26), A)
    for k in range(9):                                            # and nine peas that got away
        q = math.tau * ((3.75 + 2 * k + (k > 4)) / FOLDS)
        p = ruff(q, 0.35 + 0.06 * (k % 5)) + Y * 26
        for d in W.fibonacci(8):
            d = np.asarray(d, float)
            w.plate(p + d * 10, d, W.tangent_pair(d)[0], (13, 8, 13), A if k % 3 else B)


def soup(w):
    """The spoon comes in over the edge."""
    w.part = "spoon"
    tip = at(0.06, -0.20, G0 + 165)
    end = Z * 1070 + X * 210 + Y * 60
    v = W.unit(end - tip)
    n = np.cross(v, X)
    n = n if n @ Y > 0 else -n
    side = np.cross(n, v)
    for g in range(3):
        for j in range((1, 6, 11)[g]):
            a = math.tau * j / (1, 6, 11)[g]
            e = side * math.cos(a) + v * math.sin(a) * 1.3
            w.plate(tip + e * 21 * g + n * (4 * g * g - 16), n - W.unit(e + n * 1e-6) * 0.35 * g, np.cross(n, e) if g else v, (23, 8, 25), C if g == 2 else A)
    long = np.linalg.norm(end - tip) - 60
    for g in range(13):
        w.plate(tip + v * (58 + long * (g + 0.5) / 13), n, v, (17 + 5 * (g == 12), 11, long / 13 * 0.96), C if g % 3 else W.BLUE)
    w.part = "people"
    e = end - v * 20
    u = W.unit(Y + 0.0 * e)
    for k in range(3):                                            # three to hold it, standing on the lace
        q = math.atan2(end[2], end[0]) + (0.0, 0.12, -0.12)[k]
        q = (math.floor(q * FOLDS / math.tau) + 0.25) * math.tau / FOLDS + (0, 1, -1)[k] * math.tau / FOLDS
        p = ruff(q, 0.80) + Y * 6
        person(w, p, Y, -p + Y * (p @ Y), (B, A, C)[k], (C, B, A)[k], (2.3, 2.3), 1.35)
    for k in range(9):                                            # and more who are only looking for something
        q = (3 * k + 2.25) * math.tau / FOLDS
        p = ruff(q, 0.55 + 0.1 * (k % 3)) + Y * 6
        if p @ Z > 700:
            continue
        o = W.unit(np.array([p[0], 0, p[2]]))
        person(w, p, Y, np.cross(Y, o) * (-1) ** k, (A, B, C)[k % 3], (C, A, B)[k % 3], ((0.4, 0.4), (2.4, 0.5), (1.2, 1.2))[k % 3], 1.15)


def gown(w):
    """What there is underneath, as far as anybody knows."""
    w.part = "gown"
    for g in range(7):
        r = 330 + 34 * g + 10 * g * g * 0.4
        y = -(440 + 72 * g)
        if r * r + y * y > 1100 ** 2 or r * r + y * y < (G0 + 12) ** 2:
            r = max(r, math.sqrt(max(0, (G0 + 16) ** 2 - y * y)))
        n = 30
        for j in range(n):
            a = math.tau * (j + 0.5) / n
            o = X * math.cos(a) + Z * math.sin(a)
            p = o * r + Y * y
            if np.linalg.norm(p) > 1100:
                continue
            w.plate(p, o + Y * 0.5, Y - o * 0.5, (math.tau * r / n * 0.95, 11, 74), B if j % 3 else (C if g % 2 else W.BLUE))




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


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def core(w):
    ball(w, 38, 14, lambda lat, q: (W.BLUE, 0))


def build(w):
    face(w)
    pigeon(w)
    soup(w)
    ribbon(w)
    gown(w)
    core(w)
    land.first(w, "face", "crown", "pigeon", "spoon", "people", "bead", "lace", "point", "linen", "gown", "core")
    beds(w, G0 - 4)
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




_o = lambda q, r, y: X * math.cos(q) * r + Z * math.sin(q) * r + Y * y
_q = math.tau / FOLDS
SHOTS = {
    "whole": look(Z * 1010 + Y * 330 - X * 180, -Y * 40 + Z * 60, 110, Y),
    "face": look(Z * 900 + Y * 130 - X * 190, Y * 40 + Z * 300, 92, Y),
    "fold": look(_o(4.75 * _q, 1085, LOW + 5), _o(4.75 * _q, 500, LOW + 30), 100, Y),
    "pigeon": look(_o(17.75 * _q, 1040, LOW + 90), _o(17.75 * _q, 820, LOW + 40), 92, Y),
    "over": look(_o(9.0 * _q, 950, 160), _o(13 * _q, 800, LOW), 104, Y),
    "under": look(_o(21 * _q, 900, -520), _o(17 * _q, 640, -160), 106, Y),
}
PARTS = {"nucleus": "Nest", "membrane": "Lace", "cytoplasm": ("Petal", "clumps"), "sky": "Hewasageneral"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pitaya", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Octopus", "Space", 4), ("Deinopis", "Mass", 4), ("Macroglossum", "Charge", 4), ("TreeFrog", "Time", 4), ("Podiceps", "Space", 4))]
HIVES = []
