"""A funnel of pitch that is letting go of one drop every ten years: black, and hard enough to break with a hammer, and running, with nine drops in the jar below, a camera that was switched off, and a chair.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "twohundredyears"
SEED = 2655
NAME = "You May Have to Wait"
DESCRIPTION = "You can hit it with a hammer and it goes to bits. It is also running. They put it in a funnel, and let it settle for three years, and then they cut the end off, and that was before the war. It has done nine. Nobody has ever seen one go. The first man was out of the room. The next one went to get a cup of tea. Then there was a camera on it, day and night, and that was the day the camera broke. There is one on the way now, a fat one, on a thread. There is a chair."
ORIGIN = {
    "maker": "a professor who wanted to show his class something, in 1927",
    "today": "any year now",
    "needs": "pitch, a funnel, and somebody to look away",
}
GLASS, PITCH, WAITING = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def ring(w, y, r, n, size, dom, part, tilt=0.0, skip=None):
    for i in range(n):
        a = math.tau * (i + 0.5 * (int(y) % 2)) / n
        o = np.array([math.cos(a), 0, math.sin(a)])
        if skip and skip(o, i):
            continue
        p = o * r + UP * y
        if 440 < np.linalg.norm(p) < 1130:
            w.part = part
            w.plate(p, o + UP * tilt, UP - o * tilt, (math.tau * r / n * 0.92, size[0], size[1]), dom if (i % 9) else W.BLUE)


def drop(w):
    """The one that is on its way, with the core in it: fat, black, and on a thread."""
    for d in W.fibonacci(300):
        if d[2] < -0.35 and d[1] < 0.35 and abs(d[0]) < 0.52:
            continue                                                         # somebody has let the light in, so that you can look
        r = 480 + 70 * max(0, d[1]) ** 5
        w.part = "drop"
        w.plate(d * r, d, W.tangent_pair(d)[0], (64, 10, 64), PITCH if int(700 * (d[0] + 1)) % 8 else W.BLUE)
    for j in range(5):
        ring(w, 560 + 38 * j, 46 - 15 * math.sin(j / 4 * math.pi), 7, (17, 38), PITCH, "thread")


def funnel(w):
    """The funnel, and the rest of the pitch, that has all the time in the world."""
    for j in range(6):
        ring(w, 752 + 54 * j, 84 + 92 * j, 9 + 8 * j, (15, 100), GLASS, "funnel", -0.55, lambda o, i: o[2] < -0.5 and i % 2)
    for j in range(4):
        r = 60 + 88 * j
        ring(w, 930, r, max(5, int(math.tau * r / 78)), (38, 32), PITCH, "pitch", 30.0)
    for a in (1.57, 3.60, 5.83):                                                # what it is standing in
        o = np.array([math.cos(a), 0, math.sin(a)])
        w.part = "stand"
        w.rod([o * (700 + 0.0 * t) + UP * (800 - 1500 * t) for t in np.linspace(0, 1, 24)], 30, 30, 62, W.BLUE, normal=o)


def jar(w):
    """The jar underneath, with the other nine in it, one on top of another, each still settling."""
    for j in range(6):
        ring(w, -960 + 74 * j, 440 + 14 * math.sin(j), 30, (13, 66), GLASS, "jar", 0, lambda o, i: o[2] < -0.1 and (i % 3) > 0)
    for m in range(9):
        a = m * W.GOLDEN
        r0 = 0 if m == 8 else 200 + 40 * (m % 2)
        c = np.array([r0 * math.cos(a), -960 + (120 if m == 8 else 26 * (m % 3)), r0 * math.sin(a)])
        for d in W.fibonacci(30):
            if d[1] < -0.2:
                continue
            p = c + d * [128, 92, 128]
            if 480 < np.linalg.norm(p) < 1135:
                w.part = "the other nine"
                w.plate(p, d / np.array([128, 92, 128.0]), W.tangent_pair(d)[0], (62, 9, 62), PITCH)


def waiting(w):
    """The chair, the camera that broke, and a cup of tea with nobody holding it."""
    c = np.array([790.0, -360, -330])
    for at, size in (((0, 0, 0), (150, 22, 150)), ((66, 105, 0), (20, 22, 140)), ((66, 190, 0), (20, 60, 140)), ((66, 50, 60), (18, 90, 18)), ((66, 50, -60), (18, 90, 18))) + tuple(((x, -84, z), (20, 140, 20)) for x in (-58, 58) for z in (-58, 58)):
        w.part = "chair"
        w.plate(c + np.array(at, float) * 1.25, UP, [0, 0, 1], (size[0] * 1.25, size[1] * 1.25, size[2] * 1.25), WAITING)
    c = np.array([-800.0, 60, -330])
    look = W.unit(-c)
    side = W.unit(np.cross(UP, look))
    top = np.cross(look, side)
    w.part = "camera"
    for s in (-1, 1):
        w.plate(c + side * 34 * s, top, look, (64, 96, 176), WAITING if s > 0 else W.BLUE)
    for k in range(3):
        for i in range(9):
            g = math.tau * i / 9
            o = side * math.cos(g) + top * math.sin(g)
            w.plate(c + look * (112 + 34 * k) + o * (36 + 5 * k), o, look, (26 + 4 * k, 12, 30), WAITING)
    for e in (-1, 1):
        for i in range(12):
            g = math.tau * i / 12
            o = look * math.cos(g) + top * math.sin(g)
            w.plate(c + top * 118 + look * 58 * e + o * 44, side, np.cross(side, o), (22, 26, 23), WAITING)
    for i in range(3):
        g = math.tau * i / 3 + 0.4
        w.part = "camera"
        w.rod([c - top * 62 + (np.array([math.cos(g), 0, math.sin(g)]) * 170 - UP * 420) * t for t in np.linspace(0, 1, 9)], 20, 20, 52, W.BLUE)
    c = np.array([820.0, -330 + 60, -320])
    for j in range(3):
        for i in range(10):
            g = math.tau * i / 10
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "tea"
            w.plate(c + o * (30 + 6 * j) * 1.2 + UP * (26 * j - 30), o - UP * 0.2, UP, (22 + 4 * j, 10, 25), GLASS)


def build(w):
    drop(w)
    funnel(w)
    jar(w)
    waiting(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "thread", "chair", "camera", "tea", "drop", "the other nine", "pitch", "funnel", "jar", "stand")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 60, -1160], [0, -20, 0], 112),
    "chair": eye([1080, -60, -40], [240, -60, -200], 106),
    "camera": eye([-1020, 330, -60], [60, -120, -80], 104),
    "jar": eye([330, -520, -920], [0, -760, 0], 98),
}
PARTS = {"nucleus": "Hourglass", "membrane": "Onlysomuch", "cytoplasm": ("Drop", "funnel"), "sky": "Pantry"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Mass", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Gecko", "Time", 4), ("Moth", "Space", 3), ("Beetle", "Mass", 3), ("Firefly", "Charge", 3))]
HIVES = []
