"""An islet in the pancreas: a round town of soft cells round the core where the sugar is counted, each packed with small dark parcels, a blood vessel winding in and out of it, and outside it bunches of grape-like glands on a branching pipe that takes their juice to lunch.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "bitofbothsides"
SEED = 2511
NAME = "Two Biscuits With It"
DESCRIPTION = "You had two biscuits. Nobody else knows. In here everybody knows. The round town in the middle is an islet, and all it does all day is count the grains of sugar going by in the blood. Fly in with the blood. It goes in at one side, winds between the houses and comes out at the other. When there are too many grains a house opens its door and puts its small parcels out in the road, and everywhere else in you a lot of cupboards open. When there are not enough, the houses round the edge put out a different parcel, and the cupboards give some back. The bunches of grapes outside have never been asked about sugar. They do gravy. Pint after pint of it, down the pipe, for whatever you eat next. It is a biscuit. It will be all right."
ORIGIN = {
    "maker": "an animal that eats at meal times and has to last until the next one",
    "today": "eleven in the morning, four minutes after the second biscuit",
    "needs": "somebody to count, a road to count beside, and parcels ready to go",
}
CELL, GRAPE, BLOOD = (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2])
UP = np.array([0.0, 1.0, 0.0])


def road(t):
    """The blood: in from the left, one and a half times round the town, out at the right."""
    f = math.pi * (1 + 3 * t)
    r = 590 + 34 * math.cos(9 * t)
    lat = 0.62 * math.sin(math.tau * t * 1.02 + 0.4)
    p = np.array([math.cos(f) * math.cos(lat), math.sin(lat), math.sin(f) * math.cos(lat)]) * r
    out = max(0, 0.09 - t, t - 0.91) / 0.09
    return p * (1 + 0.85 * out ** 1.3)


def vessel(w, line):
    """A pipe of blood with its windows, open along the side that faces away from the core."""
    n = len(line)
    for i in range(n):
        g = W.unit(line[min(n - 1, i + 1)] - line[max(0, i - 1)])
        o = W.unit(line[i] - g * (line[i] @ g))
        s = np.cross(g, o)
        far = np.linalg.norm(line[min(n - 1, i + 1)] - line[max(0, i - 1)]) / (2 if 0 < i < n - 1 else 1)
        for j in range(12):
            a = math.tau * (j + 0.5 * (i % 2)) / 12
            if math.cos(a) > 0.12:              # the open side, and the windows
                continue
            d = o * math.cos(a) + s * math.sin(a)
            w.part = "vessel"
            w.plate(line[i] + d * 66, d, g, (33, 13, far * 0.9), BLOOD)
        if i % 3 == 1:                                                       # what goes by: red cells, and the sugar
            w.part = "red cell"
            c = line[i] + s * (16 if i % 2 else -16)
            q = W.unit(o + g * 0.5)
            for k in range(6):
                b = math.tau * k / 6
                e = W.unit(np.cross(q, g)) * math.cos(b) + W.unit(np.cross(q, np.cross(q, g))) * math.sin(b)
                w.plate(c + o * 12 + e * 24, q, e, (24, 14, 20), BLOOD)
        elif i % 3 == 2:
            for k in range(3):
                w.part = "sugar"
                w.plate(line[i] + s * (k * 26 - 26) + o * 14 * (k % 2), W.unit(o + s * 0.3), g, (20, 20, 20), W.BLUE)


def house(w, c, r, i, line):
    """A cell: an open cup of soft plates, a pale nucleus, and its parcels crowded to the side where the road is."""
    near = line[np.argmin(np.linalg.norm(line - c, axis=1))]
    door = W.unit(near - c)
    edge = i % 4 == 0
    for d in W.fibonacci(46):
        if d @ door > 0.3:
            continue
        w.part = "house"
        w.plate(c + d * r, d, W.tangent_pair(d)[0], (r * 0.47, 13, r * 0.47), W.BLUE if (d @ door) > 0.08 else CELL)
    for d in W.fibonacci(12):
        w.part = "nucleus"
        w.plate(c - door * r * 0.34 + d * r * 0.27, d, W.tangent_pair(d)[0], (r * 0.24, 8, r * 0.24), W.BLUE)
    a, b = W.tangent_pair(door)
    for k in range(11):
        f, q = k * W.GOLDEN, math.sqrt((k + 0.5) / 11)
        p = c + door * r * (0.40 + 0.3 * ((k * 0.7549) % 1)) + (a * math.cos(f) + b * math.sin(f)) * r * 0.56 * q
        w.part = "parcel"
        w.plate(p, door, a, (25, 25, 25), GRAPE if edge else BLOOD)
    if i % 3 == 0:                                                           # an open one, putting its parcels out
        for k in range(4):
            w.part = "parcel out"
            w.plate(c + door * (r + 14 + 25 * k) + (a if k % 2 else b) * 15, door, a, (15, 15, 15), W.BLUE if k == 3 else BLOOD)


def town(w, line):
    done = []
    for i, d in enumerate(W.fibonacci(30)):
        for R in (590, 680, 760):
            c = d * (R + 14 * math.sin(i * 2.3))
            r = 104 + 11 * math.sin(i * 1.7)
            if np.linalg.norm(line - c, axis=1).min() < r + 74 or any(np.linalg.norm(c - q) < (r + s) * 1.02 for q, s in done):
                continue
            if d @ W.unit([0.1, 0.25, -1]) > 0.9:                             # the way in
                continue
            house(w, c, r, i, line)
            done.append((c, r))
            break


def grapes(w):
    """Bunches outside: each berry an open rosette of wedge cells with gravy grains, all on one branching pipe."""
    trunk = [np.array(p, float) for p in ((-1090, -300, 130), (-930, -520, 210), (-640, -760, 250), (-260, -890, 230), (180, -930, 160), (560, -850, 60), (840, -640, -40), (1010, -380, -60))]
    w.part = "pipe"
    w.rod(trunk, 58, 58, 84, W.BLUE)
    twigs = []
    for i, (base, d) in enumerate((((-930, -520, 210), (-0.3, 1, 0.7)), ((-640, -760, 250), (-0.2, -0.3, 1)), ((-640, -760, 250), (-0.6, -0.2, -1)), ((-260, -890, 230), (0, -0.05, 1)), ((-260, -890, 230), (0, 0.02, -1)),
                                   ((180, -930, 160), (0.1, 0.1, 1)), ((180, -930, 160), (0.1, 0, -1)), ((560, -850, 60), (0.3, -0.1, 1)), ((560, -850, 60), (0.2, -0.2, -1)), ((840, -640, -40), (0.4, 0.4, 1)), ((840, -640, -40), (0.2, 0.3, -1)), ((1010, -380, -60), (-0.1, 1, 0.3)))):
        b, d = np.array(base, float), W.unit(d)
        e = b + d * 330
        e = e * min(1.0, 990 / np.linalg.norm(e))
        m = (b + e) / 2
        m = m * (np.linalg.norm(b) / np.linalg.norm(m)) * 0.99
        m = m * min(1, 1000 / np.linalg.norm(m))
        w.part = "pipe"
        w.rod([b + (m - b) * 0.18, m, e], 27, 27, 62, W.BLUE)
        twigs.append((e, W.unit(e - m)))
    for i, (e, d) in enumerate(twigs):
        a, b = W.tangent_pair(d)
        for k in range(6):
            f = math.tau * k / 5 + i
            c = e + (a * math.cos(f) + b * math.sin(f)) * 112 - d * 20 if k < 5 else e + d * 104
            r = 64
            n = np.linalg.norm(c)
            if not 720 < n < 1085:
                continue
            for v in W.fibonacci(20):
                if v @ W.unit(-c) > 0.72:                                    # open on the side that is flown past
                    continue
                w.part = "grape"
                w.plate(c + v * r, v, W.tangent_pair(v)[0], (40, 15, 40), GRAPE)
                if (k + i) % 2 == 0:
                    w.part = "gravy"
                    w.plate(c + v * r * 0.42, v, W.tangent_pair(v)[0], (12, 12, 12), CELL)


def nerve(w):
    """One nerve that comes down from the top to say that lunch has been smelt."""
    pts = [np.array(p, float) for p in ((330, 1080, 180), (300, 960, 130), (180, 880, 60), (40, 800, 40), (-60, 720, 90))]
    w.part = "nerve"
    w.rod(pts, 34, 34, 60, CELL)
    for i, (at, d) in enumerate(((1, (-1, -0.3, 0.6)), (2, (0.9, -0.5, -0.4)), (3, (-0.8, -0.35, -0.7)), (4, (0.1, -0.5, 1)))):
        q = [pts[at] + W.unit(d) * s + np.array([0, -s * s / 1300.0, 0]) for s in (30, 130, 240, 350, 440)]
        q = [x for x in q if 640 < np.linalg.norm(x) < 1120]
        if len(q) > 1:
            w.part = "nerve"
            w.rod(q, 17, 17, 50, CELL)
            for v in W.fibonacci(8):
                w.plate(q[-1] + v * 22, v, W.tangent_pair(v)[0], (20, 9, 20), CELL)


def build(w):
    line = np.array([road(t) for t in np.linspace(0, 1, 118)])
    line = np.array([p for p in line if np.linalg.norm(p) < 1080])
    vessel(w, line)
    town(w, line)
    grapes(w)
    nerve(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 970), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "vessel", "red cell", "sugar", "house", "nucleus", "parcel", "pipe", "grape", "nerve", "gravy", "parcel out")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([160, 260, -1090], [0, -70, 0], 88),
    "road": eye([-1000, 90, -250], [-420, 40, 200], 100),
    "grapes": eye([80, -560, -640], [120, -930, 100], 104),
    "above": eye([-330, 1000, -330], [60, 200, 60], 100),
}
PARTS = {"nucleus": "Probablysour", "membrane": "Bloodstream", "cytoplasm": ("Solution", "layers"), "sky": "Hehashadthecake"}
FLORA = [
    {"species": "Mistletoe", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Space", 4), ("Firefly", "Charge", 5), ("Hedgehog", "Mass", 2), ("Beetle", "Time", 4))]
HIVES = []
