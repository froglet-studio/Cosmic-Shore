"""It is due. Everybody can feel it.
"""
import math

import numpy as np

import land
import world as W

KEY = "fruit"
SEED = 2161
NAME = "One More Go"
DESCRIPTION = "The core is the works of a fruit machine. Three great reels turn round it, painted with cherries, bells, lemons, stars and sevens, and they have just stopped. Seven, seven, and the seven above the cherry. Slip in at the end and fly round between the reels and the core, where you can see how it is done, then out past the lever. Some coins did come out. They are the ones that went in."
ORIGIN = {
    "maker": "somebody who understands you very well",
    "today": "nothing here has ever stopped just short of anything on purpose",
    "needs": "three wheels, and a reason to look at them again",
}
R = 690.0
G0 = 450.0
H = W.frame([0.25, 0.30, 0.92], [0.90, 0.30, -0.34])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]                              # Y is the axle
N = 10                                                           # pictures to a reel
STEP = math.tau / N
CELL = R * STEP / 13                                             # one square of paint
WIDE = 3.0 * 100
FRONT = 0.0                                                      # where the window is


def at(e, y=0.0, r=R):
    """(place, out, up the window, right), for somebody in front of the machine."""
    g = X * math.cos(e) + Z * math.sin(e)
    t = Z * math.cos(e) - X * math.sin(e)
    return g * r + Y * y, g, t, np.cross(t, -g)


SIGN = 1.0 if np.cross(Z, -X) @ Y > 0 else -1.0                  # which way along the axle is to the right

A, B, C = W.TEAMS
PICTURES = {
    #   the pictures, one letter to a square: a, b and c are the paints and w is white
    "seven": (".........", "ccccccc..", "ccccccc..", "cc...cc..", "....cc...", "....cc...", "...cc....", "...cc....", "..ccc....", "..ccc...."),
    "cherry": ("......a..", ".....aa..", "....a.a..", "...a...a.", "..a....a.", ".bbb..bbb", "bbwbbbbwb", "bbbbbbbbb", ".bbb..bbb", "........."),
    "bell": ("....w....", "...ccc...", "..ccccc..", "..cwccc..", "..cwccc..", ".cccccccc"[:9], ".ccccccc.", "ccccccccc", "...www...", "....w...."),
    "lemon": (".........", "..aaaaa..", ".aaaaaaa.", "aawwaaaaa", "aawaaaaaa", "aaaaaaaaa", ".aaaaaaa.", "..aaaaa..", "......aa.", "........."),
    "star": ("....b....", "....b....", "...bbb...", "bbbbbbbbb", ".bbbwbbb.", "..bbbbb..", "..bbbbb..", ".bbb.bbb.", ".bb...bb.", "........."),
    "bar": (".........", "wwwwwwwww", "aaaaaaaaa", "awwawwaww", "awwawwaww", "awawawaww", "aaaaaaaaa", "wwwwwwwww", ".........", "........."),
}
REELS = (("seven", "cherry", "bell", "lemon", "star", "bar", "cherry", "bell", "star", "lemon"),
         ("seven", "star", "lemon", "cherry", "bell", "bar", "star", "lemon", "cherry", "bell"),
         ("cherry", "seven", "star", "bell", "lemon", "cherry", "bar", "star", "bell", "lemon"))
PAINT = {"a": A, "b": B, "c": C, "w": W.BLUE}


def reels(w):
    for k, reel in enumerate(REELS):
        mid = SIGN * (k - 1) * 345.0
        for i, name in enumerate(reel):
            e0 = FRONT + STEP * i
            rows = PICTURES[name]
            w.part = "picture"
            for r, row in enumerate(rows):
                for c, ch in enumerate(row):
                    if ch == ".":
                        continue
                    p, g, t, s = at(e0 + (4.5 - r) * CELL / R, mid + SIGN * (c - 4) * 29.0, R + 13)
                    w.plate(p, g, Y, (CELL * 0.94, 9, 27.5), PAINT[ch])
        w.part = "reel"
        n = 100
        for i in range(n):                                       # paper, with the light coming through it between pictures
            if i % 10 in (4, 5, 6):
                hue = PAINT["c"] if i % 10 == 5 else W.BLUE
            else:
                hue = W.BLUE
            for q in range(3):
                p, g, t, s = at(math.tau * i / n, mid + (q - 1) * 98.0, R)
                w.plate(p, g, Y, (math.tau * R / n * 0.90, 6, 95), hue)
        w.part = "rim"
        n = 60
        for i in range(n):
            for z in (-1, 1):
                p, g, t, s = at(math.tau * (i + 0.5) / n, mid + z * 156, R - 2)
                w.plate(p, Y, t, (44, 9, math.tau * R / n * 0.93), (A, B, A)[k] if i % 2 else W.BLUE)
        w.part = "spoke"
        for i in range(10):
            for z in (-1, 1):
                p, g, t, s = at(math.tau * (i + 0.25 * k) / 10, mid + z * 150, 0)
                far = R - 26
                near = math.sqrt(max(0.0, (G0 + 16) ** 2 - (mid + z * 150) ** 2)) if abs(mid + z * 150) < G0 else 130.0
                m = max(2, round((far - near) / 62))
                for j in range(m):
                    w.plate(p + g * (near + (far - near) * (j + 0.5) / m), Y, g, (17, 12, (far - near) / m * 0.94), W.BLUE if j % 2 else C)


def cabinet(w):
    """Only the front of it, standing out from the reels: three windows, the line, and a row of lamps."""
    w.part = "window"
    r = R + 92
    half = 0.50
    for y in (-520, -172, 172, 520):
        for i in range(12):
            e = -half + 2 * half * (i + 0.5) / 12
            p, g, t, s = at(e, y, r)
            w.plate(p, g, t, (30, 16, 2 * half * r / 12 * 0.94), B)
    for e in (-half, half):
        for i in range(18):
            p, g, t, s = at(e, -520 + 1040 * (i + 0.5) / 18, r)
            w.plate(p, g, Y, (34, 18, 54), B)
            p, g, t, s = at(e * 1.09, -520 + 1040 * (i + 0.5) / 18, r + 14)
            w.plate(p, g, Y, (24, 24, 24), C if i % 2 else W.BLUE)
    w.part = "line"                                              # it pays on this one
    for i in range(24):
        y = -500 + 1000 * (i + 0.5) / 24
        p, g, t, s = at(0.0, y, r + 26)
        w.plate(p, g, Y, (7, 7, 26), C)
    for z in (-1, 1):
        for i in range(4):
            p, g, t, s = at(0.0, z * (556 + 16 * i), r + 26)
            w.plate(p, g, t, (13, 10, 26 + 26 * i), C)


def lever(w):
    """Down, and on its way back up."""
    w.part = "lever"
    y = SIGN * 620
    for j in range(3):
        for i in range(10):
            t0 = math.tau * (i + 0.5) / 10
            o = X * math.cos(t0) + Z * math.sin(t0)
            w.plate(o * (92 - 20 * j) + Y * (y + SIGN * 26 * j), o, Y, (math.tau * (92 - 20 * j) / 10 * 0.92, 8, 24), B if j != 1 else W.BLUE)
    a = Y * (y + SIGN * 40)
    v = W.unit(X * 0.80 - Z * 0.42 + Y * SIGN * 0.10)
    n = 11
    for i in range(n):
        for z in (-1, 1):
            w.plate(a + v * (80 + 50 * i) + Y * z * 13, Y, v, (24, 9, 47), W.BLUE if i % 2 else A)
    for j in range(5):
        lat = math.pi * (j + 0.5) / 5 - math.pi / 2
        c = a + v * (80 + 50 * n + 60)
        p, q = W.tangent_pair(v)
        m = max(4, round(9 * math.cos(lat)))
        for i in range(m):
            t0 = math.tau * (i + 0.5 * (j % 2)) / m
            o = (p * math.cos(t0) + q * math.sin(t0)) * math.cos(lat) + v * math.sin(lat)
            w.plate(c + o * 66, o, np.cross(v, o), (38, 8, math.tau * 66 * math.cos(lat) / m * 0.92), B)


def coin(w, c, n, r=40.0):
    a, b = W.tangent_pair(W.unit(n))
    n = W.unit(n)
    for i in range(8):
        t = math.tau * (i + 0.5) / 8
        o = a * math.cos(t) + b * math.sin(t)
        w.plate(c + o * r * 0.86, n, np.cross(n, o), (r * 0.30, 11, math.tau * r * 0.86 / 8 * 0.95), C)
        if i % 2 == 0:
            w.plate(c + o * r * 0.36, n, o, (r * 0.50, 8, r * 0.60), C)


def coins(w):
    """A little stream of them from under the window, falling away and slowing down."""
    w.part = "coin"
    rng = np.random.default_rng(SEED)
    for i in range(30):
        t = (i + 0.5) / 30
        p, g, _, _ = at(-0.74 - 1.30 * t, 260 * math.sin(2.1 * i) * (0.25 + 0.75 * t), R + 120 + 170 * math.sin(math.pi * t) + 40 * math.sin(3.7 * i))
        coin(w, p, rng.normal(size=3), 34 + 8 * (i % 3))


def works(w):
    w.part = "works"
    m = 40
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        c = max(4, round(math.tau * r / 48))
        for i in range(c):
            q = math.tau * (i + 0.5 * (j % 2)) / c
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            g = Z * math.cos(q) - X * math.sin(q)
            w.plate(d * (G0 - 14), d, g, (math.pi * G0 / m * 0.90, 8, math.tau * r / c * 0.90), A if j % 5 == 2 and i % 2 else W.BLUE)
            if (3 * i + 5 * j) % 12 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    coins(w)
    lever(w)
    cabinet(w)
    reels(w)
    works(w)
    land.first(w, "picture", "coin", "lever", "line", "window", "rim", "reel", "spoke", "works")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}


SHOTS = {
    "whole": look(at(0.0, 0, 1130)[0], at(0.0, 0, 0)[0], 100, Z),
    "line": look(at(0.12, -SIGN * 250, 1100)[0], at(0.02, SIGN * 120, 690)[0], 88, Z),
    "back": look(at(2.7, 260, 1090)[0], at(2.5, 0, 600)[0], 90, at(2.7)[2]),
    "inside": look(at(1.0, 60, 575)[0], at(1.9, 0, 600)[0], 104, at(1.4)[1]),
    "lever": look(at(-0.9, SIGN * 860, 700)[0], at(-0.3, SIGN * 420, 560)[0], 92, Z),
    "coins": look(at(-1.35, SIGN * 420, 1010)[0], at(-1.1, 0, 800)[0], 96, at(-1.3)[2]),
}
PARTS = {"nucleus": "Splash", "membrane": "Lampions", "cytoplasm": ("Ring", "streams"), "sky": "Witheverything"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.35},
    {"species": "AirPlant", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 7), ("Beetle", "Mass", 4), ("Hummingbird", "Space", 4), ("Silkmoth", "Time", 3))]
HIVES = []
