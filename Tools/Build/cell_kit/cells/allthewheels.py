"""He drew every wheel of it, and he never saw it turn.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "allthewheels"
SEED = 2796
NAME = "It Was Right, They Just Never Built It"
DESCRIPTION = "People used to work out the tables by hand, and other people copied them, and ships ran into things. He said that he wished it could be done by steam. So he drew it. There is a stack of wheels for every number, and each wheel has got the figures on it from nought to nine, and when one of them goes past nine it reaches round behind and gives the next one up a push. You turn the handle. It adds up, and it does not get bored, and it prints it so that nobody can copy it down wrong. It has thousands of pieces. He fell out with the man who was making them, and he fell out with the government, and he had a long quarrel with some people who played the barrel organ. A hundred and fifty years after, somebody made one from the drawings. They turned the handle, and it was right."
SUBJECT = "Charles Babbage's difference engine, columns of brass number wheels, carrying the one, mechanical calculator, mathematical tables, printer."
ORIGIN = {
    "maker": "a pencil, and somebody who could not leave it alone",
    "today": "the handle is going round, a hundred and fifty years late",
    "needs": "eight thousand pieces, all of them the same as the drawing",
}
BRASS, STEEL, PAPER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
COLUMNS = 9
TALL = 12


def spot(i):
    """Where a stack stands. They go round the back in a horseshoe, and the front is left for you."""
    g = math.pi / 2 + (i - (COLUMNS - 1) / 2) * 0.585
    return np.array([math.cos(g) * 790, 0.0, math.sin(g) * 790]), np.array([math.cos(g), 0, math.sin(g)]), g


def stack(w, i):
    c, o, g0 = spot(i)
    s = np.cross(UP, o)
    for j in range(TALL):
        y = -590 + 104 * j
        figure = (3 * i * i + 7 * j + i * j) % 10                            # what it says just now
        for k in range(10):
            g = math.tau * (k + 0.5) / 10 + 0.063 * figure
            d = -o * math.cos(g) + s * math.sin(g)
            p = c + d * 112 + UP * y
            if fits(p, 455, 1165):
                w.part = "wheel"
                w.plate(p, d, UP, (66, 4.4 if k == figure else 4, 50), PAPER if k == figure else BRASS if (k + j) % 2 else W.BLUE)
            if k % 2 == 0:
                p = c + d * 96 + UP * (y + 36)
                if fits(p, 455, 1165):
                    w.part = "wheel"
                    w.plate(p, UP, d, (46, 3, 54), BRASS)
        if j < TALL - 1:                                                     # the arm that gives the next one a push; each a bit later than the last
            g = 0.50 * j + 0.7 * i
            d = -o * math.cos(g) + s * math.sin(g)
            for m in range(3):
                p = c + o * 158 * 0 + d * (134 + 25 * m) + UP * (y + 52)
                if fits(p, 455, 1165):
                    w.part = "arm"
                    w.plate(p, UP, d, (21 - 4 * m, 17, 23), STEEL)
            p = c + d * 192 + UP * (y + 72)
            if fits(p, 455, 1165):
                w.plate(p, d, UP, (15, 15, 48), STEEL)


def frame(w):
    """The frame, top and bottom, and the posts between."""
    for y in (-668, 668):
        for r in (650, 800, 930):
            n = int(5.25 * r / 60)
            for k in range(n):
                g = math.pi / 2 - 2.62 + 5.24 * (k + 0.5) / n
                d = np.array([math.cos(g), 0, math.sin(g)])
                if fits(d * r + UP * y, 455, 1168):
                    w.part = "frame"
                    w.plate(d * r + UP * y, UP, np.cross(UP, d), (58 if r == 800 else 26, 9, 5.24 * r / n - 3), STEEL if r != 800 else W.BLUE)
    for i in range(COLUMNS + 1):
        c, o, _ = spot(i - 0.5)
        for k in range(22):
            p = o * 830 + UP * (-615 + 58.5 * k)
            if fits(p, 455, 1168):
                w.part = "frame"
                w.plate(p, o, UP, (23, 20, 55), STEEL)


def handle(w):
    """The handle, on the right, and the bevel wheels that take it up to the top."""
    c = np.array([640.0, -120.0, -560.0])
    n = W.unit([0.55, 0, -0.84])
    a, b = UP, np.cross(n, UP)
    for r, wide, teeth in ((178, 46, 30), (118, 20, 20)):
        for k in range(teeth):
            g = math.tau * k / teeth
            d = a * math.cos(g) + b * math.sin(g)
            w.part = "handle"
            w.plate(c + d * r, n, np.cross(n, d), (wide, 26, math.tau * r / teeth - 3), BRASS if r > 150 else W.BLUE)
            if r > 150 and k % 2 == 0:
                w.plate(c + d * (r + 38), n, d, (19, 24, 26), BRASS)
    for k in range(5):
        d = a * math.cos(math.tau * k / 5) + b * math.sin(math.tau * k / 5)
        for m in range(5):
            w.part = "handle"
            w.plate(c + d * (20 + 26 * m), n, d, (20, 17, 25), STEEL)
    d = W.unit(a * 0.7 + b * 0.6)
    for m in range(9):
        w.part = "crank"
        w.plate(c + n * 40 + d * (26 * m), n, d, (34, 34, 24), PAPER)
    for m in range(6):
        for k in range(8):
            g = math.tau * k / 8
            s, u = W.tangent_pair(n)
            o = s * math.cos(g) + u * math.sin(g)
            w.part = "crank"
            w.plate(c + n * (62 + 24 * m) + d * 208 + o * 25, o, n, (18, 10, 22), PAPER if m % 5 else STEEL)


def printer(w):
    """And where it comes out, on the left, so that nobody can copy it down wrong."""
    c = np.array([-640.0, -160.0, -520.0])
    n = W.unit([-0.62, 0.25, -0.75])
    s = W.unit(np.cross(UP, n))
    u = np.cross(n, s)
    for e in (-1, 1):                                                        # two rollers
        for i in range(-5, 6):
            for k in range(12):
                g = math.tau * k / 12
                o = u * math.cos(g) + n * math.sin(g)
                w.part = "roller"
                w.plate(c + s * 34 * i + u * (150 * e) + o * 48, o, s, (24, 13, 32), STEEL if abs(i) == 5 else W.BLUE)
    for m in range(30):                                                      # paper, with sums on it
        t = m / 29
        p = c + n * (62 + 46 * math.sin(math.pi * t * 2) * (t > 0.5)) + u * (200 - 610 * t)
        for i in range(-4, 5):
            q = p + s * 34 * i
            if fits(q, 455, 1165):
                w.part = "paper"
                w.plate(q, n, s, (18, 26, 31 if (m * 5 + i * 3) % 7 else 14), PAPER if m % 3 == 1 and abs(i) < 4 else W.BLUE)


def build(w):
    for i in range(COLUMNS):
        stack(w, i)
    handle(w)
    printer(w)
    frame(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "arm", "wheel", "crank", "handle", "paper", "roller", "frame")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 120, -1170], [0, 0, 0], 118),
    "handle": eye([500, 160, -1060], [560, -60, -300], 92),
    "stacks": eye([-240, 260, -420], [80, -40, 700], 104),
    "above": eye([120, 1110, -330], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Oneatatime", "membrane": "Nobodysneeze", "cytoplasm": ("Snowflake", "layers"), "sky": "Everythingtheyown"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
