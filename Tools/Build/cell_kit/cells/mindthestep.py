"""A salt-finger staircase in the sea: warm salt water lying on cool fresh water, sinking in thousands of thin fingers, step below step, each step as flat as a table.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "mindthestep"
SEED = 2664
NAME = "The Sea Has Got a Floor in It"
DESCRIPTION = "There is a floor in the sea, and it is made of sea. There is another one ten metres down. The top is warm and it is salty and it wants to go down, and it cannot make up its mind, because it is warm. So it goes in fingers. Each finger lets go of its warm to the finger next door and then it is only salty, and down it goes, and in between them the fresh comes up, and they shake hands all the way. There are ten steps. You could swim through all of them and not know, only your ears would feel funny."
ORIGIN = {
    "maker": "warm salt water that cannot make up its mind",
    "today": "ten steps down, and the same tomorrow",
    "needs": "to give its warm away faster than its salt",
}
FRESH, FLOOR, SALT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
LEVELS = (800, 520, 240, -40, -320, -600, -880)


def wide(y):
    return math.sqrt(1085.0 ** 2 - y * y) - 40


def floors(w):
    """The floors, each as flat as a table, with the front let out of them so that you can see them all at once."""
    for m, y in enumerate(LEVELS):
        r0 = math.sqrt(max(0, 470.0 ** 2 - y * y)) + 40 if abs(y) < 470 else 60
        for j in range(20):
            r = r0 + 74 * j
            if r > wide(y):
                break
            n = max(5, int(math.tau * r / 92))
            for i in range(n):
                f = math.tau * (i + 0.5 * (j % 2)) / n
                o = np.array([math.cos(f), 0, math.sin(f)])
                if o @ np.array([-0.24, 0, -0.97]) > 0.30 + 0.09 * m:
                    continue
                w.part = "floors"
                w.plate(o * r + UP * (y + 5 * math.sin(3 * f + j)), UP, o, (math.tau * r / n * 0.9, 13, 64), FLOOR if (i + j) % 4 else W.BLUE)


def fingers(w):
    """The fingers: the salt goes down in one and the fresh comes up in the next, and they shake hands all the way."""
    for m in range(len(LEVELS) - 1):
        top, low = LEVELS[m], LEVELS[m + 1]
        for i in range(112):
            f = i * W.GOLDEN + m
            r = 90 + (wide((top + low) / 2) - 100) * math.sqrt((i + 0.5) / 112)
            o = np.array([math.cos(f), 0, math.sin(f)])
            if o @ np.array([-0.24, 0, -0.97]) > 0.34 + 0.09 * m:
                continue
            falls = i % 2 == 0
            long = 118 + 74 * ((i * 0.7549) % 1)
            p = o * r + UP * ((top - 26 - long / 2) if falls else (low + 26 + long / 2))
            if min(np.linalg.norm(p + UP * long / 2), np.linalg.norm(p - UP * long / 2), np.linalg.norm(p)) < 462:
                continue
            w.part = "salt fingers" if falls else "fresh fingers"
            w.plate(p, o, UP, (24, 24, long), SALT if falls else FRESH)
            end = p - UP * (long / 2 + 16) if falls else p + UP * (long / 2 + 16)
            w.plate(end, UP if falls else -UP, o, (44, 18, 44), SALT if falls else FRESH)


def swimmer(w):
    """Somebody going down through it, who has not noticed a thing, only their ears feel funny."""
    c = np.array([-560.0, 60, -700])
    way = W.unit([0.62, -0.62, 0.20])
    side = W.unit(np.cross(way, [0, 0, 1]))
    up = np.cross(side, way)
    w.part = "swimmer"
    w.plate(c, up, way, (74, 44, 128), SALT)
    w.plate(c + up * 40 - way * 4, up, way, (42, 32, 100), FLOOR)
    for q in W.fibonacci(12):
        w.plate(c + way * 106 + q * 34, q, W.tangent_pair(q)[0], (32, 11, 32), FRESH if q @ way < 0.5 else W.BLUE)
    for s in (-1, 1):
        w.rod([c + side * 48 * s + way * (54 + 46 * t) + side * s * 62 * math.sin(math.pi * t) for t in np.linspace(0, 1, 5)], 18, 18, 40, SALT)
        w.rod([c + side * 22 * s - way * (76 + 122 * t) + up * 26 * s * math.sin(math.pi * t) for t in np.linspace(0, 1, 5)], 24, 24, 40, SALT)
        w.plate(c + side * 24 * s - way * 238, up, way, (52, 10, 78), FRESH)
    for k in range(9):
        w.plate(c + way * 96 + UP * (62 + 34 * k) + side * 16 * math.sin(k * 1.7), UP, way, (15 + 2 * k, 10, 15 + 2 * k), W.BLUE)


def build(w):
    swimmer(w)
    floors(w)
    fingers(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "swimmer", "floors", "salt fingers", "fresh fingers")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([200, 200, -1130], [-20, -20, 0], 114),
    "between": eye([420, 90, -860], [-60, 60, 200], 108),
    "swimmer": eye([-250, 330, -1130], [-520, 20, -640], 90),
    "under": eye([-120, -1000, -520], [0, 0, 60], 106),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Impossiblestairs", "cytoplasm": ("Thereshe", "swell"), "sky": "Waders"}
FLORA = [
    {"species": "Dinobryon", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.7},
    {"species": "Ceratium", "element": "Charge", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Time", 5), ("Crab", "Mass", 3), ("Penguin", "Space", 3), ("Firefly", "Charge", 3))]
HIVES = []
