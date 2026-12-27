"""It is a book, and it has been burnt, and it must not on any account be opened.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "everyleafofit"
SEED = 2703
NAME = "Do Not Unroll It Whatever You Do"
DESCRIPTION = "It was a library, and a mountain fell on it. What came out of the ground looked like lumps of charcoal, and people used some of them on the fire. They are books, rolled up, yards and yards long, and if you unroll one it is dust. So nobody unrolls it. They turn it round slowly in a very thin bright light, and look at it from every side at once, and then unroll it in a machine that is only thinking. It is black ink on black paper. The first word that anybody read off the inside of one was purple."
SUBJECT = "A burnt papyrus scroll from Herculaneum, unrolled and read by X-ray without opening it."
ORIGIN = {
    "maker": "a library that a mountain fell on",
    "today": "black ink on black paper, still rolled up",
    "needs": "to be read without being opened",
}
PAPER, BEAM, INK = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AXIS = W.unit([0.90, 0.28, -0.32])                                          # along the roll
P = W.unit(np.cross(AXIS, [0.0, 1.0, 0.0]))
Q = np.cross(AXIS, P)
#        the word they read, as strokes in a box one wide and one and a half high
LETTERS = {
    "P": ((0, 0, 0, 1.5), (0, 1.5, 0.8, 1.35), (0.8, 1.35, 0.8, 0.85), (0.8, 0.85, 0, 0.7)),
    "p": ((0, 0, 0, 1.5), (1, 0, 1, 1.5), (0, 1.5, 1, 1.5)),
    "O": ((0.1, 0.2, 0.1, 1.3), (0.1, 1.3, 0.5, 1.5), (0.5, 1.5, 0.9, 1.3), (0.9, 1.3, 0.9, 0.2), (0.9, 0.2, 0.5, 0), (0.5, 0, 0.1, 0.2)),
    "F": ((0.5, 0, 0.5, 1.5), (0.0, 0.45, 0.0, 1.05), (0.0, 1.05, 0.5, 1.2), (0.5, 1.2, 1, 1.05), (1, 1.05, 1, 0.45), (1, 0.45, 0.5, 0.3), (0.5, 0.3, 0, 0.45)),
    "Y": ((0.5, 0, 0.5, 0.75), (0.5, 0.75, 0, 1.5), (0.5, 0.75, 1, 1.5)),
    "A": ((0, 0, 0.5, 1.5), (0.5, 1.5, 1, 0), (0.22, 0.55, 0.78, 0.55)),
    "C": ((0.95, 1.3, 0.5, 1.5), (0.5, 1.5, 0.08, 1.2), (0.08, 1.2, 0.08, 0.3), (0.08, 0.3, 0.5, 0), (0.5, 0, 0.95, 0.2)),
}
WORD = "pOPFYPAC"


def roll(f):
    """How far out the paper is after so many turns. It was sat on by a mountain, so it is not round."""
    turns = f / math.tau
    return 486 + 88 * turns + (16 + 7 * turns) * math.sin(3 * f + 0.6) + 13 * math.sin(7 * f)


def at(f, z, lift=0.0):
    r = roll(f) + lift
    return (P * math.cos(f) + Q * math.sin(f)) * r + AXIS * z


def scroll(w):
    f = 0.4
    k = 0
    while f < math.tau * 4.55 + 0.4:
        r = roll(f)
        step = 62 / r
        long = 430 - 26 * (f / math.tau)
        for j in range(-7, 8):
            z = 61.0 * j
            if abs(z) > long + 40 * math.sin(5 * f) + 24 * math.sin(11 * f):  # its ends are burnt off uneven
                continue
            c = at(f, z)
            if not fits(c, 465, 1125) or (k * 7 + j * 11) % 23 == 0:
                continue
            d = at(f + 0.01, z) - at(f - 0.01, z)
            w.part = "paper"
            w.plate(c, np.cross(AXIS, d), AXIS, (52, 6, 52), W.BLUE if abs(z) > long - 40 else PAPER)
            if j % 2 == 0 and (k * 5 + j) % 4 != 1:                          # the lines on it, on the inside where nobody can look
                x = at(f, z, -21)
                if fits(x, 465, 1125):
                    w.part = "ink"
                    w.plate(x, np.cross(AXIS, d), d, (12 + 13 * ((k + j) % 2), 14, 20 + 11 * ((k * 3 + j) % 3)), INK)
        f += step
        k += 1


def word(w):
    """The first word that anybody has read off it for two thousand years, hung up large where it can be seen."""
    s = 118.0
    n = len(WORD)
    for k, ch in enumerate(WORD):
        a = -1.18 + 2.36 * (k + 0.5) / n
        c = np.array([math.sin(a) * 1010, 560.0, -math.cos(a) * 1010]) * 0.86
        out = W.unit(c * [1, 0, 1])
        right = np.cross(UP, -out)
        for x0, y0, x1, y1 in LETTERS[ch]:
            a0 = c + right * (x0 - 0.5) * s * 1.02 + UP * (y0 - 0.75) * s
            a1 = c + right * (x1 - 0.5) * s * 1.02 + UP * (y1 - 0.75) * s
            m = max(1, round(np.linalg.norm(a1 - a0) / 34))
            for i in range(m):
                x = a0 + (a1 - a0) * (i + 0.5) / m
                if fits(x, far=1150):
                    w.part = "word"
                    w.plate(x, -out, a1 - a0, (22, 22, np.linalg.norm(a1 - a0) / m * 0.86), INK)


def beam(w):
    """The thin bright light that goes in one side and out at the other, and what it leaves on the plate behind."""
    d = W.unit([0.10, -0.12, 0.99])
    p, q = W.tangent_pair(d)
    for s in (-1, 1):
        for t in np.arange(474, 1100, 44):
            for i in range(5):
                f = math.tau * i / 5 + t / 60
                c = d * t * s + (p * math.cos(f) + q * math.sin(f)) * 40 + UP * -20
                if fits(c):
                    w.part = "beam"
                    w.plate(c, p * math.cos(f) + q * math.sin(f), d, (24, 24, 40), BEAM if i else W.BLUE)
    c = d * 1040
    for i in range(-5, 6):                                                   # the shadow it throws: the roll, seen from every side at once
        for j in range(-5, 6):
            x = c + p * 52 * i + q * 52 * j
            r = math.hypot(i, j)
            if fits(x, far=1150) and r > 1.2:
                on = math.sin(3.1 * r + math.atan2(j, i)) > 0
                w.part = "shadow"
                w.plate(x, d, p, (44, 11 + 9 * on, 44), BEAM if on else W.BLUE)
    for m in range(5):                                                       # and the table that turns it, a very little at a time
        r = 260 + 58 * m
        n = int(math.tau * r / 58)
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            x = np.array([math.cos(f) * r, -985.0, math.sin(f) * r])
            if fits(x, far=1140):
                w.part = "table"
                w.plate(x, UP, [-math.sin(f), 0, math.cos(f)], (48, 22, 48), BEAM if i % 5 else W.BLUE)


def build(w):
    word(w)
    beam(w)
    scroll(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "word", "beam", "ink", "paper", "shadow", "table")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-1060, 60, -140], [0, 20, 0], 112),
    "other end": eye([1040, 260, -330], [0, 0, 0], 108),
    "word": eye([0, 90, -420], [0, 480, -900], 116),
    "above": eye([300, 1090, -120], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Books", "membrane": "Bookstacks", "cytoplasm": ("Schoolroom", "layers"), "sky": "Afterglow"}
FLORA = [
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Dahlia", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Silverfish", "Time", 4), ("Moth", "Charge", 4), ("Owl", "Space", 2), ("Beetle", "Mass", 3))]
HIVES = []
