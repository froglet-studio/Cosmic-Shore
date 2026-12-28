"""Lichen: a fungus that built a house of threads and a green alga that lives in it and does the cooking, seen in a slice.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "sleepingpartner"
SEED = 2659
NAME = "It Was Somebody Else Once, and It Has Never Left"
DESCRIPTION = "He could build. He could build anything, walls, roof, cellar, all out of thread, and he had nothing to eat. She could cook out of air and she had nowhere to live. That was on a bare rock, in the wind, about four hundred million years ago. They have never been seen apart since. There is a third one in the walls, people have found, and nobody had mentioned it. It grows as fast as your nails do in a week, in a year. It has been on the same gravestone since the name."
ORIGIN = {
    "maker": "one who could build and one who could cook, on a bare rock, in the wind",
    "today": "a gravestone, the north side, four hundred million years into it",
    "needs": "nothing, and it has got it",
}
COOK, BUILDER, LODGER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
CUT = W.unit([-0.22, 0.30, -0.93])                                           # the slice has been taken off this side
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def roof(w):
    """The roof: short fat threads packed together as tight as bricks, with the third one, whom nobody had mentioned, in among them."""
    for i, d in enumerate(W.fibonacci(430)):
        if d @ CUT > 0.44 or d[1] < -0.42:
            continue
        lump = 26 * math.sin(5 * d[0] + 2) * math.cos(6 * d[2])
        p = d * (1010 + lump)
        a, b = W.tangent_pair(d)
        f = i * 2.4
        w.part = "roof"
        w.plate(p, d, a * math.cos(f) + b * math.sin(f), (56, 15, 86), BUILDER if i % 5 else W.BLUE)
        if i % 9 == 0:
            ball(w, d * (944 + lump), 19, LODGER, "lodgers", 6, 12)


def kitchen(w):
    """The kitchen, just under the roof where the light gets in: round green cooks, each with somebody's arms round it."""
    for i, d in enumerate(W.fibonacci(120)):
        if d @ CUT > 0.52 or d[1] < -0.36:
            continue
        c = d * (815 + 58 * math.sin(i * 2.3))
        ball(w, c, 52, COOK, "cooks", 16, 14, 6)
        a, b = W.tangent_pair(d)
        for k in range(2):
            pts = []
            for t in np.linspace(0, 1, 7):
                f = i + math.pi * k + 3.6 * t
                q = c + (a * math.cos(f) + b * math.sin(f)) * 76 * math.sin(math.pi * (0.12 + 0.76 * t)) + d * 84 * math.cos(math.pi * (0.12 + 0.76 * t))
                pts.append(q)
            w.part = "arms"
            w.rod(pts, 15, 12, 40, BUILDER, normal=d)


def cellar(w):
    """Below that it is all loose thread and air, going every way, down to the rock."""
    dirs = W.fibonacci(90)
    for i, d in enumerate(dirs):
        if d @ CUT > 0.80:
            continue
        a, b = W.tangent_pair(d)
        f = i * 2.0
        o = a * math.cos(f) + b * math.sin(f)
        r = 500 + 190 * ((i * 0.7549) % 1)
        w.part = "cellar"
        w.rod([d * (r + 34 * math.sin(t * 2.2 + i)) + o * 78 * t for t in np.arange(-2.2, 2.3, 0.75)], 15, 13, 50, W.BLUE if i % 3 else BUILDER, normal=d)


def cups(w):
    """The cups on the roof, where it tries to send somebody out into the world. They have to find a cook when they get there."""
    for m, d in enumerate(([0.62, 0.72, -0.10], [-0.55, 0.80, 0.18], [0.12, 0.82, 0.55], [-0.90, 0.22, 0.30], [0.93, 0.05, 0.28])):
        d = W.unit(d)
        a, b = W.tangent_pair(d)
        for j in range(5):
            r = 26 + 37 * j
            n = max(5, int(math.tau * r / 42))
            for i in range(n):
                f = math.tau * (i + 0.5 * (j % 2)) / n
                o = a * math.cos(f) + b * math.sin(f)
                p = d * (1064 + 0.0014 * r * r) + o * r
                if np.linalg.norm(p) < 1140:
                    w.part = "cups"
                    w.plate(p, d - o * 0.004 * r, o, (math.tau * r / n * 0.90, 19, 34), LODGER if j < 4 else BUILDER)


def stone(w):
    """The stone, and the name, which you can still just read the end of."""
    for i in range(-7, 8):
        for k in range(-7, 8):
            p = np.array([128.0 * i, -640 - 0.0001 * (i * i + k * k) * 128 ** 2, 128.0 * k])
            if np.linalg.norm(p) < 1075:
                w.part = "stone"
                w.plate(p, UP, [0, 0, 1], (118, 44, 118), W.BLUE)
    strokes = {"E": ((-0.5, 0, 1), (0, 1, 0), (0, 0, 0), (0, -1, 0)), "L": ((-0.5, 0, 1), (0, 1, 0)), "N": ((-0.5, 0, 1), (0.5, 0, 1), (0, 0, 2))}
    for m, ch in enumerate("ELLEN"):
        for x, z, kind in strokes[ch]:
            p = np.array([-400 + 200 * m + x * 100, -590.0, -560 - z * 78])
            w.part = "name"
            w.plate(p, UP, [0, 0, 1] if kind == 1 else [1, 0, 0] if kind == 0 else [-0.55, 0, 1], (26, 30, 182 if kind == 1 else 88 if kind == 0 else 180), LODGER)


def build(w):
    kitchen(w)
    roof(w)
    cellar(w)
    cups(w)
    stone(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "cups", "name", "cooks", "lodgers", "arms", "roof", "cellar", "stone")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-260, 300, -1100], [0, 20, 0], 112),
    "kitchen": eye([-420, 420, -640], [240, 460, 420], 106),
    "roof": eye([620, 960, -330], [60, 420, 60], 104),
    "name": eye([60, -200, -1080], [0, -560, -300], 104),
}
PARTS = {"nucleus": "Lefthandsideup", "membrane": "Attic", "cytoplasm": ("Toadwood", "layers"), "sky": "Harpists"}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PricklyPear", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 3), ("Gecko", "Time", 3), ("Moth", "Space", 4), ("Firefly", "Charge", 3))]
HIVES = []
