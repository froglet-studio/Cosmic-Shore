"""There is a clock in the stone, and it is a very bad clock for anybody in a hurry.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "halfofthem"
SEED = 2723
NAME = "Half of Them Will Have Gone and Nobody Can Say Which"
DESCRIPTION = "It is a small clear crystal out of some very old sand, and when it was made it shut a few heavy atoms up inside it. They are not going to last. Now and then one goes off, all by itself, for no reason that there is, and it is something else, and it will be something else again, down fourteen stairs, and it stops at lead. You can't say which will go next. You can say when half will have gone. So somebody counts the ones that are left and the ones that are lead. This one says four thousand million years and four hundred million more, and that is before there was a proper floor."
SUBJECT = "Radioactive decay in a zircon crystal, uranium turning to lead, used as a clock for the age of rocks."
ORIGIN = {
    "maker": "some melted rock, when there was hardly any other kind",
    "today": "four thousand million and something",
    "needs": "patience",
}
CRYSTAL, LEAD, HEAVY = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AXIS = W.unit([0.30, 1.0, -0.10])
A, B = W.tangent_pair(AXIS)


def coats(w):
    """A square crystal with a point at each end, grown a coat at a time, and a corner of it broken off so that you can count them."""
    for m, half in enumerate((478, 556, 640)):
        n = int(round(2 * half * 0.80 / 56))
        for e in range(4):
            f = math.tau * e / 4 + 0.35
            o = A * math.cos(f) + B * math.sin(f)
            t = -A * math.sin(f) + B * math.cos(f)
            tall = 560 - 46 * m
            for i in range(n):
                x = 56.0 * (i - (n - 1) / 2)
                for j in range(-10, 11):
                    y = 56.0 * j
                    if abs(y) > tall:
                        continue
                    p = o * half * 0.84 + t * x + AXIS * y
                    if p @ W.unit([-0.25, 0.25, -1.0]) > 250 + 75 * m * 0 and m < 9 and p[2] < -120 + 40 * m:
                        continue
                    if fits(p, 440):
                        w.part = "coat"
                        w.plate(p, o, AXIS, (50, 3.6, 50), CRYSTAL if m != 1 and (i + j) % 3 else W.BLUE)
            for s in (-1, 1):                                                # the points
                k = 6 + m
                for a in range(k):
                    h = 1 - a / k
                    c = int(max(1, round(n * h)))
                    for i in range(c):
                        x = 56.0 * (i - (c - 1) / 2)
                        p = o * half * 0.84 * h + t * x + AXIS * s * (tall + 44 + 52 * a)
                        if fits(p, 440) and not (p[2] < -260 and s > 0):
                            w.part = "point"
                            w.plate(p, W.unit(o + 0.85 * s * AXIS), t, (50, 3.6, 50), CRYSTAL if m != 1 and (i + a) % 3 else W.BLUE)


def heavy(w):
    """The heavy ones, shut up in there: some still what they were, some lead, and two going off now."""
    k = 0
    for i, d in enumerate(W.fibonacci(64)):
        c = d * (502 + 46 * ((0.7549 * i) % 1))
        if c[2] > 200:
            continue
        gone = k % 2
        k += 1
        for q in W.fibonacci(14):
            w.part = "lead" if gone else "heavy"
            w.plate(c + q * (22 if gone else 29), q, W.tangent_pair(q)[0], ((24, 17, 24) if gone else (27, 18, 27)), LEAD if gone else HEAVY)
        if i in (9, 22, 37):
            for j, q in enumerate(W.fibonacci(30)):
                for s in range(2):
                    p = c + q * (58 + 34 * s)
                    if fits(p, 450):
                        w.part = "going off"
                        w.plate(p, W.tangent_pair(q)[0], q, (9 - 2 * s, 9 - 2 * s, 26), HEAVY if j % 3 else W.BLUE)


def stairs(w):
    """Fourteen stairs, and something different on each, and lead at the bottom."""
    for i in range(15):
        f = -0.86 + 0.322 * i
        y = 640 - 92.0 * i
        r = 830 if abs(y) < 700 else 740
        o = np.array([math.cos(f), 0, math.sin(f)])
        t = np.array([-o[2], 0, o[0]])
        c = o * r + UP * y
        c = c * min(1, 1010 / np.linalg.norm(c))
        for a in range(-2, 3):
            for b in range(-1, 2):
                w.part = "stair"
                w.plate(c + o * 50 * a + t * 62 * b, UP, o, (57, 20, 45), W.BLUE if abs(a) == 2 else LEAD if i % 3 else CRYSTAL)
        for a in range(-2, 3):
            w.part = "stair"
            w.plate(c + o * 50 * a - t * 96 + UP * 40, t, o, (72, 9, 45), W.BLUE)
        dom = HEAVY if i < 14 else LEAD
        big = 46 - 1.5 * i
        for q in W.fibonacci(22):
            w.part = "falling"
            w.plate(c + UP * (big + 16) + q * big, q, W.tangent_pair(q)[0], (big * 0.62, 11, big * 0.62), dom if q[1] < 0.75 else W.BLUE)
        for k in range(6 if i < 14 else 0):                                  # what flies off it as it goes down
            q = W.unit(o * 1.0 + UP * (0.2 + 0.22 * k) + t * 0.4 * math.sin(2 * i + k))
            p = c + UP * (big + 16) + q * (big + 40 + 12 * k)
            if fits(p, far=1135):
                w.part = "off"
                w.plate(p, W.tangent_pair(q)[0], q, (8, 8, 28), HEAVY)


def counter(w):
    """And somebody counting."""
    for row in range(9):
        y = -700 + 0 * row
        for i in range(26):
            f = math.pi * (0.10 + 0.80 * i / 25)
            r = 1030 - 44.0 * (row % 3)
            p = np.array([r * math.cos(f), -420 + 110.0 * row, r * math.sin(f)])
            p = p * min(1, 1090 / np.linalg.norm(p))
            if not fits(p, 640, 1130):
                continue
            o = W.unit(-p)
            if i % 5 == 4:
                w.part = "tally"
                w.plate(p, o, W.unit(UP + 0.9 * np.cross(o, UP)), (9, 9, 86), W.BLUE)
            else:
                w.part = "tally"
                w.plate(p, o, UP, (22, 18, 66), LEAD if i < 25 - 2 * row else HEAVY)


def build(w):
    heavy(w)
    stairs(w)
    coats(w)
    counter(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "heavy", "lead", "going off", "falling", "off", "stair", "coat", "point", "tally")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-160, 330, -1090], [0, 20, 0], 112),
    "inside": eye([-220, 240, -760], [0, 0, 0], 106),
    "stairs": eye([420, 900, -560], [640, 300, 60], 104),
    "tally": eye([-560, 620, 560], [330, -120, 960], 104),
}
PARTS = {"nucleus": "Atom", "membrane": "Ranuptheclock", "cytoplasm": ("Horology", "streams"), "sky": "Clockface"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Ammon", "Time", 3), ("Tardigrade", "Mass", 3), ("Lantern", "Charge", 4), ("Moth", "Space", 3))]
HIVES = []
