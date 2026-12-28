"""They wrote everything down except where they were.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "bringaspoon"
SEED = 3041
NAME = "Please Send Help, and a Spoon"
DESCRIPTION = "The core is an island. It has one tree. Somebody has been on it for some years, with a parrot, and has thrown a letter into the sea in a bottle every Friday without fail. There are nineteen of them out there now, as big as buses, going round and round on the same current and bumping into each other. Every one has a letter rolled up in it. The first is very polite. By the ninth they are mostly about the parrot. One has been opened and sent back, with the spelling put right. Fly in at the neck of a bottle that has lost its cork, and round the letter, and over the sea to the next one."
ORIGIN = {
    "maker": "a shipwreck, and a very large number of bottles",
    "today": "what drifts round the core here has nothing written in it",
    "needs": "glass, corks, a current that comes back, and somebody with a lot to say",
}
G0 = 456.0
H = W.frame([0.32, 0.48, 0.82], [-0.26, 0.86, -0.44])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def bottle(w, c, axis, up, size, hue, k, corked):
    """Ribs and hoops of glass, and never a pane. axis runs to the neck."""
    s = np.cross(up, axis)
    prof = [(-1.00, 0.18), (-0.97, 0.42), (-0.60, 0.44), (-0.20, 0.44), (0.18, 0.44), (0.42, 0.38), (0.58, 0.22), (0.70, 0.135), (1.00, 0.125)]
    pts = [(x * size, r * size) for x, r in prof]
    w.part = "glass"
    for i, (x, r) in enumerate(pts):
        if i in (3,):
            continue
        n = max(8, round(math.tau * r / 34))
        for j in range(n):
            a = math.tau * j / n
            o = up * math.cos(a) + s * math.sin(a)
            w.plate(c + axis * x + o * r, o, np.cross(axis, o), (11 if i not in (1, 8) else 17, 7, math.tau * r / n * 0.92), hue)
    m = 10
    for j in range(m):
        a = math.tau * (j + 0.5) / m
        o = up * math.cos(a) + s * math.sin(a)
        for i in range(len(pts) - 1):
            p, q = c + axis * pts[i][0] + o * pts[i][1], c + axis * pts[i + 1][0] + o * pts[i + 1][1]
            if j % 2 and i > 4:
                continue
            v = q - p
            w.plate((p + q) / 2, np.cross(v, np.cross(axis, o)), v, (9, 6, np.linalg.norm(v) * 0.80), hue if j % 5 else W.BLUE)
    if corked:
        w.part = "cork"
        for i in range(2):
            for j in range(6):
                a = math.tau * j / 6
                o = up * math.cos(a) + s * math.sin(a)
                w.plate(c + axis * (size * 1.02 + 20 * i + 8) + o * size * 0.095, o, axis, (size * 0.10, 7, 19), C)
        w.plate(c + axis * (size * 1.02 + 42), axis, up, (size * 0.17, 7, size * 0.17), C)
    w.part = "letter"                                             # rolled up, and coming undone
    b = 0.0
    r = size * 0.09
    i = 0
    while r < size * 0.31:
        o = up * math.cos(b) + s * math.sin(b)
        step = 25 / r
        g = np.cross(axis, o)
        for j in range(3):
            w.plate(c + axis * size * (-0.42 + 0.31 * (j - 1)) + o * r - up * size * 0.08, o, axis, (24, 5, size * 0.285), W.BLUE)
        if r > size * 0.22 and i % 2 == 0:                         # the writing
            for j in range(3):
                w.plate(c + axis * size * (-0.42 + 0.31 * (j - 1)) + o * (r + 9) - up * size * 0.08, o, axis, (6, 5, size * (0.12 + 0.10 * abs(math.sin(3 * i + j + k)))), B)
        b += step
        r += size * 0.015
        i += 1


def bottles(w):
    n = 19
    for k in range(n):
        a = math.tau * k / n
        lane = (-1, 0, 1)[k % 3]
        e = 0.40 * lane + 0.10 * math.sin(2.2 * k)
        r = 830 + 70 * math.cos(1.9 * k)
        q = X * math.cos(a) + Z * math.sin(a)
        v = Z * math.cos(a) - X * math.sin(a)
        d = W.unit(q * math.cos(e) + Y * math.sin(e))
        size = (128, 104, 146)[(k * 2) % 3]
        axis = W.unit(v * math.cos(0.7 * math.sin(3 * k)) + Y * math.sin(0.7 * math.sin(3 * k)) + d * 0.35 * math.cos(2 * k))
        up = W.unit(d - axis * (d @ axis))
        bottle(w, d * r, axis, up, size, (A, B, C)[k % 3], k, k not in (4, 11, 16))


def sea(w):
    """Long crests, which go round."""
    w.part = "sea"
    for i in range(7):
        e0 = -0.66 + 0.22 * i
        n = 40
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            if (j * 3 + i * 5) % 11 > 7:
                continue
            e = e0 + 0.055 * math.sin(4 * a + i)
            d = W.unit((X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e))
            t = W.unit(np.cross(Y, d))
            r = 655 + 20 * math.sin(6 * a + 1.4 * i)
            w.plate(d * r, W.unit(d + np.cross(d, t) * 0.45), t, (36, 8, math.tau * r * math.cos(e) / n * 0.86), A if (i + j // 4) % 3 else W.BLUE)


def island(w):
    u = Y
    top = G0 + 14
    w.part = "tree"
    last = None
    for i in range(9):
        t = i / 8
        p = u * (top + 255 * t) + X * 95 * t * t
        if last is not None:
            v = p - last
            for z in (0, 1):
                w.plate((p + last) / 2, (Z, W.unit(np.cross(v, Z)))[z], v, (30 - 13 * t, 9, np.linalg.norm(v) * 0.93), C if i % 2 else B)
        last = p
    crown = last
    for j in range(9):
        a = math.tau * j / 9
        o = X * math.cos(a) + Z * math.sin(a)
        g = np.cross(u, o)
        for i in range(6):
            t = (i + 0.5) / 6
            p = crown + o * 178 * t + u * (62 * t - 135 * t * t + 14)
            dr = W.unit(o * 178 + u * (62 - 270 * t))
            for z in (-1, 1):
                w.plate(p + g * z * 15 * math.sin(math.pi * min(1, t + 0.15)), W.unit(np.cross(dr, g) * -1 + g * z * 0.5), W.unit(dr + g * z * 0.45), (15, 6, 36), A)
    for j in range(3):
        a = 2.1 * j
        w.plate(crown + (X * math.cos(a) + Z * math.sin(a)) * 21 - u * 14, u, X, (21, 21, 21), B)
    w.part = "people"
    f = W.unit(-X * 0.4 + Z)
    c = u * top - X * 95 + Z * 60
    person(w, c, u, f, B, C, (2.9, 1.0), 1.25)
    w.part = "parrot"
    p = c + np.cross(u, f) * 27 + u * 84
    for i in range(3):
        w.plate(p + u * (4 + 13 * i), f, u, (17 - 3 * i, 13, 14), (A, C, A)[i])
    w.plate(p + u * 33 + f * 12, u, f, (6, 6, 11), B)
    w.plate(p - u * 13 - f * 9, f, W.unit(u + f * 0.4), (9, 5, 27), C)
    w.part = "crate"                                              # the ones for next week
    for i in range(9):
        q = u * (top + 6) + X * (60 + 40 * (i % 3)) - Z * (70 + 34 * (i // 3))
        for j in range(5):
            a = math.tau * j / 5
            o = X * math.cos(a) + Z * math.sin(a)
            w.plate(q + o * 11 + u * 19, o, u, (13, 6, 36), A)
        w.plate(q + u * 48, X, u, (9, 9, 21), A)
    w.part = "sand"
    for i in range(7):
        r = 26 + 46 * i
        n = max(6, round(math.tau * r / 50))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            o = X * math.cos(a) + Z * math.sin(a)
            p = W.unit(u * G0 + o * r * (1 + 0.10 * math.sin(3 * a)))
            w.plate(p * (G0 + 12), W.unit(p + o * 0.10), np.cross(p, o), (43, 10, math.tau * r / n * 0.92), C if i < 6 else W.BLUE)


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
    bottles(w)
    island(w)
    sea(w)
    core(w)
    land.first(w, "letter", "cork", "glass", "people", "parrot", "tree", "crate", "sand", "sea", "core")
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


def spot(a, e, r):
    return ((X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)) * r


def of(k):
    a = math.tau * k / 19
    return a, 0.40 * (-1, 0, 1)[k % 3] + 0.10 * math.sin(2.2 * k), 830 + 70 * math.cos(1.9 * k)


def near(k, da, de, r, fov=90):
    a, e, h = of(k)
    return look(spot(a + da, e + de, r), spot(a, e, h), fov, spot(a, e, 1))


SHOTS = {
    "whole": look(spot(0.5, 0.35, 1120), X * 0, 98, Y),
    "bottle": near(4, -0.14, -0.26, 1050),
    "open": near(11, 0.26, 0.10, 960),
    "island": look(Y * 860 - X * 230 + Z * 330, Y * 590 + X * 10, 88, Y),
    "along": look(spot(2.0, 0.0, 860), spot(2.8, 0.1, 840), 100, spot(2.0, 0, 1)),
    "above": look(Y * 1120, X * 0, 92, X),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Itisallhers", "cytoplasm": ("Spoon", "streams"), "sky": "Hassomebodyseenit"}
FLORA = [
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "FanPalm", "element": "Mass", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 0.35},
    {"species": "SeaPen", "element": "Space", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Mass", 4), ("Swallow", "Space", 5), ("Firefly", "Charge", 4), ("Crane", "Time", 3))]
HIVES = []
