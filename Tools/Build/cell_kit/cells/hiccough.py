"""It only comes when you are laughing, or have had soup, and it is a very old message from a tadpole.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hiccough"
SEED = 2740
NAME = "It Is a Message From a Tadpole"
DESCRIPTION = "A tadpole has lungs and it has gills. When it wants to use the gills it pulls in a mouthful, and slams a small door shut, so that the water does not go down the wrong way. You have got the door, and you have got the order, and you have not got the gills. So now and then, when you have had soup, the sheet under your lungs gives a great tug all by itself, and the door goes bang. Nobody knows how to make it stop. You could try being frightened. There was a man in Iowa who did it for sixty-eight years."
SUBJECT = "A hiccup, the diaphragm jerking and the glottis slamming shut, a reflex left over from the gills of a tadpole."
ORIGIN = {
    "maker": "a tadpole, a very long time ago",
    "today": "laughing, with soup",
    "needs": "a glass of water, from the wrong side",
}
TADPOLE, LUNG, BANG = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def sheet(w):
    """The sheet under the lungs, in the middle of a tug: it should be a dome, and it has just gone flat and is still ringing."""
    for m in range(15):
        r = 40 + 66.0 * m
        n = max(6, int(math.tau * r / 72))
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            y = -560 + 40 * math.cos(0.021 * r) - 0.00012 * r * r
            p = np.array([r * math.cos(f), y, r * math.sin(f)])
            if fits(p, 470, 1130) and p[2] > -250 - 0.25 * abs(p[0]):
                rib = int(f / math.tau * 26) % 2
                w.part = "sheet"
                w.plate(p, W.unit(UP + 0.8 * math.sin(0.021 * r) * np.array([math.cos(f), 0, math.sin(f)])), [math.cos(f), 0, math.sin(f)], (math.tau * r / n - 6, 9.5, 60), W.BLUE if m < 5 else BANG if rib else LUNG)


def lungs(w):
    """The two lungs, like two trees upside down, one each side."""
    rng = np.random.default_rng(2740)

    def branch(a, d, long, r, depth, s):
        b = a + d * long
        k = max(1, int(long / 40))
        for i in range(k):
            p = a + (b - a) * (i + 0.5) / k
            if fits(p, 455, 1120):
                n1, n2 = W.tangent_pair(d)
                for e in range(4 if r > 14 else 1):
                    o = (n1 * math.cos(math.tau * e / 4) + n2 * math.sin(math.tau * e / 4)) if r > 14 else n1 * 0
                    w.part = "pipe"
                    w.plate(p + o * r * 0.7, n1 if r <= 14 else o, d, (r * 1.25, r * 0.48 if r > 14 else r * 1.25, long / k - 4), LUNG if depth % 2 else W.BLUE)
        if depth == 0:
            for q in W.fibonacci(18):
                if fits(b + q * 40, 455, 1130):
                    w.part = "sac"
                    w.plate(b + q * 40, q, W.tangent_pair(q)[0], (26, 5.5, 26), LUNG)
            return
        for e in (-1, 1):
            turn = W.unit(np.cross(d, W.unit(rng.normal(size=3))))
            branch(b, W.unit(d + turn * e * 0.62 + np.array([0.16 * s, -0.10, 0])), long * 0.86, r * 0.70, depth - 1, s)
    for s in (-1, 1):
        branch(np.array([75.0 * s, 700.0, 60.0]), W.unit([0.90 * s, -0.40, 0.12]), 215, 46, 5, s)


def door(w):
    """The small door at the top, which has just gone bang."""
    c = np.array([0.0, 640.0, -330.0])
    for s in (-1, 1):
        for i in range(5):
            for k in range(7):
                p = c + np.array([s * (24 + 40 * i), -120 + 44 * k, -14.0 * i * 0.4])
                if fits(p):
                    edge = i == 4 or k in (0, 6)
                    w.part = "door"
                    w.plate(p, [0.1 * s, 0, -1], UP, (37, 26 if edge else 13, 41), BANG if edge or i == 0 else W.BLUE)
    for i in range(16):                                                      # BANG
        f = math.tau * i / 16
        o = np.array([math.cos(f), math.sin(f), 0])
        for k in range(3 if i % 2 else 2):
            p = c + UP * 12 + np.array([o[0] * 1.1, o[1], 0]) * (268 + 46 * k) - np.array([0, 0, 40.0])
            if fits(p, 440, 1140):
                w.part = "bang"
                w.plate(p, [0, 0, -1], o, (30 - 7 * k, 14, 42), BANG)


def tadpole(w):
    """Him, below, with his mouth full, slamming the door at the right time."""
    c = np.array([-60.0, -640.0, -620.0])
    f = W.unit([0.93, 0.05, -0.30])
    s = np.cross(UP, f)
    for q in W.fibonacci(150):
        p = c + f * q[2] * 158 + UP * q[1] * 104 + s * q[0] * 112
        if fits(p, 440, 1140):
            w.part = "tadpole"
            w.plate(p, W.unit(f * q[2] / 158 + UP * q[1] / 104 + s * q[0] / 112), f, (32, 29, 36), TADPOLE if q[1] > -0.4 else W.BLUE)
    for i in range(17):
        t = i / 16
        p = c - f * (165 + 27 * i) + s * 64 * math.sin(5 * t) * t + UP * 10 * i * 0.6
        h = 40 + 74 * math.sin(math.pi * min(1, 0.15 + t)) ** 1
        for e in (-1, 0, 1):
            if fits(p + UP * h * 0.55 * e, 440, 1140):
                w.part = "tail"
                w.plate(p + UP * h * 0.55 * e, W.unit(s + f * 0.4 * math.cos(5 * t)), f, (h * 0.5, 30 if e == 0 else 9, 25), TADPOLE if e == 0 else W.BLUE)
    for e in (-1, 1):
        T.ball(w, c + f * 102 + UP * 66 + s * 74 * e, 27, UP, lambda o: BANG if abs(o @ f) < 0.6 else W.BLUE, 17, 10)
        for k in range(4):                                                   # gills
            for i in range(4):
                w.part = "gill"
                w.plate(c + s * (118 + 20 * i) * e - f * (4 + 27 * k + 8 * i) + UP * (20 - 9 * i), UP, W.unit(s * e - f * 0.4), (11, 11, 19), BANG)
    for i in range(3):
        w.part = "gill"
        w.plate(c + f * 162 + s * 24 * (i - 1) - UP * 14, f, s, (13, 12, 22), BANG)


def soup(w):
    """The soup."""
    c = np.array([620.0, -480.0, -560.0])
    for m in range(5):
        r = 78 + 22 * m
        n = int(math.tau * r / 38)
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            p = c + o * r + UP * (28 * m)
            if fits(p, 440, 1140):
                w.part = "bowl"
                w.plate(p, W.unit(o - UP * 0.8), W.unit(UP + 0.8 * o), (math.tau * r / n - 4, 12, 33), W.BLUE if m != 3 else TADPOLE)
    for m in range(4):
        r = 18 + 34 * m
        n = max(5, int(math.tau * r / 36))
        for i in range(n):
            f = math.tau * i / n
            w.part = "bowl"
            w.plate(c + np.array([r * math.cos(f), 84, r * math.sin(f)]), UP, [math.cos(f), 0, math.sin(f)], (math.tau * r / n - 4, 11, 30), TADPOLE)
    for i in range(8):
        w.part = "spoon"
        w.plate(c + np.array([60.0 + 21 * i, 108 + 27 * i, -30.0]), [0, 0, -1], W.unit([21, 27, 0]), (14 if i else 34, 11, 31), W.BLUE)


def build(w):
    tadpole(w)
    soup(w)
    door(w)
    lungs(w)
    sheet(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "gill", "tadpole", "tail", "bowl", "spoon", "door", "bang", "pipe", "sac", "sheet")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1140], [0, 0, 0], 112),
    "door": eye([-200, 700, -1000], [0, 640, -300], 96),
    "tadpole": eye([120, -420, -1090], [-160, -620, -600], 96),
    "lung": eye([-900, 330, -560], [-460, 300, 120], 104),
}
PARTS = {"nucleus": "Blessyou", "membrane": "Keys", "cytoplasm": ("Tadpole", "streams"), "sky": "Croakers"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
