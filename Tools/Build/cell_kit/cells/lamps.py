"""Whoever is last up turns them off. Nobody has admitted to being last.
"""
import math

import numpy as np

import land
import world as W

KEY = "lamps"
SEED = 1949
NAME = "I Was Reading That"
DESCRIPTION = "Eight coloured glass lamps stand round a polished table that has no edge, each shade pieced together from hundreds of bits of glass into dragonflies, poppies, fish scales or peacock eyes. Their chains hang down to be pulled. Fly up inside a shade and round the bulb, and look out at the evening through the pattern."
ORIGIN = {
    "maker": "a window maker who had a great many small pieces left over",
    "today": "light here belongs to whatever is alive and glowing",
    "needs": "a skin of coloured glass with the light on the inside",
}
G0 = 456.0
H = W.frame([0.22, 0.90, 0.36], [0.94, -0.20, 0.1])
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 1, 1), (-1, 1, 1.05), (1, -1, 1), (-1, -1, 1), (1, 1.05, -1), (-1, 1, -1), (1, -1, -1.05), (-1, -1, -1))]
#        shape, pattern, how tall the stand is, how wide the shade
LAMPS = (("dome", "dragonfly", 375, 205), ("cone", "poppy", 330, 190), ("bell", "scales", 400, 185), ("globe", "peacock", 350, 165),
         ("dome", "lattice", 330, 195), ("bell", "poppy", 360, 195), ("cone", "dragonfly", 390, 200), ("dome", "peacock", 345, 200))
#        (how far out, how high) up the shade from hem to crown, in shades
SHAPES = {
    "dome": ((1.0, 0.0), (0.99, 0.12), (0.93, 0.27), (0.80, 0.44), (0.60, 0.58), (0.36, 0.67), (0.16, 0.70)),
    "cone": ((1.0, 0.0), (0.98, 0.08), (0.74, 0.30), (0.50, 0.52), (0.28, 0.72), (0.16, 0.80)),
    "bell": ((1.0, 0.0), (0.86, 0.10), (0.72, 0.24), (0.64, 0.42), (0.55, 0.60), (0.36, 0.74), (0.15, 0.79)),
    "globe": ((0.62, -0.42), (0.88, -0.24), (1.0, 0.05), (0.94, 0.36), (0.74, 0.64), (0.44, 0.84), (0.16, 0.92)),
}
ROWS, ROUND = 18, 54


def place(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 0.9 * k
    return d, a * math.cos(t) + b * math.sin(t)


def pattern(kind, a, y, k):
    """What colour the glass is, a round the shade in turns (0 to 1) and y up it (0 to 1)."""
    A, B, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    if y < 0.07 or y > 0.94:
        return B
    if kind == "dragonfly":                                      # heads down, wings out, all round the hem
        x = (a * 6) % 1.0 - 0.5
        if abs(x) < 0.07 and 0.12 < y < 0.72:
            return C
        for m, tilt in ((0.34, 0.16), (0.48, -0.10)):
            if 0.07 < abs(x) < 0.38 and abs(y - m - tilt * abs(x)) < 0.055:
                return A
        return W.BLUE if y > 0.2 else B if int(a * 42) % 2 else W.BLUE
    if kind == "poppy":
        best = W.BLUE
        for j in range(10):
            cx, cy = (j * 0.1 + 0.05 * (j % 2)) % 1.0, 0.28 + 0.27 * (j % 2)
            x = ((a - cx + 0.5) % 1.0 - 0.5) * 6.0
            q = math.hypot(x, (y - cy) * 2.4)
            if q < 0.12:
                return C
            if q < 0.37:
                best = A
        return best if best != W.BLUE else B if (int(a * 42) + 2 * int(y * 15)) % 7 == 0 else W.BLUE
    if kind == "scales":
        r = int(y * 15)
        x = (a * 21 + 0.5 * (r // 3 % 2)) % 1.0
        return (A, C, W.BLUE)[r // 3 % 3] if (r % 3 > 0 or 0.25 < x < 0.75) else W.BLUE
    if kind == "peacock":
        x = ((a * 7 + 0.5 * (y > 0.5)) % 1.0 - 0.5) * 1.1
        q = math.hypot(x, ((y - 0.28) if y <= 0.5 else (y - 0.72)) * 2.2)
        return C if q < 0.14 else A if q < 0.31 else B if q < 0.42 else W.BLUE
    i, j = int(a * 42), int(y * 15)
    return A if (i + j) % 6 == 0 or (i - j) % 6 == 0 else C if (i % 6 in (2, 3, 4)) and abs(((i + j) % 6) - 3) < 1 and j % 6 == 3 else W.BLUE


def lamp(w, k):
    shape, kind, tall, wide = LAMPS[k]
    u, f = place(k)
    s = np.cross(u, f)
    A, B, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    foot = u * (G0 - 6)
    P = np.array(SHAPES[shape])
    seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    curve = lambda y: np.array([np.interp(y * seg[-1], seg, P[:, 0]), np.interp(y * seg[-1], seg, P[:, 1])])
    base = foot + u * tall
    for j in range(ROWS):
        y = (j + 0.5) / ROWS
        c, t = curve(y), curve(min(1, y + 0.03)) - curve(max(0, y - 0.03))
        t = t / np.linalg.norm(t)
        n = ROUND if c[0] > 0.52 else ROUND // 2 if c[0] > 0.25 else ROUND // 3
        for i in range(n):
            a = (i + 0.5) / n
            o = f * math.cos(math.tau * a) + s * math.sin(math.tau * a)
            v = o * t[0] + u * t[1]
            nn = W.unit(o * t[1] - u * t[0])
            w.part = "glass"
            w.plate(base + (o * c[0] + u * c[1]) * wide, nn, v, (math.tau * c[0] * wide / n * 0.90, 5, seg[-1] * wide / ROWS * 0.90), pattern(kind, a, y, k))
            if j == 0 and i % 2 == 0 and shape != "globe":       # beads along the hem
                w.part = "bead"
                for h in range(2):
                    w.plate(base + o * c[0] * wide - u * (17 + 17 * h), o, u, (6 - h, 6 - h, 14), C if (i // 2 + h) % 2 else B)
    w.part = "stand"                                             # a trunk that opens into roots
    m = round(tall / 30)
    for j in range(m):
        y = (j + 0.5) / m
        r = 13 + 26 * (1 - y) ** 3
        for i in range(6):
            a = math.tau * i / 6 + 0.9 * y
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(foot + u * (y * (tall + 20)) + o * r, W.unit(o + u * 0.2 * (1 - y)), W.unit(u + np.cross(u, o) * 0.12), (r * 0.98, 7, tall / m), B)
    for i in range(7):
        a = math.tau * (i + 0.5) / 7
        o = f * math.cos(a) + s * math.sin(a)
        for h in range(3):
            v = W.unit(o - u * (0.55 - 0.18 * h))
            w.plate(foot + o * (50 + 27 * h) + u * (22 - 7 * h), np.cross(v, np.cross(u, o)), v, (21 - 3 * h, 9, 28), B)
        w.sow(foot + o * 122 + u * 4, u, (W.CLIMB, W.BED, W.LEDGE)[(i + k) % 3])
    top = base + u * P[-1][1] * wide
    for h, rr in ((4, 0.24), (14, 0.15), (25, 0.09)):
        w.plate(top + u * h, u, f, (wide * rr, 9, wide * rr), B)
    w.plate(top + u * 46, f, u, (11, 11, 32), C)
    for i in range(3):                                           # the arms that hold the shade, and the bulb
        a = math.tau * i / 3
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(base + u * wide * 0.10 + o * wide * 0.40, u, o, (6, 6, wide * 0.62), B)
    w.part = "bulb"
    c = base + u * wide * 0.30
    for d in W.fibonacci(20):
        w.plate(c + d * 31, d, W.tangent_pair(d)[0], (17, 5, 17), W.TEAMS[2])
    w.part = "chain"
    q = base + (f * 0.45 + s * 0.35) * wide
    for h in range(9):
        w.plate(q - u * (wide * -0.05 + 19 * h), f if h % 2 else s, u, (7, 4, 15), W.BLUE)
    w.plate(q - u * (wide * -0.05 + 19 * 9 + 6), f, u, (14, 14, 23), C)


def things(w):
    """What was left on the table: a book face down, a cup, spectacles, one slipper's worth of evening."""
    spots = [W.unit(H @ np.array(v, float)) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    for k, d in enumerate(spots):
        a, b = W.tangent_pair(d)
        f = a * math.cos(1.1 * k) + b * math.sin(1.1 * k)
        s = np.cross(d, f)
        P = lambda x, y, z: d * (G0 + z) + f * x + s * y
        A, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        if k % 3 == 0:                                           # a book, open and face down
            w.part = "book"
            for z in (-1, 1):
                v = W.unit(s * z - d * 0.62)
                n = W.unit(d + s * z * 0.62)
                for i in range(5):
                    w.plate(P((i - 2) * 46, 0, 104) + v * 74, n, v, (44, 9, 136), A)
                    w.plate(P((i - 2) * 44, 0, 90) + v * 68, n, v, (42, 12, 122), W.BLUE)
            for i in range(5):
                w.plate(P((i - 2) * 46, 0, 112), d, f, (22, 9, 43), C)
            w.plate(P(150, 0, 70) + s * 10, s, W.unit(f - d * 0.4), (12, 4, 90), C)
        elif k % 3 == 1:                                         # a cup, going cold, with steam
            w.part = "cup"
            for j in range(5):
                r = 52 + 7 * j
                for i in range(14):
                    e = math.tau * (i + 0.5 * (j % 2)) / 14
                    o = f * math.cos(e) + s * math.sin(e)
                    w.plate(P(0, 0, 22 + 21 * j) + o * r, W.unit(o - d * 0.3), np.cross(d, o), (20, 7, math.tau * r / 14 * 0.94), C if j == 3 else A if j == 4 else W.BLUE)
            for i in range(16):
                e = math.tau * i / 16
                o = f * math.cos(e) + s * math.sin(e)
                w.plate(P(0, 0, 5) + o * 112, W.unit(d - o * 0.2), np.cross(d, o), (46, 6, 41), A if i % 2 else W.BLUE)
            for i in range(7):
                e = 0.55 + 2.0 * i / 6 - 1.57
                w.plate(P(82 + 40 * math.cos(e), 0, 74 + 40 * math.sin(e)), s, W.unit(-f * math.sin(e) + d * math.cos(e)), (12, 12, 15), A)
            w.part = "steam"
            for q in range(3):
                for h in range(14):
                    t = h / 14
                    x, y = 22 * math.sin(6 * t + 2 * q) * (0.4 + t) + 24 * (q - 1), 18 * math.cos(5 * t + q)
                    dx = 22 * 6 * math.cos(6 * t + 2 * q) * (0.4 + t) / 14
                    w.plate(P(x, y, 136 + 19 * h), s, W.unit(d * 19 + f * dx), (15 * (1 - 0.6 * t), 4, 18), W.BLUE)
        else:                                                    # spectacles
            w.part = "glasses"
            for z in (-1, 1):
                for i in range(16):
                    e = math.tau * (i + 0.5) / 16
                    o = s * math.cos(e) + d * math.sin(e)
                    w.plate(P(0, 72 * z, 62) + o * 54, o, np.cross(f, o), (13, 9, math.tau * 54 / 16 * 0.95), C)
                for i in range(6):
                    w.plate(P(-22 - 34 * i, 128 * z, 78 - (0 if i < 5 else 14)), s, W.unit(f + d * (0.0 if i < 5 else 0.7)), (11, 8, 32), C)
            for i in range(3):
                w.plate(P(0, (i - 1) * 13, 84 + 4 * (i == 1)), d, s, (10, 9, 12), C)


def table(w):
    """Wood, polished, with a round lace mat under every lamp."""
    pole = H[:, 1]
    m = 40
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(3, round(math.tau * r / 76))
        for i in range(n):
            e = math.tau * (i + 0.37 * (j % 3)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = pole * math.sin(lat) + o * math.cos(lat)
            g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            if max(d @ q for q in SPOTS) > math.cos(0.38):
                continue
            w.part = "table"
            grain = math.sin(9 * lat + 1.2 * math.sin(2 * e))
            w.plate(d * (G0 - 15), d, g, (33, 7, math.tau * r / n * 0.96), W.TEAMS[2] if grain > 0.82 else W.TEAMS[1] if grain < -0.9 else W.BLUE)
    for k in range(8):
        u, f = place(k)
        s = np.cross(u, f)
        for ring, (n, ang, wide, long) in enumerate(((8, 0.075, 24, 24), (12, 0.150, 28, 30), (18, 0.225, 24, 30), (22, 0.300, 28, 32), (16, 0.365, 30, 34))):
            for i in range(n):
                e = math.tau * (i + 0.5 * (ring % 2)) / n
                o = f * math.cos(e) + s * math.sin(e)
                d = u * math.cos(ang) + o * math.sin(ang)
                w.part = "lace"
                w.plate(d * (G0 - 13), d, np.cross(d, o), (wide, 6, long), W.TEAMS[(k + 2) % 3] if ring == 4 or (ring == 2 and i % 2) else W.BLUE)


def build(w):
    for k in range(8):
        lamp(w, k)
    things(w)
    table(w)
    land.first(w, "bulb", "glass", "stand", "chain", "bead", "book", "glasses", "cup", "steam", "lace", "table")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def by(k, away, turn, h, th, fov=80):
    u, f = place(k)
    o = f * math.cos(turn) + np.cross(u, f) * math.sin(turn)
    return look(u * (G0 + h) + o * away, u * (G0 + th), fov, u)


SHOTS = {
    "whole": {"azimuth": 78, "elevation": 12, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "dragonfly": by(0, 430, 0.5, 430, 390),
    "poppy": by(1, 420, 2.6, 420, 350),
    "inside": by(2, 235, 1.9, 270, 470, 90),
    "peacock": by(3, 400, 4.4, 400, 350),
    "cup": look(W.unit(H @ np.array([-1, 0.45, 0.3])) * 820, H[:, 0] * -560, 84),
}
PARTS = {"nucleus": "Lamp", "membrane": "Thebottomline", "cytoplasm": ("Lamplight", "streams"), "sky": "Attic"}
FLORA = [
    {"species": "Foxglove", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 8), ("Firefly", "Charge", 6), ("Dragonfly", "Space", 4), ("Beetle", "Mass", 3))]
HIVES = []
