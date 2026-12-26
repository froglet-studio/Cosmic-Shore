"""It is four miles of ice with a lake under it, and nobody has been in for longer than there have been people.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "undertheice"
SEED = 2718
NAME = "There Is a Lake Down There and Nobody Has Ever Been In"
DESCRIPTION = "On the top it is the coldest place in the world, and there is a hut and a flag. Under the hut there is a hole as wide as a dinner plate, going down and down, past the snow that fell on the pharaohs and the snow that fell on nobody. Two miles and a bit. And at the bottom it is wet. It is as big as a county and as dark as a cupboard, and the ice has been the lid of it for millions of years. They stopped the drill just short and stood round it, and somebody said, well."
ORIGIN = {
    "maker": "snow, on top of snow, on top of snow",
    "today": "stopped, just short",
    "needs": "somebody to say well",
}
ICE, DEEP, PEOPLE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
LID = -360.0


def under(x, z):
    """The lid of the lake, melted into scoops from below."""
    return LID + 26 * math.sin(0.011 * x + 1) * math.cos(0.012 * z)


def ice(w):
    """Four miles of it, cut open at the front: a layer for every winter, closer and closer together the farther down you go."""
    ys = [470.0]
    gap = 78.0
    while ys[-1] > LID + 26:
        ys.append(ys[-1] - gap)
        gap = max(24, gap * 0.88)
    for a, y in enumerate(ys):
        r = 985 if abs(y) < 480 else 900
        n = int(math.tau * r / 72)
        for i in range(n):
            f = math.tau * (i + 0.5 * (a % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            if o[2] < -0.42:
                continue
            sag = 30 * math.sin(2 * f + 0.4) * (1 - (y - LID) / 900)
            p = o * r + UP * (y + sag)
            if not fits(p, far=1130):
                continue
            thick = (gap if False else (ys[a] - ys[a + 1] if a + 1 < len(ys) else 26))
            w.part = "winter"
            w.plate(p, -o, np.cross(UP, o), (thick * 0.72, 5, 66), W.BLUE if a % 6 == 5 else ICE)
            if a % 3 == 1 and i % 2:                                         # ledges, so that it is a solid thing
                q = o * (r - 74) + UP * (y + sag)
                w.part = "ledge"
                w.plate(q, UP, o, (62, 4.5, 96), ICE if a % 2 else W.BLUE)
    for i in range(150):                                                     # air, from before there was anybody
        f = math.pi * ((i * 0.7549) % 1)
        y = 430 - 760 * ((i * 0.5698) % 1)
        p = np.array([math.cos(f) * 860, y, math.sin(f) * 860])
        if fits(p, 520, 1100):
            q = W.fibonacci(150)[i]
            w.part = "bubble"
            w.plate(p, q, W.tangent_pair(q)[0], (17, 11, 17), W.BLUE)


def top(w):
    """The coldest place in the world, a hut, a flag, and wind."""
    for i in range(-15, 16):
        for j in range(-6, 17):
            x, z = 62.0 * i + 31 * (j % 2), 55.0 * j
            y = 545 + 11 * math.sin(0.016 * x + 0.02 * z)
            p = np.array([x, y, z])
            if fits(p, far=1125) and math.hypot(x - 20, z + 120) > 74:
                w.part = "snow"
                w.plate(p, W.unit([-0.10 * math.cos(0.016 * x + 0.02 * z), 1, 0]), [1, 0, 0], (50, 5, 56), W.BLUE if (i + 2 * j) % 5 else ICE)
    c = np.array([330.0, 610.0, 60.0])                                       # the hut
    for e in range(4):
        f = math.tau * e / 4
        o, t = np.array([math.cos(f), 0, math.sin(f)]), np.array([-math.sin(f), 0, math.cos(f)])
        for i in (-1, 0, 1):
            for k in range(3):
                if e == 3 and i == 0 and k < 2:
                    continue
                w.part = "hut"
                w.plate(c + o * 92 + t * 60 * i + UP * (38 * k), o, t, (34, 26, 56), PEOPLE if (k + i) % 2 else W.BLUE)
        w.part = "hut"
        for i in (-1, 0, 1):
            w.plate(c + o * 52 + t * 62 * i * 0.8 + UP * 134, W.unit(o * 0.6 + UP), t, (74, 20, 48), PEOPLE)
    for i in range(8):                                                       # the flag, on its pole
        w.part = "flag"
        w.plate(np.array([-240.0, 580 + 36.0 * i, 40]), [0, 0, -1], UP, (10, 10, 33), W.BLUE)
    for i in range(5):
        for k in range(3):
            w.part = "flag"
            w.plate(np.array([-214.0 + 33 * i, 832 - 30.0 * k, 40 + 12 * math.sin(1.4 * i)]), [0.3 * math.cos(1.4 * i), 0, -1], UP, (29, 9, 26), PEOPLE if k != 1 else W.BLUE)
    for s in (-1, 1):                                                        # and the tower over the hole
        for q in (-1, 1):
            a, b = np.array([20.0 + 92 * s, 566, -120 + 74 * q]), np.array([20.0 + 14 * s, 950, -120 + 12 * q])
            d = W.unit(b - a)
            for i in range(9):
                w.part = "tower"
                w.plate(a + (b - a) * (i + 0.5) / 9, [0, 0, -1], d, (30, 30, 39), PEOPLE)
    for k in range(5):
        t = (k + 0.7) / 5.4
        h = 92 - 78 * t
        for q in (-1, 1):
            w.part = "tower"
            w.plate(np.array([20.0, 566 + 384 * t, -120 + q * (74 - 62 * t)]), [0, 0, -1], [1, 0, 0], (11, 11, 2 * h - 20), W.BLUE)


def drill(w):
    """The hole, as wide as a dinner plate, with the drill hanging in it, stopped."""
    x, z = 20.0, -120.0
    way = lambda t: np.array([x, 545 + (LID + 74 - 545) * t, z - 370 * math.sin(0.5 * math.pi * t) ** 0.55])
    n = 46
    for i in range(n):
        a, b = way(i / n), way((i + 1) / n)
        d = W.unit(b - a)
        m = (a + b) / 2
        if fits(m, 440):
            u, v = W.tangent_pair(d)
            for e in range(8):
                g = math.tau * e / 8
                o = u * math.cos(g) + v * math.sin(g)
                if o[2] < -0.5 or not fits(m + o * 44, 440):
                    continue
                w.part = "hole"
                w.plate(m + o * 44, -o, d, (30, 6, np.linalg.norm(b - a) * 0.86), ICE if i % 5 else W.BLUE)
            w.part = "cable" if i < n - 8 else "drill"
            if i < n - 8:
                w.plate(m, u, d, (35, 35, np.linalg.norm(b - a) * 0.95), PEOPLE)
            else:
                g = 0.9 * i
                w.plate(m, u, d, (40, 40, np.linalg.norm(b - a) * 0.95), PEOPLE)
    tip = way(1.0)
    for i in range(12):
        f = math.tau * i / 12
        w.part = "drill"
        w.plate(tip + np.array([math.cos(f) * 26, 4, math.sin(f) * 26]), [math.cos(f), 0, math.sin(f)], W.unit([-math.sin(f), 0.5, math.cos(f)]), (17, 11, 17), PEOPLE)


def round_it(w):
    """They stood round it, and somebody said, well."""
    for i, (x, z) in enumerate(((150, -190), (-120, -210), (-150, -60), (20, -330), (180, -40), (-60, -320))):
        p = np.array([x, 552.0, z])
        look = W.unit(np.array([20.0, 0, -120]) - [x, 0, z])
        lean = W.unit(UP + 0.24 * look)
        w.part = "somebody"
        w.plate(p + lean * 34, look, lean, (32, 24, 56), PEOPLE)
        w.plate(p + lean * 82, look, lean, (44, 28, 40), PEOPLE)
        w.plate(p + lean * 118, look, lean, (27, 27, 27), W.BLUE)


def lake(w):
    """As big as a county, as dark as a cupboard, and somebody may or may not be in."""
    for i in range(-17, 18):
        for j in range(-15, 18):
            x, z = 58.0 * i + 29 * (j % 2), 51.0 * j
            p = np.array([x, under(x, z), z])
            if fits(p, 520, 1115) and math.hypot(x - 20, z + 490) > 60:
                e = 4
                n = W.unit([under(x - e, z) - under(x + e, z), 2 * e, under(x, z - e) - under(x, z + e)])
                w.part = "lid"
                w.plate(p, -n, [1, 0, 0], (46, 4.3, 53), ICE if (i * j) % 4 else W.BLUE)
    for i in range(-13, 14):
        for j in range(-13, 14):
            x, z = 72.0 * i, 72.0 * j
            y = -930 + 0.00020 * (x * x + z * z) + 60 * math.sin(0.008 * x) * math.sin(0.009 * z + 1)
            p = np.array([x, y, z])
            if fits(p, far=1130):
                w.part = "bed"
                w.plate(p, UP, [0, 0, 1], (64, 15, 64), DEEP if (i + j) % 4 else W.BLUE)
    for m in range(9):                                                       # slow water, going round once in a very long time
        r = 230 + 82.0 * m
        n = int(math.tau * r / 62)
        for i in range(n):
            f = math.tau * i / n
            y = -560 - 34 * (m % 4) + 24 * math.sin(3 * f + m)
            p = np.array([r * math.cos(f), y, r * math.sin(f)])
            if (i + 3 * m) % 7 < 4 and fits(p, 500, 1110):
                w.part = "water"
                w.plate(p, UP, [-math.sin(f), 0, math.cos(f)], (12, 9, 54), DEEP)
    for i in range(16):                                                      # or not
        p = np.array([-400 + 44 * (i % 4) * 5.2, -690 + 40 * math.sin(2 * i), -330 + 210 * (i // 4)])
        if fits(p, 520, 1090):
            for k in range(6):
                q = W.fibonacci(6)[k]
                w.part = "maybe"
                w.plate(p + q * 17, q, W.tangent_pair(q)[0], (17, 9, 17), W.BLUE if k % 2 else DEEP)


def build(w):
    drill(w)
    round_it(w)
    top(w)
    lake(w)
    ice(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "somebody", "drill", "cable", "hole", "tower", "flag", "hut", "maybe", "water", "winter", "ledge", "snow", "lid", "bed", "bubble")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([80, 30, -1120], [0, 0, 0], 112),
    "hut": eye([-260, 860, -640], [60, 580, -40], 100),
    "well": eye([330, -250, -1000], [0, -330, -400], 96),
    "lake": eye([-560, -560, -560], [200, -640, 260], 104),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Crazing", "cytoplasm": ("Snowflake", "layers"), "sky": "Aurora"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Copepod", "Time", 5), ("Isopod", "Mass", 3), ("Lantern", "Charge", 3), ("BigfinSquid", "Space", 2))]
HIVES = []
