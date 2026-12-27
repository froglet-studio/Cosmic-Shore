"""A photograph being printed: a small bright negative above, the core for the lens, and the same picture upside down and four times the size on the paper below.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "donotopen"
SEED = 2029
NAME = "Do Not Open That Door"
DESCRIPTION = "It is dark in here for a reason. There is one small light on, at the top, and it is shining through a very little picture of a cat, and all of the light has to go through the core to get out. It goes in the right way up and it comes out standing on its head. Everything does that, it is only polite not to mention it. Fly down the light. The cat gets bigger the whole way. At the bottom there is a sheet of paper with nothing on it at all, and it is looking straight up, and it is not going to forget this. Then it goes in the bath, and you rock it, and you wait, and first of all there are two eyes. There are others on the line, drying. They are all of the same cat. Somebody is on the stairs."
ORIGIN = {
    "maker": "a person with one good photograph and thirty-five others",
    "today": "they have been in the cupboard since lunch, and there is a towel along the bottom of the door",
    "needs": "a road of light that narrows to a point and opens again",
}
LIGHT, WORKS, PICTURE = W.TEAMS
D = W.unit([0.88, -0.34, -0.33])                                              # the way the light goes
X = W.unit(np.array([0.36, 0.0, 0.93]) - D * float(np.array([0.36, 0.0, 0.93]) @ D))
Y = np.cross(D, X)
if Y[1] > 0:
    Y = -Y
UP = np.array([0.0, 1.0, 0.0])
CAT = ("#.......#",
       "##.....##",
       "#########",
       "#.##.##.#".replace(".", "o"),
       "#########",
       "####o####",
       "##o###o##",
       ".##ooo##.",
       "..#####..")


def at(x, y, d):
    return X * x + Y * y + D * d


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def cat(w, d, cell, turn):
    """The picture, as a sheet of squares: the cat, the ground it stands on, and two whiskers a side."""
    for i in range(-6, 7):
        for j in range(-6, 7):
            r, c = j + 4, i + 4
            ch = CAT[r][c] if 0 <= r < 9 and 0 <= c < 9 else "."
            x, y = i * cell * turn, j * cell * turn
            p = at(x, y, d)
            if not ok(p):
                continue
            w.part = "cat" if ch != "." else "sheet"
            if ch == "#":
                w.plate(p - D * 0.12 * cell, D, X, (cell * 0.94, cell * 0.24, cell * 0.94), PICTURE)
            elif ch == "o":
                w.plate(p - D * 0.12 * cell, D, X, (cell * 0.94, cell * 0.24, cell * 0.94), LIGHT)
            else:
                w.plate(p, D, X, (cell * 0.94, 9, cell * 0.94), W.BLUE)


def beam(w):
    """The light: straight rays from the edge of the small picture, through the core, to the far edge of the big one."""
    for k in range(8):
        f = math.tau * k / 8 + 0.0
        c, s = math.cos(f), math.sin(f)
        q = (abs(c) ** 6 + abs(s) ** 6) ** (-1 / 6)
        for sign, edge, far in ((-1, 268.0, 640.0), (1, 505.0, 740.0)):
            a = at(sign * c * q * edge, sign * s * q * edge, sign * far)
            g = W.unit(a)
            L = np.linalg.norm(a)
            for i in range(9):
                t = 455 + (L - 455) * (i + 0.5) / 9
                step = (L - 455) / 9
                if ok(g * t) and step > 12:
                    w.part = "ray"
                    w.plate(g * t, np.cross(g, D), g, (26, 26, step * 0.88), LIGHT)


def works(w):
    """The machine: the frame the negative sits in, a strip of film through it, the lamp housing over it, the post, and the easel's four blades."""
    for e in range(4):
        f = math.tau * e / 4
        o, s = X * math.cos(f) + Y * math.sin(f), -X * math.sin(f) + Y * math.cos(f)
        for i in range(-4, 5):
            p = -D * 640 + o * 345 + s * i * 76
            if ok(p):
                w.part = "frame"
                w.plate(p, D, s, (64, 30, 72), WORKS)
        for i in range(-7, 8):
            p = D * 726 + o * 640 + s * i * 84
            if ok(p):
                w.part = "easel"
                w.plate(p, D, s, (92, 24, 79), WORKS)
    for s in (-1, 1):                                                        # the film, with its sprocket holes
        for i in range(8):
            x = s * (430 + 72 * i)
            z = -650 + 0.0011 * (abs(x) - 380) ** 2
            for j in range(-3, 4):
                p = at(j * 74, x, z)
                if ok(p) and not (abs(j) == 3 and i % 2):
                    w.part = "film"
                    w.plate(p, D - Y * 0.0022 * s * (abs(x) - 380) * 0.8, Y, (70, 12, 68), WORKS if abs(j) < 3 and i % 5 != 4 else W.BLUE)
    for i in range(5):
        r = 250 - 46 * i
        n = 22 - 3 * i
        for j in range(n):
            f = math.tau * j / n
            p = at(r * math.cos(f), r * math.sin(f), -790 - 66 * i)
            if ok(p):
                w.part = "lamp"
                w.plate(p, X * math.cos(f) + Y * math.sin(f) - D * 0.6, D, (math.tau * r / n * 0.92, 18, 70), WORKS if i % 2 == 0 else W.BLUE)


def line(w):
    """The line across the back, with prints pegged to it, each curling at the foot, and the tray with a print half come up."""
    a, b = at(-700.0, -560.0, -560.0), at(-740.0, -560.0, 480.0)
    n = 26
    for i in range(n):
        t = (i + 0.5) / n
        p = a + (b - a) * t - UP * 330 * t * (1 - t)
        g = W.unit((b - a) - UP * 330 * (1 - 2 * t))
        if ok(p):
            w.part = "line"
            w.plate(p, UP, g, (18, 18, np.linalg.norm(b - a) / n * 0.94), WORKS)
        if i % 6 == 2:
            q0 = W.unit(np.cross(g, UP))
            for k in (-1, 1):
                m = p + g * 95 * k - UP * 8
                if ok(m):
                    w.part = "peg"
                    w.plate(m, g, UP, (32, 24, 88), WORKS)
            for r in range(5):
                for c in range(-2, 3):
                    m = p + g * c * 56 - UP * (70 + 56 * r) + q0 * 5 * r * r
                    if ok(m):
                        dark = (r, c) in ((0, -2), (0, 2), (1, -2), (1, -1), (1, 0), (1, 1), (1, 2), (2, -2), (2, 0), (2, 2), (3, -1), (3, 0), (3, 1))
                        w.part = "print"
                        w.plate(m, q0 + UP * 0.18 * r, UP, (53, 14 if dark else 8, 53), PICTURE if dark else W.BLUE)


def build(w):
    cat(w, -640.0, 47.0, 1)
    cat(w, 740.0, 92.0, -1)
    beam(w)
    works(w)
    line(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "cat", "sheet", "frame", "easel", "film", "print", "peg", "line", "lamp", "ray")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(950, -260, -120), at(0, 0, 70), 112),
    "down": eye(at(470, -330, -120), at(-40, 30, 740), 104, -Y),
    "side": eye(at(330, -430, 330), at(0, 20, -640), 106, -Y),
    "line": eye(at(260, -460, 60), at(-760, -420, -20), 106),
}
PARTS = {"nucleus": "Bellowscamera", "membrane": "Alleycats", "cytoplasm": ("Papercrane", "layers"), "sky": "Bookpiles"}
FLORA = [
    {"species": "Hibiscus", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Time", 3), ("Moth", "Space", 4), ("Silverfish", "Mass", 4), ("Firefly", "Charge", 5))]
HIVES = []
