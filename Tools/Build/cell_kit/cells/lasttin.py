"""It folds up at the bottom, and nobody can stop looking at it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "lasttin"
SEED = 3067
NAME = "That Was the Last Tin of It"
DESCRIPTION = "Six big tins stand on two rails that run round the core, and they have all been knocked the same way. The paint is very thick. It comes over the lip in one long smooth rope, and falls, and when the rope gets to the bottom it cannot lie down all at once, so it goes round and round and makes a neat coil, like a snake, or a cake, until the coil gets too tall and leans, and then it starts another. Nobody has done this. Paint does it by itself, and so does honey. Somebody is standing underneath with a very small brush. Fly down a rope from the tin, and round the coil at the bottom, and in between the drips under the rails."
ORIGIN = {
    "maker": "six tins, and an elbow",
    "today": "what pours here breaks up into drops before it lands",
    "needs": "something so thick that it folds when it falls",
}
G0 = 456.0
H = W.frame([0.36, 0.40, 0.84], [-0.24, 0.90, -0.36])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

SHELF = 945.0


def spot(k):
    a = math.tau * k / 6 + 0.3
    q = X * math.cos(a) + Z * math.sin(a)
    v = Z * math.cos(a) - X * math.sin(a)
    return q, v, (A, C, B)[k % 3]


def tube(w, pts, r, hue, streak):
    """A smooth fat rope through these points."""
    n = 6
    ref = None
    for i in range(len(pts) - 1):
        v = pts[i + 1] - pts[i]
        g = W.unit(v)
        if ref is None:
            ref = W.tangent_pair(g)[0]
        ref = W.unit(ref - g * (ref @ g))
        s = np.cross(g, ref)
        x = r(i / (len(pts) - 1)) if callable(r) else r
        for j in range(n):
            a = math.tau * j / n
            o = ref * math.cos(a) + s * math.sin(a)
            w.plate((pts[i] + pts[i + 1]) / 2 + o * x, o, v, (math.tau * x / n * 0.92, 7, np.linalg.norm(v) * 0.97), streak if j == 0 else hue)


def tin(w, k):
    """On its side, with the lid hanging off, and Y is along the shelf's face. Down is toward the core."""
    q, v, hue = spot(k)
    other = (C, B, A)[k % 3]
    axis = W.unit(v * 0.94 - q * 0.34)
    up = W.unit(q - axis * (q @ axis))
    s = np.cross(axis, up)
    c = q * (SHELF + 60) - v * 90
    w.part = "tin"
    for i in range(5):
        for j in range(14):
            a = math.tau * j / 14
            o = up * math.cos(a) + s * math.sin(a)
            w.plate(c + axis * (i * 41 - 82) + o * 88, o, axis, (math.tau * 88 / 14 * 0.94, 8, 39), W.BLUE if i in (0, 4) else hue if i != 2 or j % 7 not in (3, 4, 5) else other)
    for i in range(2):                                            # the bottom of it
        r = 28 + 38 * i
        n = 6 + 6 * i
        for j in range(n):
            a = math.tau * j / n
            o = up * math.cos(a) + s * math.sin(a)
            w.plate(c - axis * 104 + o * r, axis, np.cross(axis, o), (35, 8, math.tau * r / n * 0.9), W.BLUE)
    lid = c + axis * 128 + up * 74 + s * 46
    n1 = W.unit(axis * 0.6 + up * 0.7)
    e1, e2 = W.tangent_pair(n1)
    for i in range(2):
        r = 26 + 34 * i
        n = 6 + 6 * i
        for j in range(n):
            a = math.tau * j / n
            o = e1 * math.cos(a) + e2 * math.sin(a)
            w.plate(lid + o * r, n1, np.cross(n1, o), (31, 7, math.tau * r / n * 0.9), W.BLUE if i else hue)
    # the rope: over the lip and straight down, then round and round
    w.part = "rope"
    lip = c + axis * 104 - up * 62
    foot = W.unit(lip - q * 0 + v * 20)
    pts = [c + axis * 40 - up * 58, c + axis * 80 - up * 62, lip + axis * 14 + up * 2]
    d = W.unit(lip + axis * 44)
    top = np.linalg.norm(lip) - 34
    base = G0 + 20
    pile = 7
    coil = 62
    end = base + pile * 25
    for i in range(9):
        pts.append(d * (top - (top - end - 60) * i / 8))
    tube(w, pts, lambda t: 27 - 13 * min(1, t * 1.3), hue, W.BLUE)
    w.part = "coil"
    e1, e2 = W.tangent_pair(d)
    ring = []
    m = 15
    for i in range(int(pile * m) + 1):
        t = i / (pile * m)
        a = math.tau * i / m
        r = coil * (1 - 0.34 * t) * (1 + 0.05 * math.sin(3 * a))
        ring.append(d * (base + pile * 25 * t) + (e1 * math.cos(a) + e2 * math.sin(a)) * r + e1 * 24 * t * t)
    ring.append(d * (end + 34) + e1 * 26)
    tube(w, ring, 12.5, hue, hue)
    # one that got too tall and has gone over
    g = W.unit(np.cross(d, v)) * (1 if k % 2 else -1)
    c2 = d * (G0 + 14) + g * 172
    ring = []
    for i in range(4 * 13 + 1):
        t = i / 52
        a = math.tau * i / 13
        ring.append(c2 + g * 118 * t + (d * (0.5 + 0.5 * math.cos(a)) * 74 + np.cross(d, g) * math.sin(a) * 48) * (1 - 0.25 * t) + d * 8)
    ring = [W.unit(p) * max(np.linalg.norm(p), G0 + 22) for p in ring]
    tube(w, ring, 12.5, hue, W.BLUE)
    # and a puddle, which has edges
    w.part = "puddle"
    for i in range(4):
        r = 96 + 42 * i
        n = round(math.tau * r / 46)
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            o = e1 * math.cos(a) + e2 * math.sin(a)
            if r > 165 + 62 * math.sin(3 * a + 2 * k) + 24 * math.sin(7 * a):
                continue
            p = W.unit(d * G0 + o * r)
            w.plate(p * (G0 + 11), W.unit(p + o * 0.12), np.cross(p, o), (40, 10, math.tau * r / n * 0.94), hue)


def shelf(w):
    n = 66
    for i in range(n):
        a = math.tau * i / n
        q = X * math.cos(a) + Z * math.sin(a)
        v = Z * math.cos(a) - X * math.sin(a)
        w.part = "shelf"
        for z in (-1, 1):
            w.plate(q * (SHELF - 42) + Y * z * 104, q, v, (44, 12, math.tau * SHELF / n * 0.95), W.BLUE)
        k = min(range(6), key=lambda x: -(q @ spot(x)[0]))
        w.part = "drip"
        long = 26 + 78 * abs(math.sin(2.3 * i)) ** 3
        for z in (-1, 1):
            if (i + (z > 0)) % 2:
                w.plate(q * (SHELF - 52 - long / 2) + Y * z * 128, v, q, (17, 9, long), spot(k)[2])
                w.plate(q * (SHELF - 58 - long) + Y * z * 128, v, q, (24, 12, 21), spot(k)[2])


def painter(w):
    q, v, hue = spot(0)
    d = W.unit(q * 0.9 + v * 0.62 + Y * 0.1)
    w.part = "people"
    f = W.unit(-v - d * (-v @ d))
    person(w, d * (G0 + 2), W.unit(d - f * 0.12), f, C, B, (2.5, 0.3), 1.25)
    w.part = "brush"
    s = np.cross(d, f)
    w.plate(d * (G0 + 128) + s * 38 + f * 6, f, d, (6, 6, 30), W.BLUE)
    w.plate(d * (G0 + 152) + s * 38 + f * 6, f, d, (13, 7, 17), A)
    w.part = "step"
    for k in range(9):                                            # and somebody has walked through it
        a = 0.4 + 0.19 * k
        p = W.unit((X * math.cos(a) + Z * math.sin(a)) + Y * (-0.55 + 0.03 * k))
        g = W.unit(np.cross(p, Y))
        x = np.cross(p, g) * (20 if k % 2 else -20)
        w.plate(p * (G0 + 9) + x, p, g, (22, 7, 40), A)
        w.plate(p * (G0 + 9) + x - g * 34, p, g, (19, 7, 17), A)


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
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    painter(w)
    for k in range(6):
        tin(w, k)
    shelf(w)
    core(w)
    land.first(w, "people", "brush", "rope", "coil", "tin", "step", "puddle", "shelf", "drip", "core")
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


def by(k, da, r, h):
    a = math.tau * k / 6 + 0.3 + da
    return (X * math.cos(a) + Z * math.sin(a)) * r + Y * h


SHOTS = {
    "whole": look(Y * 830 + X * 640, X * 0, 98, Y),
    "coil": look(by(1, 0.42, 640, 190), by(1, 0.09, 560, 0), 92, spot(1)[0]),
    "tin": look(by(0, 0.30, 700, 60), by(0, -0.04, 930, 0), 96, spot(0)[0]),
    "over": look(by(2, 0.30, 690, 330), by(2, 0.06, 500, 60), 92, spot(2)[0]),
    "painter": look(by(0, 0.95, 640, 130), by(0, 0.5, 540, 20), 92, spot(0)[0]),
    "above": look(Y * 1100, X * 0, 96, X),
}
PARTS = {"nucleus": "Chairs", "membrane": "Justtheonebiscuit", "cytoplasm": ("Petal", "streams"), "sky": "Nothingbutagull"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Calla", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 4), ("Beetle", "Mass", 4), ("Firefly", "Charge", 4), ("Silkmoth", "Time", 3))]
HIVES = []
