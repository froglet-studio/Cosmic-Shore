"""It has been wound up for the winter, and there is one word on the reel, and the word is don't.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "countedthecold"
SEED = 2729
NAME = "It Counted the Cold Days, and That Was Enough of Them"
DESCRIPTION = "A seed that comes up in October looks at the sun and it looks just like March. So it does not trust the sun. It has a string wound on a reel, and on the string there is one word, and the word is don't. While that can be read there will be no flowers. Each cold day winds the string up a little tighter, and one warm day at Christmas does not undo it. After about forty there is no reading it any more. Then the days get long, and something is made in the leaves and sent up the stalk, and it says now."
SUBJECT = "Vernalisation, a winter plant counting cold days before it flowers, a gene wound up on spools and silenced."
ORIGIN = {
    "maker": "a seed that does not trust the sun",
    "today": "the last cold morning",
    "needs": "forty of them",
}
GREEN, REEL, SUN = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
SOIL = -560.0


def reel(w):
    """The string on its reel. At one end it is loose and can be read. At the other it is wound so tight that nobody can."""
    axis = W.unit([1.0, 0.10, 0.0])
    u, v = W.tangent_pair(axis)
    for i in range(1750):                                                    # the string
        t = i / 1750
        f = math.tau * 22 * t ** 1.9
        x = -760 + 1520 * t
        r = 640 - 90 * t
        o = u * math.cos(f) + v * math.sin(f)
        p = axis * x * 0.86 + o * r
        d = W.unit(axis * 1520 * 0.86 / 1750 + np.cross(axis, o) * r * math.tau * 22 * 1.9 * max(t, 0.002) ** 0.9 / 1750)
        if fits(p, 470, 1130) and not (o[2] < -0.72 and abs(x) < 430):
            w.part = "string"
            w.plate(p, o, d, (26, 7, 37), REEL if i % 11 else W.BLUE)
    for k in range(8):                                                       # the spools it goes round: far apart, then close together
        t = (k + 0.5) / 8
        x = (-760 + 1520 * t ** 0.5) * 0.86
        r = 545 - 80 * t
        n = 26
        for i in range(n):
            f = math.tau * (i + 0.5 * (k % 2)) / n
            o = u * math.cos(f) + v * math.sin(f)
            p = axis * x + o * r
            if fits(p, 450, 1130) and not (o[2] < -0.72 and abs(x) < 430):
                w.part = "spool"
                w.plate(p, o, axis, (math.tau * r / n - 14, 15, 48), W.BLUE if i % 4 else REEL)


LETTERS = {
    "D": ("110", "101", "101", "101", "110"), "O": ("111", "101", "101", "101", "111"),
    "N": ("101", "111", "111", "101", "101"), "T": ("111", "010", "010", "010", "010"), "'": ("1", "1", "0", "0", "0"),
}


def word(w):
    """The one word on it."""
    x = -358.0
    for ch in "DON'T":
        rows = LETTERS[ch]
        for j, row in enumerate(rows):
            for i, bit in enumerate(row):
                if bit == "1":
                    p = np.array([x + 48 * i, 905 - 48 * j, 90.0])
                    w.part = "word"
                    w.plate(p, [0, 0, -1], UP, (46, 30, 46), SUN)
        x += 48 * len(rows[0]) + 32


def plant(w):
    """The rest of it: a flat rosette with its back to the snow, and one bud, waiting for a word."""
    c = np.array([0.0, SOIL + 20, -420.0])
    for k in range(17):
        f = k * W.GOLDEN
        long = 150 + 11 * k
        o = np.array([math.cos(f), 0, math.sin(f)])
        s = np.cross(UP, o)
        for i in range(int(long / 32)):
            t = (i + 0.5) / int(long / 32)
            wide = 62 * math.sin(math.pi * min(1, 0.16 + 0.80 * t))
            p = c + o * (48 + 32 * i) + UP * (90 - 4.4 * k + 26 * math.sin(math.pi * t))
            for e in (-1, 1):
                if fits(p + s * wide * 0.5 * e):
                    w.part = "leaf"
                    w.plate(p + s * wide * 0.52 * e, W.unit(UP + 0.25 * s * e), o, (wide * 0.94, 20, 30), GREEN if i % 4 or e > 0 else W.BLUE)
    for i in range(4):
        w.part = "bud"
        w.plate(c + UP * (110 + 33 * i), [0, 0, -1], UP, (20, 20, 31), GREEN)
    T.ball(w, c + UP * 270, 40, UP, lambda o: SUN if o[1] > 0.35 else GREEN, 23, 13)


def snow(w):
    for i in range(-15, 16):
        for j in range(-15, 16):
            x, z = 70.0 * i + 35 * (j % 2), 66.0 * j
            y = SOIL - 0.00022 * (x * x + z * z) + 16 * math.sin(0.006 * x) * math.cos(0.007 * z)
            p = np.array([x, y, z])
            if fits(p, 480, 1130):
                w.part = "snow"
                w.plate(p, UP, [0, 0, 1], (64, 12, 60), W.BLUE if (i * 5 + j * 3) % 6 else GREEN)


def tally(w):
    """Forty cold days, chalked up in fives, and one warm one at Christmas that did not count."""
    for k in range(8):
        for i in range(5):
            f = math.pi + (0.72 + 0.30 * (k % 4)) * (1 if k < 4 else -1)
            o = np.array([math.sin(f), 0, math.cos(f)])
            s = np.cross(UP, o)
            c = o * 880 - UP * 250
            if i < 4:
                for h in range(3):
                    w.part = "day"
                    w.plate(c + s * (44 * (i - 1.5)) + UP * 46 * (h - 1), -o, UP, (17, 17, 43), SUN if k == 4 and i == 0 else W.BLUE if i % 2 else GREEN)
            else:
                for h in range(5):
                    w.part = "day"
                    w.plate(c - o * 36 + s * 43 * (h - 2) + UP * 24 * (h - 2), -o, W.unit(s * 43 + UP * 24), (17, 17, 46), GREEN)


def build(w):
    word(w)
    plant(w)
    tally(w)
    reel(w)
    snow(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "word", "bud", "leaf", "day", "string", "spool", "snow")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 330, -1110], [0, 10, 0], 112),
    "plant": eye([-330, -190, -960], [20, -420, -380], 92),
    "reel": eye([-760, 420, -640], [160, 60, 60], 106),
    "tally": eye([60, -60, -760], [900, -250, -330], 104),
}
PARTS = {"nucleus": "Blessyou", "membrane": "Couldyouturnitdown", "cytoplasm": ("Snowflake", "streams"), "sky": "Hecameoverfaint"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Moth", "Space", 3), ("Kitten", "Mass", 3), ("Lantern", "Charge", 3))]
HIVES = []
