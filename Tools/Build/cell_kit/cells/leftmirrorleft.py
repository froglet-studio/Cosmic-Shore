"""One wave going through two slits and meeting itself on the other side, light where both agree and dark where they do not, with a screen that is only ever hit in one spot at a time.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "leftmirrorleft"
SEED = 2639
NAME = "Which One of You Did It"
DESCRIPTION = "There are two doors. It goes through both. If you shut one it goes through the other one, and there is one bright patch, and that is that. If you leave them both open there are stripes, and there are places where nobody ever lands, although they could when there was only one door. Send them one at a time and there are still stripes. Stand by the doors to see which one it uses, and the stripes go away. It does not like to be asked."
ORIGIN = {
    "maker": "a candle, a card with two scratches in it, and a doctor who read everything",
    "today": "one at a time, since Tuesday, to see what they would do",
    "needs": "two doors, and nobody asking",
}
AGREE, WALL, LAND = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
DOOR = 585.0
LONG = 168.0                                                                 # from the top of one wave to the top of the next


def swell(x, z):
    """How high it stands at a place on the far side: what came by the one door, and what came by the other."""
    a, b = math.hypot(x, z - DOOR), math.hypot(x, z + DOOR)
    return a, b


def far_side(w):
    """Behind the wall: two sets of rings going through each other. Where they agree it stands up, and where they do not there is nothing at all."""
    s = 56.0
    for i in range(1, 21):
        for k in range(-19, 20):
            x, z = s * i, s * k + (s / 2 if i % 2 else 0)
            r = math.hypot(x, z)
            if not 478 < r < 1010:
                continue
            a, b = swell(x, z)
            k0 = math.tau / LONG
            fa, fb = (260 / (a + 200)) ** 0.5, (260 / (b + 200)) ** 0.5
            re = fa * math.cos(k0 * a) + fb * math.cos(k0 * b)
            im = fa * math.sin(k0 * a) + fb * math.sin(k0 * b)
            strong = math.hypot(re, im)
            if strong < 0.60 * (fa + fb):
                continue                                                     # nobody ever lands here
            y = 74 * re
            w.part = "waves"
            w.plate([x, y, z], [-0.5 * im * x / r, 1, -0.5 * im * z / r], [x, 0, z], (50, 10 + 12 * max(0, re), 50), AGREE if re > 0.15 else W.BLUE)


def near_side(w):
    """Before the wall it is only one wave, quite straight, coming along."""
    for i in range(5):
        x = -170 - LONG * i
        for k in range(-16, 17):
            z = 60.0 * k
            for e in (-1, 1):
                p = np.array([x + e * 26, 34, z])
                if 470 < np.linalg.norm(p) < 1120:
                    w.part = "before"
                    w.plate(p, [0.75 * e, 1, 0], [0, 0, 1], (62, 13, 55), AGREE if (i + k) % 6 else W.BLUE)


def wall(w):
    """The wall, with the core in the middle of it and a door on either side."""
    for k in range(-15, 16):
        for j in range(-7, 9):
            z, y = 72.0 * k, 64.0 * j
            if abs(abs(z) - DOOR) < 60 and -200 < y < 330 or not 476 < math.hypot(y, z) < 1130:
                continue
            w.part = "wall"
            w.plate([0, y, z], [1, 0, 0], UP, (66, 20, 58), WALL if (j + 2 * k) % 9 else W.BLUE)
    for e in (-1, 1):                                                        # the door frames
        for f in (-1, 1):
            w.part = "doors"
            w.rod([np.array([0.0, y, e * DOOR + f * 76]) for y in np.arange(-215, 350, 56)], 22, 62, 52, W.BLUE, normal=[1, 0, 0])
        w.part = "doors"
        w.rod([np.array([0.0, 356.0, e * DOOR + f]) for f in (-90, -30, 30, 90)], 26, 62, 52, W.BLUE, normal=[1, 0, 0])


def screen(w):
    """The screen: one spot at a time, wherever each of them turned out to be, and after a week of it there are stripes."""
    k0 = math.tau / LONG
    seen = 0
    for i in range(760):
        t = -1.12 + 2.24 * ((i * 0.618034) % 1)
        x, z = 1062 * math.cos(t), 1062 * math.sin(t)
        a, b = swell(x, z)
        bright = math.cos(k0 * (a - b) / 2) ** 2
        if ((i * 0.7549) % 1) > bright ** 1.5:
            continue
        y = 300 * (2 * ((i * 0.5698 + 0.3) % 1) - 1)
        o = np.array([math.cos(t), 0, math.sin(t)])
        w.part = "spots"
        w.plate(o * 1048 + UP * y, o, UP, (27, 20, 27), LAND)
    for i in range(33):
        t = -1.16 + 2.32 * i / 32
        o = np.array([math.cos(t), 0, math.sin(t)])
        for y in (-345, 345):
            w.part = "frame"
            w.plate(o * 1058 + UP * y, UP, np.cross(UP, o), (40, 20, 72), WALL)


def lamp(w):
    """The candle."""
    for i in range(9):
        a = math.tau * i / 9
        o = np.array([math.cos(a), 0, math.sin(a)])
        w.part = "lamp"
        w.rod([np.array([-1040.0, y, 0]) + o * 46 for y in (-300, -230, -160, -90)], 30, 13, 62, WALL if i % 3 else W.BLUE, normal=o)
        w.rod([np.array([-1040.0 + 0.0, 0, 0]) + o * r + UP * y for r, y in ((14, -58), (34, -10), (31, 40), (15, 92), (4, 132))], 20, 12, 44, LAND, normal=o)


def build(w):
    far_side(w)
    near_side(w)
    wall(w)
    screen(w)
    lamp(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lamp", "spots", "waves", "doors", "before", "frame", "wall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 1100, -160], [190, 0, 0], 104),
    "over the wall": eye([590, 860, -640], [240, -40, 60], 106),
    "through the door": eye([-700, 260, -860], [330, -30, -280], 104),
    "stripes": eye([420, 420, -40], [1060, 0, 60], 110),
}
PARTS = {"nucleus": "Television", "membrane": "Paperdolls", "cytoplasm": ("Filament", "streams"), "sky": "Shehasbeenreadysincesix"}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Charge", 5), ("Firefly", "Time", 5), ("Koi", "Space", 3), ("Hedgehog", "Mass", 2))]
HIVES = []
