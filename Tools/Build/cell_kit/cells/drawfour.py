"""The inside of a mouth organ, half way through a sad one: ten small rooms in a row, two brass tongues in each, and the core in the middle room.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "drawfour"
SEED = 1879
NAME = "It Was Raining, and She Had Gone"
DESCRIPTION = "There are ten small rooms, and each has two brass tongues in it, one for blowing and one for breathing in, and everybody who has ever sat on a step with their hat pulled down has got the whole of it out of those. The core is in the fourth room, where the sad note is. Go along the row through the holes, long tongues at one end and short ones at the other, all shaking so fast that you see them in three places. There is a certain amount of crumbs in here. There is some of everybody who has ever borrowed it. The dog has gone as well, in the next verse. Nobody is going to get it back at this rate."
ORIGIN = {
    "maker": "somebody with a hat and nowhere particular to be",
    "today": "it is the bit where the train goes past",
    "needs": "a road through ten doors in a row, each a little higher than the last",
}
PLATE, BREATH, BRASS = W.TEAMS
X = W.unit([0.96, 0.17, -0.20])
Y = W.unit(np.array([0.0, 1.0, 0.0]) - X * X[1])
Z = np.cross(X, Y)
UP = np.array([0.0, 1.0, 0.0])
STEP = 196.0


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=448, hi=1130):
    return lo < np.linalg.norm(p) < hi


def rooms(w):
    """The comb: walls between the rooms with a round-cornered door each, and the two brass plates cut with slots."""
    for k in range(11):
        x = (k - 5) * STEP
        for i in range(-6, 7):
            for j in range(-3, 4):
                y, z = j * 66.0, i * 66.0
                if (y / 150) ** 4 + ((z - 200) / 190) ** 4 < 1:
                    continue
                p = at(x, y, z - 90)
                if ok(p):
                    w.part = "wall"
                    w.plate(p, X, Z, (62, 10, 62), W.BLUE if abs(j) == 3 or i in (-6, 6) else PLATE)


def tongues(w):
    """The reeds: long at the low end and short at the high end, each drawn at three moments of one shake."""
    for k in range(10):
        x = (k - 4.5) * STEP
        long = 640 - 42 * k
        for s in (-1, 1):
            z0 = 330 if s > 0 else -520
            way = -1 if s > 0 else 1
            for q, amp in enumerate((0, 1, -0.75)):
                n = int(long / 52)
                for i in range(n):
                    t = (i + 0.5) / n
                    bend = amp * 105 * t * t
                    y = s * (262 + 8) + s * bend + (0 if q == 0 else 0)
                    p = at(x, y, z0 + way * t * long)
                    sl = amp * 210 * t / long
                    g = W.unit(Z * way + Y * s * sl)
                    if not ok(p) or (q and t < 0.42):
                        continue
                    n_ = np.cross(X, g)
                    w.part = "reed"
                    w.plate(p, n_, g, ((88 if q == 0 else 72) - 16 * t, 10 if q == 0 else 6, long / n * 0.92), BRASS if q == 0 else W.BLUE)
            for f in (-1, 1):                                                 # the rivet
                p = at(x + f * 24, s * 292, z0)
                if ok(p):
                    w.part = "rivet"
                    w.plate(p, Y * s, X, (34, 18, 34), BRASS)


def covers(w):
    """The two covers, bowed, with a rolled edge at the back, open towards the first view; screws at the ends."""
    for s in (-1, 1):
        for i in range(-8, 9):
            for j in range(9):
                x = i * 122.0 * 0.96
                a = 0.30 + 0.27 * j
                y, z = 300 + 330 * math.sin(a), 470 * math.cos(a) - 130
                if s > 0 and a < 0.8 and abs(i) < 7:
                    continue
                p = at(x, s * y, z)
                if ok(p):
                    n = W.unit(Y * s * 470 * math.sin(a) + Z * 330 * math.cos(a))
                    slot = j == 6 and i % 2 == 0
                    if slot:
                        continue
                    w.part = "cover"
                    w.plate(p, n, X, (118, 7, 112), W.BLUE if j in (0, 8) or i % 5 == 0 and j == 4 else PLATE)


def breath(w):
    """The breath: ribbons that come in at the mouth side of every room, twist through its door and go out past the tongues."""
    rng = np.random.default_rng(SEED)
    for k in range(10):
        for r in range(3):
            x = (k - 4.5) * STEP + (r - 1) * 34
            ph = rng.uniform(0, math.tau)
            last = None
            for i in range(44):
                t = i / 43
                z = 640 - 1480 * t
                y = 74 * math.sin(6 * t + ph) * (0.4 + t) + (r - 1) * 150 * t * t
                q = at(x + 26 * math.sin(8 * t + ph), y, z)
                if last is not None:
                    p, d = (q + last) / 2, q - last
                    if ok(p, 456) and (z < 300 or k % 2 == r % 2):
                        g = W.unit(d)
                        n = W.unit(Y * math.cos(5 * t + ph) + X * math.sin(5 * t + ph))
                        w.part = "breath"
                        w.plate(p, W.unit(n - g * float(n @ g)), g, (30, 8, np.linalg.norm(d) * 0.9), BREATH if r != 1 or i % 7 else W.BLUE)
                last = q


def build(w):
    tongues(w)
    rooms(w)
    breath(w)
    covers(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "reed", "rivet", "wall", "breath", "cover")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1040 + Y * 360 + X * 260, Y * 10, 114),
    "tongues": eye(Z * 760 + Y * 620 - X * 420, X * 120 + Y * 180, 104),
    "row": eye(X * -1110 + Y * 60, X * 300, 104),
    "back": eye(-Z * 1090 + Y * 200, Y * 0, 114),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Headoffice", "cytoplasm": ("Latenightjazz", "layers"), "sky": "Veryloud"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Cicada", "Charge", 4), ("Starling", "Space", 4), ("Hare", "Time", 2), ("Raccoon", "Mass", 1))]
HIVES = []
