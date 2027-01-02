"""A kingfisher the instant its bill touches the water, and the core directly underneath.

It has already allowed for the fish not being where it looks. It shut its eyes a moment ago and cannot change its mind.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "kingfisher"
SEED = 491
NAME = "Already Too Late"
DESCRIPTION = "A kingfisher is coming straight down on the core with its wings shut back, and the fish have just heard about it. Fly down the length of the bird to the tip of its bill, out over the first ripples, and under the water after the fish."
PARTS = {"nucleus": "Itisnotintherules", "membrane": "Holdthereins", "cytoplasm": ("Tadpole", "streams"), "sky": "Thatisabigone"}
ORIGIN = {
    "maker": "a living kingfisher, and a pool that was quite still",
    "today": "a hunter comes at its prey along the ground both of them are on",
    "needs": "a diver: a hunter that waits outside the world of its prey and comes through the surface of it at one point, and a surface that carries the news outward in rings",
}
Y = W.unit(np.array([0.10, 0.98, 0.14]))
Z = W.unit(np.array([-0.60, 0.0, 0.80]) - Y * (np.array([-0.60, 0.0, 0.80]) @ Y))
X = np.cross(Y, Z)
COAT, WATER, VEST = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def bird(w):
    body = B.Body(B.path([at(0, 730, 0), at(0, 800, 0), at(0, 900, -6), at(0, 1010, -14)], 30), [(0, 78), (0.35, 118), (0.7, 96), (1, 46)], [(0, 76), (0.35, 108), (0.7, 88), (1, 40)], back=-Z)
    c = at(0, 690, 0)
    w.part = "bill"
    for i in range(6):                                                      # straight down
        r = 40 - 5.4 * i
        w.ring(at(0, 602 - 25 * i, 4), -Y, r, 23, 14, 6, VEST)
    w.part = "eye"
    for m in (-1, 1):
        o = W.unit(X * m * 0.9 + Z * 0.40)
        w.plate(c + o * 100 - Y * 14, o, Y, (24, 13, 24), W.BLUE)
        w.ring(c + o * 90 - Y * 14, o, 32, 20, 14, 9, VEST, face="axis")
    w.part = "cap"
    for d in W.fibonacci(86):
        p = c + X * (d @ X) * 86 + Y * (d @ Y) * 84 + Z * (d @ Z) * 90
        if d @ Y < -0.75:
            continue
        w.plate(p, d, W.unit(Y - d * (d @ Y) + X * 1e-3), (30, 14, 40), VEST if d @ Z > 0.35 and d @ Y > -0.1 else COAT)
    w.part = "crest"
    for j in range(13):                                                     # blown up the back of the neck
        f = (j - 6) * 0.20
        d = W.unit(-Z * math.cos(f) + X * math.sin(f))
        b = W.unit(Y * 0.86 + d * 0.5)
        w.rod([c + d * 88 + Y * 26 + b * e for e in (8, 46, 84, 118)], 17, 13, 36, COAT, normal=d, taper=lambda u: 1.2 - 0.7 * u)
    for m in (-1, 1):                                                       # the wings, half shut and swept up
        s = at(m * 96, 812, -18)
        wrist = at(m * 232, 742, -10)
        for lay, (cnt, L0, L1, wd, part, z) in enumerate(((10, 420, 230, 38, "flight feather", -22), (7, 240, 140, 42, "covert", 6), (5, 116, 78, 42, "shoulder", 34))):
            for i in range(cnt):
                t = i / (cnt - 1)
                b = 1.02 - 1.0 * t
                root = wrist + (s - wrist) * t * 0.92 + Z * z
                d = W.unit(X * m * math.sin(b) + Y * math.cos(b))
                L = L0 + (L1 - L0) * t ** 1.4
                w.part = part
                w.rod([hold(root + d * e, 480, 1160) for e in np.linspace(10, L, max(3, int(L / 48)))], wd, 13, 46, (W.BLUE if lay == 1 and i % 2 else COAT), normal=Z, taper=lambda u: 1.12 - 0.42 * u * u)
    w.part = "tail"
    for j in range(7):
        f = (j - 3) * 0.11
        d = W.unit(Y * math.cos(f) + X * math.sin(f) - Z * 0.05)
        w.rod([at((j - 3) * 15, 1008, -34) + d * e for e in (8, 62, 122)], 27, 12, 52, COAT if j % 2 == 0 else W.BLUE, normal=Z)
    w.part = "foot"
    for m in (-1, 1):                                                       # tucked up
        for j in range(3):
            w.rod([at(m * 34 + (j - 1) * 13, 930, 92) + W.unit(Y + Z * 0.3) * e for e in (6, 34, 62)], 11, 11, 26, VEST, normal=Z)
    w.part = "coat"
    B.tufts(w, body, 12, 32, lambda s, f, i, q: VEST if math.cos(f) < 0.1 else COAT, along=1, out=0.08, long=1.5, thick=15, seed=11)
    w.sow(at(330, 960, -60), X, W.LEDGE)
    w.sow(at(-330, 960, -60), -X, W.LEDGE)


def water(w):
    """The surface, with the first rings going out. The news has got as far as the seventh."""
    rings = 23
    for i in range(rings):
        r = 500 + 28 * i
        lift = 66 * math.exp(-((i - 2) / 2.6) ** 2) * (1 if i % 2 == 0 else -0.55) + 17 * math.sin(i * 1.55) * math.exp(-i / 13)
        y = 40 + lift
        if math.hypot(r, y) > 1165:
            break
        m = int(2 * math.pi * r / 54)
        slope = 0.30 * math.cos(i * 1.55) * math.exp(-i / 13)
        for q in range(m):
            f = 2 * math.pi * (q + 0.5 * (i % 2)) / m
            if i > 7 and (q * 7 + i * 3) % 11 < 2:                          # gaps, so that the fish show through
                continue
            d = X * math.cos(f) + Z * math.sin(f)
            w.part = "ripple"
            w.plate(d * r + Y * y, W.unit(Y - d * slope), d, (50, 8, 25), W.BLUE if i % 4 == 1 else WATER)
        if i in (9, 16):
            for q in range(5):
                f = 2 * math.pi * (q + 0.3 * i) / 5
                d = X * math.cos(f) + Z * math.sin(f)
                w.sow(d * r + Y * (y + 40), Y, W.CLIMB)
    w.part = "drop"                                                         # the crown it has knocked up
    for j in range(30):
        f = 2 * math.pi * j / 30
        d = X * math.cos(f) + Z * math.sin(f)
        h = 150 + 70 * math.sin(j * 2.1)
        P = [d * (486 + 0.22 * e + 0.0012 * e * e) + Y * (96 + e) for e in np.linspace(0, h, 5)]
        w.rod(P, 26, 15, h / 4 * 0.92, WATER, normal=d, taper=lambda u: 1.25 - 0.75 * u)
        tip = P[-1] + Y * 44 + d * 12
        for e, z in ((0, 24), (34 + 9 * (j % 3), 15)):
            w.plate(tip + Y * e, d, Y, (z, z, z), W.BLUE)


def fish(w):
    """Every one of them has turned outward at once."""
    rm = D.Room(w)
    n = 0
    for i, d in enumerate(W.fibonacci(330)):
        if not -0.93 < d @ Y < -0.16:
            continue
        flat = W.unit(d - Y * (d @ Y))
        for r in ((700, 1010) if i % 2 else (860,)):
            c = d * r
            g = W.unit(flat * 0.9 - Y * 0.28 + np.cross(Y, flat) * 0.35 * math.sin(i * 2.3))
            if not rm.free(c, 78, 4):
                continue
            up = W.unit(Y - g * (Y @ g))
            s_ = np.cross(up, g)
            w.part = "fish"
            for a, (hgt, wide) in ((46, (32, 26)), (14, (46, 30)), (-18, (40, 32)), (-46, (22, 20))):
                bend = s_ * 10 * math.sin(a * 0.04 + i)
                w.plate(c + g * a + bend, s_, g, (hgt, wide, 29), W.BLUE if a == 14 else VEST if n % 3 else COAT)
            w.part = "fin"
            for m in (-1, 1):
                w.rod([c - g * 60 + up * m * 6, c - g * 90 + up * m * 32], 20, 11, 36, VEST if n % 3 else COAT, normal=s_)
            if n % 9 == 0:
                w.sow(c + up * 70, up, W.CLIMB)
            rm.see()
            n += 1


def build(w):
    bird(w)
    water(w)
    fish(w)
    B.first(w, "eye", "bill", "crest", "foot", "drop", "tail", "cap", "shoulder", "covert", "flight feather", "coat")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 420, 1070).tolist(), "target": at(0, 300, 0).tolist(), "fov": 108},
    "bird": {"pos": at(520, 640, 740).tolist(), "target": at(0, 780, 0).tolist(), "fov": 92},
    "under": {"pos": at(-380, -560, 880).tolist(), "target": at(60, -40, -60).tolist(), "fov": 108},
    "tail": {"pos": at(430, 1010, -330).tolist(), "target": at(-40, 300, 60).tolist(), "fov": 104},
}
FLORA = [
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Iris", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Frogspawn", "element": "Time", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kingfisher", "Charge"), ("Minnow", "Space"), ("Mayfly", "Mass"), ("WaterStrider", "Time"))]
HIVES = []
