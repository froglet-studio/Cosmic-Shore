"""You have been awake for sixteen hours, and somebody has sat down in the wrong chair.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "wrongchair"
SEED = 2749
NAME = "The Coffee Is Sitting in Somebody Else's Chair"
DESCRIPTION = "All day long there is a small thing being left over, every time that you think. It goes and sits down. There are chairs for it, and when enough of them are taken you begin to yawn. Then you have a cup of coffee. What is in the coffee is nearly the same shape. It is not the same, it does not do anything, but it fits in the chair, and it sits there with its newspaper, and the ones who ought to be sitting down have to stand about. They have not gone away. They are all still there when it gets up, and they sit down all at once."
SUBJECT = "Caffeine blocking the adenosine receptors of a brain cell so that it does not feel tired."
ORIGIN = {
    "maker": "a second cup, at ten past four",
    "today": "every chair is taken and nobody has asked them to leave",
    "needs": "about five hours",
}
CHAIR, TIRED, COFFEE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def frame_(f):
    o = np.array([math.cos(f), 0, math.sin(f)])
    return o, np.cross(UP, o)


def floor_(w):
    """The steps that the chairs stand on, going up all round like a circus."""
    for m, (r, y) in enumerate(ROWS):
        n = int(math.tau * r / 74)
        for i in range(n):
            o, s = frame_(math.tau * i / n)
            w.part = "step"
            w.plate(o * r + UP * (y - 12), UP, o, (math.tau * r / n - 5, 13, 128), CHAIR if (i + m) % 4 else W.BLUE)
            w.part = "riser"
            w.plate(o * (r - 74) + UP * (y - 58), o, UP, (math.tau * (r - 74) / n - 5, 11, 70), W.BLUE)


ROWS = ((330, -640), (480, -545), (630, -425), (780, -280), (920, -110))


def chair(w, p, o, s):
    f = -o
    w.part = "chair"
    w.plate(p + UP * 46, UP, f, (68, 13, 62), CHAIR)
    for a in (-1, 1):
        w.plate(p + UP * 88 - f * 36 + s * 25 * a, f, UP, (13, 13, 74), CHAIR)
        for b in (-1, 1):
            w.plate(p + UP * 20 + s * 27 * a + f * 24 * b, f, UP, (11, 11, 38), CHAIR)
    w.plate(p + UP * 122 - f * 37, f, s, (38, 14, 68), CHAIR)


def coffee(w, p, o, s, k):
    """He is not doing anything. He is reading the paper."""
    f = -o
    w.part = "coffee"
    T.limb(w, [p + UP * 66 + f * 2, p + UP * 118 - f * 4], 24, COFFEE, 25)
    w.part = "coffee"
    T.ball(w, p + UP * 158, 25, UP, lambda q: COFFEE, 17, 10)
    for a in (-1, 1):
        w.part = "coffee"
        w.plate(p + UP * 62 + f * 40 + s * 13 * a, UP, f, (17, 15, 40), COFFEE)
        w.plate(p + UP * 30 + f * 62 + s * 13 * a, f, UP, (16, 14, 50), COFFEE)
        w.part = "paper"
        w.plate(p + UP * 112 + f * 56 + s * 27 * a, W.unit(f - s * 0.45 * a), UP, (50, 7, 66), W.BLUE)


def tired(w, p, o, s, k):
    """And they are the ones who ought to be sitting there."""
    f = -o
    lean = s * 0.22 * math.sin(2.1 * k) + f * 0.10
    up = W.unit(UP + lean)
    for a in (-1, 1):
        w.part = "tired"
        w.plate(p + UP * 38 + s * 14 * a, f, UP, (17, 16, 72), TIRED)
    w.part = "tired"
    T.limb(w, [p + UP * 78, p + UP * 78 + up * 78], 25, TIRED, 25)
    h = p + UP * 78 + up * 122
    w.part = "tired"
    T.ball(w, h, 29, up, lambda q: TIRED, 18, 10)
    w.part = "yawn"
    w.plate(h + f * 33 - up * 8, f, up, (17, 9, 24), W.BLUE)
    for a in (-1, 1):
        w.part = "yawn"
        w.plate(h + f * 33 + up * 13 + s * 12 * a, f, s, (6, 8, 15), COFFEE)
    w.part = "arm"
    T.limb(w, [p + UP * 78 + up * 66 + s * 26, p + UP * 78 + up * 62 + s * 60 + f * 20, h + f * 46 + s * 18 - up * 12] if k % 3 else [p + UP * 78 + up * 66 + s * 26, p + UP * 150 + s * 64, h + up * 66 + s * 50], 9, TIRED, 22)
    w.part = "arm"
    T.limb(w, [p + UP * 78 + up * 66 - s * 26, p + UP * 96 - s * 48, p + UP * 58 - s * 44], 9, TIRED, 22)


def house(w):
    k = 0
    for m, (r, y) in enumerate(ROWS):
        n = int(math.tau * r / 128)
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n + 0.13
            if m == 4 and math.sin(f) < -0.45 or m == 3 and math.sin(f) < -0.86:
                continue
            o, s = frame_(f)
            k += 1
            if (k * 0.7549) % 1 < 0.60:
                p = o * (r + 6) + UP * (y - 4)
                chair(w, p, o, s)
                coffee(w, p, o, s, k)
            else:
                tired(w, o * (r - 8) + UP * (y - 4), o, s, k)


def cup(w):
    """The cup that did it, being poured out over the lot of them."""
    c = np.array([-120.0, 850.0, 330.0])
    ax = W.unit([0.62, 0.62, -0.42])
    a, b = W.tangent_pair(ax)
    for m in range(6):
        r = 128 + 13 * m
        for i in range(24):
            g = math.tau * i / 24
            o = a * math.cos(g) + b * math.sin(g)
            w.part = "cup"
            p = c + ax * (44 * m - 110) + o * r
            if fits(p, 470, 1165):
                w.plate(p, W.unit(o - 0.28 * ax), ax, (math.tau * r / 24 - 4, 13, 41), W.BLUE if m != 3 else TIRED)
    for i in range(20):
        t = i / 20
        lip = c + ax * 120 + np.array([150.0, -60, -80])
        p = lip + np.array([330 * t, -520 * t * t - 40 * t, -90 * t])
        for j in range(5):
            g = math.tau * j / 5 + 3 * t
            q = p + np.array([math.cos(g), 0, math.sin(g)]) * (40 - 17 * t)
            if fits(q, 470, 1150):
                w.part = "pour"
                w.plate(q, [math.cos(g), 0, math.sin(g)], W.unit([330, -1040 * t - 40, -90]), (36, 12, 34), COFFEE)


def build(w):
    house(w)
    cup(w)
    floor_(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "yawn", "paper", "coffee", "tired", "arm", "chair", "pour", "cup", "step", "riser")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 330, -1120], [0, -230, 0], 112),
    "seats": eye([-160, 90, -640], [240, -420, 420], 96),
    "yawn": eye([560, 60, -300], [-300, -430, 380], 90),
    "cup": eye([620, 480, -820], [0, 560, 200], 100),
}
PARTS = {"nucleus": "Armchair", "membrane": "Whosthere", "cytoplasm": ("Teatime", "layers"), "sky": "Itwasthisbig"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
