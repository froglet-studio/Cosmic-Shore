"""It is asleep, and somebody is going round with a hose.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thenightshift"
SEED = 2742
NAME = "Somebody Comes In at Night and Hoses It Down"
DESCRIPTION = "All day long you think, and it makes a mess. There is nowhere to put it, because there are no drains in there, and for a long time nobody could make out where it went. Then somebody looked at one that was asleep. When you go to sleep they all shrink a bit, and there are lanes between them that were not there before, and the water comes in down the outside of the pipes, in time with your heart, and goes through all the lanes and takes out the rubbish. That is what it is for. So when you cannot think straight, it is only that nobody has been round."
SUBJECT = "The brain being washed in sleep, spinal fluid flowing along the blood vessels and carrying away waste, the glymphatic system."
ORIGIN = {
    "maker": "everything that you thought about yesterday",
    "today": "ten past three in the morning",
    "needs": "you to stay asleep",
}
WATER, HEAD, RUBBISH = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def lump(w):
    """The one who is asleep: the folds of it, drawn in a bit, with lanes between them that were not there at teatime."""
    for i, q in enumerate(W.fibonacci(2100)):
        a, e = math.atan2(q[0], -q[2]), math.asin(q[1])
        fold = math.sin(5.0 * a + 2.2 * math.sin(3 * e) + 0.8 * math.sin(7 * e)) + 0.55 * math.sin(6.5 * e + 1.7 * math.sin(4 * a))
        lane = abs(fold) < 0.22 or abs(q[0]) < 0.045                         # and one down the middle
        if q[2] < -0.74 and abs(q[1]) < 0.56:
            continue
        r = np.array([790.0, 640.0, 860.0]) if not lane else np.array([705.0, 560.0, 775.0])
        p = q * r + np.array([0, 40.0, 40.0])
        if e < -0.95 or not fits(p, 450, 1120):
            continue
        n = W.unit(q / r)
        w.part = "lane" if lane else "fold"
        w.plate(p, n, W.tangent_pair(n)[0], (57, 9.5 if lane else 14, 57), WATER if lane else HEAD if fold > 0 else W.BLUE)


def pipes(w):
    """The pipes, and the water coming in down the outside of them, in time with your heart."""
    for k in range(9):
        f = math.tau * k / 9 + 0.35
        if math.sin(f) < -0.88:
            continue
        o = np.array([math.cos(f), 0, math.sin(f)])
        last = None
        for i in range(24):
            t = i / 23
            e = 1.30 - 2.2 * t
            g = f + 0.24 * math.sin(4.2 * t + k)
            q = np.array([math.cos(g) * math.cos(e), math.sin(e), math.sin(g) * math.cos(e)])
            p = q * np.array([880.0, 730.0, 950.0]) + np.array([0, 40.0, 40.0])
            if last is not None and fits(p, 560, 1125):
                d = W.unit(p - last)
                n = W.unit(q)
                s = np.cross(d, n)
                w.part = "pipe"
                w.plate((p + last) / 2, n, d, (30, 30, np.linalg.norm(p - last) * 0.9), RUBBISH if i % 6 == 0 else W.BLUE)
                if (i % 4) < 3:                                              # the water, in pulses
                    for z in (-1, 1):
                        w.part = "water"
                        w.plate((p + last) / 2 + s * 37 * z, W.unit(s * z + 0.3 * n), d, (32, 13, np.linalg.norm(p - last) * 0.86), WATER)
            last = p


def rubbish(w):
    """What was in there: crumpled bits of the day."""
    for i in range(66):
        q = W.fibonacci(66)[i]
        c = q * np.array([750.0, 600.0, 820.0]) + np.array([0, 40.0, 40.0])
        if q[2] < -0.70 and abs(q[1]) < 0.5 or not fits(c, 560, 1080):
            continue
        for k, o in enumerate(W.fibonacci(7)):
            w.part = "bit"
            w.plate(c + o * 17, W.unit(o + 0.7 * W.fibonacci(19)[(i + 3 * k) % 19]), W.tangent_pair(o)[1], (24, 11, 27), RUBBISH)


def hose(w):
    """Somebody going round with a hose, with boots on, and a cart."""
    c = np.array([-250.0, -770.0, -600.0])
    f = W.unit([0.9, 0.0, 0.25])
    s = np.cross(UP, f)
    T.limb(w, [c + UP * 116, c + UP * 262], 42, W.BLUE, 29)
    T.ball(w, c + UP * 326, 42, UP, lambda o: RUBBISH if o[1] > 0.1 else HEAD, 22, 11)
    for e in (-1, 1):
        T.limb(w, [c + UP * 112 + s * 23 * e, c + UP * 14 + s * 27 * e + f * 16 * e], 21, RUBBISH, 25)
        T.limb(w, [c + UP * 246 + s * 46 * e, c + UP * 186 + s * 52 * e + f * 54, c + UP * 214 + s * 18 * e + f * 122], 14, HEAD, 25)
    nozzle = c + UP * 220 + f * 150
    pts = [nozzle, c + UP * 120 + f * 60 - s * 90, c + UP * 16 - f * 80 - s * 60, c + UP * 6 - f * 230 + s * 20, c + UP * 8 - f * 380 + s * 60]
    p = W.resample(pts, 27)
    for a, b in zip(p, p[1:]):
        if fits((a + b) / 2, far=1140):
            w.part = "hose"
            w.plate((a + b) / 2, W.tangent_pair(W.unit(b - a))[0], W.unit(b - a), (17, 17, 25), WATER)
    for k in range(-2, 3):                                                   # what comes out of it
        for i in range(13):
            t = i / 12
            g = nozzle + f * (30 + 430 * t) + UP * (330 * t - 170 * t * t + 34 * k * t) + s * (-22 * k * t)
            if fits(g, 440, 1130):
                w.part = "jet"
                w.plate(g, s, W.unit(f * 430 + UP * (330 - 340 * t + 34 * k)), (12, 12, 31), WATER)
    d = c - f * 210 - s * 60                                                 # the cart
    for i in range(5):
        for j in range(4):
            for h in range(3):
                if h and 0 < i < 4 and 0 < j < 3:
                    continue
                g = d - f * 40 * i + s * 40 * (j - 1.5) + UP * (52 + 38 * h)
                if fits(g, far=1140):
                    w.part = "cart"
                    w.plate(g, UP if not h else f if i in (0, 4) else s, f if not h or i not in (0, 4) else UP, (37, 13, 37), W.BLUE if h % 2 else HEAD)
    for i in range(-9, 11):                                                  # the pavement
        for j in range(-3, 4):
            g = np.array([-100.0 + 60 * i, -786 - 0.00035 * (60 * i) ** 2, -580.0 + 60 * j])
            if fits(g, 440, 1135):
                w.part = "street"
                w.plate(g, UP, [0, 0, 1], (55, 14, 55), W.BLUE if (i + j) % 3 else WATER)


def moon(w):
    c = np.array([620.0, 720.0, -330.0])
    for q in W.fibonacci(150):
        if (q - np.array([0.62, 0.25, -0.35])) @ W.unit([0.7, 0.3, -0.5]) < 0.05 and fits(c + q * 112, far=1150):
            w.part = "moon"
            w.plate(c + q * 112, q, W.tangent_pair(q)[0], (30, 13, 30), RUBBISH)


def build(w):
    hose(w)
    moon(w)
    pipes(w)
    rubbish(w)
    lump(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hose", "jet", "cart", "moon", "pipe", "water", "bit", "street", "fold", "lane")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([80, 160, -1140], [0, 0, 0], 112),
    "above": eye([240, 960, -520], [0, 200, 60], 104),
    "hose": eye([-60, -560, -1100], [-160, -640, -600], 92),
    "side": eye([1020, 260, -420], [200, 60, 60], 104),
}
PARTS = {"nucleus": "Sloth", "membrane": "Steam", "cytoplasm": ("Bloodstream", "streams"), "sky": "Sincethursday"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
