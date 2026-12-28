"""It is a pea on a stalk, and it is in charge, and it has never met any of the people it writes to.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thepea"
SEED = 2713
NAME = "It Is the Size of a Pea and It Runs the Whole House"
DESCRIPTION = "It hangs under the brain in a small bony saddle, on a stalk, like a cherry. It has two halves, and they do not come from the same place at all. The back one is a piece of brain that came down, and the front one is a piece of the roof of a mouth that went up. It sends letters. Grow a bit. That is enough. Make some milk. Hold on to the water, she has forgotten her bottle. It has never seen any of the people that it writes to, and it knows what they are doing because they write back."
SUBJECT = "The pituitary gland hanging on its stalk under the brain, giving out hormones."
ORIGIN = {
    "maker": "a piece of brain coming down, and a piece of the roof of a mouth going up",
    "today": "writing letters",
    "needs": "people to write back",
}
BRAIN, MOUTH, POST = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def halves(w):
    """The two halves of it, one in front and one behind, with the pea showing in the gap."""
    for i, d in enumerate(W.fibonacci(560)):
        if d[1] > 0.80 or d[2] < -0.80 or abs(d[1] + 0.05) < 0.10 and d[2] < 0:
            continue
        side = d[0] + 0.30 * d[2]
        if abs(side) < 0.10:
            continue
        r = 520 + 26 * math.sin(7 * d[0] + 2) * math.sin(6 * d[1]) * math.cos(7 * d[2])
        w.part = "back half" if side > 0 else "front half"
        t = W.tangent_pair(d)[0]
        if side > 0:                                                         # brain, which is all long threads coming down
            w.plate(d * r, d, W.unit(np.cross(np.cross(d, UP), d) + 0.001 * t), (22, 12, 64), BRAIN if i % 6 else W.BLUE)
        else:                                                                # mouth, which is all small round rooms
            w.plate(d * r, d, t, (45, 13, 45), MOUTH if i % 7 else W.BLUE)


def stalk(w):
    """The stalk it hangs by, with the threads in it."""
    for k in range(18):
        t = k / 17
        c = np.array([90 * math.sin(2.2 * t), 500 + 470 * t, 60 * t])
        r = 96 - 52 * math.sin(math.pi * min(1, t * 1.15)) + 160 * max(0, t - 0.62) ** 1.2
        n = 15
        for i in range(n):
            f = math.tau * i / n + 0.12 * k
            o = np.array([math.cos(f), 0, math.sin(f)])
            if fits(c + o * r, 455, 1130):
                w.part = "stalk"
                w.plate(c + o * r, o, W.unit([0.12 * -o[2], 1, 0.12 * o[0]]), (17, 13, 27), BRAIN if i % 5 else W.BLUE)


def folds(w):
    """The underside of the brain, close overhead."""
    for i in range(-19, 20):
        for j in range(-19, 20):
            x, z = 54.0 * i + 27 * (j % 2), 47.0 * j
            q = math.hypot(x, z)
            if q > 880 or q < 210:
                continue
            v = math.sin(0.012 * x + 1.9 * math.sin(0.008 * z)) + math.sin(0.013 * z + 1.7 * math.sin(0.009 * x + 1))
            y = 700 + 62 * abs(v) ** 0.7 * (1 if v > 0 else 0.7) - 0.00018 * q * q
            p = np.array([x, y, z])
            if fits(p, far=1125) and abs(v) > 0.13:
                w.part = "brain"
                w.plate(p, W.unit([-x * 0.0003, -1, -z * 0.0003]), [0, 0, 1], (47, 12, 40), BRAIN if v > 0 else W.BLUE)


def saddle(w):
    """The small bony saddle that it sits in."""
    for i in range(-15, 16):
        for j in range(-15, 16):
            x, z = 57.0 * i, 57.0 * j
            q = math.hypot(x, z)
            if q > 850:
                continue
            y = -640 + 0.00052 * x * x + 95 * math.exp(-((z - 470) / 130) ** 2) * math.exp(-(x / 330) ** 2) + 60 * math.exp(-((z + 470) / 120) ** 2) * math.exp(-(x / 330) ** 2)
            p = np.array([x, y, z])
            hole = math.sin(0.021 * x) * math.sin(0.019 * z + 1) > 0.72
            if fits(p, 470, 1125) and not hole:
                w.part = "saddle"
                w.plate(p, W.unit([-0.00104 * x, 1, 0]), [0, 0, 1], (50, 11, 50), W.BLUE if (i + j) % 2 else MOUTH)


def envelope(w, c, n, up, big):
    x = np.cross(up, n)
    w.part = "letter"
    w.plate(c, n, x, (big * 0.66, 13, big), POST)
    for s in (-1, 1):
        w.plate(c + n * 12 + up * big * 0.13 + x * s * big * 0.22, n, W.unit(x * s + up * 0.62), (7, 8, big * 0.50), W.BLUE)
    w.plate(c + n * 12 - up * big * 0.18, n, x, (5, 7, big * 0.5), W.BLUE)


def letters(w):
    """Out it all goes, down four pipes, and some of it coming back."""
    for q, (a, b) in enumerate(((-0.55, 1), (0.55, 1), (-2.45, 1), (2.45, 1), (3.1, -1))):
        for i in range(27):
            t = i / 26
            f = a - math.pi / 2 + 0.55 * math.sin(2.4 * t) * (1 if q % 2 else -1)
            r = 590 + 440 * t
            y = -60 - 330 * math.sin(1.7 * t) * b + 80 * (q % 3)
            c = np.array([r * math.cos(f), y, r * math.sin(f)])
            if not fits(c, 540, 1105):
                continue
            d = W.unit([math.cos(f), -0.35 * b, math.sin(f)])
            if i % 2 == 0:
                look = W.unit(np.array([0, 120, -1500.0]) - c)
                envelope(w, c, look, W.unit(UP - look * look[1]), 88)
            u, v = W.tangent_pair(d)
            if i % 2:
                for e in range(10):
                    g = math.tau * e / 10
                    o = u * math.cos(g) + v * math.sin(g)
                    if fits(c + o * 72, far=1140):
                        w.part = "pipe"
                        w.plate(c + o * 72, o, d, (39, 9, 30), MOUTH if e % 3 else W.BLUE)


def pigeonholes(w):
    """And where it sorts them."""
    for s in (-1, 1):
        for i in range(5):
            for j in range(5):
                f = math.pi / 2 + s * (0.42 + 0.20 * i)
                o = np.array([math.cos(f), 0, math.sin(f)])
                t = np.array([-o[2], 0, o[0]])
                c = o * 935 + UP * (-190 + 104.0 * j)
                w.part = "pigeonhole"
                for e in (-1, 1):
                    w.plate(c + UP * 50 * e, UP, t, (76, 9, 176), BRAIN if s < 0 else MOUTH)
                    w.plate(c + t * 88 * e, t, UP, (76, 9, 88), BRAIN if s < 0 else MOUTH)
                for k in range((i * 3 + j * 5 + (s > 0)) % 4):
                    w.part = "sorted"
                    w.plate(c - UP * (34 - 19 * k) - o * 6, UP, t, (62, 10, 96), POST)


def build(w):
    letters(w)
    halves(w)
    stalk(w)
    pigeonholes(w)
    folds(w)
    saddle(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "letter", "sorted", "pipe", "stalk", "front half", "back half", "pigeonhole", "brain", "saddle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 90, -1130], [0, 60, 0], 108),
    "stalk": eye([-560, 460, -560], [60, 620, 60], 100),
    "letters": eye([700, 60, -760], [380, -60, -200], 98),
    "sorting": eye([-330, 160, -40 + 640], [560, 0, 700], 104),
}
PARTS = {"nucleus": "Anatomy", "membrane": "Twentymattresses", "cytoplasm": ("Schoolroom", "layers"), "sky": "Bookpiles"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Mouse", "Mass", 4), ("Hummingbird", "Time", 3), ("Lantern", "Charge", 3))]
HIVES = []
