"""The inside of the lock on a safe: four wheels on one spindle round the core, each with one notch, and ten great bolts waiting to be let go.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "leftfour"
SEED = 1931
NAME = "Left Four, Right Seventeen"
DESCRIPTION = "Somebody is listening to you through a glass. They have got their ear flat against the door, and they are holding their breath, and so are the other two. There are four wheels in here, all on one pin, and the core is the pin. Each wheel has one notch cut in the edge. Three of the notches are lined up already. There is an arm above them that would like nothing more than to fall in. Fly through the notches from the front to the back, and see how far round the last one has to go. It is a bit more to the left. You could tell them. It is somebody's birthday, by the way. It is always somebody's birthday."
ORIGIN = {
    "maker": "a firm in Leeds that has never said how it works",
    "today": "the guard has gone to see what the noise was, and there was not any noise",
    "needs": "a road through four gates, and the last one is not where the others are",
}
WHEEL, BOLT, BRASS = W.TEAMS
AX = W.unit([0.36, 0.16, 0.92])
S = W.unit(np.cross([0.0, 1.0, 0.0], AX))
T = np.cross(AX, S)
UP = np.array([0.0, 1.0, 0.0])


def at(a, r, h=0.0):
    return (S * math.cos(a) + T * math.sin(a)) * r + AX * h


def ok(p, lo=450, hi=1128):
    return lo < np.linalg.norm(p) < hi


def off(a, b):
    return abs((a - b + math.pi) % math.tau - math.pi)


GATE = math.radians(96)
LEVELS = [(330, GATE), (130, GATE), (-70, GATE), (-270, GATE - 1.15)]


def wheels(w):
    """Four thick rings with a square notch in each, pale ticks round the edge, and the small pin that makes one push the next."""
    for q, (h, notch) in enumerate(LEVELS):
        for i in range(3):
            r = 500 + 62 * i
            m = int(math.tau * r / 74)
            for j in range(m):
                a = notch + math.tau * (j + 0.5) / m
                if off(a, notch) < 74 / r and i > 0:
                    continue
                for s in (-1, 1):
                    if i == 1 and j % 9 < 4:                                 # windows, to see through to the next wheel
                        continue
                    p = at(a, r, h + 27 * s)
                    if ok(p):
                        w.part = "wheel"
                        w.plate(p, AX, at(a, 1.0), (math.tau * r / m * 0.92, 5, 58), W.BLUE if i == 1 or q % 2 and i == 0 else WHEEL)
        r = 662
        m = 60
        for j in range(m):
            a = notch + math.tau * (j + 0.5) / m
            if off(a, notch) < 74 / r:
                continue
            w.part = "wheel"
            w.plate(at(a, r, h), at(a, 1.0), AX, (math.tau * r / m * 0.90, 6, 74), W.BLUE if j % 5 == 0 else WHEEL)
        for s in (-1, 1):                                                    # the two cheeks of the notch, bright
            a = notch + s * 80 / 600
            for i in range(2):
                w.part = "gate"
                w.plate(at(a, 575 + 58 * i, h), at(a + math.pi / 2, 1.0), at(a, 1.0), (72, 12, 54), BRASS)
        a = notch + 2.2 + q
        for i in range(4):
            w.part = "peg"
            f = math.tau * i / 4
            w.plate(at(a, 590, h - 98) + (S * math.cos(f) + T * math.sin(f)) * 24, S * math.cos(f) + T * math.sin(f), AX, (34, 10, 80), BRASS)


def arm(w):
    """The arm over the notches with its bar along all four, held up by the last wheel, on a pivot with a curled spring."""
    for i in range(11):
        h = 390 - 74 * i
        for e in range(4):
            f = math.tau * e / 4 + math.pi / 4
            c = at(GATE, 724, h)
            d = at(GATE, 1.0) * math.cos(f) + at(GATE + math.pi / 2, 1.0) * math.sin(f)
            if ok(c + d * 28):
                w.part = "arm"
                w.plate(c + d * 27, d, AX, (48, 12, 68), BRASS)
    for i in range(9):
        t = i / 8
        a = GATE + 0.10 + 0.92 * t
        r = 748 + 90 * math.sin(math.pi * t) + 40 * t
        for j in range(-1, 2):
            p = at(a, r + 52 * j * (1.0 - 0.35 * t), 60)
            if ok(p):
                w.part = "arm"
                w.plate(p, AX, at(a + math.pi / 2, 1.0), (50 * (1.0 - 0.35 * t), 24, 88), W.BLUE if j == 0 and i % 3 == 1 else BRASS)
    c = at(GATE + 1.03, 800, 60)
    for i in range(74):
        f = math.tau * 3.6 * i / 74
        r = 24 + 82 * i / 74
        d = S * math.cos(f) + T * math.sin(f)
        p = c + d * r - AX * 70
        if ok(p):
            w.part = "spring"
            w.plate(p, d, np.cross(AX, d), (30, 7, max(14, math.tau * 3.6 / 74 * r * 0.95)), BRASS)


def bolts(w):
    """Ten round bolts standing out all round, on one ring with slanting slots that pulls them all in at once."""
    for k in range(10):
        a = math.tau * k / 10 + 0.12
        o, g = at(a, 1.0), at(a + math.pi / 2, 1.0)
        for i in range(5):
            r = 790 + 62 * i
            m = 10
            for e in range(m):
                f = math.tau * e / m
                d = g * math.cos(f) + AX * math.sin(f)
                p = o * r + d * 82 - AX * 210
                if ok(p):
                    w.part = "bolt"
                    w.plate(p, d, o, (math.tau * 82 / m * 0.92, 11, 56), W.BLUE if i == 0 else BOLT)
        for i in range(2):
            for e in range(6 if i else 3):
                f = math.tau * e / (6 if i else 3)
                d = g * math.cos(f) + AX * math.sin(f)
                p = o * 1104 + d * (52 if i else 18) - AX * 210
                if ok(p, 450, 1175):
                    w.part = "bolt"
                    w.plate(p, o, d, (46, 10, 46), BOLT)
    for i in range(3):
        r = 690 + 58 * i
        m = int(math.tau * r / 70)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            slot = off((a * 10) % math.tau, 1.2 + 0.0) < 0.9 + 0.0 and i == 1
            p = at(a, r, -520)
            if ok(p) and not slot:
                w.part = "plate"
                w.plate(p, AX, at(a, 1.0), (math.tau * r / m * 0.92, 10, 54), W.BLUE if i == 1 else BOLT)
    for i in range(-10, 11):                                                 # the back of the door, riveted, a long way behind
        for j in range(-10, 11):
            p = S * i * 82 + T * j * 82 - AX * 700
            if ok(p) and math.hypot(i, j) * 82 < 860 and math.hypot(i, j) * 82 > 200:
                w.part = "door"
                w.plate(p, AX, S, (77, 8, 77), WHEEL if (i % 4 == 0 and j % 4 == 0) else W.BLUE)


def dial(w):
    """The numbers, on the far side of the steel: a ring of ticks in front, long at every ten."""
    for j in range(100):
        a = GATE - math.tau * j / 100
        long = 66 if j % 10 == 0 else (42 if j % 5 == 0 else 26)
        p = at(a, 800 - long / 2, 480)
        if ok(p):
            w.part = "tick"
            w.plate(p, AX, at(a, 1.0), (24 if j % 10 == 0 else 14, 10, long), WHEEL if j % 10 == 0 else W.BLUE)


def build(w):
    arm(w)
    wheels(w)
    bolts(w)
    dial(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "arm", "gate", "peg", "spring", "wheel", "bolt", "plate", "tick", "door")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(AX * 940 - S * 560 + UP * 300, UP * 10, 116),
    "notches": eye(at(GATE - 0.1, 660, 900), at(GATE - 0.2, 600, -200), 100),
    "bolts": eye(at(-0.5, 1000, 420), at(0.1, 700, -400), 104),
    "arm": eye(at(GATE + 0.7, 980, 480), at(GATE + 0.4, 640, 0), 104),
}
PARTS = {"nucleus": "Padlocks", "membrane": "Contraption", "cytoplasm": ("Pockets", "streams"), "sky": "Parting"}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Raccoon", "Mass", 2), ("Weevil", "Charge", 4), ("Gecko", "Time", 3), ("Moth", "Space", 3))]
HIVES = []
