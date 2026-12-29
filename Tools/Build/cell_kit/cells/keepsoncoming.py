"""There are two things in the jar that can't stand each other, and she is pulling a rope out from between them.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "keepsoncoming"
SEED = 2779
NAME = "It Just Keeps On Coming"
DESCRIPTION = "It was the end of the last lesson, and she had saved it up. She poured one thing in the bottom of the jar, and then a different thing on the top of it, down a rod, so that they did not mix. Where they touch there is a skin. She picked up the middle of the skin with a pair of tweezers, and it came up in a tent, and then it was a rope. Every time that you pull some away there is a new bit of edge, and it makes itself again. She walked to the back of the room with it. She went out of the door. It isn't in the jar, there is only water and some stuff that smells of fish. It is stockings, and it is parachutes. The bell went, and nobody got up."
SUBJECT = "The nylon rope trick, polymer made where two liquids meet and pulled out of a beaker as a thread, polyamide."
ORIGIN = {
    "maker": "a teacher who had saved it for the last lesson",
    "today": "she is half way down the corridor",
    "needs": "the windows open",
}
OVER, UNDER, ROPE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def jar(w):
    """The jar, with a lip to it, and lines up the side, and the front of it open."""
    n = 58
    for m in range(19):
        y = -790 + 60 * m
        r = 730 + (34 * ((m - 16) / 2) ** 2 if m > 16 else 0)
        if m == 0:
            r = 700
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            if o[2] < -0.52 and 1 < m < 17:
                continue
            if m not in (0, 1, 17, 18) and (i + m) % 3 == 0:
                continue
            p = o * r + UP * y
            if fits(p, 460, 1165):
                mark = m % 3 == 0 and 40 <= i <= 45
                w.part = "jar"
                w.plate(p, o, UP, (math.tau * r / n - 4, 12, 56), ROPE if mark else W.BLUE)
    for m in range(12):
        r = 28 + 58 * m
        k = max(5, int(math.tau * r / 62))
        for i in range(k):
            f = math.tau * i / k
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "jar"
            w.plate(o * r - UP * 812, UP, o, (math.tau * r / k - 4, 12, 54), W.BLUE)


def liquids(w):
    """Two of them, that do not get on. The one underneath is in rings and the one on top is in beads."""
    for m in range(7):
        y = -720 + 82 * m
        for j in range(3):
            r = 660 - 74 * j
            n = int(math.tau * r / 78)
            for i in range(n):
                f = math.tau * (i + 0.5 * (m % 2)) / n
                o = np.array([math.cos(f), 0, math.sin(f)])
                if o[2] < -0.40 and j == 0:
                    continue
                p = o * r + UP * (y + 12 * math.sin(3 * f + m))
                if fits(p, 470, 1150) and (i + m + j) % 3 and (j == 0 or m < 3):
                    w.part = "under"
                    w.plate(p, UP + 0.3 * o * math.sin(3 * f), np.cross(UP, o), (22, 13, 66), UNDER if m % 3 else W.BLUE)
    rng = np.random.default_rng(66)
    put = []
    for _ in range(4000):
        f, y, r = rng.uniform(0, math.tau), rng.uniform(-90, 250), rng.uniform(500, 670)
        p = np.array([math.cos(f) * r, y, math.sin(f) * r])
        if p[2] < -330 or any(np.linalg.norm(p - q) < 96 for q in put):
            continue
        put.append(p)
        for q in W.fibonacci(12):
            w.part = "over"
            w.plate(p + q * 29, q, W.tangent_pair(q)[0], (24, 11, 24), OVER)


def skin(w):
    """The skin between them, coming up in the middle in a tent."""
    for m in range(13):
        t = m / 12
        r = 668 - 232 * t
        y = -168 + 150 * t ** 2.2
        n = int(math.tau * r / 42)
        for i in range(n):
            f = math.tau * i / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            fold = 16 * t * math.sin(18 * f)
            p = o * r + UP * (y + fold)
            if fits(p, 440, 1150):
                w.part = "skin"
                w.plate(p, W.unit(UP + 0.55 * t * o + 0.5 * t * math.cos(18 * f) * np.cross(UP, o)), o, (math.tau * r / n - 3, 9, 19), ROPE if i % 3 else W.BLUE)
    for i in range(30):                                                      # up the sides of the middle, in cords, to the one place
        f = math.tau * i / 30
        last = None
        for k in range(16):
            g = (-0.02 + 1.52 * k / 15)
            r = 452 + 6 * math.sin(4 * g)
            p = np.array([math.cos(f) * math.cos(g) * r, math.sin(g) * r + 18, math.sin(f) * math.cos(g) * r])
            if last is not None:
                w.part = "cord"
                w.plate((p + last) / 2, p, p - last, (17 - 9 * k / 15, 10, np.linalg.norm(p - last) + 1), ROPE)
            last = p


def rope(w):
    """The rope, wound on a rod, and her hands."""
    c = np.array([0.0, 850.0, -40.0])
    for k in range(22):
        y = 482 + 15 * k
        for s in range(3):
            g = math.tau * s / 3 + 0.55 * k
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "rope"
            w.plate(UP * y + o * 15 + np.array([0, 0, -40.0 * k / 22]), o, UP + 0.55 * np.cross(UP, o), (19, 13, 20), ROPE)
    for m in range(15):                                                      # what she has got so far
        x = -210 + 30 * m
        r = 62 + 20 * math.sin(math.pi * m / 14)
        for i in range(16):
            g = math.tau * i / 16
            o = np.array([0.0, math.cos(g), math.sin(g)])
            w.part = "rope"
            w.plate(c + np.array([x + 13 * i / 16, 0, 0]) + o * r, o, np.cross([1.0, 0, 0], o), (25, 15, math.tau * r / 16 - 1), ROPE if m % 5 else W.BLUE)
    for m in range(18):
        x = -510 + 60 * m
        if abs(x) < 232:
            continue
        for i in range(6):
            g = math.tau * i / 6
            o = np.array([0.0, math.cos(g), math.sin(g)])
            w.part = "rod"
            w.plate(c + np.array([x, 0, 0]) + o * 22, o, [1, 0, 0], (21, 11, 56), W.BLUE)
    for e in (-1, 1):                                                        # a hand at each end
        q = c + np.array([330.0 * e, 0, 0])
        for k in range(4):
            y = 32 * (k - 1.5)
            w.part = "hand"
            T.limb(w, [q + np.array([y, 26, 62]), q + np.array([y, 56, 8]), q + np.array([y, 30, -48]), q + np.array([y, -14, -44])], 15, OVER, 20)
        T.limb(w, [q + np.array([0, 16, 70]), q + np.array([60.0 * e, 0, 170]), q + np.array([110.0 * e, -30, 290])], 46, OVER, 32)
        T.limb(w, [q + np.array([84.0 * e, -14, 220]), q + np.array([140.0 * e, -50, 390])], 60, UNDER, 36)


def build(w):
    rope(w)
    skin(w)
    liquids(w)
    jar(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hand", "rope", "rod", "cord", "skin", "over", "under", "jar")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 260, -1165], [0, 0, 0], 114),
    "rope": eye([-240, 860, -900], [0, 700, 0], 92),
    "jar": eye([460, -160, -1060], [0, -240, 0], 104),
    "above": eye([200, 1120, -260], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Lovelyday", "membrane": "Bottles", "cytoplasm": ("Snowflake", "layers"), "sky": "Pantry"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
