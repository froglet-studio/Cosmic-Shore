"""A tin of sardines with the lid rolled half way back, and the core lying in the row where the third one was.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "sameschool"
SEED = 1999
NAME = "They Were All at the Same School"
DESCRIPTION = "Nobody has got any room, and nobody is making a fuss. They are lying head to tail, very neatly, in their best oil, the way they were put. The core is in the third place along. There was somebody there. Nobody has said anything about that either. Over the top the lid is going back, all in one curl, round and round the key, with a noise like a small saw, and there is a light coming in, and the shadow of a fork. Fly along between two of them, from a tail to a head and round. They used to do this in the sea, you know. There were nine million of them, all turning at once, and nobody ever bumped into anybody. It is not so different. Budge up."
ORIGIN = {
    "maker": "a factory in Portugal, with a picture of a lady on the front",
    "today": "there is toast on, and a cat who has heard the key",
    "needs": "a road between long smooth sides, under a roof that is rolling itself up",
}
TIN, FISH, OIL = W.TEAMS
X = W.unit([0.93, 0.10, -0.35])
Y = W.unit(np.array([0.10, 0.62, 0.78]) - X * float(np.array([0.10, 0.62, 0.78]) @ X))
Z = np.cross(X, Y)
if Z[2] < 0:
    Z = -Z
UP = np.array([0.0, 1.0, 0.0])
LX, LZ, DEEP = 760.0, 640.0, -430.0


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1130):
    return lo < np.linalg.norm(p) < hi


def tin(w):
    """The tin: a ribbed floor, a wall with round corners and a rolled rim, and nothing on top as far as the curl."""
    for i in range(-11, 12):
        for j in range(-9, 10):
            x, z = i * 68.0, j * 70.0
            if (abs(x) / LX) ** 6 + (abs(z) / LZ) ** 6 > 1:
                continue
            p = at(x, DEEP - 60 + (12 if j % 3 == 0 else 0), z)
            if ok(p):
                w.part = "tin"
                w.plate(p, Y, X, (65, 5, 64), W.BLUE if j % 3 == 0 else TIN)
    n = 74
    for j in range(n):
        f = math.tau * (j + 0.5) / n
        c, s = math.cos(f), math.sin(f)
        k = (abs(c) ** 6 + abs(s) ** 6) ** (-1 / 6)
        x, z = LX * c * k, LZ * s * k
        nx, nz = c * abs(c) ** 4 / LX, s * abs(s) ** 4 / LZ
        m = W.unit(X * nx + Z * nz)
        g = np.cross(Y, m)
        long = 62 if abs(x) < 600 and abs(z) < 500 else 70
        for i in range(5):
            if z > 560 and i > 2 and abs(x) < 520:                           # low in front
                continue
            p = at(x * 1.03, DEEP - 10 + 88 * i, z * 1.03)
            if ok(p):
                w.part = "wall"
                w.plate(p, m, Y, (long, 6, 83), W.BLUE if i == 4 or j % 3 == 0 else TIN)


def lid(w):
    """The lid, rolling back from the right to the left round the key: a flat part still on, then a curl of two and a half turns."""
    y0, x0 = 70.0, -330.0
    for i in range(6):
        x = -700 + 66 * i
        for j in range(-8, 9):
            p = at(x, y0, j * 70.0)
            if ok(p) and (abs(x) / LX) ** 6 + (abs(j * 70) / LZ) ** 6 < 1:
                w.part = "lid"
                w.plate(p, Y, X, (66, 5, 62), W.BLUE if j in (-8, 8) or (i + j) % 7 == 0 else TIN)
    c = np.array([x0, y0 + 212.0])
    a, r = -math.pi / 2, 212.0
    while r > 60:
        step = 58 / r
        a2 = a + step / 2
        for j in range(-8, 9):
            p = at(c[0] + r * math.cos(a2), c[1] + r * math.sin(a2), j * 70.0)
            if ok(p):
                n = X * math.cos(a2) + Y * math.sin(a2)
                w.part = "curl"
                w.plate(p, n, np.cross(Z, n), (66, 5, 54), W.BLUE if abs(j) == 8 else TIN)
        a += step
        r -= 0.12 * 58
    for j in range(-15, 13):                                                 # the key through the middle of it, with a loop at the near end
        for e in range(5):
            f = math.tau * e / 5
            p = at(c[0] + 26 * math.cos(f), c[1] + 26 * math.sin(f), 60 + j * 56.0)
            if ok(p):
                w.part = "key"
                w.plate(p, X * math.cos(f) + Y * math.sin(f), Z, (28, 25, 52), OIL)
    for e in range(26):
        f = math.tau * e / 26
        p = at(c[0], c[1], 850) + (X * 1.5 * math.cos(f) + Z * 0.8 * math.sin(f)) * 105
        g = W.unit(X * -1.5 * math.sin(f) + Z * 0.8 * math.cos(f))
        if ok(p):
            w.part = "key"
            w.plate(p, Y, g, (38, 30, 34), OIL if e % 5 else W.BLUE)


def fish(w, x, turn, bend):
    """One sardine on its side: a long spindle of scales, a row of spots, a gill, an eye, a small fin and a forked tail."""
    L = 600.0
    for i in range(19):
        t = (i + 0.5) / 19
        z = turn * (-L + 2 * L * t)
        half = 128 * (math.sin(math.pi * min(1.0, 0.12 + 0.86 * t) ** 0.9)) ** 0.75 * (1.0 if t < 0.72 else 1.0 - 1.9 * (t - 0.72)) + 8
        cx = x + bend * 40 * math.sin(math.pi * t * 1.4)
        for e in range(12):
            f = math.tau * (e + 0.5 * (i % 2)) / 12
            p = at(cx + half * 0.92 * math.cos(f), -230 + half * 0.92 * math.sin(f), z)
            if not ok(p, 440):
                continue
            n = W.unit(X * math.cos(f) + Y * math.sin(f))
            up = math.sin(f)
            colour = W.BLUE if up < -0.3 or i in (4, 12) else FISH
            if 0.5 < up < 0.8 and i % 3 == 0 and i > 5:
                colour = OIL
            w.part = "fish"
            w.plate(p, n, Z, (math.tau * half * 0.92 / 12 * 0.92, 10, 2 * L / 19 * 0.94), colour)
        if i == 2:
            for s in (-1, 1):
                p = at(cx + s * 0, -230 + half * 0.92 + 16, z)
                if ok(p, 440):
                    w.part = "eye"
                    w.plate(p, Y, Z, (44, 14, 44), OIL)
                    break
    for s in (-1, 1):
        for i in range(4):
            z = turn * (L + 20 + 36 * i)
            p = at(x + s * (18 + 26 * i), -230, z)
            if ok(p):
                w.part = "tail"
                w.plate(p, Y, W.unit(Z * turn + X * s * 0.7), (40 - 5 * i, 10, 46), FISH)


def oil(w):
    """The oil: drops of every size, a bay leaf, peppercorns, and a slice of lemon."""
    rng = np.random.default_rng(SEED)
    for k in range(38):
        c = at(rng.uniform(-690, 690), rng.uniform(-120, 60), rng.uniform(-560, 560))
        R = rng.uniform(13, 34)
        if not ok(c, 490):
            continue
        for d in W.fibonacci(8 if R < 22 else 14):
            w.part = "oil"
            w.plate(c + d * R, d, W.tangent_pair(d)[0], (R, 17, R), OIL if k % 4 else W.BLUE)
    for i in range(6):
        for s in (-1, 1):
            for q in range(2):
                wide = 74 * math.sin(math.pi * (i + 0.7) / 6.6)
                p = at(520 + s * wide * (0.28 + 0.5 * q), 40 + 20 * q, -330 + 62 * i)
                if ok(p):
                    w.part = "bay"
                    w.plate(p, W.unit(Y - X * s * 0.4), Z, (wide * 0.5, 9, 57), OIL)


def build(w):
    for x, turn, bend in ((-585, 1, 0.3), (-315, -1, -0.5), (315, 1, 0.4), (585, -1, -0.3)):
        fish(w, x, turn, bend)
    lid(w)
    tin(w)
    oil(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "fish", "tail", "key", "curl", "lid", "wall", "bay", "tin", "oil")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "curl": eye(at(560, 520, 620), at(-330, 160, 0), 104),
    "between": eye(at(450, 60, 800), at(440, -260, -200), 100),
    "whole": eye([330, 640, 790], [60, -90, 0], 112),
    "over": eye(Y * 960 + X * 330, Y * -100 + X * 120, 104, -Z),
}
PARTS = {"nucleus": "Koi", "membrane": "Lidwasloose", "cytoplasm": ("Minnow", "even"), "sky": "River"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 2), ("Gull", "Space", 4), ("Krill", "Time", 5), ("Crab", "Charge", 3))]
HIVES = []
