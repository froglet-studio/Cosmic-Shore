"""The whole of the sound is in one groove of air, going round a corner.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "aroundthecorner"
SEED = 2725
NAME = "You Can Hear Them and You Cannot See Them, and Here Is Why"
DESCRIPTION = "Somebody is talking on the other side of the wall, and there is a door. The voice comes through the door in long slow waves, as long as you are, and a wave that long takes no notice of a corner. It opens like a fan, and it is in the whole of your room. The light came to the same door in waves so short that a thousand of them would sit on a pin, and it went straight on across the carpet in the shape of a door. So you know who it is, and what they said about you, and you have not been seen."
SUBJECT = "Diffraction of sound waves round a corner through an open door, while light goes straight on."
ORIGIN = {
    "maker": "somebody saying your name in the next room",
    "today": "coming round the door",
    "needs": "a gap about as wide as a voice is long",
}
SOUND, HOUSE, LIGHT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
FLOOR = -520.0
DOOR = 215.0                                                                 # half as wide as the way through


def house(w):
    """A wall down the middle, a door standing open in it, boards on the floor."""
    for j in range(-9, 10):
        for k in range(12):
            x, y = 60.0 * j * 1.9 + 57 * (k % 2), FLOOR + 32 + 64.0 * k
            p = np.array([0.0, y, x])
            if abs(x) < DOOR + 56 and y < 330 or not fits(p, 440, 1130):
                continue
            for s in (-1, 1):
                w.part = "wall"
                w.plate(p + np.array([26.0 * s, 0, 0]), [s, 0, 0], [0, 0, 1], (57, 11, 107), HOUSE if (j + k) % 5 else W.BLUE)
    for s in (-1, 1):                                                        # the frame
        for k in range(14):
            p = np.array([0.0, FLOOR + 32 + 62.0 * k, s * (DOOR + 26)])
            if fits(p, 440):
                w.part = "frame"
                w.plate(p, [0, 0, -s], UP, (84, 16, 56), W.BLUE)
    for i in range(-3, 4):
        w.part = "frame"
        w.plate(np.array([0.0, FLOOR + 880, 66.0 * i]), -UP, [0, 0, 1], (84, 16, 60), W.BLUE)
    for i in range(8):                                                       # the door, pushed back
        for k in range(13):
            q = 34 + 50.0 * i
            p = np.array([-q * 0.94 - 30, FLOOR + 40 + 60.0 * k, DOOR + 48 + q * 0.34])
            if fits(p, 455, 1130):
                panel = i in (0, 7) or k in (0, 6, 12)
                w.part = "door"
                w.plate(p, W.unit([0.34, 0, 0.94]), UP, (45, 18 if panel else 9, 55), HOUSE if panel else W.BLUE)
    for i in range(-16, 17):
        for j in range(-8, 9):
            x, z = 66.0 * i, 104.0 * j + 52 * (i % 2)
            p = np.array([x, FLOOR - 0.00006 * (x * x + z * z), z])
            if fits(p, 470, 1130):
                lit = x > 40 and abs(z) < DOOR - 20
                w.part = "board"
                w.plate(p, UP, [0, 0, 1], (60, 10, 98), W.BLUE if (i + 2 * j) % 4 == 0 else HOUSE if not lit else LIGHT)


def voice(w):
    """The voice: flat waves up to the door, and round ones after it."""
    for m in range(6):                                                       # on this side they are straight
        x = -190.0 - 150 * m
        for h in range(5):
            y = -330 + 150.0 * h
            for i in range(-9, 10):
                p = np.array([x - 0.00018 * (62.0 * i) ** 2 * 0.4, y, 62.0 * i])
                if fits(p, 462, 1120):
                    w.part = "wave"
                    w.plate(p, [1, 0, 0], [0, 0, 1], (34 if h % 2 else 20, 14, 57), SOUND)
    for m in range(6):                                                       # and on that side they open like a fan
        r = 250 + 150.0 * m
        for h in range(5):
            y = -330 + 150.0 * h
            n = int(math.pi * r / 64)
            for i in range(n):
                f = -math.pi / 2 + math.pi * (i + 0.5) / n
                p = np.array([r * math.cos(f) + 40, y + 0.1 * r * (h - 2) * 0.4, r * math.sin(f)])
                if fits(p, 462, 1125):
                    w.part = "wave"
                    w.plate(p, [math.cos(f), 0, math.sin(f)], [-math.sin(f), 0, math.cos(f)], (34 if h % 2 else 20, 14, math.pi * r / n - 6), SOUND)


def light(w):
    """The light went straight on."""
    for i in range(7):
        z = -165 + 55.0 * i
        for h in range(5):
            y = -420 + 210.0 * h
            for k in range(34):
                p = np.array([-1050 + 64.0 * k, y, z])
                if fits(p, 470, 1120) and (k + i + h) % 3:
                    w.part = "light"
                    w.plate(p, UP, [1, 0, 0], (11, 11, 52), LIGHT)


def person(w, c, look, sit, dom, part):
    f = W.unit(look)
    s = np.cross(UP, f)
    c = np.asarray(c, float)
    w.part = part
    T.limb(w, [c + UP * 120, c + UP * 290], 58, dom, 32)
    T.ball(w, c + UP * 368, 52, UP, lambda o: dom, 25, 11)
    for e in (-1, 1):
        if sit:
            T.limb(w, [c + UP * 124 + s * 32 * e, c + UP * 124 + s * 34 * e + f * 130, c + s * 34 * e + f * 140], 24, dom, 30)
        else:
            T.limb(w, [c + UP * 124 + s * 30 * e, c + s * 34 * e], 26, dom, 30)
        T.limb(w, [c + UP * 282 + s * 62 * e, c + UP * 196 + s * 88 * e + f * 24, c + UP * (190 + 130 * (e > 0)) + s * (50 + 14 * (e > 0)) * e + f * (110 - 80 * (e > 0))], 17, dom, 27)


def people(w):
    """Two of them in there, talking about you, and you, out here, with a biscuit."""
    person(w, [-760, FLOOR + 10, -330], [0.2, 0, 1], False, LIGHT, "talker")
    person(w, [-790, FLOOR + 10, 20], [0.1, 0, -1], False, LIGHT, "talker")
    person(w, [610, FLOOR + 60, -640], [-0.35, 0, -0.6], True, LIGHT, "you")
    c = np.array([610.0, FLOOR + 10, -640])
    f = W.unit([-0.35, 0, -0.6])
    s = np.cross(UP, f)
    for i in range(-2, 3):
        for j in range(-2, 2):
            w.part = "chair"
            p = c + s * 48 * i + f * (48 * j + 40) + UP * 66
            if fits(p, far=1140):
                w.plate(p, UP, f, (44, 14, 44), W.BLUE)
        for k in range(7):
            w.part = "chair"
            p = c + s * 48 * i - f * 92 + UP * (90 + 46 * k)
            if fits(p, far=1140):
                w.plate(p, f, UP, (44, 14, 42), W.BLUE if (i + k) % 3 else HOUSE)




def build(w):
    people(w)
    house(w)
    voice(w)
    light(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "talker", "you", "chair", "frame", "door", "wall", "wave", "light", "board")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([160, 900, -660], [20, -160, 0], 108),
    "round the corner": eye([860, 260, -640], [120, -120, 0], 106),
    "talkers": eye([-560, 60, -900], [-700, -230, -100], 104),
    "above": eye([60, 1050, -60], [0, -300, 0], 110),
}
PARTS = {"nucleus": "Snailhouse", "membrane": "Symphony", "cytoplasm": ("Note", "streams"), "sky": "Phonographs"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Macaw", "Time", 3), ("Kitten", "Mass", 3), ("Moth", "Space", 3), ("Lantern", "Charge", 3))]
HIVES = []
