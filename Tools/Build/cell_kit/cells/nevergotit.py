"""A paper shredder at work: two rows of round cutters turning into one another, a letter going down between them, and long curling strips falling away below round the core.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "nevergotit"
SEED = 2207
NAME = "We Never Got That Letter"
DESCRIPTION = "It came on Monday, with a red bit at the top. The core is what it said. There are two rows of round knives, and they turn towards each other, each one in the gap between two of the others, so close that there is only room for the thickness of a page, and the page is going in. It is not cross about it. It goes in as one thing and it comes out as eighteen, and each of them has a bit of the date on it. They are lovely, the strips. They fall in long slow curls, like something at a party. Fly down in between two of them, spinning the way that they spin. Somebody very patient with a great deal of tape could put you back. Shake your head. No. Nothing here. Try the other office. We never got that letter."
ORIGIN = {
    "maker": "a man in a hurry, who looked at the thing in the kitchen that makes the noodles",
    "today": "the inspector is parking the car",
    "needs": "two rows of wheels that nearly touch, and a slow soft rain of ribbons under them",
}
PAPER, KNIFE, RED = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
X = W.unit([0.97, 0.02, 0.24])                                               # along the rollers
Y = W.unit(UP - X * float(UP @ X))
Z = np.cross(X, Y)
HIGH = 690.0
R = 190.0


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def cutters(w):
    """The knives: a wheel every so often on each roller, hooked at the edge, those of one between those of the other."""
    for s in (-1, 1):
        for i in range(-6, 7):
            x = i * 116.0 + (58 if s > 0 else 0)
            c = at(x, HIGH, s * 152)
            if np.linalg.norm(c) > 1010:
                continue
            for j in range(14):
                f = math.tau * j / 14 + 0.2 * i
                d = Y * math.cos(f) + Z * math.sin(f)
                t = np.cross(X, d) * s
                for r, size, col in ((R - 34, (30, 17, 76), KNIFE), (R - 104, (30, 24, 40), W.BLUE)):
                    p = c + d * r
                    if ok(p) and (r > 100 or j % 2 == 0):
                        w.part = "knife"
                        w.plate(p, d, t, size, col)
                if j % 2 == 0:
                    p = c + d * (R + 14) + t * 16
                    if ok(p):
                        w.part = "hook"
                        w.plate(p, d - t * 0.5, t + d * 0.6, (26, 22, 50), KNIFE)
        for i in range(-12, 13):
            for j in range(6):
                f = math.tau * j / 6
                d = Y * math.cos(f) + Z * math.sin(f)
                p = at(i * 68, HIGH, s * 152) + d * 44
                if ok(p) and abs(i * 68) < 830:
                    w.part = "axle"
                    w.plate(p, d, X, (42, 9, 64), KNIFE)


def letter(w):
    """The letter: a sheet still whole above, bending over, with a red band at the top and lines of writing."""
    for i in range(-10, 11):
        for j in range(9):
            x = i * 72.0
            y = 890 + 52 * j if j < 4 else 1046 + 20 * (j - 4)
            z = 0 if j < 3 else -26 * (j - 2) ** 1.6
            p = at(x, y, z)
            q = at(x, y + 30, z - 14 * max(0, j - 2))
            if ok(p):
                w.part = "letter"
                w.plate(p, np.cross(X, q - p), X, (56, 11, 67), RED if j > 5 else (W.BLUE if j % 2 and abs(i) < 8 else PAPER))


def strips(w):
    """The strips: each a ribbon that starts between two knives and curls down past the core, one loose turn after another."""
    rng = np.random.default_rng(SEED)
    for k in range(18):
        x0 = (k - 8.5) * 84.0
        side = 1 if k % 2 else -1
        ph, turn, rad = rng.uniform(0, 6), rng.uniform(4.2, 7.0), rng.uniform(56, 92)
        out = rng.uniform(420, 620) * side
        pts, ups = [], []
        n = 170
        length = rng.uniform(0.80, 1.0)
        for i in range(int(n * length)):
            t = i / n
            fall = 470 - 1290 * t
            away = out * math.sin(min(1.0, t * 1.9) * math.pi / 2)
            x = x0 * (1 + 0.10 * t)
            c = at(x, fall, away)
            a = ph + math.tau * turn * t
            g = min(1.0, t * 5)
            p = c + (Z * math.cos(a) + X * math.sin(a)) * rad * g
            m = np.linalg.norm(p)
            if m < 505:
                p = p * (505 / m)
            pts.append(p)
        pts = [p for p in pts if np.linalg.norm(p) < 1120]
        if len(pts) < 10:
            continue
        P = np.array(pts)
        col = RED if k % 5 in (0, 2) else W.BLUE if k % 5 == 4 else PAPER
        w.part = "strip"
        w.rod(P, 44, 10, 58, col, normal=lambda p, X=X: W.unit(p - X * float(p @ X) * 0.9))


def bin_(w):
    """The bin: a pale rim and tall slats, and a heap of old strips in the bottom, flat as straw."""
    for j in range(44):
        f = math.tau * j / 44
        d = X * math.cos(f) + Z * math.sin(f)
        for y in (-330, -404):
            p = d * 1010 + Y * y
            if ok(p):
                w.part = "bin"
                w.plate(p, d, Y, (math.tau * 1010 / 44 * 0.92, 18, 68), W.BLUE)
        if j % 2 == 0:
            for i in range(5):
                p = d * (960 - 62 * i) + Y * (-480 - 74 * i)
                if ok(p):
                    w.part = "bin"
                    w.plate(p, d - Y * 0.6, Y - d * 0.75, (76, 8, 84), KNIFE)
    rng = np.random.default_rng(SEED + 1)
    for i in range(210):
        f, r = rng.uniform(0, math.tau), 640 * math.sqrt(rng.uniform(0, 1))
        p = at(r * math.cos(f), -900 + rng.uniform(0, 130) + 0.00022 * r * r, r * math.sin(f))
        if ok(p, 640):
            g = W.unit(rng.normal(size=3) * (1, 0.3, 1))
            w.part = "straw"
            w.plate(p, Y + rng.normal(size=3) * 0.3, g, (30, 13, 98), (PAPER, RED, PAPER, W.BLUE)[i % 4])


def build(w):
    cutters(w)
    letter(w)
    strips(w)
    bin_(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hook", "knife", "axle", "letter", "strip", "bin", "straw")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(120, 60, 1130), at(0, 30, 0), 114),
    "knives": eye(at(-240, 860, 700), at(60, 680, 0), 100),
    "among": eye(at(-930, -60, 330), at(60, 0, 200), 106),
    "up": eye(at(260, -620, 760), at(0, 330, 0), 108),
}
PARTS = {"nucleus": "Bessiewentfirst", "membrane": "Bookstacks", "cytoplasm": ("Wager", "streams"), "sky": "Bookpiles"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Raccoon", "Charge", 3), ("Moth", "Space", 4), ("Gecko", "Time", 3), ("Penguin", "Mass", 2))]
HIVES = []
