"""A shower of particles from space: one very fast speck hits the top of the air and breaks, and its pieces break, and theirs, until ten thousand million of them come down on a field of tanks in a flat round sheet.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "throughtheroof"
SEED = 2648
NAME = "It Is Coming Through the Roof, All of It"
DESCRIPTION = "It set out before there was a here to come to. It is one speck, and it is going as fast as a thing can, and it has got as much push in it as a tennis ball, a good hard serve, all in the one speck. Nothing has been in its way until today. Then it hits the top of the sky. That breaks, and the bits hit something, and they break, and it goes on like that all the way down. A cow has just been gone through by four hundred of them. She has not looked up."
ORIGIN = {
    "maker": "something a very long way off, that was having a very bad day",
    "today": "twenty millionths of a second after it hit the sky",
    "needs": "one speck, going as fast as a thing can, and a field",
}
STRAIGHT, FIELD, SPARKS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
GROUND = -790.0


def track(w, p, q, wide, dom, part):
    d = q - p
    n = max(1, int(np.linalg.norm(d) / 62))
    for i in range(n):
        c = p + d * (i + 0.5) / n
        if 448 < np.linalg.norm(c) < 1120:
            w.part = part
            w.plate(c, W.tangent_pair(W.unit(d))[0], d, (wide, wide, np.linalg.norm(d) / n * 0.92), dom)


def shower(w):
    """One comes in and breaks, and its bits break, and theirs. It hits the sky where the core is, and goes round it both sides."""
    a = np.array([330.0, 1040, -160])
    for e in range(9):
        t = e / 9
        track(w, a * (1 - t) + np.array([140.0, 455, -60]) * t, a * (1 - t - 0.085) + np.array([140.0, 455, -60]) * (t + 0.085), 40, SPARKS if e % 3 else W.BLUE, "the one")
    level = []
    for i in range(12):
        f = math.tau * i / 12 + 0.2
        o = np.array([math.cos(f), 0, math.sin(f)])
        level.append((o * 330 + UP * 330, o * 505 + UP * 90, i))
    for p, q, i in level:
        track(w, p, q, 27, SPARKS, "shower")
        out = W.unit([q[0], 0, q[2]])
        side = np.cross(UP, out)
        for m, e in enumerate((-1, 1)):
            q2 = q + out * (30 + 26 * math.sin(i * 2.1 + m)) + side * e * 72 - UP * 270
            track(w, q, q2, 20, SPARKS, "shower")
            for g in (-1, 1):
                q3 = q2 + out * (44 + 60 * math.sin(i + 2.0 * m + g)) + side * g * 44 - UP * (250 + 40 * math.sin(i * 1.3 + g))
                track(w, q2, q3, 14, SPARKS if g > 0 else W.BLUE, "shower")
    for i in range(9):                                                       # the ones that do not break: straight down, through anything
        f = i * W.GOLDEN
        r = 520 + 330 * ((i * 0.7549) % 1)
        o = np.array([math.cos(f), 0, math.sin(f)])
        track(w, o * r * 0.72 + UP * 560, o * r - UP * 1000, 15, STRAIGHT, "straight ones")


def sheet(w):
    """The front of it: a flat round sheet of specks, a mile across and about as thick as a door, on its way down to the field."""
    for i in range(210):
        f, r = i * W.GOLDEN, 860 * math.sqrt((i + 0.5) / 210)
        y = GROUND + 150 + 0.00022 * r * r
        if math.hypot(r, y) > 1100:
            continue
        w.part = "sheet"
        w.plate([r * math.cos(f), y, r * math.sin(f)], UP, [math.cos(f), 0, math.sin(f)], (22, 16, 22) if i % 3 else (15, 15, 15), STRAIGHT if i % 3 == 0 else SPARKS if i % 3 == 1 else W.BLUE)


def field(w):
    """The field, with a tank of water every so often, listening, and a cow."""
    s = 215.0
    for i in range(-4, 5):
        for k in range(-4, 5):
            c = np.array([s * (i + 0.5 * (k % 2)), GROUND - 60, s * 0.866 * k])
            if np.linalg.norm(c) > 1040:
                continue
            if (i, k) in ((-2, -2), (-1, -3)):
                continue
            if (i, k) == (-1, -2):
                cow(w, c + UP * 34)
                continue
            for j in range(9):
                f = math.tau * j / 9
                o = np.array([math.cos(f), 0, math.sin(f)])
                w.part = "tanks"
                w.plate(c + o * 56 + UP * 34, o, UP, (37, 13, 66), FIELD)
            w.plate(c + UP * 78, UP, [1, 0, 0], (76, 12, 76), W.BLUE)
            w.plate(c + UP * 116 + np.array([24.0, 0, 0]), [1, 0, 0], UP, (12, 12, 58), FIELD)
    for i in range(-8, 9):
        for k in range(-8, 9):
            p = np.array([124.0 * i, GROUND - 88, 124.0 * k])
            if np.linalg.norm(p) < 1120:
                w.part = "grass"
                w.plate(p, UP, [0, 0, 1], (112, 8, 112), FIELD if (i * 3 + k * 5) % 3 else W.BLUE)


def cow(w, c):
    for at, size, dom in (((0, 62, 0), (118, 62, 58), W.BLUE), ((-34, 66, -31), (40, 34, 9), SPARKS), ((30, 74, -31), (34, 26, 9), SPARKS), ((-84, 74, 0), (48, 40, 36), W.BLUE), ((-116, 62, 0), (22, 24, 30), SPARKS), ((-74, 104, 14), (10, 26, 9), SPARKS), ((-74, 104, -14), (10, 26, 9), SPARKS), ((66, 50, 0), (9, 60, 9), FIELD)) + tuple(((x, 14, z), (15, 46, 15), W.BLUE) for x in (-42, 42) for z in (-20, 20)):
        w.part = "the cow"
        w.plate(c + np.array(at, float) * 1.9, UP, [0, 0, 1], (size[0] * 1.9, size[1] * 1.9, size[2] * 1.9), dom)


def build(w):
    shower(w)
    sheet(w)
    field(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the cow", "the one", "shower", "straight ones", "tanks", "sheet", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-330, 120, -1090], [0, -100, 0], 110),
    "cow": eye([-520, -600, -690], [-130, -700, -330], 92),
    "above": eye([-420, 900, -520], [40, 0, 0], 106),
    "under": eye([780, -420, -560], [0, -200, 0], 106),
}
PARTS = {"nucleus": "Chinashop", "membrane": "Moonvillage", "cytoplasm": ("Meteors", "streams"), "sky": "Downtown"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 4), ("Starling", "Space", 5), ("Hedgehog", "Mass", 3), ("Firefly", "Charge", 4))]
HIVES = []
