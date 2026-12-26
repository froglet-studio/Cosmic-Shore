"""It was the only one, and it was in the way.
"""
import math

import numpy as np

import land
import world as W

KEY = "mowing"
SEED = 2251
NAME = "Round the Daisy"
DESCRIPTION = "Somebody is mowing the inside of a hoop, up and down in proper stripes, with the cuttings flying over a shoulder and the long grass still to do on the far side. The core is the head of a daisy as tall as a house. There was only the one, so the mower has gone carefully round it, and a ring of long grass has been left standing about its foot. Fly along the stripes, then in among the petals."
ORIGIN = {
    "maker": "one person with a mower and most of a Sunday",
    "today": "grass here grows as long as it likes, and nothing has ever cut it",
    "needs": "a lawn that never ends, and a soft heart",
}
G0 = 456.0
H = W.frame([0.88, 0.22, 0.42], [-0.30, 0.94, 0.14])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]                              # Y is the axle of the hoop
A, B, C = W.TEAMS                                                # grass, petals, everything somebody bought
RL = 1018.0
LANES, WIDE = 10, 68.0
ROOT = 0.0                                                       # where round the hoop the daisy grows
FACE = -(X * math.cos(ROOT) + Z * math.sin(ROOT))                # the way the daisy looks
HERE = 1.15                                                      # how far the mower has got


def at(e, y, h=0.0):
    """(place, up off the lawn, on round the hoop, across it)"""
    g = X * math.cos(e) + Z * math.sin(e)
    return g * (RL - h) + Y * y, -g, Z * math.cos(e) - X * math.sin(e), Y


def lane(j):
    return (j - (LANES - 1) / 2) * WIDE


def long(j, e):
    """Is it still long here?"""
    s = math.remainder(e - ROOT, math.tau) * RL
    if math.hypot(s, lane(j)) < 150:
        return True                                              # left for the daisy
    if j == 2 and abs(math.remainder(e - 4.0, math.tau)) < 0.10:
        return True                                              # missed a bit
    return j > 6 or (j == 6 and HERE < e % math.tau)


def lawn(w):
    n = 84
    rng = np.random.default_rng(SEED)
    for j in range(LANES):
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            p, u, f, s = at(e, lane(j))
            tall = long(j, e)
            w.part = "turf"
            w.plate(p, u, f, (WIDE * 0.95, 10, math.tau * RL / n * 0.95), A if (j % 2 == 0 and not tall) else W.BLUE)
            if (i * 3 + j * 5) % 17 == 0 and not tall:
                w.sow(p + u * 6, u, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
            if not tall:
                continue
            w.part = "long"
            for a, b in ((-18, -20), (18, -2), (-10, 18)):
                h = rng.uniform(62, 104)
                v = W.unit(u + s * rng.uniform(-0.24, 0.24) + f * rng.uniform(-0.1, 0.34))
                w.plate(p + s * a + f * b + u * 7 + v * h * 0.5, f, v, (10, 5, h), A)


def mower(w):
    K = 1.9
    e = HERE + 0.02
    p, u, f, s = at(e, lane(6), 8)
    P = lambda x, y, z: p + (s * x + f * y + u * z) * K
    w.part = "mower"
    w.plate(P(0, 0, 14), u, f, (36 * K, 15 * K, 46 * K), C)
    w.plate(P(0, 0, 27), u, f, (20 * K, 10 * K, 22 * K), W.BLUE)
    for x in (-1, 1):
        for y in (-18, 18):
            for q in range(6):
                a = math.tau * q / 6
                d = f * math.cos(a) + u * math.sin(a)
                w.plate(P(x * 23, y, 9) + d * 8 * K, d, np.cross(s, d), (6 * K, 4 * K, 8 * K), B)
        w.plate(P(x * 13, -45, 38), s, W.unit(-f * 48 + u * 38), (4 * K, 4 * K, 54 * K), W.BLUE)
    w.plate(P(0, -70, 57), u, s, (5 * K, 5 * K, 34 * K), C)
    for k in range(3):                                           # the box
        w.plate(P(0, -30 - 8 * k, 15 + 4 * k), f, u, (30 * K, 4 * K, 18 * K), C)
    w.part = "mower"
    q = at(e - 92 * K / RL, lane(6), 8)
    person(w, q[0], q[1], q[2], C, B, (1.2, 1.2), 1.75)
    w.part = "cut"                                               # cuttings
    rng = np.random.default_rng(3)
    for m in range(3):
        for i in range(26):
            t = (i + 0.5) / 26
            side = (m - 1) * 0.55 - 0.9
            c = P(0, 0, 26) + (-f * (150 + 50 * m) * t * 2.6 + s * side * 230 * t + u * (4 * t * (1 - t) * (210 + 40 * m)))
            v = W.unit(rng.normal(size=3))
            w.plate(c, W.unit(np.cross(v, u)), v, (9, 5, 26), A)


def daisy(w):
    base = -FACE
    s1 = Y
    s2 = np.cross(FACE, Y)
    w.part = "petal"
    for ring, (n, out, droop) in enumerate(((17, 800, 0.10), (17, 730, 0.36))):
        for k in range(n):
            a = math.tau * (k + 0.5 * ring) / n
            g = s1 * math.cos(a) + s2 * math.sin(a)
            t = np.cross(FACE, g)
            m = 9
            for i in range(m):
                q = (i + 0.5) / m
                r = 440 + (out - 440) * q
                lift = 100 - 90 * ring + 60 * math.sin(math.pi * q * 0.8) - (110 + 190 * droop) * q ** 2
                slope = (60 * math.pi * 0.8 * math.cos(math.pi * q * 0.8) - 2 * (110 + 190 * droop) * q) / (out - 440)
                v = W.unit(g + FACE * slope)
                wide = 128 * (0.55 + 0.45 * math.sin(math.pi * min(1, q * 1.15) ** 0.8)) * (1 - 0.62 * max(0, q - 0.8) / 0.2)
                for x in (-1, 0, 1):
                    w.plate(g * r + FACE * lift + t * x * wide / 3 + FACE * (-9 if x == 0 else 0), np.cross(v, t), v, (wide / 3 * 0.93, 7, (out - 440) / m * 0.95), B if (x or i < 7) else W.BLUE)
    w.part = "eye"                                               # the yellow of it, in two sets of spirals
    n = 760
    for i in range(n):
        z = 1 - 1.12 * (i + 0.5) / n
        a = i * math.pi * (3 - math.sqrt(5))
        r = math.sqrt(1 - z * z)
        d = FACE * z + (s1 * math.cos(a) + s2 * math.sin(a)) * r
        t = W.unit(np.cross(d, FACE))
        h = 26 if i < 170 else 44
        w.plate(d * (G0 + h / 2 - 12), t, d, (28, 24, h), C)
        if i % 24 == 7:
            w.sow(d * (G0 + h - 10), d, (W.BED, W.CLIMB, W.LEDGE)[i // 24 % 3])
    w.part = "cup"
    for j in range(9):
        c = math.pi * 0.53 + j * 0.166
        r = G0 * math.sin(c)
        m = max(5, round(math.tau * r / 92))
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m
            g = s1 * math.cos(a) + s2 * math.sin(a)
            d = FACE * math.cos(c) + g * math.sin(c)
            w.plate(d * (G0 - 12), d, np.cross(FACE, g), (0.166 * G0 * 0.94, 9, math.tau * r / m * 0.94), A if (i + j) % 2 else W.BLUE)
    w.part = "stem"
    for j in range(11):
        h = 462 + (RL - 470) * (j + 0.5) / 11
        bend = s2 * 26 * math.sin(math.pi * (h - 460) / 555)
        for i in range(8):
            a = math.tau * (i + 0.5 * (j % 2)) / 8
            g = s1 * math.cos(a) + s2 * math.sin(a)
            w.plate(base * h + bend + g * 34, g, base, (25, 8, 47), A)
    for a in (0.7, 3.9):                                         # two leaves at the foot
        g = s1 * math.cos(a) + s2 * math.sin(a)
        t = np.cross(base, g)
        for i in range(7):
            q = (i + 0.5) / 7
            wide = 80 * math.sin(math.pi * (0.12 + 0.8 * q))
            for x in (-1, 1):
                w.plate(base * (900 - 190 * q + 120 * q * q) + g * (50 + 230 * q) + t * x * wide * 0.27, W.unit(base + t * x * 0.25), W.unit(g - base * (0.8 - q)), (wide * 0.5, 7, 34), A)


def garden(w):
    """Somebody in a deckchair, a table, a shed and a washing-up bowl of a sun hat."""
    w.part = "chair"
    for e, y, hue in ((2.35, lane(1), B), (2.55, lane(3), C)):
        p, u, f, s = at(e, y, 6)
        K = 2.1
        P = lambda a, b, c: p + (s * a + f * b + u * c) * K
        for i in range(8):                                       # the canvas sags
            t = (i + 0.5) / 8
            c = P(0, -34 + 74 * t, 16 + 58 * (t - 0.32) ** 2 * 2.1)
            v = W.unit(f * 74 + u * 58 * 2.1 * 2 * (t - 0.32))
            w.plate(c, np.cross(v, s), v, (40 * K, 3 * K, 9.4 * K), hue if i % 2 else W.BLUE)
        for x in (-1, 1):
            w.plate(P(x * 23, 4, 26), s, W.unit(f * 70 + u * 50), (4 * K, 4 * K, 96 * K), W.BLUE)
            w.plate(P(x * 27, 4, 20), s, W.unit(f * 60 - u * 44), (4 * K, 4 * K, 74 * K), W.BLUE)
        w.plate(P(0, 5, 37), W.unit(u - f * 0.5), W.unit(f + u * 0.6), (25 * K, 15 * K, 32 * K), A)
        w.plate(P(0, -22, 32), u, f, (22 * K, 10 * K, 30 * K), W.BLUE)
        w.plate(P(0, 25, 58), W.unit(u - f * 0.4), s, (17 * K, 17 * K, 17 * K), W.BLUE)
        w.plate(P(0, 27, 70), u, f, (36 * K, 5 * K, 36 * K), hue)
    w.part = "shed"
    p, u, f, s = at(3.15, lane(1), 6)
    P = lambda a, b, c: p + s * a + f * b + u * c
    for k in range(7):
        h = 15 + 29 * k
        for x in (-1, 1):
            w.plate(P(x * 88, 0, h), s, f, (27, 9, 232), B if k % 2 else W.BLUE)
            w.plate(P(0, x * 118, h) if x > 0 or k > 5 else P(-55, x * 118, h), f, s, (27, 9, 166 if x > 0 or k > 5 else 58), B if k % 2 else W.BLUE)
    for x in (-1, 1):
        for i in range(4):
            w.plate(P(x * 52, -96 + 64 * i, 236), W.unit(u * 110 + s * x * 62), f, (124, 9, 60), C)
    for q in range(5):                                           # its door, open
        w.plate(P(32 + 16 * q, -132 - 11 * q, 92), W.unit(f + s * 0.7), u, (17, 7, 172), C)


def build(w):
    lawn(w)
    mower(w)
    daisy(w)
    garden(w)
    land.first(w, "mower", "chair", "shed", "petal", "stem", "eye", "cup", "cut", "turf", "long")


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
    "whole": look(Y * 940 + FACE * 330, Y * 0.0 - FACE * 60, 96, FACE),
    "mower": look(at(HERE + 0.24, lane(4), 170)[0], at(HERE - 0.12, lane(6), 80)[0], 82, at(HERE, 0)[1]),
    "daisy": look(FACE * 760 + Y * 700, -FACE * 60, 88, FACE),
    "petals": look(FACE * 330 + Y * 860, FACE * 40 + Y * 100 + np.cross(FACE, Y) * 180, 92, FACE),
    "garden": look(at(1.95, lane(4), 190)[0], at(2.75, lane(1), 60)[0], 86, at(2.3, 0)[1]),
    "stripes": look(at(3.75, 150, 170)[0], at(4.5, -40, 90)[0], 90, at(4.0, 0)[1]),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Pinwheels", "cytoplasm": ("Pappus", "streams"), "sky": "Pencil"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "Foxglove", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Space", 3), ("Beetle", "Mass", 4), ("Swallow", "Charge", 5), ("Silkmoth", "Time", 4))]
HIVES = []
