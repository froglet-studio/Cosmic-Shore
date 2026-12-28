"""Quantum tunnelling: something running at a hill it cannot get over, most of it bouncing back in ripples, and a little of it, quite small and quite sure of itself, already on the far side.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "halfwaythroughthewall"
SEED = 2654
NAME = "It Should Not Be on That Side"
DESCRIPTION = "It has not got enough. Everybody has worked it out. The hill is this high, and it has got enough push to get this far up, and then it will come back, and it does, it comes back, look at all those ripples. And there it is on the other side. It did not go over. There is no hole. It was never in the middle, nobody has seen it in the middle. It is only a small one, and it does not happen often. If it did not happen at all the sun would go out."
ORIGIN = {
    "maker": "a sum that somebody did on the back of a train ticket, and did not like",
    "today": "it does not happen often, but it is happening now",
    "needs": "a wall, not enough push, and something that was never told that it had to choose",
}
COMING, WALL, THROUGH = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
HALF = 235.0
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def height(x):
    """What it is like at each place: tall and crowded before the wall, dying away inside it, and small and quite steady after."""
    if x < -HALF:
        return 190 * math.cos((x + HALF) / 128 * math.pi)
    if x < HALF:
        return 190 * math.exp(-(x + HALF) / 235)
    return 58 * math.cos((x - HALF) / 100 * math.pi)


def water(w):
    """One thing, all the way along: it goes into the wall big and comes out of it small."""
    for i in range(43):
        x = -1010 + 48.0 * i
        slope = (height(x + 4) - height(x - 4)) / 8
        for k in range(-9, 13):
            z = 72.0 * k + 18 * math.sin(i * 0.4)
            p = np.array([x, height(x) - 40, z])
            r = np.linalg.norm(p)
            if not 474 < r < 1120 or abs(z) > 860 or (abs(x) < HALF and k % 2):
                continue
            w.part = "before" if x < -HALF else "inside" if x < HALF else "after"
            w.plate(p, [-slope, 1, 0], [0, 0, 1], (min(110, 44 * math.hypot(1, slope)), 14, 66), W.BLUE if abs(x) < HALF or (i % 8 == 2) else COMING if x < 0 else THROUGH)


def wall(w):
    """The wall, that it has not got enough push to get over, cut through so that you can see how thick it is."""
    for e in (-1, 1):
        for j in range(-8, 10):
            for k in range(-11, 12):
                y, z = 92.0 * j + 46 * (k % 2), 88.0 * k
                p = np.array([e * HALF, y, z])
                if not 480 < np.linalg.norm(p) < 1130 or z < -430 or abs(y + 40 - (height(e * HALF))) < 90:
                    continue
                w.part = "wall"
                w.plate(p, [1, 0, 0], UP, (80, 26, 84), WALL if (j + k) % 6 else W.BLUE)
    for j in range(9, 11):
        for i in range(-2, 3):
            for k in range(-3, 9):
                p = np.array([94.0 * i, 92.0 * j + 40, 96.0 * k])
                if np.linalg.norm(p) < 1130 and j == 10:
                    w.part = "wall"
                    w.plate(p, UP, [0, 0, 1], (86, 26, 88), WALL)


def it(w):
    """It, on the wrong side, looking as if nothing had happened; and it, four times over, going up the wall and coming back."""
    ball(w, [860, 230, -330], 92, THROUGH, "it", 40, 19, 8)
    for i in range(5):
        w.part = "whoosh"
        w.plate([740 - 52 * i, 232 + 5 * i, -330 - 8 * i], UP, [1, 0, 0], (54 - 8 * i, 16, 34), THROUGH)
    for m, (x, y) in enumerate(((-960, 300), (-790, 480), (-600, 610), (-430, 660), (-560, 790), (-740, 760))):
        r = 78 if m == 3 else 62
        for q in W.fibonacci(26):
            w.part = "tries"
            w.plate(np.array([x, y, -330.0 + 36 * m]) + q * r, q, W.tangent_pair(q)[0], (r * 0.50, 12, r * 0.50), COMING if m < 4 else W.BLUE)


def build(w):
    it(w)
    water(w)
    wall(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it", "tries", "whoosh", "before", "after", "inside", "wall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 190, -1130], [0, 60, 0], 110),
    "wrong side": eye([1000, 330, -560], [120, 20, 0], 106),
    "before": eye([-900, 560, -620], [120, -60, 60], 106),
    "under": eye([260, -900, -520], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Straightdownhesaid", "membrane": "Terminus", "cytoplasm": ("Workbench", "layers"), "sky": "Tube"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 3), ("Hare", "Time", 4), ("Moth", "Space", 4), ("Firefly", "Charge", 4))]
HIVES = []
