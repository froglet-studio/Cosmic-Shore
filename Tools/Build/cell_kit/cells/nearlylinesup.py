"""Do not look behind the wardrobe.
"""
import math

import numpy as np

import land
import world as W

KEY = "nearlylinesup"
SEED = 2381
NAME = "It Nearly Lines Up"
DESCRIPTION = "The inside of a great hoop is being papered, one long strip at a time, all the way round. The pattern is a big flower on a curling stem, and it has to meet at every join. At one join it does not, by about a hand, and everything after it is wrong too. The last strip has let go at the top and is coming down over the person who was holding it. The core is the lampshade, with the light still on. Follow the flowers round until you find the bad join."
ORIGIN = {
    "maker": "two people who said they did not need to measure",
    "today": "walls here grow their own patterns and never have a join",
    "needs": "paste, a ladder, and somebody to say it looks fine",
}
G0 = 456.0
H = W.frame([0.34, 0.90, 0.26], [0.90, -0.40, 0.18])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]                              # Y is the way across the hoop: floor to ceiling
A, B, C = W.TEAMS
R, TALL = 1062.0, 330.0                                          # the wall, and half its height
N = 16                                                           # strips of paper there is room for
DONE = 12                                                        # how many are up
BAD = 7                                                          # the one that was hung wrong
STEP = math.tau / N


def at(e, h=0.0, inn=0.0):
    """(place on the wall, inward, on round the wall)"""
    g = X * math.cos(e) + Z * math.sin(e)
    return g * (R - inn) + Y * h, -g, Z * math.cos(e) - X * math.sin(e)


def slip(k):
    return 74.0 if k >= BAD else 0.0


def paper(w):
    wide = STEP * R
    for k in range(DONE):
        e0 = STEP * (k + 0.5)
        hue, leaf = B, A
        w.part = "paper"
        rows = 11
        for j in range(rows):
            h = -TALL + 2 * TALL * (j + 0.5) / rows
            for i in range(6):
                p, u, f = at(e0 + STEP * ((i + 0.5) / 6 - 0.5), h)
                w.plate(p, u, f, (2 * TALL / rows * 0.95, 7, wide / 6 * 0.95), W.BLUE)
        w.part = "pattern"
        turn = 330.0                                             # how far down before it comes again
        for m in range(-2, 3):
            mid = m * turn + slip(k) + (turn / 2 if k % 2 else 0)
            if abs(mid) < TALL - 40:                             # the flower
                c, u, f = at(e0, mid, 12)
                for i in range(7):
                    a = math.tau * i / 7
                    d = f * math.cos(a) + Y * math.sin(a)
                    w.plate(c + d * 45, u, d, (31, 9, 34), hue)
                    w.plate(c + d * 87, u, d, (56, 9, 46), hue)
                    w.plate(c + d * 121 + u * 2, u, d, (34, 9, 17), C)
                w.plate(c + u * 9, u, f, (44, 13, 44), C)
        for m in range(-2, 2):                                   # the stem, which goes from flower to flower across the joins
            wave = lambda x: m * turn + slip(k) + turn / 4 * (1 - math.cos(math.pi * (k + x)))
            for i in range(14):
                x0, x1 = i / 14 - 0.5, (i + 1) / 14 - 0.5
                if abs(x0 + x1) < 0.62 or abs(wave(x0)) > TALL - 14 or abs(wave(x1)) > TALL - 14:
                    continue
                p, u, f = at(e0 + STEP * (x0 + x1) / 2, (wave(x0) + wave(x1)) / 2, 11)
                v = at(e0 + STEP * x1, wave(x1), 11)[0] - at(e0 + STEP * x0, wave(x0), 11)[0]
                w.plate(p, u, v, (24, 9, np.linalg.norm(v) * 0.95), leaf)
            for z in (-1, 1):                                    # and a leaf either side of it
                x = 0.40 * z
                h = wave(x)
                p, u, f = at(e0 + STEP * x, h, 11)
                g = W.unit(at(e0 + STEP * (x + 0.02), wave(x + 0.02), 11)[0] - at(e0 + STEP * (x - 0.02), wave(x - 0.02), 11)[0])
                up = np.cross(u, g) * z
                v = W.unit(up + g * 0.5 * z)
                if abs(h + 130 * (v @ Y)) > TALL - 20 or abs(h) > TALL - 30:
                    continue
                for j in range(4):
                    q = (j + 0.5) / 4
                    w.plate(p + v * (20 + 104 * q), u, v, (52 * math.sin(math.pi * (0.16 + 0.76 * q)), 9, 25), leaf)

def bare(w):
    """What is under it, and still to do."""
    w.part = "plaster"
    rng = np.random.default_rng(SEED)
    for k in range(DONE, N):
        for j in range(9):
            for i in range(5):
                if rng.random() < 0.10:
                    continue
                p, u, f = at(STEP * (k + (i + 0.5) / 5), -TALL + 2 * TALL * (j + 0.5) / 9)
                w.plate(p, u, f, (2 * TALL / 9 * 0.93, 7, STEP * R / 5 * 0.93), W.BLUE)
    w.part = "rail"                                              # skirting, and the rail along the top
    n = 96
    for z in (-1, 1):
        for i in range(n):
            p, u, f = at(math.tau * (i + 0.5) / n, z * (TALL + 24), 9)
            w.plate(p, u, f, (34, 20, math.tau * R / n * 0.94), C if z < 0 else W.BLUE)
            p, u, f = at(math.tau * (i + 0.5) / n, z * (TALL + 10), 60)
            if z < 0:
                w.plate(p, Y, f, (100, 8, math.tau * (R - 60) / n * 0.93), W.BLUE)
                if i % 4 == 1:
                    w.sow(p + Y * 5, Y, (W.BED, W.CLIMB, W.LEDGE)[i // 4 % 3])


def falling(w):
    """The last one, on its way down."""
    w.part = "falling"
    e0 = STEP * (DONE + 0.5)
    pts = [(-TALL, 8)]
    for i in range(1, 9):
        pts.append((-TALL + 46 * i, 8 + 0.6 * i * i))
    h, d = pts[-1]
    for i in range(1, 15):                                       # over the top and down
        a = i / 14 * 3.5
        pts.append((h + 62 * math.sin(a) + 22 * i / 14, d + 92 * (1 - math.cos(a)) + 3 * i))
    for n, ((h1, d1), (h2, d2)) in enumerate(zip(pts, pts[1:])):
        for i in range(6):
            x = (i + 0.5) / 6 - 0.5
            p1, u, f = at(e0 + STEP * x, h1, d1)
            p2 = at(e0 + STEP * x, h2, d2)[0]
            v = p2 - p1
            w.plate((p1 + p2) / 2, np.cross(f, v), f, (np.linalg.norm(v) * 0.94, 7, STEP * R / 6 * 0.94), B if i in (2, 3) and n % 5 in (1, 2, 3) else A if i in (0, 5) and n % 4 == 1 else C if n % 9 == 8 else W.BLUE)


def ladder(w, e, lean, high):
    """Two legs and the rungs, up the wall."""
    w.part = "ladder"
    f = at(e)[2]
    foot, head = at(e, -TALL + 20, 60 + lean)[0], at(e, -TALL + 20 + high, 34)[0]
    v = W.unit(head - foot)
    long = np.linalg.norm(head - foot)
    for z in (-1, 1):
        for i in range(5):
            w.plate(foot + v * long * (i + 0.5) / 5 + f * z * 34, f, v, (11, 11, long / 5 * 0.95), C)
    n = int(long / 36)
    for i in range(n):
        w.plate(foot + v * long * (i + 0.7) / n, np.cross(f, v), f, (8, 14, 56), C)
    return foot, v, long


def hands(w):
    e = STEP * (DONE + 0.5)
    foot, v, long = ladder(w, e + 0.02, 190, 330)
    w.part = "people"
    p, u, f = at(e + 0.02, -TALL + 20, 0)
    person(w, foot + v * long * 0.52 + u * 24, Y, -u, C, A, (2.6, 2.7), 1.5)
    p, u, f = at(e + 0.10, -TALL + 20, 235)
    person(w, p, Y, W.unit(-u - f * 0.4), A, C, (2.3, 0.3), 1.6)     # underneath, being helpful
    e2 = STEP * (BAD + 0.02)
    p, u, f = at(e2 - 0.10, -TALL + 20, 170)
    person(w, p, Y, -u + f * 0.4, C, B, (0.2, 1.2), 1.7)             # has seen it
    p, u, f = at(e2 - 0.24, -TALL + 20, 150)
    person(w, p, Y, W.unit(f - u * 0.5), A, C, (0.1, 0.1), 1.7)      # is not going to say
    w.part = "table"                                             # paste and a bucket, and the next strip
    p, u, f = at(STEP * (DONE + 2.1), -TALL + 20, 120)
    for i in range(6):
        w.plate(p + f * (i - 2.5) * 50 + Y * 74, Y, f, (92, 9, 47), W.BLUE)
        if i in (0, 5):
            for z in (-1, 1):
                w.plate(p + f * (i - 2.5) * 46 + u * z * 34 + Y * 34, f, Y, (10, 10, 66), C)
    for i in range(12):
        a = math.tau * i / 12
        d = u * math.cos(a) + Y * math.sin(a)
        for j in range(3):
            w.plate(p + Y * 103 + f * (j - 1) * 62 + d * 21, d, f, (11, 6, 58), B if j == 1 else W.BLUE)
    q = p + f * 210
    for j in range(3):
        for i in range(8):
            a = math.tau * (i + 0.5 * (j % 2)) / 8
            d = u * math.cos(a) + f * math.sin(a)
            w.plate(q + d * (30 + 4 * j) + Y * (14 + 25 * j), d, np.cross(Y, d), (23, 7, 23 + 3 * j), C if j == 2 else W.BLUE)


def core(w):
    """The lampshade: panels with a trim, and a fringe of light at the bottom."""
    w.part = "core"
    m = 26
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(8, 12 * round(math.tau * r / 62 / 12))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t = Z * math.cos(q) - X * math.sin(q)
            seam = abs(math.remainder(q, math.tau / 12)) < 0.6 * math.tau / n
            hue = C if j in (3, 21) else B if seam and 3 < j < 21 else W.BLUE
            w.plate(d * (G0 - 16 + (7 if hue is not W.BLUE else 0)), d, t, (math.pi * G0 / m * 0.93, 9, math.tau * r / n * 0.93), hue)
            if (3 * i + 5 * j) % 17 == 0 and abs(lat) < 1.2:
                w.sow(d * (G0 - 9), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    hands(w)
    falling(w)
    core(w)
    paper(w)
    bare(w)
    land.first(w, "people", "falling", "table", "ladder", "pattern", "core", "rail", "paper", "plaster")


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
    "whole": look(Y * 1010 + at(STEP * 3)[1] * 260, at(STEP * 8)[0] * 0.25, 98, at(STEP * 3)[1] * -1),
    "join": look(at(STEP * BAD, 30, 430)[0], at(STEP * BAD, 0)[0], 94, Y),
    "down": look(at(STEP * (DONE - 0.55), -40, 420)[0], at(STEP * (DONE + 0.5), -120, 90)[0], 88, Y),
    "along": look(at(STEP * 0.4, -170, 170)[0], at(STEP * 2.6, 60, 60)[0], 92, Y),
    "room": look(at(STEP * 14.6, 40, 210)[0], at(STEP * 11.6, -60, 120)[0], 94, Y),
    "lamp": look(at(STEP * 5, 120, 110)[0], -at(STEP * 5, 0, 700)[0], 92, Y),
}
PARTS = {"nucleus": "Moire", "membrane": "Clockwork", "cytoplasm": ("Wardrobe", "streams"), "sky": "Bedroom"}
FLORA = [
    {"species": "Rose", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Ivy", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Foxglove", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 6), ("Hummingbird", "Space", 4), ("Firefly", "Charge", 5), ("Beetle", "Mass", 3))]
HIVES = []
