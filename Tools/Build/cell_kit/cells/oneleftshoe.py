"""Left and right handed molecules: one small hand-shaped thing and its mirror twin, a mirror between them, and a glove-shaped pocket that only one of them fits.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "oneleftshoe"
SEED = 2650
NAME = "It Is the Same One in the Mirror and It Will Not Go In"
DESCRIPTION = "They are the same. They have got the same bits, joined up to the same bits, in the same order, and they weigh the same, and they boil at the same time. One is lemons and the other is oranges. It is like gloves. You can turn it over as much as you like, and you can turn it round, and it is still a left one. Everybody who is alive is made of left ones. Nobody knows who picked. There is a pocket here, and he goes in, look, and his brother has been trying since breakfast."
ORIGIN = {
    "maker": "a man with a pair of tweezers and two sorts of crystal",
    "today": "since breakfast",
    "needs": "a mirror, one glove, and a little patience, which will not help",
}
LEFTIE, GLOVE, RIGHTIE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def stick(w, p, q, dom):
    d = q - p
    a, b = W.tangent_pair(W.unit(d))
    for o in (a, b, -a, -b):
        w.part = "sticks"
        w.plate((p + q) / 2 + o * 17, o, d, (23, 11, np.linalg.norm(d) - 150), dom)


def twin(w, c, hand, dom, turn=0.0):
    """One of them. It has four different things to hold, and they are the same four, whichever one you have got."""
    m, n = math.cos(turn), math.sin(turn)
    def at(x, y, z):
        x *= hand
        return c + np.array([x * m - y * n, x * n + y * m, z])
    ball(w, c, 74, W.BLUE, "twins", 26, 19)
    arms = (((-150, 105, -60), 1), ((165, 85, -40), 2), ((-20, -80, -165), 3), ((15, -165, 85), 4))
    for (x, y, z), kind in arms:
        p = at(x, y, z)
        stick(w, c, p, W.BLUE)
        ball(w, p, 54 if kind != 4 else 84, dom, "twins", 20 if kind != 4 else 34, 18, 0 if kind != 4 else 5)
        if kind == 1:                                                        # a ring
            for k in range(6):
                f = k * math.pi / 3
                ball(w, at(x - 105 + 84 * math.cos(f), y + 90 + 84 * math.sin(f), z), 34, dom, "twins", 9, 15)
        if kind == 2:                                                        # a chain
            for k in range(3):
                ball(w, at(x + 62 + 56 * k, y + 60 + 40 * (k % 2) * -1 + 34 * k, z + 20 * k), 38, dom, "twins", 10, 15)
        if kind == 3:                                                        # a pair of ears
            for e in (-1, 1):
                ball(w, at(x + 58 * e, y - 48, z - 48), 31, dom, "twins", 9, 14)


def mirror(w):
    """The mirror, standing between them, with the core in the glass."""
    for j in range(3):
        for i in range(64):
            f = math.tau * i / 64
            o = np.array([0, math.cos(f), 0.86 * math.sin(f)])
            r = (640, 700, 765)[j]
            w.part = "frame"
            w.plate(o * r + np.array([24.0 * (j == 1), 0, 0]), [1, 0, 0] if j != 2 else o, np.cross([1, 0, 0], o), (52, 30 if j == 1 else 13, math.tau * r / 64 * 0.86), GLOVE if j != 1 else W.BLUE)
    for i in range(16):
        f = math.tau * i / 16
        o = np.array([0, math.cos(f), 0.86 * math.sin(f)])
        for k, s in enumerate((46, 30)):
            w.part = "frame"
            w.plate(o * (830 + 52 * k), [1, 0, 0], o, (s * 1.3, 26, s * 1.5), GLOVE)
    for j in range(4):                                                       # the glass, only where it catches the light
        for i in range(19 - 2 * j):
            f = -0.9 + 0.075 * i + 0.16 * j
            r = 492 + 34 * j
            o = np.array([0, math.cos(f), 0.86 * math.sin(f)])
            w.part = "glass"
            w.plate(o * r, [1, 0, 0], np.cross([1, 0, 0], o), (20, 8, 32), W.BLUE)


def pocket(w, c, inside):
    """The pocket. There are two of them here and they are the same way round, because there is only the one sort."""
    for d in W.fibonacci(230):
        if d[1] > 0.02 + 0.13 * math.sin(3 * math.atan2(d[2], d[0]) + 0.5):
            continue
        dent = 26 * math.sin(4 * d[0] + 1) * math.cos(5 * d[2])
        p = c + d * [300 + dent, 215 + dent, 270 + dent]
        if 470 < np.linalg.norm(p) < 1140:
            w.part = "pocket"
            w.plate(p, d / np.array([300, 215, 270.0]), W.tangent_pair(d)[0], (56, 13, 56), GLOVE if inside or int(500 * (d[0] + 1)) % 4 else W.BLUE)


def twin_small(w):
    """The one who has gone in, looking pleased, and his brother, on top of the other one, with a leg in the air."""
    for c, hand, dom, turn in ((np.array([-660.0, -520, -40]), 1, LEFTIE, 0.0), (np.array([700.0, -330, -60]), -1, RIGHTIE, 0.9)):
        m, n = math.cos(turn), math.sin(turn)
        for x, y, z, r in ((0, 0, 0, 50), (-105, 60, -40, 44), (112, 52, -30, 44), (-10, -62, -96, 40), (10, -96, 60, 56), (-172, 104, -40, 30), (172, 100, -30, 30)):
            x *= hand
            ball(w, c + np.array([x * m - y * n, x * n + y * m, z]), r, dom if r != 50 else W.BLUE, "small twins", 14, 15)


def build(w):
    twin(w, np.array([-690.0, 210, -60]), 1, LEFTIE)
    twin(w, np.array([690.0, 210, -60]), -1, RIGHTIE)
    pocket(w, np.array([-660.0, -540, -40]), True)
    pocket(w, np.array([660.0, -540, -40]), False)
    twin_small(w)
    mirror(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "sticks", "twins", "small twins", "pocket", "frame", "glass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-110, 170, -1130], [0, -90, 0], 94),
    "leftie": eye([-330, 420, -830], [-720, 160, 0], 100),
    "brother": eye([330, -160, -900], [720, -340, 0], 100),
    "side": eye([-1050, 330, -360], [100, 0, 0], 106),
}
PARTS = {"nucleus": "Dotheycomeinones", "membrane": "Laboratory", "cytoplasm": ("Solution", "layers"), "sky": "Lanterns"}
FLORA = [
    {"species": "Staurastrum", "element": "Charge", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.6},
    {"species": "PricklyPear", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Penguin", "Mass", 3), ("Gecko", "Time", 3), ("Firefly", "Charge", 4))]
HIVES = []
