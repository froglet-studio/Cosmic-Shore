"""A leaf letting go in autumn: a layer of cork cells growing across the stalk, the green being taken apart and carried indoors, and the pipes shut one after another.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "lastoneout"
SEED = 2652
NAME = "The Whole Street Has Been Told to Go Quietly"
DESCRIPTION = "It is not the wind. The wind only gets the blame. It has been going on for three weeks. First they took the green apart, it was the good china, and carried it indoors down the stairs, and what was left was the yellow, that had been behind it all summer. Then they shut the pipes. Then a wall went up across the stalk, very neat, one brick thick, with the mortar left out of one side. After that it is hanging on by three threads. It was asked nicely."
ORIGIN = {
    "maker": "a beech, at the end of a drive, that does this every year",
    "today": "the third week of October",
    "needs": "shorter days, some cork, and nobody to make a fuss",
}
GREEN, CORK, YELLOW = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
AXIS = W.unit([0.22, 1.0, 0.10])
A, B = W.tangent_pair(AXIS)


def at(f, r, h):
    return AXIS * h + (A * math.cos(f) + B * math.sin(f)) * r


def stalk(w):
    """The end of the stalk, cut open towards you: a thick skin above the wall and another below it, and a hand's breadth of daylight between."""
    for side in (-1, 1):
        for j in range(8):
            h = side * (150 + 98 * j)
            r = 700 + 34 * math.cos(j * 0.5) + (24 * j if side > 0 else 0)
            n = int(math.tau * r / 92)
            for i in range(n):
                f = math.tau * (i + 0.5 * (j % 2)) / n
                o = at(f, 1, 0)
                p = at(f, r + 16 * math.sin(f * 7), h)
                if o[2] < -0.12 or np.linalg.norm(p) > 1125:
                    continue
                w.part = "stalk"
                w.plate(p, o, AXIS, (math.tau * r / n * 0.92, 24, 90), (CORK if (i + j) % 6 else W.BLUE) if side > 0 else (YELLOW if (i * 3 + j) % 4 else GREEN))


def bricks(w):
    """The wall, one brick thick: finished at the back, and going up brick by brick at the front, with the mortar left out underneath."""
    for j in range(5):
        r = 500 + 74 * j
        n = int(math.tau * r / 88)
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            o = at(f, 1, 0)
            if o[2] < -0.55 + 0.10 * j:
                continue
            for k in range(2):
                w.part = "bricks"
                w.plate(at(f, r, 26 - 58 * k), AXIS, o, (math.tau * r / n * 0.86, 44, 64), CORK if k == 0 else W.BLUE)
    for i in range(9):                                                       # some still lying about
        f = -math.pi / 2 + (i - 4) * 0.24
        d = W.fibonacci(9)[i]
        w.part = "loose"
        w.plate(np.array([(i - 4) * 105.0, 30 + 22 * math.sin(i * 2), -720 - 30 * math.cos(i)]), UP + d * 0.5, d, (74, 42, 62), CORK)


def pipes(w):
    """The pipes, five of them, each shut with a plug; and the three threads that are all that is holding it."""
    for m in range(5):
        f0 = math.pi / 2 + (m - 2) * 0.62
        c = at(1.2 + (m - 2) * 0.66, 590, 0)
        c = c if c[2] > -200 else c * [1, 1, -1]
        for side in (-1, 1):
            for j in range(10):
                h = side * (92 + 62 * j)
                for i in range(7):
                    g = math.tau * (i + 0.5 * (j % 2)) / 7
                    o = A * math.cos(g) + B * math.sin(g)
                    p = c + AXIS * h + o * 46
                    if 455 < np.linalg.norm(p) < 1110:
                        w.part = "pipes"
                        w.plate(p, o, AXIS, (37, 12, 56), GREEN if j % 4 else W.BLUE)
            for q in W.fibonacci(10):
                w.part = "plugs"
                w.plate(c + AXIS * side * 66 + q * 34, q, W.tangent_pair(q)[0], (32, 13, 32), CORK)
    for m, x in enumerate((-520, 40, 560)):
        p, q = np.array([x, 210.0, -560]), np.array([x + 60.0 * (m - 1), -230.0, -590])
        w.part = "threads"
        w.rod([p + (q - p) * t + np.array([26 * math.sin(t * 7 + m), 0, 0]) for t in np.linspace(0, 1, 9)], 17, 15, 46, YELLOW, normal=[0, 0, 1])


def china(w):
    """The green, taken apart, going indoors: up a long stair in small pieces, everybody carrying one."""
    for i in range(44):
        t = i / 43
        f = -2.6 + 5.6 * t
        r = 880 - 60 * t
        p = np.array([r * math.sin(f) * 0.9, -760 + 1560 * t, -r * math.cos(f) * 0.72])
        if not 480 < np.linalg.norm(p) < 1110:
            continue
        along = np.array([math.cos(f), 0.35, math.sin(f) * 0.72])
        w.part = "stair"
        w.plate(p, UP, along, (92, 13, 58), W.BLUE)
        if i % 2 == 0:
            w.part = "china"
            for k in range(3):
                g = math.tau * k / 3 + i
                w.plate(p + UP * 48 + np.array([math.cos(g), 0, math.sin(g)]) * 25, UP + np.array([math.cos(g), 0, math.sin(g)]), [-math.sin(g), 0, math.cos(g)], (32, 15, 42), GREEN)


def build(w):
    bricks(w)
    pipes(w)
    stalk(w)
    china(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "threads", "loose", "plugs", "bricks", "pipes", "china", "stair", "stalk")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([420, 300, -900], [-40, -30, 120], 106),
    "wall": eye([-300, 330, -1080], [0, -20, 60], 104),
    "threads": eye([-700, -60, -860], [120, 0, -300], 100),
    "below": eye([330, -960, -420], [0, -60, 100], 106),
}
PARTS = {"nucleus": "Wheelbarrow", "membrane": "Laboratory", "cytoplasm": ("Leaflitter", "even"), "sky": "Rooftops"}
FLORA = [
    {"species": "Mistletoe", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 4), ("Moth", "Time", 4), ("Starling", "Space", 4), ("Beetle", "Charge", 3))]
HIVES = []
