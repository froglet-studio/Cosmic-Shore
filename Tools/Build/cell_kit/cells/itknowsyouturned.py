"""There is a weight in here on four springs, and it is the only one who noticed that you lay down.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itknowsyouturned"
SEED = 2720
NAME = "It Knows You Have Turned It Over and It Will Turn Over Too"
DESCRIPTION = "There is a chip in your telephone, and in the chip there is a weight, on springs, and the weight has fingers, and the fingers stand between other fingers and do not touch. The whole of it would sit on the end of a pin. Tilt it, and the weight slides over by less than the width of one atom of anything you can think of, and the gaps on one side get smaller and the gaps on the other get larger. It counts what is in the gaps. Then it turns the picture the right way up, and you were lying on your side, and you did not want it to."
SUBJECT = "The gyroscope and accelerometer in a telephone, a tiny silicon weight on springs with comb fingers that feels when it is turned."
ORIGIN = {
    "maker": "acid, eating round a pattern",
    "today": "noticing",
    "needs": "somebody to lie down",
}
FIXED, SPRING, WEIGHT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
LEAN = 0.38                                                                  # how far over it has been tipped
X = np.array([math.cos(LEAN), math.sin(LEAN), 0.0])
Y = np.array([-math.sin(LEAN), math.cos(LEAN), 0.0])
Z = np.array([0.0, 0.0, -1.0])
SLID = 15.0                                                                  # and how far the weight has gone, because of it


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def weight(w):
    """The weight: a square plate with holes in it, so that the acid could get underneath, and a great many fingers."""
    for i in range(-13, 14):
        for j in range(-13, 14):
            x, y = 47.0 * i, 47.0 * j
            if max(abs(x), abs(y)) < 440 or math.hypot(x, y) < 470:
                continue
            hole = i % 3 == 0 and j % 3 == 0
            for z in (-34, 34):
                p = at(x - SLID, y, z)
                if fits(p) and not hole:
                    w.part = "weight"
                    w.plate(p, Z * np.sign(z), Y, (42, 12, 42), WEIGHT if (i + j) % 4 else W.BLUE)
            if hole:
                for e in range(4):
                    f = math.tau * e / 4
                    o = X * math.cos(f) + Y * math.sin(f)
                    if fits(at(x - SLID, y) + o * 20):
                        w.part = "hole"
                        w.plate(at(x - SLID, y) + o * 20, o, Z, (32, 8, 54), W.BLUE)


def fingers(w):
    """Fingers standing between fingers, and not touching."""
    for s in (-1, 1):
        for j in range(-8, 9):
            y = 70.0 * j
            for i in range(5):
                p = at(s * (672 + 48.0 * i) - SLID, y)
                if fits(p, far=1120):
                    w.part = "finger"
                    w.plate(p, Y, X, (54, 15, 44), WEIGHT)
            for i in range(6):
                p = at(s * (712 + 48.0 * i), y + 35)
                if fits(p, far=1130):
                    w.part = "other finger"
                    w.plate(p, Y, X, (66, 12, 44), FIXED)
            for z in (-22, 22):
                p = at(s * 985, y + 17, z)
                if fits(p, far=1135):
                    w.part = "wall"
                    w.plate(p, X * -s, Y, (40, 16, 64), FIXED if j % 3 else W.BLUE)
            for k in range(3):                                               # what is in the gaps, being counted
                p = at(s * (735 + 82.0 * k), y + 17)
                if fits(p, far=1110) and (j + k) % 2:
                    w.part = "count"
                    w.plate(p, X, Y, (8, 8, 15 if s > 0 else 21), W.BLUE)


def springs(w):
    """Four thin springs, folded up small, with its whole weight on them."""
    for t in (-1, 1):
        for s in (-1, 1):
            x0 = s * 430
            for k in range(6):
                y = t * (672 + 44.0 * k)
                for i in range(7):
                    p = at(x0 + s * (-150 + 50.0 * i) - SLID * (1 - k / 5), y)
                    if fits(p, far=1130):
                        w.part = "spring"
                        w.plate(p, Y, X, (44, 13, 46), SPRING)
                if k < 5:
                    e = 1 if k % 2 else -1
                    p = at(x0 + s * 172 * e - SLID * (1 - k / 5), y + t * 22)
                    if fits(p, far=1130):
                        w.part = "bend"
                        w.plate(p, X * e * s, Y, (44, 13, 38), SPRING)
            for i in range(3):
                for j in range(2):
                    p = at(x0 + s * (-60 + 60 * i), t * (925 + 46 * j))
                    if fits(p, far=1140):
                        w.part = "anchor"
                        w.plate(p, Z, X, (40, 60, 52), SPRING if (i + j) % 2 else W.BLUE)


def telephone(w):
    """The telephone, tipped as you tipped it, and the picture in it the right way up again."""
    c = np.array([0.0, 0.0, 800.0])
    for i in range(-6, 7):
        for t in (-1, 1):
            p = c + X * 58 * i + Y * 400 * t * 0 + Y * (640 * t if False else 400 * t)
            if fits(p + Z * 0, far=1140):
                w.part = "case"
                w.plate(p, Y * t, X, (84, 20, 53), SPRING if i % 3 else W.BLUE)
    for j in range(-6, 7):
        for s in (-1, 1):
            p = c + X * 382 * s + Y * 58 * j
            if fits(p, far=1140):
                w.part = "case"
                w.plate(p, X * s, Y, (84, 20, 53), SPRING if j % 3 else W.BLUE)
    rows = ("..............", "...X......X...", "...XX....XX...", "...XXXXXXXX...", "..XXXXXXXXXX..", "..XXOXXXXOXX..", "..XXXXXXXXXX..", "..XXXXOOXXXX..", "..XXXOXXOXXX..", "...XXXXXXXX...", "....XXXXXX....", "..............")
    n = len(rows)
    for a, row in enumerate(rows):
        for b, v in enumerate(row):
            x, y = 47.0 * (b - 6.5), 47.0 * ((n - 1) / 2 - a)
            p = c + np.array([x, y, 26 if v == "." else 0])
            if abs(np.dot(p - c, X)) < 345 and abs(np.dot(p - c, Y)) < 365 and fits(p, far=1140):
                w.part = "picture"
                w.plate(p, Z, UP, (42, 12, 42), {"X": WEIGHT, "O": W.BLUE, ".": FIXED}[v])


def chip(w):
    """The rest of the chip, with wires as thin as hair going off it."""
    for i in range(26):
        f = math.tau * i / 26
        a = at(960 * math.cos(f), 960 * math.sin(f), -190)
        for k in range(9):
            t = k / 8
            p = a * (0.90 + 0.10 * t) + Z * (-60 - 560 * t + 260 * math.sin(math.pi * t) * 1.2)
            q = a * (0.90 + 0.10 * (t + 0.02)) + Z * (-60 - 560 * (t + 0.02) + 260 * math.sin(math.pi * (t + 0.02)) * 1.2)
            if fits(p, 520, 1130):
                w.part = "wire"
                w.plate(p, W.tangent_pair(W.unit(q - p))[0], W.unit(q - p), (13, 13, 66), W.BLUE if i % 3 else SPRING)


def build(w):
    weight(w)
    springs(w)
    fingers(w)
    telephone(w)
    chip(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "finger", "spring", "bend", "weight", "hole", "other finger", "wall", "anchor", "count", "picture", "case", "wire")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 180, -1120], [0, 0, 0], 110),
    "fingers": eye([660, 560, -560], [820, 330, 0], 96),
    "spring": eye([-560, 760, -520], [-330, 720, 0], 100),
    "picture": eye([430, 330, 240], [0, 0, 800], 108),
}
PARTS = {"nucleus": "Jackinthebox", "membrane": "Hourglasses", "cytoplasm": ("Dust", "streams"), "sky": "Patchwork"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Time", 4), ("Lantern", "Charge", 4), ("Moth", "Space", 3), ("Ant", "Mass", 4))]
HIVES = []
