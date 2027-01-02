"""He was only colouring in the counties.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "neverneedafifth"
SEED = 2801
NAME = "You Will Never Need a Fifth"
DESCRIPTION = "He was colouring in a map of the counties, and he had four crayons. You are not allowed to put two the same next to each other. They can touch at a corner, and that does not count. He got to the end and he had not needed another one, and he thought that was funny, so he asked his brother, and his brother asked his teacher, and the teacher could not find a map that needed five. Nobody could. You can make the countries any shape you like. You can put one inside another one. They tried for a hundred and twenty-four years. In the end they gave it to a computer, and it looked at nearly two thousand maps for fifty days, and it said that four was enough. Some people were very upset, because nobody could check it. The rest of us went and got the crayons."
SUBJECT = "The four colour theorem, four color map theorem, map colouring, Guthrie, counties of England, neighbouring countries never the same colour, graph colouring, Appel and Haken computer proof, planar graph, globe of countries"
ORIGIN = {
    "maker": "a young man with a map and four crayons, who had only sat down to colour it in",
    "today": "the last one, and there is a crayon left that will do",
    "needs": "a country that nobody has thought of, and there isn't one",
}
FERN, PLUM, HONEY = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
CRAYONS = (FERN, PLUM, HONEY, W.BLUE)           # that is all of them
R = 790.0
FRONT = W.unit(np.array([0.10, 0.16, -1.0]))


def counties():
    """Thirty-four countries of any shape you like, and no two neighbours the same. It is worked out, not chosen."""
    rng = np.random.default_rng(17)
    seat = W.fibonacci(34) + rng.normal(scale=0.15, size=(34, 3))
    seat /= np.linalg.norm(seat, axis=1)[:, None]
    tile = W.fibonacci(2900)
    bent = tile + 0.085 * np.sin(5.3 * tile[:, [1, 2, 0]] + 1.1) + 0.045 * np.sin(12.1 * tile[:, [2, 0, 1]])
    near = bent @ seat.T
    own = near.argmax(1)
    order = np.sort(near, axis=1)
    edge = order[:, -1] - order[:, -2] < 0.021
    touch = [set() for _ in range(34)]
    for i, d in enumerate(tile):
        for j in np.nonzero(tile @ d > math.cos(0.082))[0]:
            if own[i] != own[j]:
                touch[own[i]].add(own[j])
    size = np.bincount(own, minlength=34)
    todo = sorted(range(34), key=lambda i: -len(touch[i]))
    paint, used = {}, [0, 0, 0, 0]

    def colour(k):
        if k == len(todo):
            return True
        me = todo[k]
        for c in sorted(range(4), key=lambda c: used[c]):
            if all(paint.get(n) != c for n in touch[me]):
                paint[me] = c
                used[c] += size[me]
                if colour(k + 1):
                    return True
                used[c] -= size[me]
                del paint[me]
        return False
    assert colour(0)
    return tile, own, edge, paint


def crayon(w, tip, back, dom, long=400.0, r=36.0):
    """A crayon with its paper on, worn down a bit."""
    d = W.unit(back)
    a, b = W.tangent_pair(d)
    n = 9
    for m in range(int(long / 34)):
        x = 17 + 34 * m
        q = r * min(1.0, 0.30 + x / 95)
        for k in range(n):
            g = math.tau * k / n
            o = a * math.cos(g) + b * math.sin(g)
            p = tip + d * x + o * q
            if fits(p, 440, 1145):
                w.part = "crayon"
                w.plate(p, o, d, (math.tau * q / n * 0.92, 13, 31), W.BLUE if m in (4, 9) and dom != W.BLUE else dom if dom != W.BLUE or m not in (4, 9) else FERN)


def build(w):
    tile, own, edge, paint = counties()
    last = own[(tile @ FRONT).argmax()]                                      # the one that is being done now
    middle = W.unit(tile[own == last].mean(0))
    a, b = W.tangent_pair(middle)
    for i, d in enumerate(tile):
        g = math.acos(np.clip(d @ FRONT, -1, 1))
        if g < 0.62 and own[i] != last:                                      # not drawn yet: you can come in here
            continue
        if own[i] == last:
            continue
        s = np.cross(d, a)
        if edge[i]:
            continue
        w.part = "country"
        hill = 26 * math.sin(3.0 * d[0] + 2) * math.sin(4.0 * d[1])
        w.plate(d * (R + hill), d, s, (52, 12, 46), CRAYONS[paint[own[i]]])
        if i % 41 == 7:                                                      # its chief town
            for m in range(3):
                w.part = "town"
                w.plate(d * (R + hill - 20 - 23 * m), s, d, (30 - 8 * m, 30 - 8 * m, 21), W.BLUE if paint[own[i]] < 3 else FERN)
    where = [(0.72, 0.42, 0), (-0.80, 0.30, 1), (0.62, -0.62, 2), (-0.55, -0.72, 3)]
    for x, y, k in where:
        tip = W.unit(np.array([x * 0.86, y * 0.86, -0.74])) * 850
        crayon(w, tip, W.unit(np.array([x * 0.9, y * 0.9, -0.62])) * 0.35 + np.array([x, y, 0.05]) * 0.8 + np.array([0.3 if x < 0 else -0.2, 0.25, 0]), CRAYONS[k])
        for m in range(9):                                                   # the scribble it has just done
            q = tip * 0.955 + np.array([26.0 * (m - 4), 34 * (-1) ** m, 0])
            w.part = "scribble"
            w.plate(q, tip, np.array([0.55 * (-1) ** m, 1, 0]), (15, 9, 70), CRAYONS[k])
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "crayon", "scribble", "town", "country")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 90, -1174], [0, 0, 0], 118),
    "crayons": eye([260, 380, -1080], [200, 60, -300], 100),
    "side": eye([1150, 160, 160], [0, 0, 0], 112),
    "inside": eye([-330, 180, -520], [500, -120, 420], 104),
}
PARTS = {"nucleus": "Puzzlecube", "membrane": "Spillikins", "cytoplasm": ("Wager", "layers"), "sky": "Vigil"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
