"""One plate of the world going under another: a sea floor in long slabs coming in from the left and bending down past the core into the hot, the land on the right crumpled into folds by it, drops of melted rock coming up off the slab like beads through the thick of it to a row of volcanoes, the deep trench where the two meet, and a very small house on the edge with the washing out.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "quietsofar"
SEED = 2618
NAME = "It Has Been Very Quiet Lately"
DESCRIPTION = "Two very large things have met, and neither of them was looking. The wet one is the older and the heavier, so it goes underneath, and takes everything with it, mud, wrecks, whole mountains with the sea still on them. Nothing slides that far without a sound. It sticks. The top one bends, and goes on bending, like a ruler on the edge of a desk. It sticks for two hundred years and then it lets go, all in one go, on a Thursday. Follow it down past the middle, where it starts to sweat. The sweat is rock, and it wants to come up, and you can see where it does. Somebody has built a house on the edge and put the washing out. They say the soil is very good, and that it has been very quiet lately."
ORIGIN = {
    "maker": "a world that is still hot in the middle and has not finished settling",
    "today": "a hundred and ninety nine years since the last time",
    "needs": "a cold heavy floor, a light thick land, and nowhere for either to go",
}
SEA, LAND, MELT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
FRONT = -470.0                                                               # nothing solid nearer the main view than this


def slab(s):
    """The path of the plate that goes under, by distance along it: level under the sea, over the edge, and down round the core."""
    if s < 560:
        return np.array([-985.0 + s, 490.0 - 26 * math.sin(s / 560 * math.pi) - 40 * (s / 560) ** 3])
    a = (s - 560) / 640
    r = 700 + 34 * math.sin(a * 2)
    t = math.radians(130) - a * -1.0 * 0
    # from (-450, 465) it bends round the left side of the core and goes in under it
    t = math.radians(134) + a * math.radians(66)
    return np.array([r * math.cos(t) + 36 * (1 - min(1, a * 3)), r * math.sin(t) - 38 * (1 - min(1, a * 3))])


def plate_under(w):
    length = 2170
    for layer in range(3):
        n = 46
        for i in range(n):
            s = length * (i + 0.5) / n
            p, q = slab(s), slab(s + 6)
            along = W.unit(np.array([*(q - p), 0.0]))
            off = np.array([-along[1], along[0], 0.0])
            for k in range(9):
                z = -500 + 125 * k
                hot = max(0.0, (s - 1250) / 900)
                c = np.array([p[0], p[1], z]) - off * (46 * layer) + UP * 7 * math.sin(i * 1.9 + k * 2.3)
                if hot and ((i * 7 + k * 5 + layer * 3) % 17) / 17 < hot * 0.62:
                    continue                                                 # it is wearing away as it goes down
                if not 440 < np.linalg.norm(c) < 1105:
                    continue
                w.part = "sea floor"
                w.plate(c, off, along, (116, (24, 15, 15)[layer], length / n * 0.93), (SEA, W.BLUE, SEA)[layer])
    for i in range(9):                                                       # small mountains of the sea bed, on their way
        s = 60 + 78 * i
        p = slab(s)
        z = -430 + 860 * ((i * 0.7549) % 1)
        for j in range(3):
            c = np.array([p[0], p[1] + 34 + 34 * j, z])
            if np.linalg.norm(c) < 1120:
                w.part = "sea mounts"
                w.plate(c, UP, [math.cos(i), 0, math.sin(i)], (86 - 25 * j, 30, 86 - 25 * j), SEA)


def crust(x, z):
    """The top of the land: folds, tightest beside the trench, and the line of volcanoes behind them."""
    d = x + 330
    fold = 62 * math.sin(d / 46 + z / 210) * math.exp(-d / 360)
    return 560 + 120 * (1 - math.exp(-d / 150)) + fold - 0.00022 * z * z - 0.00028 * max(0, x - 250) ** 2


def land_over(w):
    for layer in range(4):
        for i in range(27):
            x = -320 + 46 * i
            for k in range(10):
                z = -520 + 116 * k
                deep = layer * 42
                y = crust(x, z) - deep
                if x < -320 + 58 * layer:                                    # the lip leans out over the trench
                    continue
                dx = (crust(x + 4, z) - crust(x - 4, z)) / 8
                p = np.array([x, y, z])
                if not 475 < np.linalg.norm(p) < 1115 or min(math.hypot(x - v[0], z - v[1]) for v in VOLCANOES) < 62:
                    continue
                w.part = "land"
                w.plate(p, [-dx, 1, 0], [0, 0, 1], (43 * math.hypot(1, dx), 15, 108), W.BLUE if layer in (1, 3) else LAND)


VOLCANOES = [(150, -350), (235, -60), (165, 230), (300, 440)]


def volcanoes(w):
    for v, (x, z) in enumerate(VOLCANOES):
        base = crust(x, z)
        tall = (250, 300, 230, 190)[v]
        for j in range(7):
            r = 150 - 17 * j
            m = max(8, int(math.tau * r / 62))
            for i in range(m):
                a = math.tau * (i + 0.5 * (j % 2)) / m
                p = np.array([x + r * math.cos(a), base + tall * (j + 0.5) / 7, z + r * math.sin(a)])
                if np.linalg.norm(p) > 1130:
                    continue
                w.part = "cone"
                w.plate(p, [math.cos(a) * 1.6, 1, math.sin(a) * 1.6], [math.cos(a), -1.6, math.sin(a)], (math.tau * r / m * 0.93, 15, 46), MELT if (i + v) % 4 == 0 else LAND)
        top = np.array([x, base + tall, z])
        for k in range(16 if v < 2 else 7):                                  # what it is throwing
            a = k * W.GOLDEN
            h = (150 if v < 2 else 60) * (0.35 + 0.65 * ((k * 0.7549) % 1))
            c = top + np.array([math.cos(a) * h * 0.62, h, math.sin(a) * h * 0.62])
            if np.linalg.norm(c) < 1140:
                w.part = "thrown"
                w.plate(c, [math.cos(a), 1, math.sin(a)], [math.sin(a), 0, -math.cos(a)], (27, 21, 32), MELT)


def rising(w):
    """The sweat: beads of melt leaving the slab and going up round the core to the volcanoes, joining on the way."""
    for v, (x, z) in enumerate(VOLCANOES):
        for b in range(3):
            z0 = z * 0.8 + (-80, 0, 80)[b]
            start = slab(1330 + 130 * b + 60 * v)
            s = np.array([start[0], start[1], z0])
            e = np.array([x, crust(x, z) - 190, z])
            pts = []
            for t in np.linspace(0, 1, 26):
                # round the right hand side of the core: swing the angle from under to above
                a0, a1 = math.atan2(s[1], s[0]) % math.tau - math.tau, math.atan2(e[1], e[0])
                a = a0 + (a1 - a0) * t
                r = math.hypot(s[0], s[1]) * (1 - t) + math.hypot(e[0], e[1]) * t + 40 * math.sin(t * 9 + b * 2) + (b - 1) * 44 * math.sin(math.pi * t)
                pts.append(np.array([r * math.cos(a), r * math.sin(a), z0 * (1 - t) + z * t]))
            pts = [p for p in pts if 460 < np.linalg.norm(p) < 1130]
            for i, p in enumerate(pts[1:-1], 1):
                along = pts[i + 1] - pts[i - 1]
                big = 0.62 + 0.55 * abs(math.sin(i * 0.9 + b + v))
                w.part = "melt"
                for q, d in ((0, W.tangent_pair(W.unit(along))[0]), (1, W.tangent_pair(W.unit(along))[1])):
                    w.plate(p + d * 19 * big, d, along, (40 * big, 13, 46 * big), MELT)
                    w.plate(p - d * 19 * big, d, along, (40 * big, 13, 46 * big), MELT)


def house(w):
    x, z, g = -70, -430, 1.9
    b = crust(x, z) + 22 + 22 * g
    for s in (-1, 1):
        w.part = "house"
        w.plate([x + 26 * s * g, b, z], [1, 0, 0], UP, (50 * g, 10, 44 * g), W.BLUE)
        w.plate([x, b, z + 26 * s * g], [0, 0, 1], UP, (44 * g, 10, 44 * g), W.BLUE)
        w.plate([x + 17 * s * g, b + 38 * g, z], [s, 1.1, 0], [0, 0, 1], (50 * g, 10, 66 * g), MELT)
    w.plate([x, b - 6 * g, z - 33 * g], [0, 0, 1], UP, (13 * g, 9, 28 * g), SEA)
    for q in (88, 262):
        w.rod([[x + q, b - 40, z - 12], [x + q, b + 46, z - 12]], 11, 11, 50, W.BLUE)
    for i in range(4):                                                       # the washing
        w.part = "washing"
        w.plate([x + 112 + 42 * i, b + 14 + 5 * math.sin(i * 2), z - 12 - 8 * math.sin(i)], [0.3 * math.sin(i * 2), 0, 1], UP, (31, 9, 46 + 12 * (i % 2)), (SEA, W.BLUE, MELT, SEA)[i])


def build(w):
    plate_under(w)
    land_over(w)
    volcanoes(w)
    rising(w)
    house(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "house", "washing", "cone", "melt", "thrown", "sea mounts", "sea floor", "land")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 180, -1160], [0, 60, 0], 104),
    "trench": eye([-330, 930, -760], [0, 610, -260], 96),
    "volcanoes": eye([700, 850, -620], [150, 700, 0], 98),
    "underneath": eye([330, -860, -640], [-60, -300, 0], 100),
}
PARTS = {"nucleus": "Oilrig", "membrane": "Seabed", "cytoplasm": ("Fossils", "streams"), "sky": "Notseenyou"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 4), ("Tern", "Space", 4), ("Hedgehog", "Time", 3), ("Koi", "Charge", 4))]
HIVES = []
