"""Nobody has looked yet, so do not ask.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nobodyhaslooked"
SEED = 2831
NAME = "The Cat Is Perfectly Well and the Cat Is Not"
DESCRIPTION = "There is a cat in the box. There is also a very small bit of something in there that may go off in the next hour, or it may not, and it is exactly as likely as not, and if it does then there is a hammer, and there is a bottle. So has it? You would say it either has or it hasn't. But when things are as small as that they do not seem to make up their minds until somebody looks. And nobody has looked. So it has gone off, and it has not, and there is a cat sitting up washing one ear, and there is a cat lying down, and it is the same cat, and the lid is on. He only said it to show how silly it was. He did not have a cat. He had a dog called Burschie. The cat has been in there since 1935, and it would like you to know that it has been able to see out the entire time."
SUBJECT = "Schrodinger's cat, quantum superposition, Erwin Schrodinger, cat in a sealed box alive and dead, radioactive atom, Geiger counter, hammer and flask of poison, measurement problem"
ORIGIN = {
    "maker": "a man with a dog called Burschie",
    "today": "the lid is on, and it has been able to see out the entire time",
    "needs": "nobody to look",
}
WELL, NOT, BOX = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
FLOOR = -560.0


def cat_up(w, c, f, k, dom):
    """Sitting up, and washing one ear."""
    f = W.unit(f)
    s = np.cross(UP, f)
    h = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * k
    w.part = "cat"
    T.limb(w, [h(-26, 26), h(-20, 66), h(-4, 108), h(6, 134)], 38 * k, dom, 20 * k)
    head(w, h(16, 178), f, s, UP, k, dom)
    for e in (-1, 1):                                                        # haunches, and the paws together
        for q in W.fibonacci(16):
            w.part = "cat"
            w.plate(h(-14, 32, 36 * e) + q * 27 * k, q, W.tangent_pair(q)[0], (21 * k, 11, 21 * k), dom)
        w.plate(h(30, 8, 30 * e), UP, f, (22 * k, 14 * k, 38 * k), W.BLUE)
    T.limb(w, [h(20, 104, -16), h(30, 60, -14), h(34, 10, -12)], 10 * k, dom, 18 * k)
    T.limb(w, [h(22, 108, 26), h(56, 128, 44), h(46, 176, 50)], 10 * k, dom, 18 * k)
    T.limb(w, [h(-50, 14), h(-66, 12, 44), h(-30, 10, 88), h(24, 10, 88)], 11 * k, dom, 18 * k)


def head(w, o, f, s, u, k, dom, shut=False):
    w.part = "head"
    for q in W.fibonacci(46):
        d = f * q[0] + u * q[1] + s * q[2]
        w.plate(o + d * 42 * k, d, W.tangent_pair(d)[0], (21 * k, 11 * k, 21 * k), dom)
    for e in (-1, 1):
        w.plate(o + (f * 40 + s * 17 * e + u * 9) * k, f + s * 0.3 * e, u, (15 * k, 12 * k, (5 if shut else 19) * k), W.BLUE)
        for m in range(2):
            w.plate(o + (s * (25 + 3 * m) * e + u * (42 + 17 * m) - f * 4) * k, f, u + 0.2 * s * e, ((28 - 13 * m) * k, 11 * k, 17 * k), dom)
        for m in range(3):                                                   # whiskers
            v = W.unit(s * e + u * 0.22 * (m - 1) + f * 0.2)
            w.plate(o + f * 40 * k + v * 44 * k - u * 10 * k, u, v, (6 * k, 7, 38 * k), W.BLUE)
    w.plate(o + (f * 45 - u * 7) * k, f, u, (13 * k, 12 * k, 10 * k), W.BLUE)


def cat_down(w, c, f, k, dom):
    """Lying on its side. It is the same cat."""
    f = W.unit(f)
    s = np.cross(UP, f)
    h = lambda x, y, z=0.0: c + (s * x + UP * y + f * z) * k
    w.part = "cat"
    T.limb(w, [h(-74, 34), h(-30, 38), h(24, 38), h(62, 36)], 36 * k, dom, 21 * k)
    head(w, h(112, 40, 6), W.unit(f + s * 0.25), UP, -s, k, dom, True)
    for x, z in ((-66, 78), (-48, 84), (42, 84), (60, 78)):
        T.limb(w, [h(x, 26, 24), h(x + 5, 18, 52), h(x - 5, 12, z + 16)], 10 * k, dom if x in (-66, 42) else W.BLUE, 18 * k)
    T.limb(w, [h(-108, 26), h(-144, 14, 14), h(-160, 10, 56), h(-140, 10, 92)], 11 * k, dom, 18 * k)


def slats(w):
    """The box. The near side is off, or nobody would be able to tell you any of this."""
    H, D = 660.0, 560.0
    for i in range(17):
        x = -H + 2 * H * i / 16
        for m in range(21):
            y = FLOOR + 54 * m
            p = np.array([x, y, D])
            if i % 4 != 3 and fits(p, 480, 1160) and y < 540:
                w.part = "box"
                w.plate(p, Z, UP, (72, 7, 50), BOX if (i + m // 5) % 3 else W.BLUE)
        for m in range(19):
            z = D - 56 * m
            p = np.array([x, FLOOR - 16, z])
            if fits(p, 480, 1160) and z > -760:
                w.part = "box"
                w.plate(p, UP, Z, (72, 7, 52), BOX if (i + m // 6) % 2 else W.BLUE)
    for e in (-1, 1):                                                        # the lid, which has come up at one side
        for j in range(3):
            for m in range(24):
                a = 0.16
                p = np.array([(-640 + 56 * m), 640 + (56 * m) * a, 420 - 300 * j - (40 if e > 0 else -40)])
                if fits(p, 480, 1160):
                    w.part = "lid"
                    w.plate(p, UP - X * a, X + UP * a, (72, 7, 52), BOX if m % 6 else W.BLUE)


def works(w):
    """The very small bit of something, the hammer, and the bottle."""
    o = np.array([0.0, -640.0, -640.0])
    for k in range(16):                                                      # the bottle
        g = math.tau * k / 16
        d = np.array([math.cos(g), 0, math.sin(g)])
        for y, r in ((0, 62), (36, 66), (72, 60), (104, 40), (134, 22), (162, 22)):
            if r < 30 and k % 2:
                continue
            w.part = "bottle"
            w.plate(o + UP * y + d * r, d, UP, (math.tau * r / (16 if r > 30 else 8) * 0.92, 10, 33), NOT if y < 60 else W.BLUE)
    p = o + UP * 330 + X * 200                                               # and the hammer, which has or has not come down
    for up, dom in ((0.0, WELL), (-0.62, NOT)):
        d = np.array([-math.cos(up), math.sin(up), 0])
        q = p + Z * (26 if dom == NOT else -26)
        for m in range(7):
            w.part = "hammer"
            w.plate(q + d * 34 * m, Z, d, (15, 15, 31), W.BLUE if m % 3 else dom)
        n = np.array([d[1], -d[0], 0]) * (1 if up == 0 else 1)
        for m in range(-2, 3):
            w.part = "hammer"
            w.plate(q + d * 236 + np.array([-d[1], d[0], 0]) * 31 * m, d, np.array([-d[1], d[0], 0]), (46, 46, 28), dom)
    for q in W.fibonacci(20):
        w.part = "atom"
        w.plate(p + X * 120 + UP * 20 + q * 36, q, W.tangent_pair(q)[0], (24, 11, 24), WELL if q[0] < 0 else NOT)
    for r in range(2):
        a, b = W.tangent_pair(W.unit(np.array([0.5, 0.6 - 1.2 * r, -0.6])))
        for k in range(18):
            g = math.tau * k / 18
            w.part = "atom"
            w.plate(p + X * 120 + UP * 20 + (a * math.cos(g) + b * math.sin(g)) * 78, np.cross(a, b), b * math.cos(g) - a * math.sin(g), (9, 10, 24), W.BLUE)


def build(w):
    cat_up(w, np.array([-640.0, FLOOR, -330.0]), np.array([0.45, 0, -0.9]), 2.5, WELL)
    cat_down(w, np.array([590.0, FLOOR, -400.0]), np.array([-0.35, 0, -0.93]), 2.1, NOT)
    works(w)
    slats(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "head", "cat", "bottle", "hammer", "atom", "box", "lid")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1172], [0, -40, 0], 118),
    "well": eye([-330, -80, -1110], [-640, -240, -330], 88),
    "not": eye([330, -160, -1110], [600, -460, -400], 88),
    "above": eye([200, 900, -740], [0, -100, 0], 108),
}
PARTS = {"nucleus": "Goldfishbowl", "membrane": "Witches", "cytoplasm": ("Spark", "even"), "sky": "Blackboard"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
