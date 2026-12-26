"""Supercooled water: a bottle of water colder than ice that is still water, with one touch at the top, and the ice running down through it in ferns faster than you can look.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "whatisitwaitingfor"
SEED = 2665
NAME = "It Would Rather Be Ice but Nobody Has Started"
DESCRIPTION = "It is eight below in there and it is still water. It knows. It has been wanting to be ice for an hour, and it cannot think how you begin. There is not a scratch on the glass to begin on. There is not a speck. Nobody has knocked. If you put it down hard, if you so much as tap it, one bit of it goes, and then the bit next to that has got something to copy, and it is all down the bottle in ferns before you have got your hand away. It gets warmer when it does it. You would not think so."
ORIGIN = {
    "maker": "a clean bottle, and a cold night, and nobody knocking",
    "today": "about a third of a second after somebody did",
    "needs": "one bit to go first, so that the rest have something to copy",
}
ICE, WATERS, HAND = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def outline(y):
    """How wide the bottle is at a height."""
    if y < -800:
        return 640 - 60 * (1 - (y + 870) / 70)
    if y < 380:
        return 640
    t = min(1, (y - 380) / 330)
    return 640 - 450 * (0.5 - 0.5 * math.cos(math.pi * t))


def bottle(w):
    """The bottle: only the lines of it, because it is a very clean one."""
    for k in range(10):
        f = math.tau * k / 10 + 0.16
        o = np.array([math.cos(f), 0, math.sin(f)])
        w.part = "glass"
        w.rod([o * outline(y) + UP * y for y in np.linspace(-850, 1010, 30)], 15, 13, 60, W.BLUE, normal=o)
    for y in (-850, -480, 400, 690, 1010):
        r = outline(y)
        n = max(8, int(math.tau * r / 66))
        for i in range(n):
            f = math.tau * i / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "rings"
            w.plate(o * (r + 16) + UP * y, o, [-math.sin(f), 0, math.cos(f)], (32 if y in (690, 1010) else 20, 17, math.tau * r / n * 0.9), W.BLUE)


def ferns(w):
    """The ice, coming down from the one touch at the top, in ferns."""
    for k in range(9):
        f0 = math.tau * k / 9 + 0.40
        long = 25 + (k * 4) % 9
        spine = []
        for j in range(long):
            y = 870 - 56 * j
            f = f0 + 0.05 * math.sin(j * 0.9 + k)
            r = max(80, outline(y) - 78)
            spine.append((np.array([r * math.cos(f), y, r * math.sin(f)]), f))
        for j in range(long - 1):
            p, f = spine[j]
            q = spine[j + 1][0]
            o = np.array([math.cos(f), 0, math.sin(f)])
            if np.linalg.norm((p + q) / 2) < 440:
                continue
            down = W.unit(q - p)
            w.part = "spines"
            w.plate((p + q) / 2, o, down, (24, 20, np.linalg.norm(q - p) * 0.94), W.BLUE)
            if j < 3 or j % 2:
                continue
            reach = min(178, 0.27 * max(200, outline(p[1])) + 12) * min(1, (long - j) / 7)
            for s in (-1, 1):                                                # sixty degrees, always sixty degrees
                side = np.cross(o, down) * s
                way = W.unit(side * 0.866 + down * 0.5)
                n = max(1, int(reach / 40))
                for i in range(n):
                    c = p + way * (34 + 40 * i)
                    c = c - o * 0.0009 * (34 + 40 * i) ** 2
                    w.part = "fronds"
                    w.plate(c, o, way, (30 - 2.8 * i, 15, 39), ICE)
                    if i and i < n - 1:
                        for e in (-1, 1):
                            tip = W.unit(way * 0.5 + np.cross(o, way) * 0.866 * e)
                            w.plate(c + tip * 24, o, tip, (15, 12, 27), ICE)


def still(w):
    """What is still water, lower down, standing about in no order at all and not looking at one another."""
    for i in range(210):
        f = i * W.GOLDEN
        y = -830 + 700 * ((i * 0.7549) % 1)
        r = 590 * math.sqrt((i * 0.5698) % 1)
        p = np.array([r * math.cos(f), y, r * math.sin(f)])
        if np.linalg.norm(p) < 480:
            continue
        d = W.fibonacci(210)[(i * 89) % 210]
        w.part = "still water"
        w.plate(p, d, W.tangent_pair(d)[0], (40, 22, 40), WATERS)
        w.plate(p + W.tangent_pair(d)[0] * 34, d, W.tangent_pair(d)[0], (17, 15, 20), W.BLUE)


def finger(w):
    """The one who tapped it."""
    tip = np.array([90.0, 1030, -30])
    way = W.unit([0.80, 0.10, 0.10])
    for j in range(8):
        r = 40 + 3 * j + (9 if j in (3, 4) else 0)
        c = np.array([230.0, 1010, -40]) + way * 46 * j + UP * (-13 * j - 2.4 * j * j)
        for i in range(7):
            f = math.tau * i / 7
            a, b = W.tangent_pair(way)
            o = a * math.cos(f) + b * math.sin(f)
            if np.linalg.norm(c + o * r) < 1140:
                w.part = "finger"
                w.plate(c + o * r, o, way, (math.tau * r / 7 * 0.86, 17, 42), HAND)
    for k in range(3):                                                       # the rest of the hand, folded
        c0 = np.array([610.0, 800 - 84 * k, -40 - 30 * k])
        for j in range(4):
            c = c0 + np.array([-70.0 * j, -8 * j, -20 * j])
            w.part = "hand"
            w.plate(c, W.unit([-0.2, 0.3, -1]), [1, 0, 0], (70, 66, 62), HAND if j else W.BLUE)
    for i in range(12):
        f = math.tau * i / 12
        w.part = "tap"
        w.plate(np.array([150 * math.cos(f), 1035 + 14 * math.sin(3 * f), 150 * math.sin(f)]), [math.cos(f), 0.4, math.sin(f)], UP, (17, 12, 54), HAND)


def build(w):
    finger(w)
    ferns(w)
    bottle(w)
    still(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "finger", "hand", "tap", "spines", "fronds", "rings", "glass", "still water")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-300, 260, -1110], [0, 40, 0], 116),
    "tap": eye([-260, 1010, -760], [60, 760, 0], 100),
    "ferns": eye([760, 260, -760], [0, 180, 0], 102),
    "still": eye([330, -960, -560], [0, -330, 0], 106),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Constellation", "cytoplasm": ("Snowflake", "even"), "sky": "Beacon"}
FLORA = [
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Mass", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Penguin", "Mass", 4), ("Moth", "Space", 4), ("Firefly", "Charge", 3), ("Hare", "Time", 3))]
HIVES = []
