"""A chain reaction: one slow small thing goes into a heavy lump, the lump wobbles like a drop and comes in two, and two or three more small things fly out of it to find the next.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "allthewaydowntoone"
SEED = 2640
NAME = "It Splits, and Then They Split"
DESCRIPTION = "They built it under the seats of a football ground, out of black bricks, and nobody told the football. A man stood on the top with an axe, in case. One goes in, quite slowly. The big one takes it, and wobbles, and gets a waist, and then there are two of them going away from each other very fast, and three small ones that did not belong to anybody. Two get lost. One finds the next. If it is always exactly one, you can boil a kettle on it."
ORIGIN = {
    "maker": "somebody with a great many black bricks and the use of a football ground",
    "today": "twenty-five past three on a cold afternoon",
    "needs": "one to go in, and on average exactly one to come out again",
}
LEFT, RIGHT, LOOSE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def splitting(w):
    """The big one, at the very moment: a lump at each end, and a waist that is just about to go, with the core in it."""
    for e, dom, size in ((-1, LEFT, 285), (1, RIGHT, 330)):
        c = np.array([e * (1010 - size), e * 26.0, 0])
        for i, d in enumerate(W.fibonacci(72 if e < 0 else 92)):
            p = c + d * size
            if 505 < np.linalg.norm(p) < 1125:
                ball(w, p, 46, dom, "lumps", 9, 14, 0 if i % 5 else 2)
        for j in range(3):                                                   # the shoulders, leaning in over the waist
            r = 330 - 34 * j
            for i in range(17):
                a = math.tau * (i + 0.5 * (j % 2)) / 17
                p = np.array([e * (395 - 62 * j), (r + 40 * j) * 1.12 * math.cos(a), (r + 40 * j) * 1.12 * math.sin(a)])
                p = p if np.linalg.norm(p) > 500 else W.unit(p) * (500 + 6 * j)
                ball(w, p, 38, dom, "waist", 7, 13)


def loose(w):
    """The small ones that did not belong to anybody, each with the way it has come behind it, and who it is going to meet."""
    for i, (d, far) in enumerate((((-0.18, 0.86, -0.46), True), ((0.30, -0.78, -0.55), False), ((0.12, 0.42, 0.90), True))):
        d = W.unit(d)
        a, b = W.tangent_pair(d)
        for k in range(9):
            t = 470 + 44 * k
            w.part = "tracks"
            w.plate(d * t, a, d, (26 + 4 * k, 24, 30), LOOSE)
        ball(w, d * 880, 62, LOOSE, "loose ones", 20, 30)
        if far:                                                              # the next big one, round, that has not heard
            for q in W.fibonacci(16):
                p = d * 1040 + q * 74
                ball(w, p, 24, LEFT if q[0] > 0 else RIGHT, "next", 5, 11)
    for k in range(10):                                                      # and the slow one that started it
        t = 0.5 + k
        w.part = "tracks"
        w.plate([-60 - 32 * t, 455 + 52 * t, -330 - 30 * t], [1, 0, 0.3], [-32, 52, -30], (17, 12, 24), LOOSE if k % 2 else W.BLUE)


def pile(w):
    """The black bricks, in steps, under the seats, with holes left for the lumps, and the man on the top with an axe."""
    for j in range(6):
        y = -1010 + 74 * j
        for i in range(-8, 9):
            for k in range(-6, 9):
                p = np.array([124.0 * i + 62 * (j % 2), y, 118.0 * k])
                r = np.linalg.norm(p)
                if not 700 + 34 * j < r < 1130 or p[2] < -560 + 150 * j or (i + 2 * k + j) % 3 == 0:
                    continue
                w.part = "bricks"
                w.plate(p, UP, [1, 0, 0], (104, 60, 112), RIGHT if (i + k + j) % 15 == 0 else W.BLUE)
                if (i * 3 + k + j) % 7 == 0:
                    w.part = "slugs"
                    w.plate(p + np.array([0, 0, -64.0]), [0, 0, 1], UP, (62, 34, 50), LOOSE)
    c = np.array([610.0, -500, 560])
    for at, size, dom in (((-14, 40, 0), (22, 24, 76), RIGHT), ((14, 40, 0), (22, 24, 76), RIGHT), ((0, 118, 0), (58, 34, 76), LEFT), ((0, 182, 0), (34, 34, 38), W.BLUE), ((-46, 146, -10), (58, 17, 18), LEFT), ((-78, 178, -10), (13, 13, 116), W.BLUE), ((-98, 224, -10), (40, 13, 38), LOOSE)):
        w.part = "the man"
        w.plate(c + np.array(at, float), [0, 0, 1], UP, size, dom)


def build(w):
    splitting(w)
    loose(w)
    pile(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the man", "loose ones", "tracks", "slugs", "lumps", "waist", "next", "bricks")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-150, 330, -1110], [0, 20, 0], 108),
    "one end": eye([-1030, 330, -420], [80, -30, 0], 104),
    "pile": eye([300, -260, -960], [120, -520, 300], 104),
    "above": eye([90, 1110, -260], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Whoiswalkingwho", "membrane": "Whereistherestofme", "cytoplasm": ("Slowlane", "streams"), "sky": "Blackboard"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 6), ("Beetle", "Mass", 3), ("Starling", "Space", 4), ("Hare", "Time", 3))]
HIVES = []
