"""A penguin's foot / dolphin's flipper: warm blood going down in the middle and cold blood coming back in a ring of small pipes wrapped round it, handing the heat across before it can get to the ice.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "crossthreaded"
SEED = 2661
NAME = "Two Rivers That Never Touch, Going Opposite Ways"
DESCRIPTION = "He has been standing on the ice since June and he has not got cold feet, or rather he has, that is the trick of it. The warm goes down the middle. The cold comes up all round it, in little pipes, hugging it, and by the time the warm has got to the bottom it has given it all away, and by the time the cold has got to the top it has been given it. Nobody is any worse off. His feet are one degree. One degree is all they need. There is an egg on them."
ORIGIN = {
    "maker": "a great many winters, and nobody who could go indoors",
    "today": "August, forty below, with the egg on",
    "needs": "to give it all away on the way down, and be given it on the way up",
}
COLD, FOOT, WARM = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
FRONT = -math.pi / 2                                                         # toward the way in


def ring(c, r, f):
    return np.array([c[0] + r * math.cos(f), c[1], c[2] + r * math.sin(f)])


def down(w):
    """The one that goes down, in the middle: hot at the top, and by the bottom it has given it all away."""
    for j in range(17):
        y = 760 - 88 * j
        r = 474 + 10 * math.sin(j * 1.3)
        n = 24
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            if abs((f - FRONT + math.pi) % math.tau - math.pi) < 0.62 + 0.10 * math.sin(j * 1.7):
                continue
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "down"
            w.plate(o * r + UP * y, o, UP, (math.tau * r / n * 0.90, 18, 80), W.BLUE if j % 3 else COLD if y < -330 else WARM)


def up(w):
    """The ones that come up: eight small ones wound round it as close as they can get, cold at the bottom and warm by the top."""
    for k in range(8):
        f0 = FRONT + 0.52 + (math.tau - 1.04) * k / 7
        for j in range(20):
            t = j / 19
            f = f0 + 0.62 * math.sin(math.pi * 1.6 * t)
            y = -640 + 1400 * t
            c = np.array([660 * math.cos(f), y, 660 * math.sin(f)])
            for i in range(6):
                g = math.tau * (i + 0.5 * (j % 2)) / 6
                o = np.array([math.cos(g), 0, math.sin(g)])
                w.part = "up"
                w.plate(c + o * 72, o, UP, (66, 15, 66), WARM if t > 0.62 + 0.07 * math.sin(k * 2.2) else COLD if (i + j) % 6 else W.BLUE)


def foot(w):
    """The foot: three fat toes with a web between, and a claw on each, standing on the ice."""
    for k in range(3):
        g = FRONT + 0.56 * (k - 1)
        look = np.array([math.cos(g), 0, math.sin(g)])
        side = np.cross(UP, look)
        for j in range(11):
            t = j / 10
            c = look * (170 + 520 * t) + UP * (-745 - 34 * t)
            r = 108 - 34 * t
            for i in range(9):
                a = math.tau * i / 9
                o = side * math.cos(a) + UP * math.sin(a) * 0.72
                w.part = "toes"
                w.plate(c + o * r, o, look, (math.tau * r / 9 * 0.86, 20, 62), FOOT if (i + j) % 6 else W.BLUE)
        w.part = "claws"
        for j in range(4):
            c = look * (748 + 44 * j) + UP * (-790 - 12 * j * j)
            if np.linalg.norm(c) < 1150:
                w.plate(c, UP + look * 0.3 * j, look, (56 - 13 * j, 34 - 6 * j, 42), W.BLUE)
    for m in (-0.5, 0.5):                                                    # the web
        for j in range(7):
            for i in range(-1, 2):
                g = FRONT + 0.56 * m + 0.10 * i
                look = np.array([math.cos(g), 0, math.sin(g)])
                w.part = "web"
                w.plate(look * (380 + 58 * j) + UP * (-790 - 3 * j), UP, look, (0.10 * (380 + 58 * j) * 0.8, 14, 50), FOOT)
    for i in range(-7, 8):                                                   # the ice
        for k in range(-7, 8):
            p = np.array([128.0 * i + 40 * (k % 2), -900 - 14 * math.sin(i * 1.7 + k * 2.3), 128.0 * k])
            if np.linalg.norm(p) < 1120 and (i * 7 + k * 3) % 8:
                w.part = "ice"
                w.plate(p, UP + np.array([math.sin(i + k), 0, math.cos(i * 2 - k)]) * 0.05, [0, 0, 1], (112, 26, 112), COLD if (i + 2 * k) % 5 == 0 else W.BLUE)


def egg(w):
    """The egg, on top of the feet, where it is all for."""
    c = np.array([0.0, -560, -690])
    for j in range(9):
        h = -0.92 + 1.84 * j / 8
        r = 150 * math.sqrt(1 - h * h) * (1 - 0.14 * h)
        n = max(5, int(math.tau * r / 54))
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "egg"
            w.plate(c + o * r + UP * 182 * h, o + UP * h * 0.85, UP - o * h * 0.85, (math.tau * r / n * 0.9, 17, 46), WARM if (i + j) % 7 else W.BLUE)


def coat(w):
    """The bottom edge of the coat, hanging down over it all: small stiff feathers, laid like slates."""
    for j in range(5):
        r = 800 - 16 * j
        n = 40
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            if abs((f - FRONT + math.pi) % math.tau - math.pi) < 0.5 - 0.05 * j:
                continue
            y = 800 - 74 * j if r > 700 else 700
            p = o * r + UP * (y - 60)
            if np.linalg.norm(p) < 1130:
                w.part = "coat"
                w.plate(p, o - UP * 0.30, UP + o * 0.30, (92, 14, 118), FOOT if (i + j) % 4 else W.BLUE)


def build(w):
    egg(w)
    foot(w)
    up(w)
    down(w)
    coat(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "egg", "claws", "toes", "web", "down", "up", "coat", "ice")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-300, 60, -1100], [0, -190, 0], 116),
    "egg": eye([330, -330, -1060], [-20, -620, -500], 100),
    "pipes": eye([820, 330, -620], [260, 120, 60], 104),
    "above": eye([-420, 1000, -330], [0, 200, 40], 106),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Fishofthedayagain", "cytoplasm": ("Icefloe", "layers"), "sky": "Flukes"}
FLORA = [
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Penguin", "Mass", 5), ("Tern", "Space", 4), ("Koi", "Time", 3), ("Moth", "Charge", 3))]
HIVES = []
