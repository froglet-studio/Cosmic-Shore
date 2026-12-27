"""A seismograph in the middle of an earthquake: the drum of paper round the core with its line gone wild, the heavy weight on its spring, the pen, and the wave going through the ground below.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "justalorry"
SEED = 2203
NAME = "It Was Probably a Lorry"
DESCRIPTION = "Nothing has happened since Tuesday. The core is inside a drum, and the drum goes round once an hour with a sheet of paper on it, and a pen draws a line. Straight. Straight. Straight. There is a great weight hung on a spring, and it does the only clever thing here, which is to stay where it is. When the ground moves, everything moves but that. So, look. Go round with the gold line. There is the small one, quick and tight, that is only saying that there is a letter coming. Count. One, two, three, four. Then the big one. It goes right off the edge of the paper. Come underneath and see the ground, it is going by like a carpet being shaken. The cups on the hooks are singing. It has stopped. Well. It was probably a lorry."
ORIGIN = {
    "maker": "two plates of the world that have been leaning on one another since before there were people",
    "today": "eleven minutes past four in the morning, four hundred miles off",
    "needs": "a drum to draw on, one heavy thing that will not move, and a floor that will",
}
PAPER, WEIGHT, INK = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
X = W.unit([0.96, 0.03, -0.28])                                              # along the drum
Y = W.unit(UP - X * float(UP @ X))
Z = np.cross(X, Y)
R = 540.0


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def shake(s):
    """How far the pen is thrown, s along the whole of its line from 0 to 1: quiet, the small wave, the great one, and its long tail."""
    if s < 0.34:
        return 5 * math.sin(s * 300)
    if s < 0.50:
        return 34 * math.sin(s * 520) * min(1, (s - 0.34) * 30)
    return 118 * math.exp(-(s - 0.53) * 5.0) * min(1.0, (s - 0.50) * 26) * math.sin(s * 330) * (0.75 + 0.25 * math.sin(s * 61))


def drum(w):
    """The drum: paper in long plates, ruled, with wheels at the ends, and the line wound seven times round it."""
    n = 46
    for i in range(-10, 11):
        for j in range(n):
            f = math.tau * j / n
            if 1.05 < f < 1.75 and abs(i) < 9:                               # a sheet torn off, to go in by
                continue
            d = Y * math.cos(f) + Z * math.sin(f)
            p = X * i * 72.0 + d * R
            if ok(p):
                w.part = "paper"
                w.plate(p, d, X, (math.tau * R / n * 0.95, 9, 69), W.BLUE if j % 6 == 0 or abs(i) == 10 else PAPER)
    N = 1500
    pts = []
    for k in range(N):
        s = k / (N - 1)
        f = 1.8 + math.tau * 6.9 * s
        x = -610 + 1220 * s + shake(s) * 1.0
        if 1.0 < f % math.tau < 1.8:
            if len(pts) > 3:
                line(w, pts)
            pts = []
            continue
        pts.append(X * x + (Y * math.cos(f) + Z * math.sin(f)) * (R + 34))
    if len(pts) > 3:
        line(w, pts)
    for s in (-1, 1):
        for r in (470, 380, 290, 200):
            m = int(math.tau * r / 80)
            for j in range(m):
                f = math.tau * j / m
                p = X * s * 770 + (Y * math.cos(f) + Z * math.sin(f)) * r
                if ok(p) and (r in (470, 200) or j % 4 == 0):
                    w.part = "wheel"
                    w.plate(p, X * s, Y * math.cos(f) + Z * math.sin(f), (70, 20, 82), WEIGHT)


def line(w, pts):
    w.part = "line"
    w.rod(pts, 24, 22, 44, INK)


def weight(w):
    """The weight that stays where it is, on its spring and its long arm, and the pen at the end."""
    c = at(330, 860, 120)
    for i in range(3):
        for j in range(12):
            f = math.tau * j / 12
            d = X * math.cos(f) + Z * math.sin(f)
            p = c + d * 150 + Y * (66 * (i - 1))
            if ok(p):
                w.part = "weight"
                w.plate(p, d, Y, (74, 34, 61), W.BLUE if i == 1 else WEIGHT)
    for s in (-1, 1):
        for r, m in ((104, 8), (40, 3)):
            for j in range(m):
                f = math.tau * j / m
                d = X * math.cos(f) + Z * math.sin(f)
                p = c + d * r + Y * s * 106
                if ok(p):
                    w.part = "weight"
                    w.plate(p, Y * s, d, (70, 18, 60), WEIGHT)
    pts = [c + X * (-170 - 640 * t) + Y * (30 * math.sin(math.pi * t) - 20 * t) for t in np.linspace(0, 1, 14)]
    w.part = "arm"
    w.rod([p for p in pts if ok(p, 470, 1130)], 46, 34, 62, WEIGHT)
    e = c + X * -330
    coil = [at(-420, 1010, 60) + (e - at(-420, 1010, 60)) * t + (X * math.cos(t * 50) + Z * math.sin(t * 50)) * 52 for t in np.linspace(0, 1, 90)]
    w.part = "spring"
    w.rod([p for p in coil if ok(p, 470, 1130)], 18, 18, 42, INK)
    q = c + X * -10 - Y * 150
    for i in range(3):
        p = q - Y * 60 * i - X * 40 * i
        if ok(p, 590):
            w.part = "pen"
            w.plate(p, Z, Y + X * 0.6, (44 - 12 * i, 40 - 10 * i, 62), INK)


def ground(w):
    """The ground, with the wave going through it, in layers, cracked once from side to side."""
    for k in range(3):
        for i in range(-13, 14):
            for j in range(-9, 10):
                x, z = i * 80.0, j * 80.0
                amp = 92 * math.exp(-((x + 200) / 620) ** 2)
                ph = x / 118.0
                y = -760 - 82 * k + amp * math.sin(ph) + 0.00010 * z * z
                crack = x - 260 - 60 * math.sin(z / 130)
                if abs(crack) < 46:
                    continue
                if crack > 0:
                    y -= 74
                p = at(x, y, z)
                if ok(p, 600):
                    slope = amp * math.cos(ph) / 118.0
                    w.part = "ground"
                    w.plate(p, Y - X * slope, X + Y * slope, (75, 11, 75), W.BLUE if k == 1 else (PAPER if k == 0 else WEIGHT))


def build(w):
    drum(w)
    weight(w)
    ground(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "pen", "weight", "line", "spring", "arm", "wheel", "ground", "paper")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(60, 160, 1120), at(0, 20, 0), 114),
    "line": eye(at(560, 420, 820), at(200, 160, 0), 100),
    "weight": eye(at(-560, 860, 480), at(260, 760, 100), 100),
    "under": eye(at(-240, -420, 900), at(60, -640, 0), 104),
}
PARTS = {"nucleus": "Velodrome", "membrane": "Contraption", "cytoplasm": ("Splinter", "layers"), "sky": "Moonrise"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Starling", "Space", 4), ("Hedgehog", "Mass", 2), ("Beetle", "Charge", 4))]
HIVES = []
