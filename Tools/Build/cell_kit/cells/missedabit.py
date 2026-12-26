"""It is always the bit you cannot reach.
"""
import math

import numpy as np

import land
import world as W

KEY = "missedabit"
SEED = 2521
NAME = "You Missed a Bit"
DESCRIPTION = "The core is a great round window that has not been cleaned for a very long time. Eight people are hanging down it on ropes from a rail in the sky, each with a bucket and a blade on a stick, wiping it in big curves from side to side, and above each of them the glass is clear. It is slow work and there are soap bubbles all over the place. High up on the clear side, where everybody has already been, there is one small square that is still dirty. Fly down beside a rope and look for it."
ORIGIN = {
    "maker": "whoever built the window and did not think about who would clean it",
    "today": "rain does it here, now and then, and nobody minds the marks",
    "needs": "rope, a bucket, and no fear of heights",
}
G0 = 456.0
H = W.frame([0.30, 0.44, 0.85], [0.20, 0.88, -0.44])
X, Y, Z = H[:, 0], H[:, 1], H[:, 2]                              # Y is up
A, B, C = W.TEAMS
N = 8
REACH = (0.30, -0.10, 0.62, -0.42, 0.12, 0.80, -0.68, 0.42)      # how far down each of them has got
RAIL, TOP = 640.0, 880.0


def way(q):
    return X * math.cos(q) + Z * math.sin(q)


def on(lat, q, r=G0):
    """(place, out, round, up the glass)"""
    d = Y * math.sin(lat) + way(q) * math.cos(lat)
    return d * r, d, Z * math.cos(q) - X * math.sin(q), Y * math.cos(lat) - way(q) * math.sin(lat)


def swing(k, lat):
    """The blade goes from side to side as it comes down: -1 to 1 across the sector."""
    return math.sin((lat - REACH[k]) * 15 + 0.9)


def glass(w):
    w.part = "core"
    rows = 40
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        n = max(8, 8 * max(1, round(math.tau * G0 * math.cos(lat) / 46 / 8)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            k = int(q / math.tau * N) % N
            x = (q / math.tau * N) % 1.0 * 2 - 1                 # across this one's part
            line = REACH[k] + 0.13 * math.cos(x * math.pi / 2)   # the last wipe is a curve
            p, d, f, up = on(lat, q, G0 - 14)
            missed = k == 3 and 0.60 < lat < 0.80 and abs(x) < 0.34
            if lat > line and not missed:
                hue = A if lat < line + 0.11 else W.BLUE         # the last stripe is still wet
                w.plate(p, d, f, (math.pi * G0 / rows * 0.94, 9, math.tau * G0 * math.cos(lat) / n * 0.95), hue)
            else:
                w.plate(p + d * 6, d, f, (math.pi * G0 / rows * 0.90, 8, math.tau * G0 * math.cos(lat) / n * 0.90), B if missed else W.BLUE if (3 * i + 7 * j) % 8 == 0 else C)
            if (3 * i + 5 * j) % 19 == 0 and abs(lat) > 0.4:
                w.sow(p + d * 14, d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def cleaners(w):
    K = 1.6
    for k in range(N):
        q = math.tau * (k + 0.5) / N
        lat = REACH[k] + 0.30
        p, d, f, up = on(lat, q)
        side = 1 if k % 2 else -1
        c = p + d * 118                                          # sat in a sling, feet on the glass
        w.part = "people"
        hue, hat = (B, A)[k % 2], (C, B)[k % 2]
        u = W.unit(Y * 0.9 + d * 0.35)
        t = f
        fr = W.unit(np.cross(t, u))
        fr = fr if fr @ d < 0 else -fr
        P = lambda a, b, h: c + (t * a + fr * b + u * h) * K
        w.plate(P(0, 0, 0), fr, u, (30 * K, 17 * K, 36 * K), hue)
        w.plate(P(0, 0, 30), fr, u, (18 * K, 18 * K, 18 * K), W.BLUE)
        w.plate(P(0, -2, 44), u, fr, (25 * K, 9 * K, 28 * K), hat)
        w.plate(P(0, -4, -22), u, fr, (40 * K, 7 * K, 26 * K), C if hue != C else A)
        for z in (-1, 1):
            w.plate(P(z * 9, 26, -20), t, fr, (12 * K, 12 * K, 44 * K), W.BLUE)
        foot = on(REACH[k] + 0.10, q + side * 0.16)[0] + d * 14  # the blade
        hand = P(side * 20, 16, 18)
        w.plate((hand + foot) / 2, t, foot - hand, (9, 9, np.linalg.norm(foot - hand)), hat)
        w.plate(foot, d, f, (17, 13, 96), hat)
        w.plate((P(side * 18, 0, 12) + hand) / 2, t, hand - P(side * 18, 0, 12), (8 * K, 8 * K, 26 * K), hue)
        w.part = "bucket"
        b = c - d * 0 - f * side * 74 - Y * 60
        for i in range(8):
            a = math.tau * i / 8
            o = X * math.cos(a) + Z * math.sin(a)
            w.plate(b + o * 25, o, Y, (18, 7, 44), (A, C)[k % 2])
        for i in range(5):
            w.plate(b + Y * 30 + (X * math.cos(i * 1.3) + Z * math.sin(i * 1.3)) * 14, Y, X, (17, 17, 17), W.BLUE)
        w.part = "rope"
        hook = way(q) * RAIL + Y * TOP
        for a0, a1, m in ((c + u * 60 * K, hook, 9), (b + Y * 40, hook + f * side * -40, 9)):
            for i in range(m):
                e0, e1 = a0 + (a1 - a0) * i / m, a0 + (a1 - a0) * (i + 1) / m
                w.plate((e0 + e1) / 2, f, e1 - e0, (8, 8, np.linalg.norm(e1 - e0) * 0.96), W.BLUE)
        w.part = "trolley"
        w.plate(hook + Y * 14, Y, f, (56, 40, 120), (B, A, C)[k % 3])


def rail(w):
    w.part = "rail"
    m = 72
    for r in (RAIL - 34, RAIL + 34):
        for i in range(m):
            q = math.tau * (i + 0.5) / m
            w.plate(way(q) * r + Y * (TOP + 42), Y, Z * math.cos(q) - X * math.sin(q), (15, 15, math.tau * r / m * 0.96), (A, W.BLUE, C)[i // 3 % 3])
    for k in range(4):
        q = math.tau * k / 4 + 0.39
        for i in range(12):
            w.plate(way(q) * (RAIL - 60) * (i + 0.5) / 12 + Y * (TOP + 42), Y, way(q), (22, 15, 46), B if i % 2 else W.BLUE)
    w.sow(Y * (TOP + 52), Y, W.BED)


def bubbles(w):
    """Hoops and ribs, never panes."""
    w.part = "bubble"
    n = 0
    for i, d in enumerate(W.fibonacci(30)):
        r = 760 + 60 * (i * 7 % 5)
        c = d * r
        if (c @ Y) > 560 or abs(c @ Y) < 0:
            continue
        q = (34, 58, 84, 46, 70)[i % 5]
        s, f = W.tangent_pair(d)
        hue = (A, B, C, W.BLUE)[n % 4]
        n += 1
        for a, b in ((s, f), (s, d), (f, d)):
            m = max(12, round(math.tau * q / 24))
            for j in range(m):
                e = math.tau * (j + 0.5) / m
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(c + o * q, o, b * math.cos(e) - a * math.sin(e), (13, 9, math.tau * q / m * 0.95), hue)


def build(w):
    cleaners(w)
    rail(w)
    glass(w)
    bubbles(w)
    land.first(w, "people", "bucket", "trolley", "rope", "core", "rail", "bubble")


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


Q3 = math.tau * 3.5 / N
SHOTS = {
    "whole": look(way(1.9) * 1010 + Y * 330, Y * 90, 88),
    "wiping": look(on(0.55, math.tau * 1.5 / N + 0.38, 790)[0], on(0.05, math.tau * 1.5 / N, 480)[0], 88),
    "missed": look(on(0.95, Q3 + 0.30, 800)[0], on(0.68, Q3, 456)[0], 84),
    "rope": look(way(math.tau * 4.5 / N + 0.2) * 760 + Y * 700, on(0.1, math.tau * 4.5 / N, 500)[0], 92),
    "below": look(way(4.4) * 700 - Y * 760, Y * 60, 92),
    "bubbles": look(way(0.4) * 980 - Y * 120, way(1.5) * 620, 96),
}
PARTS = {"nucleus": "Masks", "membrane": "Tracery", "cytoplasm": ("Ring", "streams"), "sky": "Leadlight"}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "SeaPen", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Dragonfly", "Time", 4), ("Hummingbird", "Charge", 4), ("Beetle", "Mass", 3))]
HIVES = []
