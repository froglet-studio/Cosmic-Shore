"""A crater being made: the ring of ground thrown up like a crown the moment after something hit, with the middle bouncing back up in a peak and rays of broken rock going out.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "aquarterpastfour"
SEED = 2645
NAME = "It Fell In Four Days Ago"
DESCRIPTION = "It was only the size of a bus, and it was not even going to stop. It went in. The ground did what a pond does. It went down, and it came up in a ring, and the ring stood up higher than any mountain, for about as long as it takes to say so, and everything that had been underneath was on the top, upside down. Then the middle came back up to see. If you are quick you can still catch it at that, because it is rock now, and it has stopped."
ORIGIN = {
    "maker": "something about as big as a bus, that was not even going to stop",
    "today": "four seconds after",
    "needs": "a very great hurry, and ground that had been lying quietly in layers",
}
OVER, UNDER, HOT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def crown(w):
    """The ground, standing up in a ring: thrown out in one leaning sheet that comes to pieces along the top."""
    for j in range(13):
        t = j / 12
        r = 600 + 330 * t ** 1.25
        y = -440 + 830 * t
        n = int(math.tau * r / 78)
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            o = np.array([math.cos(a), 0, math.sin(a)])
            top = 0.62 + 0.30 * abs(math.sin(a * 6.5 + 0.6)) ** 1.6 + 0.08 * math.sin(a * 17)
            if t > top or (o @ np.array([-0.42, 0, -0.91]) > 0.80 and t > 0.12):
                continue                                                     # a piece of it has gone already, on this side
            p = o * r + UP * y
            if not 470 < np.linalg.norm(p) < 1120:
                continue
            w.part = "crown"
            w.plate(p, o - UP * 0.46 * (0.4 + t), UP + o * 0.46 * (0.4 + t), (math.tau * r / n * 0.92, 21, 72), W.BLUE if j == 5 else UNDER if t < 0.42 else OVER)
            if t > top - 0.09:                                               # the points, and what is coming off them
                for k in range(3):
                    q = p + (UP * 0.9 + o * 0.5) * (76 + 62 * k) + np.cross(UP, o) * 18 * math.sin(i * 3 + k)
                    if np.linalg.norm(q) < 1140 and np.linalg.norm(q - np.array([-420, 420, -1010])) > 380:
                        w.part = "crumbs"
                        w.plate(q, o + UP * math.sin(i + k), UP + o * math.cos(i * 2 + k), (31 - 7 * k, 26 - 6 * k, 40 - 9 * k), OVER if k else HOT)


def ground(w):
    """The ground that is left: layers that had been lying quietly, bent up and over at the edge so that the oldest is on top."""
    for m in range(4):
        for j in range(6):
            r = 640 + 84 * j
            y = -560 - 74 * m + 190 * math.exp(-j / 1.4) - 0.10 * (r - 640)
            n = int(math.tau * r / 96)
            for i in range(n):
                a = math.tau * (i + 0.5 * ((j + m) % 2)) / n
                o = np.array([math.cos(a), 0, math.sin(a)])
                p = o * r + UP * y
                if not 640 < np.linalg.norm(p) < 1130 or (m == 0 and (i * 5 + j * 3) % 7 == 0):
                    continue
                if m and not (o[2] < -0.2 and j == 5 - m):
                    continue                                                 # only the cut edge of the lower ones can be seen
                w.part = "ground"
                w.plate(p, UP + o * 0.9 * math.exp(-j / 1.4), np.cross(UP, o), (80, 20 + 14 * (m > 0), math.tau * r / n * 0.92), (OVER, UNDER, W.BLUE, UNDER)[m])


def peak(w):
    """The middle, coming back up to see: a rough hill of blocks under the core, with melted stone all round it."""
    for i in range(110):
        a, u = i * W.GOLDEN, ((i * 0.7549) % 1)
        r = 460 * math.sqrt(u)
        y = -470 - 330 * u + 40 * math.sin(i * 2.7)
        p = np.array([r * math.cos(a), y, r * math.sin(a)])
        if np.linalg.norm(p) < 465:
            p = W.unit(p) * 470
        d = W.fibonacci(110)[(i * 37) % 110]
        s = 54 + 44 * ((i * 0.5698) % 1)
        w.part = "peak"
        w.plate(p, W.unit(UP + d * 0.8), d, (s, s * 0.7, s * 1.25), UNDER if i % 4 else W.BLUE)
    for j in range(3):
        r = 500 + 44 * j
        n = int(math.tau * r / 60)
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            w.part = "melt"
            w.plate([r * math.cos(a), -640 + 30 * j + 14 * math.sin(3 * a + j), r * math.sin(a)], UP, [-math.sin(a), 0, math.cos(a)], (42, 24, 54), HOT)


def thrown(w):
    """The rest of it, on the way out: long straight rays, each a string of blocks with the biggest one last, and a glow behind each."""
    for k in range(15):
        a = math.tau * k / 15 + 0.12
        o = np.array([math.cos(a), 0, math.sin(a)])
        for i in range(8):
            t = i / 7
            p = o * (470 + 560 * t) + UP * (330 + 520 * t - 560 * t * t + 90 * math.sin(k * 2.2))
            if not 500 < np.linalg.norm(p) < 1130 or np.linalg.norm(p - np.array([-420, 420, -1010])) < 380:
                continue
            s = 20 + 30 * t
            d = W.fibonacci(15)[(k * 4 + i) % 15]
            w.part = "thrown"
            w.plate(p, d, o + d * 0.4, (s, s * 0.8, s * 1.3), OVER if i > 5 else HOT)


def build(w):
    crown(w)
    ground(w)
    peak(w)
    thrown(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "crown", "melt", "thrown", "peak", "crumbs", "ground")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-420, 420, -1010], [0, -90, 0], 108),
    "inside": eye([-300, 60, -640], [330, -160, 560], 108),
    "above": eye([330, 1100, -200], [0, -60, 0], 104),
    "edge": eye([980, -200, -560], [330, -260, 60], 104),
}
PARTS = {"nucleus": "Lefthandsideup", "membrane": "Frogs", "cytoplasm": ("Croaking", "rays"), "sky": "Moonwalkers"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 4), ("Hedgehog", "Mass", 3), ("Starling", "Space", 5), ("Crab", "Charge", 3))]
HIVES = []
