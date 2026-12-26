"""Two things that are the same in every way but one, and if they touch there is nothing left of them.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theotherone"
SEED = 2715
NAME = "It Is Exactly Like You and You Must Never Shake Hands"
DESCRIPTION = "It looks the same and weighs the same. It is only the other way about. The first time that anybody made any they made nine, and they were gone before anybody could look. Now they are kept in a bottle with no sides, held up in the middle of nothing by magnets, because if one of them so much as leans on a wall there is a small flash, and a little less wall, and none of it. There should have been as many of them as there are of us. Somewhere right at the beginning somebody miscounted, by one in a thousand million, and that is everything there is."
SUBJECT = "Antimatter, an atom and an anti-atom held in a magnetic bottle, annihilating when they touch."
ORIGIN = {
    "maker": "the same thing that made you, and at the same moment",
    "today": "in a bottle with no sides",
    "needs": "never to touch anything",
}
US, THEM, FLASH = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def body(w, s, dom):
    """Somebody, holding out a hand. The other one is this one the other way about."""
    m = lambda x, y, z: np.array([s * x, y, z])
    line = lambda a, b, r, r2=None: T.limb(w, [m(*a), m(*b)], r, lambda k, n: W.BLUE if k == n - 1 and r < 40 else dom, 33, (lambda t: 1 + (r2 / r - 1) * t) if r2 else None)
    w.part = "somebody"
    line((770, 250, -200), (800, -60, -170), 104, 78)                        # back
    line((800, -60, -170), (800, -170, -170), 80, 92)
    line((760, -190, -230), (640, -430, -330), 52, 40)                       # legs, one a step in front
    line((640, -430, -330), (650, -700, -260), 38, 28)
    line((820, -190, -110), (850, -440, -60), 52, 40)
    line((850, -440, -60), (900, -660, 40), 38, 28)
    line((690, 270, -270), (450, 190, -430), 38, 32)                         # the arm that is held out
    line((450, 190, -430), (190, 250, -540), 31, 22)
    line((840, 260, -130), (930, 60, -40), 38, 32)
    line((930, 60, -40), (900, -130, -130), 31, 22)
    for c, r in ((m(742, 452, -210), 96),):
        T.ball(w, c, r, UP, lambda o: dom, 32, 12, None, 1.15)
    f = W.unit(m(-0.75, 0, -0.45))
    x = np.cross(UP, f)
    for e in (-1, 1):                                                        # eyes, on the other one
        w.part = "eyes"
        w.plate(m(742, 468, -210) + f * 103 + x * 31 * e, f, UP, (19, 12, 28), W.BLUE)
    for i in range(4):                                                       # and fingers, and a gap, and that is all that there is between them
        w.part = "fingers"
        w.plate(m(142, 226 + 17.0 * i, -556), [0, 0, -1], m(-1, 0.10 * (i - 1.5), -0.1), (12, 13, 66 - 7 * abs(i - 1.6)), dom)
    w.plate(m(176, 290, -556), [0, 0, -1], m(-0.5, 0.86, 0), (13, 13, 40), dom)


def bottle(w):
    """A bottle with no sides: rings, each pushing, so that the middle of nothing is the easiest place to be."""
    for k in range(-5, 6):
        if abs(k) < 1:
            continue
        y = 690 + 26.0 * k
        r = 150 + 1.9 * k * k
        for i in range(26):
            f = math.tau * i / 26
            o = np.array([math.cos(f), 0, math.sin(f)])
            if o[2] < -0.80 and abs(k) < 3:
                continue
            w.part = "ring"
            w.plate(np.array([0, y, 40]) + o * r, o, UP, (math.tau * r / 26 - 5, 15, 18), W.BLUE if i % 4 == 0 else US if k > 0 else THEM)
    for i in range(9):                                                       # nine
        f = math.tau * i / 9
        c = np.array([88 * math.cos(f), 690 + 16 * math.sin(3 * f), 40 + 88 * math.sin(f)])
        for q in W.fibonacci(12):
            w.part = "nine"
            w.plate(c + q * 15, q, W.tangent_pair(q)[0], (12, 8, 12), FLASH)


def tunnel(w):
    """The ring that they are made in, going round and round to slow them down."""
    n = 56
    for i in range(n):
        f = math.tau * i / n
        o = np.array([math.cos(f), 0.0, math.sin(f)])
        t = np.array([-o[2], 0.0, o[0]])
        c = o * 960 + UP * (-560 + 60 * o[2])
        if not fits(c, far=1090) and np.linalg.norm(c) >= 1090:
            c = c * 1075 / np.linalg.norm(c)
        dom = US if i % 8 < 4 else THEM
        for e in range(8):
            g = math.tau * (e + 0.5) / 8
            q = o * math.cos(g) + UP * math.sin(g)
            if e == 5:
                continue
            w.part = "tunnel"
            w.plate(c + q * 62, q, t, (45, 11, 92), W.BLUE if i % 4 == 0 else dom)
        for s in (-1, 1):
            w.part = "going round"
            w.plate(c + o * 16 * s, UP, t, (11, 11, 66), FLASH)


def flash(w):
    """One of them leaned on a wall."""
    c = np.array([0.0, -640.0, -330.0])
    for i, q in enumerate(W.fibonacci(130)):
        far = 70 + 150 * ((0.7549 * i) % 1) ** 0.6
        for k in range(3):
            p = c + q * (far + 48 * k)
            if fits(p):
                w.part = "flash"
                w.plate(p, W.tangent_pair(q)[0], q, (23 - 5 * k, 23 - 5 * k, 41), FLASH if k else W.BLUE)


def mirror(w):
    """The line down the middle of everything, with one more on this side of it than on that one."""
    for i in range(-10, 11):
        for j in range(-6, 14):
            p = np.array([0.0, 74.0 * i, 74.0 * j])
            r = np.linalg.norm(p)
            if 480 < r < 1110 and np.linalg.norm(p - [0, 690, 40]) > 300 and np.linalg.norm(p - [0, -640, -330]) > 300:
                w.part = "line"
                for a, b in ((0, 1), (1, 0)):
                    w.plate(p + [0, 37 * a, 37 * b], [1, 0, 0], [0, b, a], (9, 9, 62), W.BLUE)
    for i in range(150):
        d = W.fibonacci(150)[i]
        if d[2] < -0.1 or abs(d[0]) < 0.10:
            continue
        p = d * (700 + 330 * ((0.7549 * i) % 1))
        p[0] = abs(p[0])
        for s in (-1, 1):
            c = p * [s, 1, 1]
            if fits(c, 500, 1100):
                for q in W.fibonacci(8):
                    w.part = "pair"
                    w.plate(c + q * 20, q, W.tangent_pair(q)[0], (20, 8, 20), US if s > 0 else THEM)


def build(w):
    body(w, 1, US)
    body(w, -1, THEM)
    bottle(w)
    flash(w)
    tunnel(w)
    mirror(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "fingers", "eyes", "somebody", "nine", "ring", "flash", "going round", "tunnel", "pair", "line")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 170, -1130], [0, 0, 0], 108),
    "hands": eye([-60, 470, -900], [0, 250, -540], 92),
    "bottle": eye([90, 860, -560], [0, 660, 40], 90),
    "tunnel": eye([-560, -330, -640], [560, -560, 330], 106),
}
PARTS = {"nucleus": "Molecule", "membrane": "Webs", "cytoplasm": ("Star", "layers"), "sky": "Parting"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 4), ("Moth", "Space", 4), ("Hare", "Time", 3), ("Tardigrade", "Mass", 3))]
HIVES = []
