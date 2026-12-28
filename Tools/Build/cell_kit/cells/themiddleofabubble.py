"""A bubble in water, held in the middle of a flask by sound, being squeezed so hard and so fast that it gives off a blink of blue light, with jets and shock rings round it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "themiddleofabubble"
SEED = 2646
NAME = "It Got as Hot as the Sun for No Time at All"
DESCRIPTION = "It is a very small bubble, in the middle of a round flask, and somebody is singing at it. When the note goes one way it swells, and when the note goes the other it is let go of, and all the water falls in on it from every side at once. There is nowhere for the air to go. It is as small as it can get, and then it is smaller, and there is a flash. It is blue. It does it thirty thousand times a second, always on the beat. Nobody is sure why."
ORIGIN = {
    "maker": "a round flask, a note too high to hear, and one very small bubble",
    "today": "on the beat, thirty thousand times a second",
    "needs": "water that has been boiled to get the air out, and somebody with the light off",
}
WATER, SOUND, FLASH = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def flash(w):
    """The blink: long thin rays out of the middle, and short ones between, every way at once."""
    for i, d in enumerate(W.fibonacci(38)):
        a, b = W.tangent_pair(d)
        long = 330 if i % 3 == 0 else 130
        n = max(2, int(long / 55))
        for k in range(n):
            t = (k + 0.5) / n
            w.part = "flash"
            w.plate(d * (446 + long * t), a, d, (34 * (1 - 0.75 * t), 34 * (1 - 0.75 * t), long / n * 0.94), FLASH if k or i % 3 else W.BLUE)


def falling_in(w):
    """The water, let go of, all coming in at once: blunt fingers with a splayed end, between the rays."""
    for i, d in enumerate(W.fibonacci(62)):
        if min(float(np.arccos(np.clip(d @ q, -1, 1))) for q in W.fibonacci(38)[::3]) < 0.20:
            continue
        a, b = W.tangent_pair(d)
        for k in range(5):
            t = k / 4
            r = 600 + 250 * t + 40 * math.sin(i * 2.3)
            size = 24 + 50 * t ** 1.5
            m = 3 + k // 2
            for j in range(m):
                f = math.tau * j / m + k * 0.5
                o = a * math.cos(f) + b * math.sin(f)
                w.part = "falling in"
                w.plate(d * r + o * size * 0.62, o + d * 0.4 * t, d - o * 0.5 * t, (size * 0.95, 9, 60), WATER if (j + k) % 5 else W.BLUE)


def flask(w):
    """The flask: hardly there, only the seams of it, with a neck, a clamp, and a wire going to each ear."""
    for k in range(6):
        a = math.pi * k / 6
        u = np.array([math.cos(a), 0, math.sin(a)])
        for i in range(74):
            f = math.tau * i / 74
            d = u * math.sin(f) + UP * math.cos(f)
            if d[1] > 0.95 or (i + k) % 8 == 0 or min(np.linalg.norm(d * 1075 - np.array(q)) for q in ((-420, 340, -1000), (240, 960, -420))) < 420:
                continue
            w.part = "flask"
            w.plate(d * 1075, d, u * math.cos(f) - UP * math.sin(f), (24, 12, 84), W.BLUE)
    for e in (-1, 1):                                                        # the two that do the singing, one on each side
        c = np.array([e * 985.0, 0, 0])
        for j in range(6):
            r = 48 + 44 * j
            n = max(6, int(math.tau * r / 62))
            for i in range(n):
                f = math.tau * (i + 0.5 * (j % 2)) / n
                o = np.array([0, math.cos(f), math.sin(f)])
                w.part = "singers"
                w.plate(c + o * r - np.array([e * (0.0012 * r * r), 0, 0]), [e, 0, 0] + o * 0.2, o, (math.tau * r / n * 0.92, 26, 38), SOUND if j % 3 else W.BLUE)
    for m, x in enumerate((880, 790, 710)):                                  # and the note, crossing the water from both of them
        for e in (-1, 1):
            size = 330 - 30 * m
            n = int(math.tau * size / 52)
            for i in range(n):
                f = math.tau * i / n
                o = np.array([0, math.cos(f), math.sin(f)])
                w.part = "the note"
                w.plate(np.array([e * (x - 60.0), 0, 0]) + o * size, o + [e * 0.7, 0, 0], np.cross([1, 0, 0], o), (28, 13, 46), SOUND)


def build(w):
    flash(w)
    falling_in(w)
    flask(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "flash", "singers", "the note", "falling in", "flask")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-420, 340, -1000], [0, 0, 0], 108),
    "singer": eye([-760, 260, -640], [300, -30, 60], 106),
    "above": eye([240, 960, -420], [0, 0, 0], 106),
    "close": eye([130, -160, -800], [-40, 40, 0], 104),
}
PARTS = {"nucleus": "Hesqueaks", "membrane": "Hewashesyoudry", "cytoplasm": ("Laboratory", "rays"), "sky": "Hush"}
FLORA = [
    {"species": "Globigerina", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.7},
    {"species": "Spirogyra", "element": "Time", "count": 2, "cap": 3, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 6), ("Koi", "Space", 4), ("Moth", "Time", 3), ("Penguin", "Mass", 2))]
HIVES = []
