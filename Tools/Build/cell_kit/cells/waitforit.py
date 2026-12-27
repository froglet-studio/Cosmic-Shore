"""A tuned bell modes / quartz crystal watch: a tiny tuning fork of quartz in a can, shaking thirty two thousand times a second, a coil and a cog that lets one tooth go by each time it has counted enough.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "waitforit"
SEED = 2681
NAME = "It Is Ringing Because Nobody Told It to Stop"
DESCRIPTION = "In your watch there is a fork. It is the size of an eyelash, and it is made of the same stuff as sand, and it is shaking. It cannot help it. If you squeeze it, it gives a little spark, and if you give it a little spark, it squeezes, so once somebody has started it there is no end to it. It shakes thirty two thousand seven hundred and sixty eight times. Then something says one. That number is only two, and two, and two, fifteen times over, so anybody could halve it down. One. And a cog goes round by a tooth, and a hand goes round by a hair, and you are late."
ORIGIN = {
    "maker": "the same stuff as sand, cut very small",
    "today": "thirty two thousand seven hundred and sixty seven",
    "needs": "one more, and then somebody to say one",
}
FORK, SPARK, COGS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
NEAR = np.array([0.0, 0.0, -1.0])


def fork(w):
    """The fork, with the core between its two arms, and the arms in the places they have just been."""
    for s in (-1, 1):
        for g in range(4):                                                   # g = 0 is where it is now
            for j in range(20):
                t = j / 19
                y = -520 + 1240 * t
                bend = (0, 62, 124, 176)[g] * t ** 1.8
                x = s * (520 + bend)
                c = np.array([x, y, 60.0 * 0])
                if not 470 < np.linalg.norm(c) < 1105:
                    continue
                lean = np.array([s * (0, 0.12, 0.24, 0.34)[g] * t ** 0.8, 1, 0])
                if g == 0:
                    for z in (-1, 0, 1):
                        w.part = "fork"
                        w.plate(c + np.array([0, 0, 78.0 * z]), [s, 0, 0], lean, (70, 21, 60), FORK if (j + z) % 6 else W.BLUE)
                    if j % 2 == 0 and j < 14:                                 # the gold paint on it that carries the spark
                        w.part = "paint"
                        w.plate(c + np.array([-s * 44.0, 0, 0]), [s, 0, 0], lean, (120, 13, 50), SPARK)
                elif j > 7:
                    w.part = "where it was"
                    w.plate(c + np.array([s * 26.0, 0, 0]), [s, 0, 0], lean, (150 - 24 * g, 9, 40), FORK)
    for j in range(5):                                                       # the foot
        for i in range(-6, 7):
            c = np.array([88.0 * i * (1 - 0.10 * j), -590 - 62 * j, 0])
            for z in (-1, 0, 1):
                if np.linalg.norm(c) < 1090:
                    w.part = "foot"
                    w.plate(c + np.array([0, 0, 78.0 * z]), [0, 0, -1] if z else UP, UP if z else [1, 0, 0], (80 * (1 - 0.10 * j), 17, 55), FORK if (i + j) % 5 else W.BLUE)


def halving(w):
    """The counting: two, and two, and two, all the way down to one."""
    for row in range(7):
        n = 2 ** (6 - row)
        y = 900 - 74 * row
        for i in range(n):
            f = (i + 0.5) / n * 2 - 1
            g = f * (0.92 - 0.05 * row)
            r = math.sqrt(max(1, 1040 ** 2 - y * y))
            c = np.array([r * math.sin(g), y, r * math.cos(g)])
            w.part = "counting"
            w.plate(c, c * [1, 0, 1], UP, (min(46, 1.5 * r / n * 0.55), 17, 44), SPARK if row < 6 else COGS)


def cog(w, c, r, teeth, turn, look, dom, part):
    a = W.unit(np.cross(UP, look))
    b = np.cross(look, a)
    n = teeth
    for i in range(n):
        f = math.tau * (i + 0.5) / n + turn
        o = a * math.cos(f) + b * math.sin(f)
        w.part = part
        w.plate(c + o * r, o, np.cross(look, o), (54, 30, math.tau * r / n * 0.92), dom)
        w.plate(c + o * (r + 33), o, np.cross(look, o), (50, 34, math.tau * r / n * 0.46), dom)
    for i in range(5):
        f = math.tau * i / 5 + turn
        o = a * math.cos(f) + b * math.sin(f)
        for k in range(max(1, int((r - 60) / 46))):
            w.part = part + " spokes"
            w.plate(c + o * (50 + 46 * k), look, o, (30, 24, 42), W.BLUE)
    w.plate(c, look, UP, (62, 52, 62), W.BLUE)


def train(w):
    """The cogs, and the hand, which goes round by a hair."""
    look = W.unit([0.42, 0.10, -0.90])
    c1 = np.array([-560.0, -420, -560])
    look = W.unit([-0.45, -0.25, -0.86])
    a = W.unit(np.cross(UP, look))
    b = np.cross(look, a)
    cog(w, c1, 190, 20, 0.0, look, COGS, "cogs")
    cog(w, c1 + a * 292 + b * 96, 92, 10, 0.18, look, COGS, "cogs")
    c3 = c1 - a * 40 - b * 292
    cog(w, c3, 92, 10, 0.05, look, COGS, "cogs")
    for k in range(6):                                                       # the hand
        w.part = "hand"
        q = c1 + look * 66 + (b * 0.92 + a * 0.40) * (40 + 46 * k)
        w.plate(q, look, b * 0.92 + a * 0.40, (34 - 4 * k, 15, 43), COGS)
    k0 = np.array([640.0, -520, -520])                                       # the coil that gives it a kick, once a second
    ax = W.unit([0.62, 0.10, 0.40])
    p, q = W.tangent_pair(ax)
    pts = []
    for t in np.linspace(0, 1, 150):
        f = math.tau * 8 * t
        c = k0 + ax * (-150 + 300 * t) + (p * math.cos(f) + q * math.sin(f)) * 96
        if 455 < np.linalg.norm(c) < 1125:
            pts.append(c)
    w.part = "coil"
    w.rod(pts, 21, 18, 34, SPARK)
    for m in range(4):                                                       # tick
        for i in range(14):
            f = -0.9 + 1.8 * i / 13
            o = -ax * math.cos(f) + q * math.sin(f)
            c = k0 - ax * 160 + o * (90 + 62 * m)
            if 470 < np.linalg.norm(c) < 1120 and (i + m) % 5:
                w.part = "tick"
                w.plate(c, o, np.cross(o, p), (13, 11, 20 + 8 * m), COGS)


def build(w):
    train(w)
    fork(w)
    halving(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hand", "cogs", "coil", "paint", "counting", "tick", "cogs spokes", "fork", "foot", "where it was")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-130, 130, -1150], [0, 0, 0], 116),
    "cogs": eye([-720, -300, -1130], [-440, -360, -420], 92),
    "between": eye([60, 900, -560], [0, 0, 60], 104),
    "side": eye([1040, 260, -380], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Telephones", "membrane": "Hourglasses", "cytoplasm": ("Horology", "layers"), "sky": "Sentries"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 4), ("Hare", "Time", 4), ("Firefly", "Charge", 4), ("Moth", "Space", 3))]
HIVES = []
