"""Inside a lump of iron: rooms of small magnets, all pointing one way in each room and another way in the next, with walls between where they turn round by degrees.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "badlittlemagnets"
SEED = 2638
NAME = "Everybody Near Me Agrees"
DESCRIPTION = "Everybody in this room points the same way. They are quite sure about it. Everybody in the next room is quite sure too, and they point the other way, and if you walk from the one to the other nobody is ever more than a little bit different from the person beside them. So from outside it is not a magnet at all. Then somebody comes along with a big one, and the rooms that agree with it get bigger, and the walls go by with a crackle."
ORIGIN = {
    "maker": "a lump of iron, cooling down, with nobody in charge",
    "today": "just before somebody comes along with a big one",
    "needs": "a great many small magnets who only ever ask the one beside them",
}
UP = np.array([0.0, 1.0, 0.0])
ROOMS = 13


def rooms():
    seeds = [W.unit(d + 0.22 * np.array([math.sin(i * 3.1), math.cos(i * 2.3), math.sin(i * 1.7)])) for i, d in enumerate(W.fibonacci(ROOMS))]
    ways = [W.unit(v) for v in ([1, 0, 0], [0, 1, 0], [0, 0, 1])]
    pick, sign = [], []
    for i, s in enumerate(seeds):                                            # nobody has the same way of pointing as the room next door
        near = sorted(range(i), key=lambda j: -float(seeds[j] @ s))[:3]
        used = [pick[j] for j in near]
        flat = [1 - abs(float(s @ v)) for v in ways]
        order = sorted(range(3), key=lambda k: (used.count(k), -flat[k]))
        pick.append(order[0])
        sign.append(1 if i % 2 else -1)
    return seeds, ways, pick, sign


def magnet(w, p, out, way, size, dom, part):
    """One small magnet: an arrow, so that you can see what it thinks."""
    way = W.unit(way)
    side = np.cross(way, out)
    if np.linalg.norm(side) < 0.2:
        side = W.tangent_pair(way)[0]
    side = W.unit(side)
    n = np.cross(side, way)
    w.part = part
    w.plate(p - way * size * 0.13, n, way, (size * 0.20, size * 0.17, size * 0.62), dom)
    for e in (-1, 1):
        w.plate(p + way * size * 0.30 + side * e * size * 0.135, n, way - side * e * 0.9, (size * 0.17, size * 0.17, size * 0.40), dom)


def build(w):
    seeds, ways, pick, sign = rooms()
    look = W.unit([-0.35, 0.30, -0.89])                                      # a piece has been cut out here, to see in by
    for layer, (r, n, size) in enumerate(((575, 330, 92), (815, 470, 112), (1065, 330, 128))):
        for i, d in enumerate(W.fibonacci(n)):
            if d @ look > (0.80, 0.66, 0.30)[layer]:
                continue
            score = sorted(((float(d @ s), k) for k, s in enumerate(seeds)), reverse=True)
            (s1, k1), (s2, k2) = score[0], score[1]
            gap = math.acos(min(1, s2)) - math.acos(min(1, s1))
            v1 = ways[pick[k1]] * sign[k1]
            v2 = ways[pick[k2]] * sign[k2]
            p = d * r
            wall = 0.15 - 0.02 * layer
            if gap < wall:                                                   # in the wall they turn round by degrees, and for a moment they all stand up
                t = 0.5 - 0.5 * gap / wall
                way = v1 * (1 - t) + v2 * t + d * 1.7 * t
                magnet(w, p, W.tangent_pair(d)[0], way, size * 1.08, W.BLUE, "walls")
            elif layer < 2 or k1 % 3 == 0:                                   # on the outside only a few whole rooms are left standing
                magnet(w, p, d, v1, size, W.TEAMS[pick[k1]], "rooms")
    c = np.array([-560.0, 930, -190])                                        # here it comes
    way = W.unit([0.62, -0.75, 0.16])
    a, b = W.tangent_pair(way)
    for j in range(5):
        for e, f in ((a, b), (b, a), (-a, b), (-b, a)):
            p = c - way * 58 * (j - 1) + e * 62
            if np.linalg.norm(p) < 1120:
                w.part = "a big one"
                w.plate(p, e, way, (112, 16, 52), W.BLUE if j == 0 else W.TEAMS[0 if j < 3 else 2])
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a big one", "rooms", "walls")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-200, 210, -690], [200, -50, 420], 108),
    "lump": eye([-420, 360, -1040], [0, 0, 0], 104),
    "wall": eye([-330, 90, -760], [-560, 60, 300], 104),
    "above": eye([330, 1080, -300], [0, 60, 0], 104),
}
PARTS = {"nucleus": "Shehasawarmheart", "membrane": "Flats", "cytoplasm": ("Filings", "streams"), "sky": "Laboratory"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Penguin", "Mass", 4), ("Starling", "Space", 5), ("Beetle", "Charge", 3), ("Gecko", "Time", 3))]
HIVES = []
