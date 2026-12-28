"""Somebody has shut the window, and it is thirty-seven in here, and it is always thirty-seven.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "twodegrees"
SEED = 2739
NAME = "Two Degrees Either Way and We Should Have to Stop"
DESCRIPTION = "There is a small person at the bottom of the brain with a thermometer, who has never once been thanked. A bit too warm, and all the little doors in the skin are opened and the taps are turned on. A bit too cold, and the doors are shut, and every hair is told to stand up, as if you still had fur, and the muscles are set to shivering, which is work for no reason but the heat. Two degrees either way and we should have to stop. When you are ill it puts the needle up on purpose, and you ask for a blanket."
SUBJECT = "The body's thermostat, the hypothalamus keeping its temperature at thirty-seven degrees by sweating, shivering and goosebumps."
ORIGIN = {
    "maker": "a small person with a thermometer",
    "today": "thirty-seven, as it was yesterday",
    "needs": "a thank you, one of these days",
}
COLD, SKIN, HOT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def dial(w):
    """The dial: a great half ring over it all, cold on the one side and hot on the other, with a narrow green part in the middle."""
    for m in range(4):
        r = 700 + 62 * m
        n = int(math.pi * r / 58)
        for i in range(n):
            f = -0.12 + (math.pi + 0.24) * (i + 0.5) / n
            p = np.array([-math.cos(f) * r, math.sin(f) * r - 20, 260.0])
            if not fits(p, 470, 1130):
                continue
            t = (i + 0.5) / n
            w.part = "dial"
            w.plate(p, [0, 0, -1], [-math.cos(f), math.sin(f), 0], (math.pi * r / n - 5, 24, 57), W.BLUE if abs(t - 0.5) < 0.07 else COLD if t < 0.5 else HOT)
    for i in range(41):                                                      # the marks
        f = math.pi * i / 40
        long = 5 if i % 10 == 0 else 2
        for k in range(long):
            p = np.array([-math.cos(f) * (660 - 30 * k), math.sin(f) * (660 - 30 * k) - 20, 236.0])
            if fits(p, 470):
                w.part = "mark"
                w.plate(p, [0, 0, -1], [-math.cos(f), math.sin(f), 0], (15, 13, 27), W.BLUE)
    f = math.pi / 2 + 0.045                                                  # the needle, which is a very little over
    for i in range(12):
        p = np.array([-math.cos(f) * (470 + 41 * i), math.sin(f) * (470 + 41 * i) - 20, 180.0])
        w.part = "needle"
        w.plate(p, [0, 0, -1], [-math.cos(f), math.sin(f), 0], (34 - 2.4 * i, 22, 38), HOT)


def person(w):
    """The small person, at a desk, with a thermometer, and a hand on each tap."""
    c = np.array([0.0, -760.0, -560.0])
    T.limb(w, [c + UP * 70, c + UP * 190], 46, SKIN, 29)
    T.ball(w, c + UP * 262, 47, UP, lambda o: SKIN if o[1] < 0.55 else W.BLUE, 23, 11)
    for e in (-1, 1):
        T.limb(w, [c + UP * 178 + np.array([52.0 * e, 0, 0]), c + np.array([140.0 * e, 116, -20]), c + np.array([228.0 * e, 168, -10])], 15, SKIN, 26)
        for m in range(2):                                                   # the taps
            for i in range(14):
                f = math.tau * i / 14
                r = 54 - 26 * m
                w.part = "tap"
                w.plate(c + np.array([262.0 * e + r * math.cos(f), 178 + r * math.sin(f), -6]), [math.cos(f), math.sin(f), 0], [-math.sin(f), math.cos(f), 0], (15, 13, math.tau * r / 14 - 3), COLD if e < 0 else HOT)
        for i in range(5):
            w.part = "tap"
            w.plate(c + np.array([262.0 * e, 178, 26 + 38 * i]), [0, 1, 0], [0, 0, 1], (22, 22, 35), W.BLUE)
    for i in range(-4, 5):
        for j in range(3):
            w.part = "desk"
            w.plate(c + np.array([46.0 * i, 56, -86 + 44 * j]), UP, [0, 0, 1], (42, 14, 41), W.BLUE if i % 4 else SKIN)
    for i in range(8):                                                       # the thermometer
        w.part = "glass"
        w.plate(c + np.array([112.0, 86 + 24 * i, -90]), [0, 0, -1], UP, (14, 14, 22), HOT if i < 5 else W.BLUE)


def skin(w):
    """The skin on the two sides: too cold over here, with every hair up and all the doors shut; too hot over there, with all the taps on."""
    for s in (-1, 1):
        for i in range(12):
            for j in range(9):
                x = s * (330 + 66 * i)
                z = -330 + 84.0 * j
                bump = 0.0
                if s < 0:
                    a, b = (x + 1056) / 198.0, (z + 330) / 210.0
                    bump = 58 * math.exp(-4.5 * ((a - round(a)) ** 2 + (b - round(b)) ** 2))
                p = np.array([x, -430 - 0.00018 * x * x + bump, z])
                if fits(p, 470, 1120):
                    w.part = "skin"
                    w.plate(p, UP, [0, 0, 1], (61, 14, 78), W.BLUE if (i + j) % 3 else SKIN)
    for a in range(0, 5):                                                    # hairs, standing up as if there were still fur
        for b in range(0, 4):
            x, z = -1056 + 198.0 * a, -330 + 210.0 * b
            y = -430 - 0.00018 * x * x + 74
            for i in range(9):
                p = np.array([x + 0.7 * i * i, y + 34 * i, z])
                if fits(p, 470, 1130):
                    w.part = "hair"
                    w.plate(p, [0, 0, -1], W.unit([0.04 * i, 1, 0]), (17 - 1.3 * i, 17 - 1.3 * i, 32), COLD)
    for a in range(4):                                                       # and the taps on, over there
        for b in range(4):
            x, z = 430.0 + 170 * a + 60 * (b % 2), -330 + 196.0 * b
            y = -430 - 0.00018 * x * x
            for k in range(3):                                               # a coiled pipe under the skin
                for i in range(10):
                    f = math.tau * i / 10
                    p = np.array([x + 32 * math.cos(f), y - 52 - 26 * k - 2.6 * i, z + 32 * math.sin(f)])
                    if fits(p, 470, 1135):
                        w.part = "coil"
                        w.plate(p, [math.cos(f), 0, math.sin(f)], [-math.sin(f), 0, math.cos(f)], (13, 12, 18), HOT)
            r = 27 + 13 * ((a * 3 + b) % 3)
            for q in W.fibonacci(22):
                p = np.array([x, y + 24 + r, z]) + q * r
                if q[1] > -0.75 and fits(p, 470, 1130):
                    w.part = "bead"
                    w.plate(p, q, W.tangent_pair(q)[0], (r * 0.72, 11, r * 0.72), COLD)


def heat(w):
    """Heat, going off it."""
    for a in range(5):
        for b in range(3):
            x, z = 470.0 + 115 * a, -240 + 230.0 * b
            for i in range(14):
                p = np.array([x + 32 * math.sin(0.8 * i + a), -250 + 41 * i, z])
                if fits(p, 500, 1110):
                    w.part = "heat"
                    w.plate(p, [0, 0, -1], W.unit([0.62 * math.cos(0.8 * i + a), 1, 0]), (17, 12, 40), HOT if i % 3 else W.BLUE)


def shiver(w):
    """And the muscles over here, shivering, which is work for no reason but the heat."""
    for k in range(4):
        for i in range(24):
            x = -1010 + 27.0 * i
            y = 60 + 118 * k
            p = np.array([x, y + (19 if i % 2 else -19), 120.0 - 60 * k])
            if fits(p, 520, 1120):
                w.part = "shiver"
                w.plate(p, [0, 0, -1], W.unit([1, -1.1 if i % 2 else 1.1, 0]), (24, 24, 40), SKIN)


def build(w):
    person(w)
    dial(w)
    skin(w)
    shiver(w)
    heat(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tap", "desk", "glass", "needle", "hair", "bead", "coil", "shiver", "heat", "dial", "mark", "skin")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 120, -1130], [0, 30, 0], 112),
    "person": eye([-160, -500, -1060], [0, -600, -560], 92),
    "cold": eye([-560, 160, -900], [-760, -260, 0], 100),
    "hot": eye([560, 200, -900], [740, -260, 0], 100),
}
PARTS = {"nucleus": "Halfwayin", "membrane": "Cactushotel", "cytoplasm": ("Bubbles", "layers"), "sky": "Coal"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
