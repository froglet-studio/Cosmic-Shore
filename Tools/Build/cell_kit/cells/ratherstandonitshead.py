"""It was the right way up when he let go of it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ratherstandonitshead"
SEED = 2829
NAME = "It Would Rather Stand on Its Head"
DESCRIPTION = "It is a little fat top with a stalk, like a mushroom, and you spin it by the stalk. It goes round very well. And then it starts to lean. You think that it is going to fall over, because that is what they do. It leans and it leans, and the stalk is scraping on the table, and there is a sort of a hop. And it is standing on its stalk. It is upside down, with the heavy end in the air, still spinning, and looking very pleased. That is the wrong way for anything to go. It has gone uphill. It has had to slow down to pay for it. And there is something worse, if you look. It has begun to go round the other way, if you ask the top, but not if you ask the table. There is a picture of two of the cleverest men in the world, bent right down with their hands on their knees, at the opening of a new building, looking at one on the floor."
SUBJECT = "The tippe top, a spinning top that turns itself upside down onto its stem, sliding friction, angular momentum, Niels Bohr and Wolfgang Pauli photograph, inversion of a spinning top"
ORIGIN = {
    "maker": "somebody who let go of it the right way up",
    "today": "the two cleverest men in the world have got their hands on their knees",
    "needs": "a smooth floor, and to be allowed to finish",
}
TOP, STALK, MEN = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
FLOOR = -400.0


def top(w, c, axis, k, spin):
    """A tippe top. Most of a ball, with a stalk in it; axis is the way the stalk points, and c is the middle of the ball."""
    a = W.unit(axis)
    x, y = W.tangent_pair(a)
    for q in W.fibonacci(int(230 * min(1.3, k * k * 0.8 + 0.2))):
        h = q @ np.array([0, 1.0, 0])
        if h > 0.62:                                                         # sliced off flat, with a dish in it
            continue
        d = x * q[0] + a * q[1] + y * q[2]
        band = int((h + 1) * 5.2)
        p = c + d * 100 * k
        if fits(p, 455, 1168):
            w.part = "top"
            w.plate(p, d, np.cross(a, d), (18.5 * k, 12, 18.5 * k), W.BLUE if int(math.atan2(q[2], q[0]) / math.tau * 12 + 12) % 3 == 0 and q[1] > -0.9 else TOP)
    for r, n in ((66, 15), (36, 9)):
        for i in range(n):
            g = math.tau * i / n
            o = x * math.cos(g) + y * math.sin(g)
            w.part = "top"
            w.plate(c + (o * r + a * (54 if r > 40 else 46)) * k, a, o, (math.tau * r * k / n * 0.92, 11, 28 * k), TOP if (i + spin) % 3 else W.BLUE)
    for m in range(5):
        for i in range(6):
            g = math.tau * (i + 0.5 * (m % 2)) / 6
            o = x * math.cos(g) + y * math.sin(g)
            w.part = "stalk"
            w.plate(c + (o * (23 + (9 if m == 4 else 0)) + a * (70 + 25 * m)) * k, o, a, (24 * k, 13, 24 * k), STALK)
    for i in range(20):                                                      # and the way it is going round
        g = math.tau * i / 20
        if i % 5 == 4:
            continue
        o = np.array([math.cos(g), 0, math.sin(g)])
        p = c + o * 138 * k + UP * 34 * k
        if fits(p, 455, 1165):
            w.part = "spin"
            w.plate(p, o, np.cross(UP, o), (12, 9, 34 * k), W.BLUE)


def looker(w, c, f, k, hair):
    """One of the two men, bent right down with his hands on his knees."""
    f = W.unit(f)
    s = np.cross(UP, f)
    h = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * k
    w.part = "man"
    T.limb(w, [h(-34, 98), h(-12, 126), h(26, 143), h(62, 146)], 29 * k, MEN, 21 * k)
    head = h(104, 143)
    look = W.unit(f * 0.75 - UP * 0.65)
    for q in W.fibonacci(30):
        w.part = "head"
        w.plate(head + q * 32 * k, q, W.tangent_pair(q)[0], (19 * k, 11, 19 * k), W.BLUE if q @ look > 0.1 else hair)
    for e in (-1, 1):
        w.part = "man"
        T.limb(w, [h(-36, 92, 19 * e), h(-6, 50, 25 * e), h(-22, 6, 25 * e)], 14 * k, W.BLUE, 19 * k)
        T.limb(w, [h(56, 128, 36 * e), h(34, 92, 47 * e), h(6, 60, 34 * e)], 10 * k, MEN, 18 * k)
        w.plate(h(-4, 4, 25 * e), UP, f, (24 * k, 14, 46 * k), MEN)


def build(w):
    n = 5                                                                    # five goes at the same top, one after another
    for i in range(n):
        g = math.radians(-146 + 112 * i / (n - 1))                           # from the left, round the front, to the right
        o = np.array([math.cos(g), 0, math.sin(g)])
        k = 1.2
        tip = math.pi * (i / (n - 1)) ** 0.9                                 # how far over it has got
        a = UP * math.cos(tip) + W.unit(np.cross(UP, o)) * math.sin(tip)
        low = 100 if tip < 1.9 else max(100 * 1.0, 170 * -math.cos(tip) + 24 * math.sin(tip))
        c = o * 800 + UP * (FLOOR + 12 + low * k)
        top(w, c, a, k, i)
    looker(w, np.array([-960.0, FLOOR + 10, -120.0]), np.array([0.9, 0, -0.45]), 2.3, MEN)
    looker(w, np.array([960.0, FLOOR + 10, -120.0]), np.array([-0.9, 0, -0.45]), 2.3, STALK)
    for r, n, dom in ((560, 58, W.BLUE), (800, 84, MEN), (990, 104, W.BLUE), (1050, 110, MEN)):   # the floor of the new building, which has rings let into it
        for i in range(n):
            g = math.tau * i / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = o * r + UP * (FLOOR - 4)
            if fits(p, 470, 1165):
                w.part = "floor"
                w.plate(p, UP, np.cross(UP, o), (34, 9, math.tau * r / n * 0.92), dom)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "head", "man", "stalk", "top", "spin", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1172], [0, -130, 0], 118),
    "tops": eye([-260, -60, -1130], [60, -420, -640], 96),
    "men": eye([-360, -40, -1110], [-760, -200, 100], 84),
    "side": eye([-1080, 200, -260], [0, -160, 0], 108),
}
PARTS = {"nucleus": "Trebuchet", "membrane": "Twisters", "cytoplasm": ("Note", "rings"), "sky": "Beacon"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
