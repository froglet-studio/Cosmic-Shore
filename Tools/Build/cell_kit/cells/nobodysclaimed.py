"""The appendix, opened along one side: a blind narrow tube hanging in a curl from the corner of the gut curled right round the core, with a stone stuck in its mouth, soft round towns of guards in its wall, a velvet lining in folds, and a great many small friendly bacteria hiding at the closed end until the flood outside has gone by.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "nobodysclaimed"
SEED = 2623
NAME = "It Is Not for Nothing"
DESCRIPTION = "For a long time they said it was for nothing, a bit left over from when we ate leaves. It hangs off the corner like a coat that nobody has claimed. Now they think it is a cupboard. When something you ate has washed everything else out to sea, the good ones come creeping out of here, one at a time, and start again. There are guards in the wall, asleep in heaps. It has only one door. So everything is quite all right until the day that something the size of a cherry stone gets stuck in it."
ORIGIN = {
    "maker": "a gut that used to be a good deal longer",
    "today": "a stone in the door, and nobody inside knows yet",
    "needs": "a quiet corner with one way in",
}
WALL, GUARD, FRIEND = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def line(t):
    """The middle of the tube: from its mouth at the core, out to the right, down, and round in a curl under everything."""
    a = math.radians(62) - t * math.radians(292)
    r = 640 + 210 * math.sin(math.pi * min(1, t * 1.25)) ** 0.8 - 60 * t
    return np.array([r * math.cos(a), r * math.sin(a), 150 * math.sin(t * 5.2) - 60])


def frame(t):
    d = W.unit(line(min(1, t + 0.004)) - line(max(0, t - 0.004)))
    a = W.unit(np.array([0, 0, -1.0]) - d * (d @ np.array([0, 0, -1.0])))   # a faces the main view: that is the side that has been opened
    return line(t), d, a, np.cross(d, a)


def wide(t):
    """How wide the tube is: a little fatter just behind the stone, where it has begun to swell, and round at the end."""
    return (166 + 26 * math.exp(-((t - 0.16) / 0.10) ** 2) + 10 * math.sin(t * 17)) * math.sqrt(max(0.02, 1 - max(0, (t - 0.90) / 0.10) ** 2))


def ring(t, f, r):
    c, d, a, b = frame(t)
    return c + (a * math.cos(f) + b * math.sin(f)) * r


def tube(w):
    n = 74
    for i in range(n):
        t = 0.035 + 0.96 * (i + 0.5) / n
        r = wide(t)
        c, d, a, b = frame(t)
        step = np.linalg.norm(line(min(1, t + 0.01)) - line(t - 0.01)) / 0.02 * 0.96 / n
        cut = 1.02 if t < 0.93 else 0.30
        m = max(6, int(math.tau * r / 56))
        for k in range(m):
            f = math.tau * (k + 0.5 * (i % 2)) / m
            g = min(f, math.tau - f)
            if g < cut:
                continue
            o = a * math.cos(f) + b * math.sin(f)
            p = c + o * r
            if 440 < np.linalg.norm(p) < 1140:
                w.part = "wall"
                w.plate(p, o, d, (math.tau * r / m * 0.94, 17, step * 0.92), W.BLUE if i % 9 == 0 else WALL)
        for e in (-1, 1):                                                    # the cut edge, in its three coats
            for j, dom in enumerate((WALL, W.BLUE, GUARD)):
                o = a * math.cos(cut) + b * math.sin(cut) * e
                p = c + o * (r + 18 - 26 * j)
                if t < 0.93 and 440 < np.linalg.norm(p) < 1140:
                    w.part = "edge"
                    w.plate(p, b * math.cos(cut) * e - a * math.sin(cut), d, (23, 16, step * 0.92), dom)
        if i % 2 == 0:                                                       # the velvet: folds standing in from the wall
            for k in range(9):
                f = cut + 0.25 + (math.tau - 2 * cut - 0.5) * k / 8
                o = a * math.cos(f) + b * math.sin(f)
                h = 34 + 14 * math.sin(i * 1.3 + k * 2.1)
                q = [c + o * (r - 14) + d * 5, c + o * (r - 14 - h) + d * (8 + 9 * math.sin(i + k))]
                if min(np.linalg.norm(x) for x in q) > 445:
                    w.part = "velvet"
                    w.rod(q, 26, 11, 40, W.BLUE if (i + k) % 3 else GUARD, normal=d)


def guards(w):
    """The towns in the wall: round heaps of guards, asleep, with a few up and about over each."""
    for i in range(9):
        t = 0.15 + 0.084 * i
        f = (math.pi - 0.75, math.pi + 0.70, math.pi)[i % 3]
        c = ring(t, f, wide(t) + 34)
        if not 500 < np.linalg.norm(c) < 1075:
            continue
        for k, q in enumerate(W.fibonacci(38)):
            p = c + q * 64
            if 445 < np.linalg.norm(p) < 1140:
                w.part = "guards"
                w.plate(p, q, W.tangent_pair(q)[0], (31, 17, 31), W.BLUE if k % 9 == 4 else GUARD)


def friends(w):
    """The small ones that are hiding: short rods with tails, thick at the closed end and thinner towards the door."""
    for i in range(86):
        t = 0.95 - 0.74 * ((i + 0.5) / 86) ** 1.5
        f = i * W.GOLDEN
        r = (wide(t) - 74) * math.sqrt((i * 0.7549) % 1)
        c = ring(t, f, r)
        _, d, a, b = frame(t)
        g = W.unit(d * math.sin(i * 1.3) + a * math.cos(i * 2.1) + b * math.sin(i * 0.7))
        x, y = W.tangent_pair(g)
        if not 450 < np.linalg.norm(c) < 1130:
            continue
        w.part = "friends"
        for s in range(3):
            o = x * math.cos(math.tau * s / 3) + y * math.sin(math.tau * s / 3)
            w.plate(c + o * 9, o, g, (18, 8, 44), FRIEND)
        w.rod([c - g * (24 + 11 * k) + x * 7 * math.sin(k * 1.9 + i) for k in range(5)], 7, 6, 14, FRIEND)
    for i in range(16):                                                      # and the first few that have gone to look at the door
        a = math.tau * i / 16 + 0.2
        p = np.array([math.cos(a) * 0.62, 0.30 + math.sin(a) * 0.5, -0.80])
        p = W.unit(p) * (500 + 60 * ((i * 0.7549) % 1))
        g = W.unit(np.cross(p, [0.2, 1, 0.1]))
        w.part = "friends"
        w.plate(p, p, g, (22, 13, 46), FRIEND)


def corner(w):
    """The corner of the big gut that it hangs from: a great wide sleeve going by behind and above, with its gathers."""
    for i in range(30):
        u = i / 29
        x = -900 + 1500 * u
        c = np.array([x, 640 - 0.00022 * (x + 100) ** 2, 470])
        gather = 1 - 0.20 * abs(math.sin(u * math.pi * 4.5)) ** 6
        for k in range(21):
            f = math.tau * k / 21
            p = c + np.array([0, math.cos(f), math.sin(f)]) * 270 * gather
            if not 470 < np.linalg.norm(p) < 1125 or f % math.tau > 3.6 and f < 5.2:
                continue
            w.part = "gut"
            w.plate(p, [0, math.cos(f), math.sin(f)], [1, 0, 0], (76 * gather, 15, 46), GUARD if (k % 7) else FRIEND)


def stone(w):
    c = line(0.045)
    for i, q in enumerate(W.fibonacci(90)):
        w.part = "stone"
        w.plate(c + q * (138 + 7 * math.sin(i * 2.3)), q, W.tangent_pair(q)[0], (44, 22, 44), FRIEND if i % 4 else W.BLUE)


def build(w):
    stone(w)
    tube(w)
    guards(w)
    friends(w)
    corner(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1120), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "stone", "friends", "guards", "edge", "wall", "velvet", "gut")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-420, -260, -1060], [40, -30, 0], 104),
    "stone": eye([760, 700, -480], [300, 420, -60], 98),
    "end": eye([-700, -560, -760], [-420, -330, 40], 94),
    "above": eye([-300, 1080, -420], [60, 200, 60], 104),
}
PARTS = {"nucleus": "Phagehunt", "membrane": "Livingcell", "cytoplasm": ("Waxed", "streams"), "sky": "Gullet"}
FLORA = [
    {"species": "Hibiscus", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Raccoon", "Mass", 3), ("Koi", "Space", 4), ("Hedgehog", "Time", 3), ("Firefly", "Charge", 4))]
HIVES = []
